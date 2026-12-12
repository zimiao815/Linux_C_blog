"""一键复验第 8 期的实验（macOS / Linux 均可运行）：
  1. orphan_demo.c 用正文的编译选项编译，要求零警告；
  2. 父进程退出后，子进程仍在运行，且 ps 显示它的 PPID 已不是原父进程；
  3. 子进程第二次 getppid() 得到新的父进程 PID（macOS 为 1；Linux 上可能是 1，也可能是子收割者）；
  4. 子进程结束后 ps 查不到它：新父进程已经回收，没有留下僵尸；
  5. 输出与正文输出块一致（PID 归一化），正文唯一的 C 代码块与 orphan_demo.c 逐字一致。
结果写入 verification.json。用法：python3 verify.py
"""
from pathlib import Path
import hashlib, json, platform, re, subprocess, tempfile, time

art = Path(__file__).resolve().parent
FLAGS = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Wconversion', '-Wshadow', '-O0', '-g']
checks, record = {}, {}


def ps(pid, fields):
    r = subprocess.run(['ps', '-o', fields, '-p', str(pid)], capture_output=True, text=True)
    return r.stdout.strip()


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    cc = subprocess.run(['cc', *FLAGS, str(art / 'orphan_demo.c'), '-o', str(tmp / 'orphan_demo')],
                        capture_output=True, text=True)
    checks['compiles_without_warnings'] = cc.returncode == 0 and cc.stderr.strip() == ''
    record['compiler_stderr'] = cc.stderr

    out = tmp / 'orphan.out'
    with out.open('w') as fh:
        proc = subprocess.Popen([str(tmp / 'orphan_demo')], stdout=fh)
        parent = proc.pid
        proc.wait()                      # 父进程大约 1 秒后退出
        record['parent_exit_code'] = proc.returncode
    time.sleep(0.2)
    child = int(out.read_text().split()[1].rstrip(':'))
    during = ps(child, 'pid=,ppid=,stat=')
    record['ps_after_parent_exit'] = during
    fields = during.split()
    checks['child_still_running_after_parent_exit'] = len(fields) >= 2 and fields[0] == str(child)
    checks['ps_ppid_changed'] = len(fields) >= 2 and fields[1] != str(parent)
    time.sleep(2.5)                      # 等子进程第二次打印并退出
    text = out.read_text()
    record['stdout'] = text
    lines = text.splitlines()
    m = re.search(r'parent is (\d+) \(original parent is gone\)', text)
    record['new_parent'] = int(m.group(1)) if m else None
    if m:
        record['new_parent_comm'] = ps(m.group(1), 'comm=')
    checks['getppid_changed'] = len(lines) == 3 and m is not None and int(m.group(1)) != parent
    checks['no_zombie_after_child_exit'] = ps(child, 'pid=') == ''

    md = (art / '正文.md').read_text() if (art / '正文.md').exists() else ''
    norm = lambda s: re.sub(r'\b\d{2,}\b', 'PID', s)
    blocks = [b for b in re.findall(r'```text\n(.*?)```', md, re.S) if 'exiting without waiting' in b]
    checks['output_matches_article'] = bool(blocks) and norm(text) == norm(blocks[0])

c_blocks = re.findall(r'```c\n(.*?)```', md, re.S)
checks['article_code_matches_files'] = len(c_blocks) == 1 and c_blocks[0] == (art / 'orphan_demo.c').read_text()

code = {'orphan_demo': hashlib.sha256((art / 'orphan_demo.c').read_bytes()).hexdigest()}
ver = subprocess.run(['cc', '--version'], capture_output=True, text=True).stdout.splitlines()[0]
result = {'passed': all(checks.values()), 'checks': checks,
          'environment': {'platform': platform.platform(), 'compiler': ver, 'flags': ' '.join(FLAGS)},
          'code_sha256': code, 'record': record}
(art / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(checks, indent=2))
print(json.dumps(record, ensure_ascii=False, indent=2))
print('PASSED' if result['passed'] else 'FAILED')
