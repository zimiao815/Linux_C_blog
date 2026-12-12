"""一键复验第 7 期的实验（macOS / Linux 均可运行）：
  1. reap_demo.c、sigign_demo.c 用正文的编译选项编译，要求零警告；
  2. reap_demo：去掉 PID 后的输出必须与正文输出块一致；
  3. sigign_demo：SIG_IGN 时 ps 查不到僵尸，waitpid 返回 -1 / ECHILD；
  4. 正文唯一的 C 代码块与 reap_demo.c 逐字一致。
结果写入 verification.json。用法：python3 verify.py
"""
from pathlib import Path
import hashlib, json, platform, re, subprocess, tempfile, time

art = Path(__file__).resolve().parent
FLAGS = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Wconversion', '-Wshadow', '-O0', '-g']
checks, record = {}, {}


def ps_state(pid):
    r = subprocess.run(['ps', '-o', 'pid=,stat=,comm=', '-p', str(pid)], capture_output=True, text=True)
    return r.stdout.strip()


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    for name in ('reap_demo', 'sigign_demo'):
        cc = subprocess.run(['cc', *FLAGS, str(art / f'{name}.c'), '-o', str(tmp / name)],
                            capture_output=True, text=True)
        checks[f'{name}_compiles_without_warnings'] = cc.returncode == 0 and cc.stderr.strip() == ''
        record[f'{name}_compiler_stderr'] = cc.stderr

    # 2. 多个子进程的回收顺序
    reap = subprocess.run([str(tmp / 'reap_demo')], capture_output=True, text=True, timeout=30)
    norm = lambda s: re.sub(r'\b\d{3,}\b', 'PID', s)
    md = (art / '正文.md').read_text()
    blocks = [b for b in re.findall(r'```text\n(.*?)```', md, re.S) if 'work done' in b]
    record['reap_stdout'] = reap.stdout
    checks['reap_exit_zero'] = reap.returncode == 0
    checks['reap_output_matches_article'] = bool(blocks) and norm(reap.stdout) == norm(blocks[0])

    # 3. SIG_IGN 对照
    out = tmp / 'sigign.out'
    with out.open('w') as fh:
        proc = subprocess.Popen([str(tmp / 'sigign_demo')], stdout=fh)
        time.sleep(1.5)
        child = int(out.read_text().split()[1])
        ign_state = ps_state(child)
        proc.wait()
    record['sigign'] = {'ps_during': ign_state, 'stdout': out.read_text()}
    checks['sigign_no_zombie'] = ign_state == ''
    checks['sigign_waitpid_echild'] = 'returned -1' in out.read_text()

# 4. 正文代码块与磁盘文件一致
c_blocks = re.findall(r'```c\n(.*?)```', (art / '正文.md').read_text(), re.S)
checks['article_code_matches_files'] = len(c_blocks) == 1 and c_blocks[0] == (art / 'reap_demo.c').read_text()

code = {n: hashlib.sha256((art / f'{n}.c').read_bytes()).hexdigest()
        for n in ('reap_demo', 'sigign_demo')}
ver = subprocess.run(['cc', '--version'], capture_output=True, text=True).stdout.splitlines()[0]
result = {'passed': all(checks.values()), 'checks': checks,
          'environment': {'platform': platform.platform(), 'compiler': ver, 'flags': ' '.join(FLAGS)},
          'code_sha256': code, 'record': record}
(art / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(checks, indent=2))
print('PASSED' if result['passed'] else 'FAILED')
