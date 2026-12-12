"""程序绘制正文配图 img-sigcld-zombie.png。

内容：SIGCHLD「默认忽略 vs 显式 SIG_IGN」两种情况下子进程退出后的状态对比。
风格复用既有脚本（深蓝/青/橙）。

运行：/Users/zhaodan/.workbuddy/binaries/python/envs/default/bin/python draw_sigcld.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "img-sigcld-zombie.png"
S = 2  # 超采样
W, H = 1080, 860
BLUE, CYAN, ORANGE, GRAY = "#1F3A5F", "#1597A8", "#E8801A", "#8A97A6"
CYAN_BG, ORANGE_BG, BLUE_BG = "#E6F6F8", "#FDF0E3", "#EEF2F7"
WHITE = "#FFFFFF"
GREEN = "#2E8B57"
GREEN_BG = "#EAF5EE"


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


# === 标题 ===
text_c(W / 2, 52, "SIGCHLD：默认忽略 vs 显式 SIG_IGN", cjk(28, True), BLUE)

# === 左右分栏分隔线 ===
d.line(p(W / 2, 100, W / 2, 760), fill=GRAY, width=2 * S)

# === 左栏：默认处置（不显式设置） ===
text_c(W / 4, 120, "默认处置（不显式设置）", cjk(24, True), ORANGE)

rbox(90, 160, 450, 230, BLUE, BLUE_BG)
text_c(270, 182, "父进程", cjk(22, True), BLUE)
text_c(270, 210, "不调用 signal()", cjk(19), BLUE)

arrow_down(270, 230, 290, BLUE)

rbox(90, 290, 450, 360, BLUE, BLUE_BG)
text_c(270, 312, "子进程", cjk(22, True), BLUE)
text_c(270, 340, "_exit(0) 退出", cjk(19), BLUE)

arrow_down(270, 360, 420, ORANGE)

rbox(90, 420, 450, 500, ORANGE, ORANGE_BG)
text_c(270, 445, "僵尸进程", cjk(24, True), ORANGE)
text_c(270, 478, "留在进程表里，等 wait 回收", cjk(18), BLUE)

# === 右栏：显式 SIG_IGN ===
text_c(W * 3 / 4, 120, "显式 signal(SIGCHLD, SIG_IGN)", cjk(24, True), GREEN)

rbox(630, 160, 990, 230, GREEN, GREEN_BG)
text_c(810, 182, "父进程", cjk(22, True), GREEN)
text_c(810, 210, "signal(SIGCHLD, SIG_IGN)", cjk(18), BLUE)

arrow_down(810, 230, 290, GREEN)

rbox(630, 290, 990, 360, GREEN, GREEN_BG)
text_c(810, 312, "子进程", cjk(22, True), GREEN)
text_c(810, 340, "_exit(0) 退出", cjk(19), BLUE)

arrow_down(810, 360, 420, GREEN)

rbox(630, 420, 990, 500, GREEN, GREEN_BG)
text_c(810, 445, "被内核自动回收", cjk(24, True), GREEN)
text_c(810, 478, "不产生僵尸，waitpid 返回 ECHILD", cjk(18), BLUE)

# === 底部结论 ===
text_c(W / 2, 580, "默认忽略只是「不处理信号」，不会自动回收僵尸", cjk(21), ORANGE)
text_c(W / 2, 616, "显式 SIG_IGN（或 SA_NOCLDWAIT）才会让内核自动回收", cjk(21, True), BLUE)
text_c(W / 2, 660, "这是 System V 的 SIGCLD 语义，被 POSIX.1-2001 采纳", cjk(20), GRAY)

img = img.resize((W, H), Image.LANCZOS)
img.save(OUT)
print("saved", OUT)
