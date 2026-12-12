"""程序绘制正文配图 img-eintr-timeline.png。

内容：read 阻塞中被信号打断、返回 EINTR 的时序，标出进程/内核两个泳道
和四个步骤。风格复用既有脚本（深蓝/青/橙）。

运行：/Users/zhaodan/.workbuddy/binaries/python/envs/default/bin/python draw_eintr.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "img-eintr-timeline.png"
S = 2  # 超采样
W, H = 1080, 860
BLUE, CYAN, ORANGE, GRAY = "#1F3A5F", "#1597A8", "#E8801A", "#8A97A6"
CYAN_BG, ORANGE_BG, BLUE_BG = "#E6F6F8", "#FDF0E3", "#EEF2F7"
WHITE = "#FFFFFF"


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


def text_l(x, y, s, font, fill=BLUE):
    d.text(p(x, y), s, font=font, fill=fill, anchor="lm")


def text_r(x, y, s, font, fill=BLUE):
    d.text(p(x, y), s, font=font, fill=fill, anchor="rm")


def rbox(x0, y0, x1, y1, outline, fill, width=3):
    d.rounded_rectangle(p(x0, y0, x1, y1), radius=16 * S, outline=outline, fill=fill, width=width * S)


def vline(x, y0, y1, color=GRAY):
    d.line(p(x, y0, x, y1), fill=color, width=3 * S)


def arrow_right(x0, y, x1, color=BLUE):
    d.line(p(x0, y, x1, y), fill=color, width=4 * S)
    tri = [p(x1, y), p(x1 - 18, y - 10), p(x1 - 18, y + 10)]
    d.polygon(tri, fill=color)


def arrow_left(x0, y, x1, color=BLUE):
    d.line(p(x0, y, x1, y), fill=color, width=4 * S)
    tri = [p(x1, y), p(x1 + 18, y - 10), p(x1 + 18, y + 10)]
    d.polygon(tri, fill=color)


# === 标题 ===
text_c(W / 2, 52, "read 阻塞中被信号打断：返回 EINTR", cjk(28, True), BLUE)

# === 泳道表头 ===
LW, RW = 160, 900  # 左泳道生命线 x，右泳道生命线 x
rbox(60, 100, 380, 160, CYAN, CYAN_BG)
text_c(220, 130, "进程", cjk(24, True), CYAN)
rbox(700, 100, 1020, 160, BLUE, BLUE_BG)
text_c(860, 130, "内核", cjk(24, True), BLUE)

# 生命线
vline(LW, 160, 800)
vline(RW, 160, 800)

# === 步骤 1：进程调用 read() ===
rbox(60, 190, 380, 250, CYAN, CYAN_BG)
text_c(220, 208, "调用 read() 并阻塞", cjk(20, True), CYAN)
text_c(220, 236, "等待数据", cjk(20), BLUE)
arrow_right(LW, 250, RW, CYAN)  # 进程 → 内核

# === 步骤 2：信号到达 ===
rbox(700, 290, 1020, 350, ORANGE, ORANGE_BG)
text_c(860, 308, "信号到达", cjk(20, True), ORANGE)
text_c(860, 336, "内核唤醒进程", cjk(20), BLUE)
arrow_left(RW, 350, LW, ORANGE)  # 内核 → 进程

# === 步骤 3：执行 handler ===
rbox(60, 390, 380, 470, CYAN, CYAN_BG)
text_c(220, 415, "执行信号处理函数", cjk(19, True), CYAN)
text_c(220, 443, "handler 返回", cjk(19), BLUE)

# 步骤3→4：内核决定返回值（在中部画一个小判断框）
rbox(700, 390, 1010, 470, BLUE, BLUE_BG)
text_c(855, 415, "handler 已返回", cjk(19, True), BLUE)
text_c(855, 443, "内核决定 read 的结局", cjk(19), BLUE)
arrow_right(LW, 430, RW - 30, BLUE)

# === 步骤 4：read 返回 EINTR ===
rbox(60, 530, 380, 610, ORANGE, ORANGE_BG)
text_c(220, 548, "read 返回 -1", cjk(20, True), ORANGE)
text_c(220, 576, "errno = EINTR", cjk(18), BLUE)
arrow_left(RW, 510, LW, ORANGE)  # 内核 → 进程（返回）

# 右侧补充说明框
rbox(700, 530, 1020, 610, GRAY, WHITE)
text_c(860, 548, "若设了 SA_RESTART", cjk(18, True), GRAY)
text_c(860, 576, "则 read 自动重启，不返回 EINTR", cjk(17), BLUE)

# 底部结论
text_c(W / 2, 700, "核心机制：阻塞的慢系统调用被捕获的信号打断后，", cjk(20), BLUE)
text_c(W / 2, 736, "默认返回 -1 并把 errno 置为 EINTR", cjk(20, True), BLUE)

img = img.resize((W, H), Image.LANCZOS)
img.save(OUT)
print("saved", OUT)
