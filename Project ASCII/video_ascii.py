#!/usr/bin/env python3
"""
Video -> ASCII art berwarna, SUPER SMOOTH.
Teknik:
  - Alternate screen buffer (layar terpisah, tidak merusak scrollback)
  - Fixed canvas (tinggi & lebar sama tiap frame) -> tidak ada sisa frame
  - Padding spasi (baris selalu full width)
  - Single write() per frame (anti tearing)
  - Sync output kalau terminal mendukung (Kitty/WezTerm/iTerm2)
"""

import argparse
import os
import sys
import time
import shutil

import cv2
from PIL import Image

ASCII_CHARS = "█▓▒░"

RESET        = "\x1b[0m"
HIDE_CURSOR  = "\x1b[?25l"
SHOW_CURSOR  = "\x1b[?25h"
ALT_SCREEN   = "\x1b[?1049h"   # masuk alternate screen
EXIT_ALT     = "\x1b[?1049l"   # keluar, restore layar asli
CURSOR_HOME  = "\x1b[H"
SYNC_START   = "\x1b[?2026h"
SYNC_END     = "\x1b[?2026l"


def resize_frame(frame_bgr, new_width: int):
    h, w = frame_bgr.shape[:2]
    ratio = (h / w) * 0.55
    new_height = max(1, int(new_width * ratio))
    resized = cv2.resize(frame_bgr, (new_width, new_height),
                         interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    pil_rgb = Image.fromarray(rgb)
    pil_gray = pil_rgb.convert("L")
    return pil_rgb, pil_gray


def frame_to_lines(frame_bgr, width: int, color: bool, canvas_h: int,
                   canvas_w: int):
    """
    Kembalikan list string sepanjang canvas_h.
    Tiap baris di-pad/dipotong sehingga visual width == canvas_w.
    """
    pil_rgb, pil_gray = resize_frame(frame_bgr, width)
    rgb_px  = list(pil_rgb.getdata())
    gray_px = list(pil_gray.getdata())
    w, h    = pil_rgb.width, pil_rgb.height
    n       = len(ASCII_CHARS)

    lines = []
    for y in range(canvas_h):
        if y < h:
            row = []
            for x in range(w):
                idx = y * w + x
                ch  = ASCII_CHARS[gray_px[idx] * n // 256]
                if color:
                    r, g, b = rgb_px[idx]
                    row.append(f"\x1b[38;2;{r};{g};{b}m{ch}")
                else:
                    row.append(ch)
            s = "".join(row)
            if color:
                s += RESET
            # pad sisa lebar canvas dengan spasi
            pad = canvas_w - w
            if pad > 0:
                s += " " * pad
        else:
            # baris kosong (di bawah gambar) -> full spasi
            s = " " * canvas_w
        lines.append(s)
    return lines


def build_frame_payload(lines, canvas_h: int, first: bool) -> str:
    """
    Susun satu string besar: cursor-home + semua baris + newline.
    Tidak pernah clear screen -> tidak flicker.
    """
    parts = []
    parts.append(SYNC_START)
    parts.append(CURSOR_HOME)
    for i, line in enumerate(lines):
        parts.append(line)
        if i < canvas_h - 1:
            parts.append("\r\n")   # CR+LF biar konsisten di semua terminal
    parts.append(RESET)
    parts.append(SYNC_END)
    return "".join(parts)


def compute_canvas(width: int, video_w: int, video_h: int):
    ratio = (video_h / video_w) * 0.55
    canvas_h = max(1, int(width * ratio))
    return canvas_h, width


def render_video(video_path, width, fps_target, color, loop, max_seconds):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Tidak bisa buka video: {video_path}", file=sys.stderr)
        sys.exit(1)

    src_fps      = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frame_count  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    vid_w        = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))  or 1
    vid_h        = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 1
    duration     = frame_count / src_fps if src_fps else 0

    canvas_h, canvas_w = compute_canvas(width, vid_w, vid_h)

    if fps_target and fps_target > 0:
        step        = max(1, int(round(src_fps / fps_target)))
        frame_delay = 1.0 / fps_target
    else:
        step        = 1
        frame_delay = 1.0 / src_fps

    # Cek terminal cukup besar
    term = shutil.get_terminal_size((80, 24))
    if canvas_w > term.columns or canvas_h > term.lines - 1:
        print(f"⚠️  Canvas {canvas_w}x{canvas_h} > terminal "
              f"{term.columns}x{term.lines}. Perkecil -w.",
              file=sys.stderr)

    print(f"🎬 {os.path.basename(video_path)}  "
          f"({src_fps:.1f} fps, {duration:.1f}s)  "
          f"→ canvas {canvas_w}x{canvas_h} @ ~{1/frame_delay:.1f} fps",
          file=sys.stderr)
    print("Tekan Ctrl+C untuk berhenti.\n", file=sys.stderr)
    time.sleep(0.4)

    out = sys.stdout
    out.write(ALT_SCREEN)
    out.write(HIDE_CURSOR)
    out.flush()

    start_wall = time.time()
    try:
        while True:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            frame_idx   = 0
            next_time   = time.time()
            first_frame = True

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_idx % step == 0:
                    lines = frame_to_lines(frame, width, color,
                                           canvas_h, canvas_w)
                    payload = build_frame_payload(lines, canvas_h, first_frame)

                    out.write(payload)
                    out.flush()

                    first_frame = False

                    next_time += frame_delay
                    sleep_for = next_time - time.time()
                    if sleep_for > 0:
                        time.sleep(sleep_for)

                    if max_seconds and (time.time() - start_wall) > max_seconds:
                        raise KeyboardInterrupt

                frame_idx += 1

            if not loop:
                break
            time.sleep(0.3)
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        out.write(RESET)
        out.write(SHOW_CURSOR)
        out.write(EXIT_ALT)
        out.flush()
        print("✅ Selesai.", file=sys.stderr)


def build_argparser():
    p = argparse.ArgumentParser(
        description="Video -> ASCII art super smooth (alternate screen).")
    p.add_argument("input")
    p.add_argument("-w", "--width", type=int, default=80)
    p.add_argument("--fps", type=float, default=15.0)
    p.add_argument("--no-color", action="store_true")
    p.add_argument("--loop", action="store_true")
    p.add_argument("--max-seconds", type=float, default=None)
    return p


def main():
    args = build_argparser().parse_args()
    if not os.path.isfile(args.input):
        print(f"❌ File tidak ditemukan: {args.input}", file=sys.stderr)
        sys.exit(1)
    render_video(args.input, args.width, args.fps,
                 not args.no_color, args.loop, args.max_seconds)


if __name__ == "__main__":
    main()