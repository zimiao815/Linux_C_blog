"""封面合成：豆包底图（默认 images/cover-doubao/v4-portrait.png，可传参指定） 居中裁 900×383，左侧叠加标题文字。不加水印。
运行：/Users/zhaodan/.workbuddy/binaries/python/envs/default/bin/python make_cover_38.py
"""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

ART = Path(__file__).resolve().parent
W, H, S = 900, 383, 3
ORANGE, WHITE, SOFT = (255, 150, 60), (255, 255, 255), (190, 210, 240)


def cjk(size, bold=True):
    return ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", size * S, index=8 if bold else 2)


def mono(size):
    return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size * S, index=1)


bg = Image.open(ART / (sys.argv[1] if len(sys.argv) > 1 else "images/cover-doubao/v4-portrait.png")).convert("RGB")
h = round(bg.height * W / bg.width)
bg = bg.resize((W, h), Image.LANCZOS)
top = (h - H) // 2
bg = bg.crop((0, top, W, top + H)).resize((W * S, H * S), Image.LANCZOS)
# 左侧压暗渐变，保证标题在照片上清晰可读
shade = Image.new("L", bg.size, 0)
sd = ImageDraw.Draw(shade)
for x in range(0, 600 * S):
    sd.line([(x, 0), (x, H * S)], fill=int(215 * max(0.0, 1 - x / (600 * S)) ** 1.3))
bg = Image.composite(Image.new("RGB", bg.size, (6, 14, 36)), bg, shade)
d = ImageDraw.Draw(bg)


def t(x, y, s, font, fill):
    d.text((x * S, y * S), s, font=font, fill=fill, anchor="ls")


X = 44
t(X, 92, "进程基础 · 第 5 期", cjk(20), ORANGE)
# 主标题：status ≠ 退出码
f_code_big, f_cn_big = mono(52), cjk(54)
x = X
for s, f, c in (("status", f_code_big, WHITE), (" ≠ ", f_cn_big, ORANGE), ("退出码", f_cn_big, WHITE)):
    t(x, 172, s, f, c)
    x += d.textlength(s, font=f) / S
# 反常识的实测结果
f_code = mono(23)
x = X
for s, c in (("_exit(3)", WHITE), (" → ", ORANGE), ("status = 0x0300", ORANGE)):
    t(x, 232, s, f_code, c)
    x += d.textlength(s, font=f_code) / S
t(X, 290, "waitpid 拿到的结束状态，该怎么读？", cjk(22, bold=False), SOFT)

bg.resize((W, H), Image.LANCZOS).save(ART / "cover-38-waitpid.png", optimize=True)
print(ART / "cover-38-waitpid.png")
