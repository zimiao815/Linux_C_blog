"""程序绘制正文配图 img-reentrant-printf.png。

内容：信号打断 printf 导致重入、破坏 stdio 全局缓冲区的示意。
风格复用既有脚本（深蓝/青/橙）。

运行：/Users/zhaodan/.workbuddy/binaries/python/envs/default/bin/python draw_reentrant.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "img-reentrant-printf.png"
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


def arrow_right(x0, y, x1, color=BLUE, dashed=False):
    if dashed:
        # 虚线箭头
        seg = 12
        x = x0
        while x < x1 - seg:
            d.line(p(x, y, x + seg, y), fill=color, width=3 * S)
            x += seg * 2
    else:
        d.line(p(x0, y, x1, y), fill=color, width=4 * S)
    tri = [p(x1, y), p(x1 - 18, y - 10), p(x1 - 18, y + 10)]
    d.polygon(tri, fill=color)


def arrow_down(x, y0, y1, color=BLUE, dashed=False):
    if dashed:
        seg = 12
        y = y0
        while y < y1 - seg:
            d.line(p(x, y, x, y + seg), fill=color, width=3 * S)
            y += seg * 2
    else:
        d.line(p(x, y0, x, y1), fill=color, width=4 * S)
    tri = [p(x, y1), p(x - 10, y1 - 18), p(x + 10, y1 - 18)]
    d.polygon(tri, fill=color)


# === 标题 ===
text_c(W / 2, 52, "信号打断 printf：同一个缓冲区被二次进入", cjk(28, True), BLUE)

# === 左侧：主程序执行 printf ===
rbox(60, 110, 460, 280, CYAN, CYAN_BG)
text_c(260, 150, "主程序正在执行 printf()", cjk(22, True), CYAN)
text_c(260, 195, "① 把数据写入全局缓冲区", cjk(19), BLUE)
text_c(260, 230, "② 更新计数器与指针（改到一半）", cjk(19), BLUE)

# === 右侧：信号处理函数里再调用 printf ===
rbox(620, 110, 1020, 280, BLUE, BLUE_BG)
text_c(820, 150, "信号处理函数里又调用 printf()", cjk(22, True), BLUE)
text_c(820, 195, "③ 再次进入同一个 printf", cjk(19), BLUE)
text_c(820, 230, "④ 读到「改了一半」的缓冲区", cjk(19), BLUE)

# === 中部：共享的 stdio 全局缓冲区 ===
rbox(250, 360, 830, 540, ORANGE, ORANGE_BG)
text_c(540, 400, "stdio 全局缓冲区", cjk(24, True), ORANGE)
text_c(540, 440, "数据 · 计数器 · 指针", cjk(20), BLUE)
text_c(540, 480, "（静态分配，全进程共享）", cjk(19), GRAY)
text_c(540, 515, "状态不一致，结果不可预测", cjk(20, True), ORANGE)

# === 底部：结论 ===
text_c(W / 2, 620, "printf 依赖全局缓冲区，被打断后重入会破坏状态", cjk(21), BLUE)
text_c(W / 2, 658, "因此 printf 不是异步信号安全函数", cjk(21, True), BLUE)

# 箭头：主程序 printf → 缓冲区（向下）
arrow_down(260, 280, 360, CYAN)
# 箭头：信号处理函数 printf → 缓冲区（向下）
arrow_down(820, 280, 360, BLUE, dashed=True)

# 箭头：主程序 → 信号处理函数（信号打断，向右）
arrow_right(460, 195, 620, ORANGE)
text_c(540, 175, "信号打断", cjk(18, True), ORANGE)

img = img.resize((W, H), Image.LANCZOS)
img.save(OUT)
print("saved", OUT)
