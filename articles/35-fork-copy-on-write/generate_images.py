"""Generate individually tracked assets through the installed image skill."""
from pathlib import Path
import os
import subprocess
import sys

art = Path(__file__).resolve().parent
kind = sys.argv[1]
if kind not in {"cover", "cow"}:
    raise SystemExit("choose cover or cow")
name = "cover-35-cow" if kind == "cover" else "img-cow-pages"
env = dict(os.environ)
env["IMAGE_OUTPUT_DIR"] = str(art / "images" / kind / "outputs")
raise SystemExit(subprocess.call([
    sys.executable, "/Users/zhaodan/.codex/skills/gpt-imagegen/scripts/image_api.py",
    "generate", "--json", "--name", name,
    "--prompt", (art / "images" / f"{kind}-prompt.txt").read_text(),
    "--output", str(art / f"{name}.png"),
], cwd=art, env=env))
