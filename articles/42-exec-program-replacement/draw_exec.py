"""正文配图：exec 用新程序替换当前进程映像，PID 保持不变（1080x608）。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

art = Path(__file__).resolve().parent
W, H = 1080, 608
img = Image.new('RGB', (W, H), '#ffffff')
d = ImageDraw.Draw(img)
CJK = '/System/Library/Fonts/PingFang.ttc'
MONO = '/System/Library/Fonts/Menlo.ttc'
f_title = ImageFont.truetype(CJK, 34, index=2)
f_box = ImageFont.truetype(CJK, 24, index=2)
f_small = ImageFont.truetype(CJK, 20)
f_mono = ImageFont.truetype(MONO, 21)
NAVY, ORANGE, GRAY, BLUE = '#1f2d4d', '#f08c2e', '#9aa3b2', '#2f6fd6'


def box(xy, fill, outline, text, sub=None, color='#ffffff', dashed=False):
    x0, y0, x1, y1 = xy
    if dashed:
        d.rounded_rectangle(xy, 12, fill=fill)
        for x in range(x0, x1, 16):
            d.line([(x, y0), (min(x + 9, x1), y0)], fill=outline, width=3)
            d.line([(x, y1), (min(x + 9, x1), y1)], fill=outline, width=3)
        for y in range(y0, y1, 16):
            d.line([(x0, y), (x0, min(y + 9, y1))], fill=outline, width=3)
            d.line([(x1, y), (x1, min(y + 9, y1))], fill=outline, width=3)
    else:
        d.rounded_rectangle(xy, 12, fill=fill, outline=outline, width=3)
    cy = (y0 + y1) / 2 - (14 if sub else 0)
    d.text(((x0 + x1) / 2, cy), text, font=f_box, fill=color, anchor='mm')
    if sub:
        d.text(((x0 + x1) / 2, cy + 30), sub, font=f_small, fill=color, anchor='mm')


def arrow(p, q, color, width=4):
    import math
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    d.line([p, (x1 - ux * 16, y1 - uy * 16)], fill=color, width=width)
    d.polygon([(x1, y1), (x1 - ux * 20 - uy * 10, y1 - uy * 20 + ux * 10),
               (x1 - ux * 20 + uy * 10, y1 - uy * 20 - ux * 10)], fill=color)


d.text((W / 2, 46), 'exec：替换进程映像，进程还是同一个', font=f_title, fill=NAVY, anchor='mm')

# 左右两块：替换前 / 替换后
d.text((W / 4, 96), '替换前', font=f_box, fill=GRAY, anchor='mm')
d.text((3 * W / 4, 96), '替换后', font=f_box, fill=ORANGE, anchor='mm')

# 替换前的映像（灰）
box((70, 130, 470, 185), '#f3f4f6', GRAY, '代码段：程序 A 的指令', color='#6b7280')
box((70, 200, 470, 255), '#f3f4f6', GRAY, '数据段 / 堆：A 的变量与内存', color='#6b7280')
box((70, 270, 470, 325), '#f3f4f6', GRAY, '栈：A 的局部变量、调用链', color='#6b7280')

# 替换后的映像（橙）
box((610, 130, 1010, 185), '#fdf0e2', ORANGE, '代码段：程序 B 的指令', color='#b45f06')
box((610, 200, 1010, 255), '#fdf0e2', ORANGE, '数据段 / 堆：B 的变量与内存', color='#b45f06')
box((610, 270, 1010, 325), '#fdf0e2', ORANGE, '栈：B 的局部变量、调用链', color='#b45f06')

# 中间水平粗箭头 + exec 标注
d.line([(490, 227), (560, 227)], fill=ORANGE, width=5)
d.polygon([(570, 227), (548, 217), (548, 237)], fill=ORANGE)
d.text((530, 187), 'exec', font=f_mono, fill=ORANGE, anchor='mm')

# 底部：PID 不变的说明
d.text((W / 2, 375), 'PID 不变：还是同一个进程，只是内容被换掉', font=f_box, fill=NAVY, anchor='mm')

# PID 徽标行：前后都是同一个 PID
box((250, 410, 465, 465), '#eaf1fd', BLUE, 'PID = 95240', color='#1a4a8a')
box((615, 410, 830, 465), '#eaf1fd', BLUE, 'PID = 95240', color='#1a4a8a')
d.text((540, 437), '=', font=f_box, fill=GRAY, anchor='mm')

# 底部保留属性说明
d.text((W / 2, 505), '保留：PID、父进程 PID、进程组、已打开的 fd、当前目录', font=f_small, fill=NAVY, anchor='mm')
d.text((W / 2, 545), '被替换：代码段、数据段、堆、栈（程序 A 的内容全部消失）', font=f_small, fill=NAVY, anchor='mm')

img.save(art / 'img-exec-replace.png')
print('saved')
