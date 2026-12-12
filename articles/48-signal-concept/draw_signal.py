"""【已弃用】程序绘制正文配图 img-signal-delivery.png 的早期版本。

2026-12-02 起正文机制图改用 doubao-image AI 生图（见 images/mechanism-ai.png，
已覆盖 img-signal-delivery.png）。本脚本仅保留作早期记录，不再用于正文配图。

内容：信号从「产生」到「递送」的分层时序，标出内核/进程两个层次，
以及 pending（未决）这一中间状态。风格复用既有脚本（深蓝/青/橙）。

运行：/Users/zhaodan/.workbuddy/binaries/python/envs/default/bin/python draw_signal.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "img-signal-delivery.png"
S = 2  # 超采样
W, H = 1080, 900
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


def rbox(x0, y0, x1, y1, outline, fill, width=3):
    d.rounded_rectangle(p(x0, y0, x1, y1), radius=16 * S, outline=outline, fill=fill, width=width * S)


def arrow_down(x, y0, y1, color=BLUE):
    d.line(p(x, y0, x, y1), fill=color, width=4 * S)
    tri = [p(x, y1), p(x - 10, y1 - 18), p(x + 10, y1 - 18)]
    d.polygon(tri, fill=color)


def arrow_right(x0, y, x1, color=BLUE):
    d.line(p(x0, y, x1, y), fill=color, width=4 * S)
    tri = [p(x1, y), p(x1 - 18, y - 10), p(x1 - 18, y + 10)]
    d.polygon(tri, fill=color)


# === 标题 ===
text_c(W / 2, 60, "信号从产生到递送：内核记录，进程处理", cjk(30, True), BLUE)

# === 上层：其他进程 / 用户 触发事件 ===
rbox(40, 110, 460, 200, CYAN, CYAN_BG)
text_c(250, 142, "事件发生", cjk(26, True), CYAN)
text_c(250, 182, "用户按 Ctrl-C / 别的进程 kill()", cjk(18), BLUE)

# 事件 → 内核 箭头（起点右移，避开框内说明文字）
arrow_right(410, 200, 410, CYAN)

# === 中层：内核 ===
rbox(40, 250, 1040, 480, BLUE, BLUE_BG)
text_l(70, 290, "内核", cjk(28, True), BLUE)
text_c(540, 340, "① 产生（generation）：事件发生的那一刻，", cjk(23), BLUE)
text_c(540, 375, "内核记录下这个信号", cjk(23), BLUE)

# pending 框
rbox(180, 420, 900, 470, ORANGE, ORANGE_BG)
text_c(540, 445, "② 未决（pending）：信号在这里排队，等待递送", cjk(23), ORANGE)

# === 下层：进程 ===
rbox(40, 560, 1040, 830, CYAN, "#F2FAFB")
text_l(70, 600, "进程", cjk(28, True), CYAN)
text_c(470, 660, "③ 递送（delivery）：进程执行处置动作", cjk(24, True), BLUE)
text_c(470, 700, "默认动作终止 · 忽略 · 执行自定义处理函数", cjk(21), GRAY)

# 内核 → pending 箭头
arrow_down(250, 375, 420, BLUE)
# pending → 递送 箭头
arrow_down(470, 470, 560, BLUE)

# 右侧阻塞说明（放在进程框内右侧，与左侧说明文字分开，避免遮挡）
rbox(760, 620, 1000, 810, ORANGE, WHITE)
text_c(880, 660, "若被阻塞", cjk(21, True), ORANGE)
text_c(880, 690, "信号停在 pending", cjk(19), BLUE)
text_c(880, 716, "直到解除屏蔽", cjk(19), BLUE)
text_c(880, 746, "进程才递送它", cjk(19), BLUE)

img = img.resize((W, H), Image.LANCZOS)
img.save(OUT)
print("saved", OUT)
