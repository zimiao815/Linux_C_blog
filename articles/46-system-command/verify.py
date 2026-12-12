#!/usr/bin/env python3
"""验证 system_demo 的输出，确认四种返回值的解码正确。"""
import subprocess, sys

CC = "cc"
FLAGS = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Wconversion", "-Wshadow", "-O0", "-g"]

checks = {}

# 1. 编译无警告
r = subprocess.run([CC, *FLAGS, "system_demo.c", "-o", "system_demo"], capture_output=True, text=True)
checks["compiles_without_warnings"] = (r.returncode == 0 and r.stderr.strip() == "")

# 2. 运行
r = subprocess.run(["./system_demo"], capture_output=True, text=True)
out = r.stdout + r.stderr

checks["echo_hello_exit_0"] = "exit code = 0" in out and "raw return = 0" in out
checks["exit_7_decoded"] = "exit code = 7" in out and "raw return = 1792" in out
checks["signal_termination"] = "killed by signal 15" in out and "raw return = 15" in out
checks["nonexistent_127"] = "exit code = 127" in out and "raw return = 32512" in out
checks["system_null_nonzero"] = "returns 1" in out

failed = False
for name, ok in checks.items():
    mark = "PASS" if ok else "FAIL"
    print(f"{mark}: {name}")
    if not ok:
        failed = True

sys.exit(1 if failed else 0)
