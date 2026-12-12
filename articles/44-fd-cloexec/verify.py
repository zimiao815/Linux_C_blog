#!/usr/bin/env python3
"""验证 FD_CLOEXEC 演示程序：三种情况的 fd 继承行为。"""
import subprocess, sys, os

CC = "cc"
FLAGS = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Wconversion", "-Wshadow", "-O0", "-g"]

def run(*args):
    return subprocess.run(args, capture_output=True, text=True)

checks = {}

# 1. 编译
for src in ["check_fd.c", "cloexec_demo.c"]:
    r = run(CC, *FLAGS, src, "-o", src[:-2])
    checks[f"{src} compiles clean"] = (r.returncode == 0 and r.stderr.strip() == "")

# 2. 运行
out = run("./cloexec_demo")
merged = out.stdout + out.stderr

# 默认继承：fd 应 OPEN
checks["default fd inherited"] = "OPEN (inherited across exec)" in merged
# fcntl FD_CLOEXEC：fd 应 CLOSED
checks["fcntl FD_CLOEXEC closed"] = merged.count("CLOSED (not inherited)") >= 2
# O_CLOEXEC：fd 应 CLOSED
checks["O_CLOEXEC closed"] = "CLOSED (not inherited)" in merged
# 三个 check_fd 都正常退出
checks["three children ok"] = merged.count("ok") == 3

# 汇总
all_pass = True
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL"), name)
    if not ok:
        all_pass = False

print()
print("--- 实际输出 ---")
print(merged)
print()
print("ALL PASS" if all_pass else "SOME FAILED")
sys.exit(0 if all_pass else 1)
