#!/usr/bin/env python3
"""验证 spawn_demo 的输出。"""
import subprocess, sys

CC = "cc"
FLAGS = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Wconversion", "-Wshadow", "-O0", "-g"]

checks = {}

# 1. 编译无警告
r = subprocess.run([CC, *FLAGS, "spawn_demo.c", "-o", "spawn_demo"], capture_output=True, text=True)
checks["compiles_without_warnings"] = (r.returncode == 0 and r.stderr.strip() == "")

# 2. 运行
r = subprocess.run(["./spawn_demo"], capture_output=True, text=True)
out = r.stdout + r.stderr

# 重定向成功：子进程 exit 0，文件内容正确
checks["redirect_child_exit_0"] = "exited with 0" in out
checks["redirect_file_content"] = subprocess.run(
    ["cat", "/tmp/spawn_out.txt"], capture_output=True, text=True
).stdout.strip() == "hello from posix_spawn"

# macOS 行为：不存在的程序直接返回 2 (ENOENT)
checks["nonexistent_returns_enoent"] = "posix_spawn returned 2" in out

failed = False
for name, ok in checks.items():
    mark = "PASS" if ok else "FAIL"
    print(f"{mark}: {name}")
    if not ok:
        failed = True

sys.exit(1 if failed else 0)
