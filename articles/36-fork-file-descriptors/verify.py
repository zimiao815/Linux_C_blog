"""Compare inherited read, inherited pread and a separate open with fixed ordering."""
from pathlib import Path
import json
import os
import platform
import re
import subprocess
import tempfile

art = Path(__file__).resolve().parent
records = []
flags = "-std=c17 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -O0 -g".split()

def run(command, **kwargs):
    result = subprocess.run(command, capture_output=True, text=True, timeout=20, **kwargs)
    records.append({"command": command, "exit": result.returncode,
                    "stdout": result.stdout, "stderr": result.stderr})
    return result

def check(result, data, mode, chunk=2):
    assert result.returncode == 0 and result.stderr == "", result
    lines = result.stdout.splitlines()
    assert len(lines) == 5 and lines[2] == "child: close succeeded", lines
    before = re.fullmatch(r"parent before fork: fd=(\d+) offset=0", lines[0])
    child = re.fullmatch(r'child: fd=(\d+) n=(\d+) data="(.*)" offset=(\d+)', lines[1])
    waited = re.fullmatch(r"parent after wait: fd=(\d+) offset=(\d+)", lines[3])
    parent = re.fullmatch(r'parent: fd=(\d+) n=(\d+) data="(.*)" offset=(\d+)', lines[4])
    assert all([before, child, waited, parent]), lines
    fd = before[1]
    assert waited[1] == parent[1] == fd
    if mode != "reopen":
        assert child[1] == fd
    first = data[:chunk]
    parent_start = len(first) if mode == "shared" else 0
    second = data[parent_start:parent_start+chunk]
    assert child[2] == str(len(first)) and child[3] == first.decode()
    assert child[4] == str(0 if mode == "pread" else len(first))
    assert waited[2] == str(parent_start)
    assert parent[2] == str(len(second)) and parent[3] == second.decode()
    assert parent[4] == str(parent_start + len(second))

environment = {"system": platform.platform(), "compiler": run(["cc", "--version"]).stdout,
               "linux_executed": platform.system() == "Linux", "flags": flags}
with tempfile.TemporaryDirectory(prefix="fork-fd-article36-") as temporary:
    root = Path(temporary)
    for name in ["fork_fd", "fault_injection"]:
        result = run(["cc", *flags, str(art/f"{name}.c"), "-o", str(root/name)])
        assert result.returncode == 0 and result.stderr == "", result
    source = root / "sample.txt"
    source.write_bytes(b"ABCDEF")
    for mode, options in [("shared", []), ("pread", ["--pread"]), ("reopen", ["--reopen"])]:
        result = run([str(root/"fork_fd"), str(source), *options])
        check(result, b"ABCDEF", mode)
        (art/f"{mode}-output.txt").write_text(result.stdout)
    for data in [b"", b"A"]:
        source.write_bytes(data)
        for mode, options in [("shared", []), ("pread", ["--pread"])]:
            check(run([str(root/"fork_fd"), str(source), *options]), data, mode)
    source.write_bytes(b"ABCDEF")
    for fault, options in [("read_eintr", []), ("pread_eintr", ["--pread"]),
                           ("wait_eintr", []), ("short_read", []),
                           ("fork_eagain", []), ("read_eio", [])]:
        result = run([str(root/"fault_injection"), str(source), *options],
                     env={**os.environ, "FD_DEMO_FAULT": fault})
        records[-1]["injected_fault"] = fault
        if fault in {"fork_eagain", "read_eio"}:
            assert result.returncode != 0 and result.stderr
            assert "parent after wait:" not in result.stdout
        else:
            check(result, b"ABCDEF", "pread" if options else "shared",
                  1 if fault == "short_read" else 2)
    result = run([str(root/"fork_fd"), str(root/"missing.txt")])
    assert result.returncode != 0 and "open:" in result.stderr
    with open(os.devnull, "r") as readonly:
        result = subprocess.run([str(root/"fork_fd"), str(source)], stdout=readonly,
                                stderr=subprocess.PIPE, text=True, timeout=20)
    assert result.returncode != 0 and "printf:" in result.stderr
    records.append({"case": "stdout-read-only", "exit": result.returncode,
                    "stdout": "", "stderr": result.stderr})

(art/"sample.txt").write_bytes(b"ABCDEF")
report = {"passed": True, "environment": environment,
          "scope": "3 access modes; EOF/one-byte inputs; EINTR, short read, EAGAIN, EIO; missing file; stdout failure",
          "records": records}
(art/"verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
(art/"actual-output.txt").write_text("\n".join(
    json.dumps({k:v for k,v in r.items() if k not in {"stdout","stderr"}},ensure_ascii=False)
    +"\nstdout:\n"+r["stdout"]+"stderr:\n"+r["stderr"] for r in records))
print(json.dumps({"passed":True,"environment":environment,"scope":report["scope"]},ensure_ascii=False))
