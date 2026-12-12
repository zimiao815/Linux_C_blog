#!/usr/bin/env python3
"""exec 程序替换实验验证脚本：编译三个 demo 并核对输出。"""
import subprocess
import sys

CC = "cc"
FLAGS = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Wconversion", "-Wshadow", "-O0", "-g"]

checks = {}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

# 1. 成功路径
r = run([CC, *FLAGS, "exec_demo.c", "-o", "exec_demo"])
checks["success_compiles_without_warnings"] = (r.returncode == 0 and r.stderr.strip() == "")
out = run(["./exec_demo"])
checks["success_output_matches"] = ("replaced" in out.stdout and "child exited with 0" in out.stdout)
checks["success_no_code_after_exec"] = ("execl /bin/echo" not in out.stdout)

# 2. 失败路径
r = run([CC, *FLAGS, "exec_fail_demo.c", "-o", "exec_fail_demo"])
checks["fail_compiles_without_warnings"] = (r.returncode == 0 and r.stderr.strip() == "")
out = run(["./exec_fail_demo"])
combined = out.stdout + out.stderr
checks["fail_returns_and_errno"] = ("exec failed" in combined and "No such file or directory" in combined)
checks["fail_pid_unchanged"] = ("child exited with 7" in combined)

# 3. PID 不变
r = run([CC, *FLAGS, "exec_pid_demo.c", "-o", "exec_pid_demo"])
checks["pid_compiles_without_warnings"] = (r.returncode == 0 and r.stderr.strip() == "")
out = run(["./exec_pid_demo"])
before = [l for l in out.stdout.splitlines() if "before exec" in l]
inside = [l for l in out.stdout.splitlines() if "inside sh: pid" in l]
pid_before = before[0].split("= ")[-1] if before else ""
pid_inside = inside[0].split("= ")[-1] if inside else ""
checks["pid_unchanged_across_exec"] = (pid_before == pid_inside and pid_before != "")

passed = all(checks.values())
print(json_dump := "", end="")
for k, v in checks.items():
    print(f"{'PASS' if v else 'FAIL'}: {k}")
print("ALL PASSED" if passed else "SOME FAILED")
sys.exit(0 if passed else 1)
