#!/usr/bin/env python3
import argparse
import os
import sys
import time
import shutil
import cv2
import math

RESET        = "\x1b[0m"
HIDE_CURSOR  = "\x1b[?25l"
SHOW_CURSOR  = "\x1b[?25h"
ALT_SCREEN   = "\x1b[?1049h"
EXIT_ALT     = "\x1b[?1049l"
CURSOR_HOME  = "\x1b[H"
SYNC_START   = "\x1b[?2026h"
SYNC_END     = "\x1b[?2026l"

def get_terminal_size():
    size = shutil.get_terminal_size((80, 24))
    return size.columns, size.lines - 1

def frame_to_ascii_blocks(frame_bgr, target_w, target_h):
    # Resize gambar dengan interpolasi AREA (bagus untuk downscale)
    resized = cv2.resize(frame_bgr, (target_w, target_h), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    
    lines = []
    for y in range(0, target_h, 2):
        row_parts = []
        for x in range(target_w):
            r1, g1, b1 = rgb[y, x]
            if y + 1 < target_h:
                r2, g2, b2 = rgb[y + 1, x]
            else:
                r2, g2, b2 = r1, g1, b1
                
            fg_ansi = f"\x1b[38;2;{r1};{g1};{b1}m"
            bg_ansi = f"\x1b[48;2;{r2};{g2};{b2}m"
            row_parts.append(f"{fg_ansi}{bg_ansi}▀")
        
        row_parts.append(RESET)
        lines.append("".join(row_parts))
        
    return lines

def render_video(video_path, width=None, fps_target=30, ratio=0.55, fit_mode=False):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Tidak bisa buka video: {video_path}", file=sys.stderr)
        sys.exit(1)

    vid_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    vid_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    video_ratio = vid_w / vid_h

    term_cols, term_lines = get_terminal_size()
    
    if width:
        ascii_w = width
    else:
        ascii_w = term_cols - 2

    # --- PERHITUNGAN LEBAR & TINGGI ---
    # Dalam half-block, 1 baris karakter = 2 piksel vertikal.
    # Jadi tinggi piksel (px_h) adalah ascii_h * 2.
    # Rasio px_h / px_w harus mengikuti rasio video.
    
    ascii_h = int((ascii_w / video_ratio) * ratio)
    
    # Jika mode --fit aktif, pastikan tinggi tidak melebihi terminal
    if fit_mode and ascii_h > term_lines:
        ascii_h = term_lines
        ascii_w = int(ascii_h * video_ratio / ratio)
        
    # Pastikan minimal 2 baris (karena half-block butuh 2 piksel)
    ascii_h = max(2, ascii_h)
    ascii_w = max(2, ascii_w)

    target_px_w = ascii_w
    target_px_h = ascii_h * 2

    frame_delay = 1.0 / fps_target if fps_target > 0 else 1.0 / src_fps

    print(f"🎬 Video: {vid_w}x{vid_h} | Render: {ascii_w}x{ascii_h} chars (Rasio: {ratio})", file=sys.stderr)
    print("Tekan Ctrl+C untuk berhenti.\n", file=sys.stderr)
    time.sleep(0.5)

    out = sys.stdout
    out.write(ALT_SCREEN)
    out.write(HIDE_CURSOR)
    out.flush()

    try:
        while True:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            next_time = time.time()

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                lines = frame_to_ascii_blocks(frame, target_px_w, target_px_h)

                payload = [SYNC_START, CURSOR_HOME]
                for i, line in enumerate(lines):
                    payload.append(line)
                    if i < len(lines) - 1:
                        payload.append("\r\n")
                payload.append(SYNC_END)

                out.write("".join(payload))
                out.flush()

                next_time += frame_delay
                sleep_for = next_time - time.time()
                if sleep_for > 0:
                    time.sleep(sleep_for)

    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        out.write(RESET)
        out.write(SHOW_CURSOR)
        out.write(EXIT_ALT)
        out.flush()
        print("✅ Selesai.", file=sys.stderr)

def main():
    parser = argparse.ArgumentParser(description="Video -> Full Color Half-Block Terminal ASCII")
    parser.add_argument("input", help="Path video")
    parser.add_argument("-w", "--width", type=int, help="Lebar karakter (opsional)")
    parser.add_argument("--fps", type=float, default=30.0, help="FPS (default: 30)")
    parser.add_argument("--ratio", type=float, default=0.55, 
                        help="Rasio karakter terminal. Default 0.55. "
                             "Kecilkan (misal 0.45) jika gambar terlihat terlalu tinggi/memanjang. "
                             "Besarkan (misal 0.65) jika gambar terlihat terlalu pendek/gepeng.")
    parser.add_argument("--fit", action="store_true", 
                        help="Paksa video agar muat di layar (berguna untuk video portrait/TikTok)")
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        print(f"❌ File tidak ditemukan: {args.input}", file=sys.stderr)
        sys.exit(1)

    render_video(args.input, width=args.width, fps_target=args.fps, ratio=args.ratio, fit_mode=args.fit)

if __name__ == "__main__":
    main()