"""从正文.md 提取唯一的 C 代码块，在临时目录编译运行，并与正文输出块比对；
同时运行 verify_extra.c（正文中退出码低 8 位、EINTR、ECHILD 的依据）。结果写入 verification.json。
用法：python3 verify.py（在本目录或任意位置，均可）。"""
from pathlib import Path
import hashlib, json, platform, re, subprocess, tempfile

art = Path(__file__).resolve().parent
md = (art / '正文.md').read_text()
blocks = re.findall(r'```c\n(.*?)```', md, re.S)
outputs = re.findall(r'```text\n(.*?)```', md, re.S)
assert len(blocks) == 1 and len(outputs) == 1, 'expect exactly one C block and one output block'
FLAGS = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Wconversion', '-Wshadow', '-O0', '-g']

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=30, **kw)

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / 'main.c').write_text(blocks[0])
    cc = run(['cc', *FLAGS, str(tmp / 'main.c'), '-o', str(tmp / 'main')])
    ran = run([str(tmp / 'main')])
    extra_cc = run(['cc', '-std=gnu17', '-Wall', '-Wextra', '-O0', str(art / 'verify_extra.c'), '-o', str(tmp / 'extra')])
    extra = run([str(tmp / 'extra')])
    ver = run(['cc', '--version']).stdout.splitlines()[0]

lines = lambda s: [x.rstrip() for x in s.strip().splitlines()]
checks = {
    'main_compiles_without_warnings': cc.returncode == 0 and cc.stderr == '',
    'main_exit_code_zero': ran.returncode == 0,
    'main_stdout_matches_article': lines(ran.stdout) == lines(outputs[0]),
    'extra_compiles_without_warnings': extra_cc.returncode == 0 and extra_cc.stderr == '',
    'extra_exit_256_is_0': '_exit(256)' in extra.stdout and 'raw=0x0000 exited code=0' in extra.stdout.split('_exit(256)')[1].splitlines()[0],
    'extra_exit_257_is_1': 'code=1' in extra.stdout.split('_exit(257)')[1].splitlines()[0],
    'extra_exit_minus1_is_255': 'code=255' in extra.stdout.split('_exit(-1)')[1].splitlines()[0],
    'extra_second_wait_echild': 'second: ret=-1 errno=No child processes' in extra.stdout,
    'extra_sig_ign_echild': 'SIG_IGN: ret=-1 errno=No child processes' in extra.stdout,
    'extra_eintr_without_sa_restart': 'interrupted: ret=-1 errno=Interrupted system call' in extra.stdout,
}
result = {
    'passed': all(checks.values()),
    'checks': checks,
    'environment': {'platform': platform.platform(), 'compiler': ver, 'flags': ' '.join(FLAGS)},
    'code_sha256': hashlib.sha256(blocks[0].encode()).hexdigest(),
    'main_stdout': ran.stdout,
    'extra_stdout': extra.stdout,
}
(art / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'passed': result['passed'], 'checks': checks}, ensure_ascii=False, indent=2))
raise SystemExit(0 if result['passed'] else 1)
