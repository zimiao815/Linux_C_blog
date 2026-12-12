"""正文配图：父进程退出后，子进程被过继给接管进程（1080x608）。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

art = Path(__file__).resolve().parent
W, H = 1080, 608
img = Image.new('RGB', (W, H), '#ffffff')
d = ImageDraw.Draw(img)
CJK = '/System/Library/Fonts/PingFang.ttc'
MONO = '/System/Library/Fonts/Menlo.ttc'
f_title = ImageFont.truetype(CJK, 34, index=2)
f_box = ImageFont.truetype(CJK, 26, index=2)
f_small = ImageFont.truetype(CJK, 21)
f_mono = ImageFont.truetype(MONO, 21)
NAVY, ORANGE, GRAY, BLUE = '#1f2d4d', '#f08c2e', '#9aa3b2', '#2f6fd6'


def box(xy, fill, outline, text, sub=None, dashed=False, color='#ffffff'):
    x0, y0, x1, y1 = xy
    if dashed:
        d.rounded_rectangle(xy, 14, fill=fill)
        for x in range(x0, x1, 18):
            d.line([(x, y0), (min(x + 10, x1), y0)], fill=outline, width=3)
            d.line([(x, y1), (min(x + 10, x1), y1)], fill=outline, width=3)
        for y in range(y0, y1, 18):
            d.line([(x0, y), (x0, min(y + 10, y1))], fill=outline, width=3)
            d.line([(x1, y), (x1, min(y + 10, y1))], fill=outline, width=3)
    else:
        d.rounded_rectangle(xy, 14, fill=fill, outline=outline, width=3)
    cy = (y0 + y1) / 2 - (16 if sub else 0)
    d.text(((x0 + x1) / 2, cy), text, font=f_box, fill=color, anchor='mm')
    if sub:
        d.text(((x0 + x1) / 2, cy + 36), sub, font=f_small, fill=color, anchor='mm')


def arrow(p, q, color, dashed=False, width=4):
    import math
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    if dashed:
        t = 0
        while t < L - 20:
            d.line([(x0 + ux * t, y0 + uy * t), (x0 + ux * min(t + 14, L - 20), y0 + uy * min(t + 14, L - 20))], fill=color, width=width)
            t += 26
    else:
        d.line([p, (x1 - ux * 18, y1 - uy * 18)], fill=color, width=width)
        d.polygon([(x1, y1), (x1 - ux * 22 - uy * 11, y1 - uy * 22 + ux * 11),
                   (x1 - ux * 22 + uy * 11, y1 - uy * 22 - ux * 11)], fill=color)


d.text((W / 2, 50), '父进程先退出：子进程被过继给接管进程', font=f_title, fill=NAVY, anchor='mm')

box((70, 120, 400, 230), '#f3f4f6', GRAY, '原父进程', '已退出', dashed=True, color='#6b7280')
box((680, 120, 1010, 230), ORANGE, ORANGE, '接管进程', 'init / 子收割者 / 命名空间 1 号')
box((375, 370, 705, 480), BLUE, BLUE, '子进程', '仍在运行（孤儿进程）')

arrow((235, 230), (470, 370), GRAY, dashed=True)
d.text((215, 300), '关系断开', font=f_small, fill='#6b7280', anchor='mm')
d.line([(330, 280), (350, 315)], fill='#c0392b', width=4)
d.line([(350, 280), (330, 315)], fill='#c0392b', width=4)
arrow((845, 230), (610, 370), ORANGE)
d.text((880, 300), '成为新父进程', font=f_small, fill='#b45f06', anchor='mm')

d.text((W / 2, 520), 'getppid() 返回接管进程的 PID（macOS 实测为 1）', font=f_small, fill=NAVY, anchor='mm')
d.text((W / 2, 560), '子进程退出后，由接管进程 wait 回收，不留僵尸', font=f_small, fill=NAVY, anchor='mm')
img.save(art / 'img-orphan-reparent.png')
print('saved')
