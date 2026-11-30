"""Generate carousel slides (1080x1350 JPEG) in the ai_fukugyo_lab001 style.

Usage: python3 make_slides.py slides.json OUT_ROOT
slides.json: [{"date": "...", "title": ["line1","line2"], "subtitle": "...",
               "pages": [["heading", "body"], ...]}]
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
M = 90
YELLOW = (255, 213, 100)
WHITE = (255, 255, 255)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
JP = 0  # index of JP face inside the ttc


def font(size, bold=True):
    path = FONT if bold else FONT_R
    for idx in range(10):
        f = ImageFont.truetype(path, size, index=idx)
        if "JP" in f.getname()[0]:
            return f
    return ImageFont.truetype(path, size)


def background():
    tl, br = (14, 30, 63), (21, 159, 159)
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            t = (x / W * 0.45 + y / H * 0.55)
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(tl, br))
    return img


BG = None


def wrap(draw, text, f, width):
    lines, cur = [], ""
    no_start = "、。,.)」』!?ー〜ぁぃぅぇぉっゃゅょ"
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        if draw.textlength(cur + ch, font=f) > width and cur:
            if ch in no_start:
                lines.append(cur[:-1]); cur = cur[-1] + ch
            else:
                lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def sparkle(d, cx, cy, r, color):
    k = r * 0.18
    pts = [(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k),
           (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)]
    d.polygon(pts, fill=color)


def footer(d, n, total):
    f = font(34, bold=False)
    d.text((M, 1252), "@ai_fukugyo_lab001", font=f, fill=WHITE)
    s = f"{n}/{total}"
    d.text((W - M - d.textlength(s, font=f), 1252), s, font=f, fill=WHITE)


def cover(title_lines, subtitle, total):
    img = BG.copy(); d = ImageDraw.Draw(img)
    sparkle(d, 900, 240, 95, YELLOW)
    sparkle(d, 975, 370, 40, YELLOW)
    ft = font(100)
    y = 440
    for line in title_lines:
        d.text((M, y), line, font=ft, fill=WHITE)
        y += 139
    y += 10
    d.rounded_rectangle((M, y, M + 220, y + 12), radius=6, fill=YELLOW)
    if subtitle:
        d.text((M, y + 55), subtitle, font=font(50, bold=False), fill=WHITE)
    footer(d, 1, total)
    return img


def page(head, body, n, total):
    img = BG.copy(); d = ImageDraw.Draw(img)
    d.text((M, 212), head, font=font(78), fill=YELLOW)
    d.rounded_rectangle((M, 320, M + 160, 330), radius=5, fill=WHITE)
    fb = font(54, bold=False)
    y = 400
    for para in body.split("\n"):
        for line in wrap(d, para, fb, W - 2 * M):
            d.text((M, y), line, font=fb, fill=WHITE)
            y += 87
    footer(d, n, total)
    return img


def main():
    global BG
    specs = json.load(open(sys.argv[1], encoding="utf-8"))
    root = sys.argv[2]
    BG = background()
    for s in specs:
        out = os.path.join(root, s["date"]); os.makedirs(out, exist_ok=True)
        total = 1 + len(s["pages"])
        cover(s["title"], s.get("subtitle", ""), total).save(
            os.path.join(out, "01.jpg"), quality=92)
        for i, (h, b) in enumerate(s["pages"], start=2):
            page(h, b, i, total).save(os.path.join(out, f"{i:02d}.jpg"), quality=92)
        print(s["date"], total)


if __name__ == "__main__":
    main()
