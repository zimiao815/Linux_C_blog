"""程序绘制正文配图 img-waitpid-status-ai.png（AI 生图工具会员到期后的替代方案）。
内容与 generate_images.py 中 status 提示词一致。1080×1080。
运行：/Users/zhaodan/.workbuddy/binaries/python/envs/default/bin/python draw_status.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "img-waitpid-status-ai.png"
S = 2  # 超采样
W, H = 1080, 1080
BLUE, CYAN, ORANGE, GRAY = "#1F3A5F", "#1597A8", "#E8801A", "#8A97A6"
CYAN_BG, ORANGE_BG, BLUE_BG = "#E6F6F8", "#FDF0E3", "#EEF2F7"


def cjk(size, bold=False):
    return ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", size * S, index=8 if bold else 2)


def mono(size):
    return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size * S, index=1)


img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)


def p(*v):
    return tuple(x * S for x in v)


def text_c(cx, cy, s, font, fill=BLUE):
    d.text(p(cx, cy), s, font=font, fill=fill, anchor="mm")


def rbox(x0, y0, x1, y1, outline, fill, width=3):
    d.rounded_rectangle(p(x0, y0, x1, y1), radius=18 * S, outline=outline, fill=fill, width=width * S)


def diamond(cx, cy, hw, hh):
    pts = [p(cx, cy - hh), p(cx + hw, cy), p(cx, cy + hh), p(cx - hw, cy)]
    d.polygon(pts, fill=ORANGE_BG, outline=ORANGE, width=3 * S)


def arrow(x0, y0, x1, y1, color=BLUE):
    d.line(p(x0, y0, x1, y1), fill=color, width=4 * S)
    if x0 == x1:  # 竖直向下
        tri = [p(x1, y1), p(x1 - 11, y1 - 20), p(x1 + 11, y1 - 20)]
    else:  # 水平向右
        tri = [p(x1, y1), p(x1 - 20, y1 - 11), p(x1 - 20, y1 + 11)]
    d.polygon(tri, fill=color)


def dashed_rect(x0, y0, x1, y1, color, dash=16, gap=10, width=3):
    def seg(a, b, fixed, horiz):
        t = a
        while t < b:
            e = min(t + dash, b)
            d.line(p(t, fixed, e, fixed) if horiz else p(fixed, t, fixed, e), fill=color, width=width * S)
            t += dash + gap
    seg(x0, x1, y0, True); seg(x0, x1, y1, True)
    seg(y0, y1, x0, False); seg(y0, y1, x1, False)


# 标题
text_c(540, 70, "拿到 status 后怎么读", cjk(50, bold=True))

# 起点
rbox(150, 135, 930, 225, BLUE, BLUE_BG)
a, b, c = "waitpid(pid, &status, 0) ", "返回", " pid"
wa, wb, wc = (d.textlength(t, font=fn) / S for t, fn in ((a, mono(32)), (b, cjk(32, bold=True)), (c, mono(32))))
x = 540 - (wa + wb + wc) / 2
d.text(p(x, 180), a, font=mono(32), fill=BLUE, anchor="lm")
d.text(p(x + wa, 180), b, font=cjk(32, bold=True), fill=BLUE, anchor="lm")
d.text(p(x + wa + wb, 180), c, font=mono(32), fill=BLUE, anchor="lm")

DCX, HW, HH = 290, 245, 85
# 判断 1
arrow(DCX, 225, DCX, 300)
diamond(DCX, 385, HW, HH)
text_c(DCX, 385, "WIFEXITED(status)?", mono(27))
arrow(DCX + HW, 385, 625, 385)
text_c(580, 360, "是", cjk(28, bold=True), CYAN)
rbox(625, 320, 1030, 450, CYAN, CYAN_BG)
text_c(827, 362, "WEXITSTATUS(status)", mono(27))
text_c(827, 410, "退出码：0～255", cjk(30, bold=True))

# 判断 2
arrow(DCX, 470, DCX, 545)
text_c(DCX + 30, 506, "否", cjk(28, bold=True), GRAY)
diamond(DCX, 630, HW, HH)
text_c(DCX, 630, "WIFSIGNALED(status)?", mono(27))
arrow(DCX + HW, 630, 625, 630)
text_c(580, 605, "是", cjk(28, bold=True), CYAN)
rbox(625, 565, 1030, 695, CYAN, CYAN_BG)
text_c(827, 607, "WTERMSIG(status)", mono(27))
text_c(827, 655, "信号编号", cjk(30, bold=True))

# 错误分支（独立虚线框，不与主线相连）
dashed_rect(50, 785, 1030, 1000, ORANGE)
text_c(540, 830, "返回 -1 时看 errno", cjk(34, bold=True), ORANGE)
d.text(p(110, 895), "EINTR", font=mono(30), fill=BLUE, anchor="lm")
d.text(p(222, 895), "：重新调用", font=cjk(30), fill=BLUE, anchor="lm")
d.text(p(110, 955), "ECHILD", font=mono(30), fill=BLUE, anchor="lm")
d.text(p(222, 955), "：不是子进程，或状态已被取走", font=cjk(30), fill=BLUE, anchor="lm")

# 水印
d.text(p(1040, 1050), "公众号·理解力笔记", font=cjk(22), fill=GRAY, anchor="rm")

img.resize((W, H), Image.LANCZOS).save(OUT, optimize=True)
print(OUT)
