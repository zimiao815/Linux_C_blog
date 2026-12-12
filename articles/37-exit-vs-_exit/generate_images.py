"""Generate tracked AI images. Run with cover or paths."""
from pathlib import Path
import os,sys,subprocess
art=Path(__file__).resolve().parent
prompts={
'cover':('cover-37-exit','中文技术公众号封面，900×383，宽幅2.35:1，深藏蓝底，主体居中。两个并列的退出通道：左边通道先经过清单勾选和文件送出图标，再到出口；右边通道直接到同样的出口。扁平精致技术插画，蓝橙配色。画面只含两处文字：左下“进程基础 · 第 4 期”，右下“公众号·理解力笔记”。不要标题或其他文字。'),
'paths':('img-exit-paths-ai','白底蓝橙技术框图，中文大字，横4:3。标题“退出路径对比”。上区标“用户态”：左列 exit → atexit 回调 → stdio 刷新 → _exit；右列 _exit，注明“不调用回调、不刷新”。两列向下汇合到下区“内核态：终止进程”，其下“释放地址空间、关闭 fd”。右下角水印“公众号·理解力笔记”。各列箭头独立，不交叉。'),
'exit':('img-exit-cleanup-ai','中文极简技术流程图，白底蓝橙配色，4:3，大字。标题“exit：先收尾，再退出”。上区“用户态”内一条纵向路径：exit → atexit 回调 → 刷新 stdio 缓冲 → _exit。下区“内核态”显示“终止进程，关闭 fd，释放地址空间”。箭头从上区流向下区。右下水印“公众号·理解力笔记”。'),
'_exit':('img-direct-exit-ai','中文极简技术流程图，白底蓝橙配色，4:3，大字。标题“_exit：跳过 C 库收尾”。上区“用户态”只有 _exit 框，旁注“不执行 atexit、不刷新 stdio”。一条箭头向下到“内核态”的一个矩形框，框内分行写“终止进程”“关闭 fd；释放地址空间”。下区只有这一个框，内部禁止箭头，不表示回收先后顺序。右下水印“公众号·理解力笔记”。')
}
if len(sys.argv)!=2 or sys.argv[1] not in prompts:raise SystemExit('choose cover or paths')
kind=sys.argv[1];name,prompt=prompts[kind]
folder=art/'images'/kind
folder.mkdir(parents=True,exist_ok=True)
(folder/'prompt.txt').write_text(prompt)
env=dict(os.environ,IMAGE_OUTPUT_DIR=str(folder/'outputs'))
raise SystemExit(subprocess.call([sys.executable,'/Users/zhaodan/.codex/skills/gpt-imagegen/scripts/image_api.py','generate','--json','--name',name,'--prompt',prompt,'--output',str(art/(name+'.png'))],cwd=art,env=env))
