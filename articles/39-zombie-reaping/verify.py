"""一键复验第 6 期的实验（macOS / Linux 均可运行）：
  1. zombie_demo.c 用正文的编译选项编译，要求零警告；
  2. t=2s 时 ps 应看到状态 Z；kill -9 后仍为 Z；回收后 ps 查不到；程序报告退出码 7；
  3. 正文唯一的 C 代码块与 zombie_demo.c 逐字一致。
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
    for name in ('zombie_demo',):
        cc = subprocess.run(['cc', *FLAGS, str(art / f'{name}.c'), '-o', str(tmp / name)],
                            capture_output=True, text=True)
        checks[f'{name}_compiles_without_warnings'] = cc.returncode == 0 and cc.stderr.strip() == ''
        record[f'{name}_compiler_stderr'] = cc.stderr

    # 2. 僵尸进程的出现、kill -9 无效、回收后消失
    out = tmp / 'zombie.out'
    with out.open('w') as fh:
        proc = subprocess.Popen([str(tmp / 'zombie_demo')], stdout=fh)
        time.sleep(2)
        child = int(out.read_text().split()[1])
        before = ps_state(child)
        subprocess.run(['kill', '-9', str(child)])
        time.sleep(1)
        after_kill = ps_state(child)
        time.sleep(9)
        after_reap = ps_state(child)
        proc.wait()
    zombie_out = out.read_text()
    record['zombie'] = {'ps_before_wait': before, 'ps_after_kill9': after_kill,
                        'ps_after_reap': after_reap, 'stdout': zombie_out}
    checks['zombie_state_Z_before_wait'] = bool(re.match(rf'{child}\s+Z', before))
    checks['zombie_survives_kill9'] = bool(re.match(rf'{child}\s+Z', after_kill))
    checks['zombie_gone_after_wait'] = after_reap == ''
    checks['zombie_status_still_exit_7'] = 'exit code 7' in zombie_out


# 3. 正文代码块与磁盘文件一致
c_blocks = re.findall(r'```c\n(.*?)```', (art / '正文.md').read_text(), re.S)
checks['article_code_matches_files'] = len(c_blocks) == 1 and c_blocks[0] == (art / 'zombie_demo.c').read_text()

code = {n: hashlib.sha256((art / f'{n}.c').read_bytes()).hexdigest()
        for n in ('zombie_demo',)}
ver = subprocess.run(['cc', '--version'], capture_output=True, text=True).stdout.splitlines()[0]
result = {'passed': all(checks.values()), 'checks': checks,
          'environment': {'platform': platform.platform(), 'compiler': ver, 'flags': ' '.join(FLAGS)},
          'code_sha256': code, 'record': record}
(art / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(checks, indent=2))
print('PASSED' if result['passed'] else 'FAILED')
