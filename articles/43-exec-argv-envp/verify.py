#!/usr/bin/env python3
"""exec 参数与环境实验验证脚本：编译并核对四个 demo 的输出。"""
import subprocess
import sys

CC = "cc"
FLAGS = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Wconversion", "-Wshadow", "-O0", "-g"]

checks = {}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

# 编译 echo_args
r = run([CC, *FLAGS, "echo_args.c", "-o", "echo_args"])
checks["echo_args_compiles"] = (r.returncode == 0 and r.stderr.strip() == "")

# 1. exec_variants：四种接口
r = run([CC, *FLAGS, "exec_variants.c", "-o", "exec_variants"])
checks["variants_compiles"] = (r.returncode == 0 and r.stderr.strip() == "")
out = run(["./exec_variants"])
s = out.stdout
checks["argv0_customizable"] = ("argv[0] = hello" in s)
checks["execv_array"] = ("argv[1] = a" in s and "argv[2] = b" in s and "argv[3] = c" in s)
checks["execle_env_specified"] = ("GREETING = hello-from-env" in s)
checks["execlp_path_search"] = ("via PATH" in s)

# 2. exec_inherit_env：环境继承
r = run([CC, *FLAGS, "exec_inherit_env.c", "-o", "exec_inherit_env"])
checks["inherit_compiles"] = (r.returncode == 0 and r.stderr.strip() == "")
out = run(["./exec_inherit_env"])
checks["env_inherited"] = ("GREETING = inherited-from-parent" in out.stdout)

passed = all(checks.values())
for k, v in checks.items():
    print(f"{'PASS' if v else 'FAIL'}: {k}")
print("ALL PASSED" if passed else "SOME FAILED")
sys.exit(0 if passed else 1)
