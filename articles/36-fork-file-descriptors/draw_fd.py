"""Draw the verified object relationships after two image-service timeouts."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

art = Path(__file__).resolve().parent
im = Image.new("RGB", (1500, 1330), "#f9f8f3")
d = ImageDraw.Draw(im)
ink, blue, orange = "#19324c", "#27689f", "#ad5b1d"
font_path = "/System/Library/Fonts/PingFang.ttc"

def text(x,y,value,size=36,color=ink):
    d.text((x,y),value,font=ImageFont.truetype(font_path,size),fill=color,anchor="mm")

def box(rect,fill,outline=None):
    d.rounded_rectangle(rect,radius=20,fill=fill,outline=outline,width=3)

def arrow(points,color=ink):
    d.line(points,fill=color,width=5,joint="curve")
    x,y=points[-1]; a,b=points[-2]
    angle=math.atan2(y-b,x-a)
    d.polygon([(x,y),*((x-20*math.cos(angle+v),y-20*math.sin(angle+v)) for v in [-0.5,0.5])],fill=color)

text(750,55,"两份描述符表，一个打开文件描述",49)
text(110,115,"用户态",31,"#687d8d")
for x,label,color,fill in [(410,"父进程",blue,"#dcecf8"),(1090,"子进程",orange,"#fff0de")]:
    box((x-225,145,x+225,245),fill,color)
    text(x,179,label,38,color)
    text(x,220,"fd = 3",32)
    arrow([(x,245),(x,350)],color)
    text(x+125,307,"按 fd 查找",29,color)
    box((x-225,350,x+225,455),fill,color)
    text(x,390,"files_struct",40,color)
    text(x,433,"fdt",30)
    arrow([(x,455),(x,520)],color)
    box((x-225,520,x+225,650),fill,color)
    text(x,563,"fdtable",40,color)
    text(x,612,"fd[3]",37)

for x in range(35,1470,25):
    d.line((x,277,x+13,277),fill="#a4b1bc",width=2)
text(110,319,"内核态",31,"#687d8d")
arrow([(410,650),(410,710),(620,710),(620,775)],blue)
arrow([(1090,650),(1090,710),(880,710),(880,775)],orange)
box((420,775,1080,970),"#e7edf2",ink)
text(750,822,"struct file",46)
text(750,878,"共享的打开文件描述",37)
text(750,931,"f_pos：当前文件偏移",37)
arrow([(750,970),(750,1070)])
text(861,1020,"f_inode",33)
box((490,1070,1010,1165),"#ffffff",ink)
text(750,1117,"inode：文件对象",39)
text(750,1217,"图示为 fork 后、子进程 close 前的引用关系",30)
text(750,1255,"仅列相关字段；fd 编号不保证总是 3",28)
text(1270,1300,"公众号·理解力笔记",28,"#647586")
im.save(art/"img-fork-fd.png")
im.thumbnail((677,1200))
im.save(art/"images"/"fd-mobile-preview.png")
print("written img-fork-fd.png 1500x1330")
