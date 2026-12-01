"""Make 1080x1920 story image and reel frames in the ai_fukugyo_lab001 style."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import make_slides as ms

W, H = 1080, 1920
def bg():
    tl, br = (14, 30, 63), (21, 159, 159)
    img = Image.new("RGB", (W, H)); px = img.load()
    for y in range(H):
        for x in range(W):
            t = x / W * 0.45 + y / H * 0.55
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(tl, br))
    return img
BG = bg()

def frame(big, small=None, tag=None, big_size=120, yellow_big=False):
    img = BG.copy(); d = ImageDraw.Draw(img)
    ms.sparkle(d, 900, 330, 80, ms.YELLOW); ms.sparkle(d, 970, 440, 34, ms.YELLOW)
    if tag:
        f = ms.font(48); d.text((90, 520), tag, font=f, fill=ms.YELLOW)
    f = ms.font(big_size); lines = big.split("\n")
    y = 640
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f,
               fill=ms.YELLOW if yellow_big else ms.WHITE)
        y += int(big_size * 1.35)
    if small:
        fs = ms.font(54, bold=False); y += 60
        for ln in small.split("\n"):
            d.text(((W - d.textlength(ln, font=fs)) / 2, y), ln, font=fs, fill=ms.WHITE)
            y += 80
    fo = ms.font(40, bold=False)
    s = "@ai_fukugyo_lab001"
    d.text(((W - d.textlength(s, font=fo)) / 2, 1640), s, font=fo, fill=ms.WHITE)
    return img

out = sys.argv[1]
reel = [
    ("AIの答え、\nズレていませんか?", "頼み方を、4点で見直します", None, 3),
    ("① 役割", "AIに役割を渡す\n例:あなたはSNS担当です", "STEP 1", 4),
    ("② 目的", "何のための依頼かを伝える", "STEP 2", 3),
    ("③ 条件", "文字数や口調を決める", "STEP 3", 3),
    ("④ 形式", "箇条書き・表など\n形を決める", "STEP 4", 3),
    ("保存して、\n次の依頼で\n試してみてね", "答えは最後に自分で確認", None, 4),
]
for i, (b, s, t, sec) in enumerate(reel, 1):
    frame(b, s, t, big_size=100 if i == 1 else 120, yellow_big=bool(t)).save(f"{out}/reel_{i:02d}.png")
with open(f"{out}/reel_list.txt", "w") as fh:
    for i, r in enumerate(reel, 1):
        fh.write(f"file 'reel_{i:02d}.png'\nduration {r[3]}\n")
    fh.write(f"file 'reel_{len(reel):02d}.png'\n")
frame("AIへの頼み方\n4点の型", "① 役割 ② 目的\n③ 条件 ④ 形式\n\nくわしくはプロフィールの\n投稿から見てね", "新しい投稿をまとめました", big_size=110).convert("RGB").save(f"{out}/story.jpg", quality=92)
