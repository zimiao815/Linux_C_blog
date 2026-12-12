"""生成本篇 AI 封面与正文配图（沿用第 37 篇的 gpt-image-2 调用方式）。
需要在本机（macOS）运行：python3 generate_images.py cover  /  python3 generate_images.py status
生成后须逐字核对图中文字、箭头、水印，再把结果登记到 image-jobs.json。"""
from pathlib import Path
import os, sys, subprocess
art = Path(__file__).resolve().parent
prompts = {
'cover': ('cover-38-waitpid',
  '中文技术公众号封面，900×383，宽幅，深藏蓝底，主体居中。左侧一个父进程方块面朝右，手里一张“状态单”；右侧两个并列的子进程方块，一个标着“退出码”的小旗，一个标着“信号”的闪电，状态单从子进程流向父进程，表示父进程等待并读取子进程的结束状态。扁平精致技术插画，蓝橙配色，无电路装饰。画面只含两处文字：左下“进程基础 · 第 5 期”，右下“公众号·理解力笔记”。不要标题或其他文字。'),
'status': ('img-waitpid-status-ai',
  '中文极简技术流程图，白底蓝橙配色，4:3，大字，留白充足，移动端可读。标题“拿到 status 后怎么读”。从上到下一条主线：框“waitpid(pid, &status, 0) 返回 pid”→ 菱形“WIFEXITED(status)?”，向右“是”箭头指向框“WEXITSTATUS(status)：退出码，0～255”；向下“否”箭头指向菱形“WIFSIGNALED(status)?”，向右“是”箭头指向框“WTERMSIG(status)：信号编号”。右侧单独一个虚线框，标题“返回 -1 时看 errno”，内含两行“EINTR：重新调用”“ECHILD：不是子进程，或状态已被取走”，该虚线框不与主线连箭头。不要添加其他文字和关系。右下角水印“公众号·理解力笔记”。')
}
if len(sys.argv) != 2 or sys.argv[1] not in prompts:
    raise SystemExit('choose: ' + ' / '.join(prompts))
kind = sys.argv[1]
name, prompt = prompts[kind]
folder = art / 'images' / kind
folder.mkdir(parents=True, exist_ok=True)
(folder / 'prompt.txt').write_text(prompt)
env = dict(os.environ, IMAGE_OUTPUT_DIR=str(folder / 'outputs'))
raise SystemExit(subprocess.call([sys.executable,
  '/Users/zhaodan/.codex/skills/gpt-imagegen/scripts/image_api.py', 'generate', '--json',
  '--name', name, '--prompt', prompt, '--output', str(art / (name + '.png'))], cwd=art, env=env))
