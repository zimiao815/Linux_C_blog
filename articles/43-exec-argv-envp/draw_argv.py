"""正文配图：exec 传参——argv/envp 两个 NULL 结尾的数组传给新程序（1080x608）。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

art = Path(__file__).resolve().parent
W, H = 1080, 608
img = Image.new('RGB', (W, H), '#ffffff')
d = ImageDraw.Draw(img)
CJK = '/System/Library/Fonts/PingFang.ttc'
MONO = '/System/Library/Fonts/Menlo.ttc'
f_title = ImageFont.truetype(CJK, 34, index=2)
f_box = ImageFont.truetype(CJK, 22, index=2)
f_small = ImageFont.truetype(CJK, 18)
f_mono = ImageFont.truetype(MONO, 20)
NAVY, ORANGE, GRAY, BLUE = '#1f2d4d', '#f08c2e', '#9aa3b2', '#2f6fd6'


def rbox(xy, fill, outline, text, color='#ffffff', font=None, sub=None):
    d.rounded_rectangle(xy, 10, fill=fill, outline=outline, width=3)
    cy = (xy[1] + xy[3]) / 2 - (12 if sub else 0)
    d.text(((xy[0] + xy[2]) / 2, cy), text, font=font or f_box, fill=color, anchor='mm')
    if sub:
        d.text(((xy[0] + xy[2]) / 2, cy + 28), sub, font=f_small, fill=color, anchor='mm')


def arrow(p, q, color, width=4):
    import math
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    d.line([p, (x1 - ux * 16, y1 - uy * 16)], fill=color, width=width)
    d.polygon([(x1, y1), (x1 - ux * 20 - uy * 10, y1 - uy * 20 + ux * 10),
               (x1 - ux * 20 + uy * 10, y1 - uy * 20 - ux * 10)], fill=color)


d.text((W / 2, 40), 'exec 传参：argv 和 envp 都以 NULL 结尾', font=f_title, fill=NAVY, anchor='mm')

# 上半部分：argv 数组（蓝色）
d.text((90, 95), 'argv（参数，蓝色）', font=f_box, fill=BLUE, anchor='lm')
argv_items = ['argv[0]', 'argv[1]', 'argv[2]', 'NULL']
for i, name in enumerate(argv_items):
    x0 = 90 + i * 135
    fill = '#eaf1fd' if name != 'NULL' else '#dce6f5'
    color = '#1a4a8a' if name != 'NULL' else '#8a97ad'
    rbox((x0, 115, x0 + 120, 170), fill, BLUE, name, color=color, font=f_mono)

# envp 数组（橙色）
d.text((90, 200), 'envp（环境，橙色）', font=f_box, fill=ORANGE, anchor='lm')
env_items = ['NAME=val', 'PATH=...', 'NULL']
for i, name in enumerate(env_items):
    x0 = 90 + i * 135
    fill = '#fdf0e2' if name != 'NULL' else '#f5e3cf'
    color = '#b45f06' if name != 'NULL' else '#9a8873'
    rbox((x0, 220, x0 + 120, 275), fill, ORANGE, name, color=color, font=f_mono)

# 下半部分：调用进程 → 新程序
d.text((275, 340), '当前进程', font=f_box, fill=GRAY, anchor='mm')
rbox((150, 365, 400, 460), '#f3f4f6', GRAY, 'execl / execv', color='#6b7280', font=f_mono)

d.text((805, 340), '新程序', font=f_box, fill='#b45f06', anchor='mm')
rbox((680, 365, 930, 460), '#fdf0e2', ORANGE, 'main(argc, argv)', color='#b45f06', font=f_mono)

arrow((410, 412), (670, 412), ORANGE)
d.text((540, 340), 'exec', font=f_mono, fill=ORANGE, anchor='mm')

# 底部说明
d.text((W / 2, 510), 'argv[argc] 和 envp 的结尾都必须是空指针，新程序靠它判断结束', font=f_box, fill=NAVY, anchor='mm')
d.text((W / 2, 550), 'argv[0] 按惯例是程序名；不带 e 的接口继承 environ，带 e 的显式传 envp 并完全替换', font=f_small, fill=NAVY, anchor='mm')

img.save(art / 'img-exec-argv.png')
print('saved')
