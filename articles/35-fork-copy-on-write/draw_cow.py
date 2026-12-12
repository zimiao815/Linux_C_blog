"""Precise fallback diagram after two upstream image-generation timeouts."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

art = Path(__file__).resolve().parent
im = Image.new("RGB", (1600, 1440), "#f9f8f3")
d = ImageDraw.Draw(im)
ink, blue, orange = "#19324c", "#27689f", "#ad5b1d"
font_path = "/System/Library/Fonts/PingFang.ttc"

def text(x, y, value, size=36, color=ink):
    d.text((x, y), value, font=ImageFont.truetype(font_path, size), fill=color, anchor="mm")

def box(rect, fill, outline=None):
    d.rounded_rectangle(rect, radius=20, fill=fill, outline=outline, width=3)

def arrow(points, color):
    d.line(points, fill=color, width=5, joint="curve")
    x,y=points[-1]
    a,b=points[-2]
    angle=math.atan2(y-b,x-a)
    d.polygon([(x,y),*( (x-19*math.cos(angle+delta),y-19*math.sin(angle+delta))
                       for delta in [-0.5,0.5])],fill=color)

def process(y, label, color, fill, permission):
    box((70,y,510,y+170),fill,color)
    text(290,y+37,label,40,color)
    text(290,y+86,"虚拟地址 0x1000",34)
    text(290,y+133,"mm_struct.pgd",34)
    arrow([(510,y+85),(650,y+85)],color)
    box((650,y+15,985,y+155),fill,color)
    text(817,y+57,"页表项 PTE",36)
    text(817,y+111,permission,36,color)

text(800,60,"写时复制：地址不变，映射分开",52)
box((35,120,1565,620),"#eef2f4")
text(800,163,"写入前：选取一个仍被父子共享的私有页",40)
process(225,"父进程",blue,"#dcecf8","只读")
process(425,"子进程",orange,"#fff0de","只读")
box((1170,325,1510,495),"#ffffff",ink)
text(1340,370,"物理页 A",40)
text(1340,435,"变量值 10",36)
arrow([(985,310),(1080,310),(1080,365),(1170,365)],blue)
arrow([(985,510),(1080,510),(1080,455),(1170,455)],orange)

text(800,677,"子进程写入：触发写保护异常，内核处理页面分离",36)
box((35,735,1565,1235),"#eef2f4")
text(800,778,"处理成功后：父进程保留原页，子进程写入新页",40)
process(840,"父进程",blue,"#dcecf8","只读")
process(1040,"子进程",orange,"#fff0de","可写")
for y,label,value,color,fill in [(840,"物理页 A","变量值 10",blue,"#ffffff"),
                                (1040,"物理页 B","变量值 99",orange,"#fff0de")]:
    box((1170,y,1510,y+170),fill,color)
    text(1340,y+47,label,40,color)
    text(1340,y+112,value,36)
    arrow([(985,y+85),(1170,y+85)],color)

text(800,1295,"普通匿名私有页示意；省略中间页表层级",32)
text(800,1343,"0x1000 是示意地址，图示不是实验的物理页观测",30)
text(1350,1400,"公众号·理解力笔记",29,"#647586")
im.save(art/"img-cow-pages.png")
im.thumbnail((677,1200))
im.save(art/"images"/"cow-mobile-preview.png")
print("written img-cow-pages.png 1600x1440")
