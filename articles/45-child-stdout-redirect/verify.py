#!/usr/bin/env python3
import subprocess, os, sys

CC = "cc"
FLAGS = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Wconversion", "-Wshadow", "-O0", "-g"]
HERE = os.path.dirname(os.path.abspath(__file__))

def run(cmd):
    return subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)

checks = {}

# 1. 两个程序都能无警告编译
r = run([CC, *FLAGS, "say_hello.c", "-o", "say_hello"])
checks["say_hello_compiles"] = (r.returncode == 0 and r.stderr.strip() == "")
r = run([CC, *FLAGS, "redirect_demo.c", "-o", "redirect_demo"])
checks["redirect_demo_compiles"] = (r.returncode == 0 and r.stderr.strip() == "")

# 2. 运行主程序
r = run(["./redirect_demo"])
out = r.stdout

# 3. 不重定向：输出在 stdout
checks["no_redirect_prints_to_stdout"] = ("hello from exec'd program" in out)

# 4. 重定向后：终端 stdout 里那段 hello 只出现一次（不重定向那次），重定向那次不打印
#    具体：'[no redirect]' 后跟 hello，'[redirect] running' 后不应紧跟 hello
no_redirect_pos = out.find("[no redirect]")
redirect_pos = out.find("[redirect] running")
content_pos = out.find("[redirect] content")
segment_after_redirect = out[redirect_pos:content_pos]
checks["redirect_suppresses_terminal_output"] = ("hello from exec'd program" not in segment_after_redirect)

# 5. 文件里读到了输出（通过 content 段打印）
checks["file_contains_output"] = (out.count("hello from exec'd program") >= 2)

# 6. 退出码为 0
checks["exit_code_zero"] = (r.returncode == 0)

failed = False
for name, ok in checks.items():
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        failed = True

sys.exit(1 if failed else 0)
