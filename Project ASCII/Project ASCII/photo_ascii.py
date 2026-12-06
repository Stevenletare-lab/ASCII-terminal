import argparse
import os
import sys
from PIL import Image, ImageOps

# Karakter dari gelap -> terang
ASCII_CHARS = "█▓▒░"

RESET = "\x1b[0m"


def resize_image(image: Image.Image, new_width: int) -> Image.Image:
    """Resize sambil menjaga rasio aspek (dikoreksi untuk karakter terminal)."""
    width, height = image.size
    # Karakter terminal biasanya ~2x lebih tinggi dari lebar -> faktor 0.55
    ratio = (height / width) * 0.5
    new_height = max(1, int(new_width * ratio))
    return image.resize((new_width, new_height), Image.LANCZOS)


def pixel_to_char(p: int) -> str:
    return ASCII_CHARS[p * len(ASCII_CHARS) // 256]


def to_ansi(r: int, g: int, b: int, ch: str) -> str:
    """Bungkus karakter dengan ANSI truecolor (foreground)."""
    return f"\x1b[38;2;{r};{g};{b}m{ch}"


def image_to_ascii_colored(image: Image.Image, new_width: int, color: bool = True) -> str:
    image = ImageOps.exif_transpose(image)
    image = resize_image(image, new_width)

    rgb_img = image.convert("RGB")
    gray_img = image.convert("L")

    rgb_pixels = list(rgb_img.getdata())
    gray_pixels = list(gray_img.getdata())
    w = rgb_img.width
    h = rgb_img.height

    lines = []
    for y in range(h):
        row = []
        for x in range(w):
            idx = y * w + x
            g = gray_pixels[idx]
            ch = pixel_to_char(g)
            if color:
                r, gg, b = rgb_pixels[idx]
                row.append(to_ansi(r, gg, b, ch))
            else:
                row.append(ch)
        if color:
            row.append(RESET)
        lines.append("".join(row))
    return "\n".join(lines)


def ansi_to_html(ansi_text: str) -> str:
    """Konversi ANSI truecolor sederhana ke HTML <span style=color>."""
    import re
    out_lines = []
    for line in ansi_text.split("\n"):
        # ganti "\x1b[38;2;R;G;Bm<char>" -> <span style="color:rgb(R,G,B)">char</span>
        def repl(m):
            r, g, b, ch = m.group(1), m.group(2), m.group(3), m.group(4)
            # escape html
            ch = (ch.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;"))
            return f'<span style="color:rgb({r},{g},{b})">{ch}</span>'
        line = re.sub(r"\x1b\[38;2;(\d+);(\d+);(\d+)m(.)", repl, line)
        line = line.replace(RESET, "")
        out_lines.append(line)
    return "\n".join(out_lines)


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>ASCII Art</title>
<style>
  body {{ background:#111; margin:0; padding:20px; }}
  pre {{
    font-family: 'Courier New', monospace;
    font-size: 8px;
    line-height: 1;
    letter-spacing: 0;
    white-space: pre;
    margin: 0;
  }}
</style>
</head>
<body>
<pre>{content}</pre>
</body>
</html>
"""


def build_argparser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Konversi foto -> ASCII art berwarna di terminal."
    )
    p.add_argument("input", help="Path foto (jpg/png/bmp/webp/dll)")
    p.add_argument("-w", "--width", type=int, default=100,
                   help="Lebar karakter (default: 100). Contoh: 80, 120, 160")
    p.add_argument("--no-color", action="store_true",
                   help="Matikan warna (ASCII grayscale polos)")
    p.add_argument("-o", "--output", default=None,
                   help="Simpan hasil ke file .txt (ANSI). Contoh: hasil.txt")
    p.add_argument("--html", default=None,
                   help="Simpan hasil ke file .html (bisa dibuka di browser)")
    p.add_argument("--invert", action="store_true",
                   help="Balik terang/gelap (berguna untuk background terang)")
    return p


def main():
    args = build_argparser().parse_args()

    if not os.path.isfile(args.input):
        print(f"❌ File tidak ditemukan: {args.input}", file=sys.stderr)
        sys.exit(1)

    try:
        with Image.open(args.input) as img:
            if args.invert:
                img = ImageOps.invert(img.convert("RGB"))
            art = image_to_ascii_colored(
                img,
                new_width=args.width,
                color=not args.no_color,
            )
    except Exception as e:
        print(f"❌ Gagal memproses gambar: {e}", file=sys.stderr)
        sys.exit(1)

    # Tampilkan di terminal
    print(art)

    # Simpan .txt (ANSI)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(art)
        print(f"\n✅ Disimpan (ANSI .txt): {args.output}", file=sys.stderr)

    # Simpan .html (warna tetap)
    if args.html:
        if args.no_color:
            # versi polos -> bungkus <pre> biasa
            html = HTML_TEMPLATE.format(content=art)
        else:
            html = HTML_TEMPLATE.format(content=ansi_to_html(art))
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"✅ Disimpan (HTML): {args.html}", file=sys.stderr)


if __name__ == "__main__":
    main()