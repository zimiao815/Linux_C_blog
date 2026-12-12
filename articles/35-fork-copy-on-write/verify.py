"""Verify private stack and heap behavior; retain outputs without inferring physical pages."""
from pathlib import Path
import json
import os
import platform
import re
import subprocess
import tempfile

art = Path(__file__).resolve().parent
records = []
warnings = "-std=c17 -Wall -Wextra -Wpedantic -Wconversion -Wshadow".split()

def run(command, **kwargs):
    result = subprocess.run(command, capture_output=True, text=True, timeout=20, **kwargs)
    records.append({"command": command, "exit": result.returncode,
                    "stdout": result.stdout, "stderr": result.stderr})
    return result

def check(result, heap=False):
    assert result.returncode == 0 and result.stderr == "", result
    labels = ["before", "child", "parent after child free" if heap else "parent after wait"]
    lines = result.stdout.splitlines()
    assert len(lines) == 3, lines
    addresses = []
    for label, line, value in zip(labels, lines, [10, 99, 10]):
        match = re.fullmatch(re.escape(label) + r": address=(0x[0-9a-fA-F]+) value=(\d+)", line)
        assert match and int(match[2]) == value, lines
        addresses.append(match[1])
    assert len(set(addresses)) == 1, addresses

environment = {"system": platform.platform(), "mac_ver": platform.mac_ver()[0],
               "compiler": run(["cc", "--version"]).stdout,
               "linux_executed": platform.system() == "Linux"}
with tempfile.TemporaryDirectory(prefix="cow-article35-") as temporary:
    root = Path(temporary)
    for source in ["private_variable", "heap_ownership"]:
        for optimization in ["-O0", "-O2"]:
            binary = root / (source + optimization)
            compiled = run(["cc", *warnings, optimization, "-g", str(art / f"{source}.c"), "-o", str(binary)])
            assert compiled.returncode == 0 and compiled.stderr == "", compiled
            for attempt in range(5):
                result = run([str(binary)])
                check(result, source == "heap_ownership")
                if optimization == "-O0" and attempt == 0:
                    (art / f"{source}-output.txt").write_text(result.stdout)
    fault_binary = root / "fault-test"
    compiled = run(["cc", *warnings, "-O0", "-g", str(art / "fault_injection.c"), "-o", str(fault_binary)])
    assert compiled.returncode == 0 and compiled.stderr == "", compiled
    for fault in ["malloc_enomem", "fork_eagain", "wait_eintr", "wait_echild"]:
        result = run([str(fault_binary)], env={**os.environ, "COW_DEMO_FAULT": fault})
        records[-1]["injected_fault"] = fault
        assert result.returncode == 0, result
        if fault in {"malloc_enomem", "fork_eagain"}:
            assert "child:" not in result.stdout and result.stderr, result
    for source in ["private_variable", "heap_ownership"]:
        with open(os.devnull, "r") as readonly:
            result = subprocess.run([str(root / (source + "-O0"))], stdout=readonly,
                                    stderr=subprocess.PIPE, text=True, timeout=20)
        assert result.returncode != 0 and "printf:" in result.stderr, result
        records.append({"case": source + " stdout-read-only", "exit": result.returncode,
                        "stdout": "", "stderr": result.stderr})
    # 堆资源归属示例另用地址与未定义行为检查器验证。
    sanitized = root / "heap-sanitized"
    compiled = run(["cc", *warnings, "-O1", "-g", "-fsanitize=address,undefined",
                    "-fno-omit-frame-pointer", str(art / "heap_ownership.c"), "-o", str(sanitized)])
    assert compiled.returncode == 0 and compiled.stderr == "", compiled
    check(run([str(sanitized)]), True)

report = {"passed": True, "environment": environment,
          "scope": "20 normal runs at O0/O2; 4 injected failures; 2 stdout failures; heap ASan/UBSan",
          "not_observed": ["Linux execution", "physical page numbers", "actual COW fault timing"],
          "records": records}
(art / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
(art / "actual-output.txt").write_text("\n".join(
    json.dumps({k: v for k, v in record.items() if k not in {"stdout", "stderr"}}, ensure_ascii=False)
    + "\nstdout:\n" + record["stdout"] + "stderr:\n" + record["stderr"] for record in records))
print(json.dumps({"passed": True, "environment": environment, "scope": report["scope"]}, ensure_ascii=False))
