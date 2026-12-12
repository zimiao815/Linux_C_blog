"""Check the assembled article against its code, evidence and local assets."""
from pathlib import Path
import hashlib
import json
import re
from bs4 import BeautifulSoup
from PIL import Image

art = Path(__file__).resolve().parent
md = (art / "正文.md").read_text()
html = (art / "wechat.html").read_text()
soup = BeautifulSoup(html, "html.parser")
normalize = lambda s: re.sub(r"\s+", "", s)
code = normalize("\n".join((art / name).read_text() for name in ["fork_fd.c", "fd_example.h"]))
previous = json.loads((art / "revision-backup-20261108-narrative" / "article-verification.json").read_text())
blocks = re.findall(r"```c\n(.*?)```", md, re.S)
images = soup.find_all("img")
comparison_rows = []
for mode, description in [
    ("shared", "使用继承的 fd 调用 `read`"),
    ("pread", "使用继承的 fd，从偏移 0 调用 `pread`"),
    ("reopen", "关闭继承的 fd，重新 `open` 后调用 `read`"),
]:
    output = (art / f"{mode}-output.txt").read_text()
    child = re.search(r'child: fd=\d+ n=\d+ data="(.*?)"', output)
    waited = re.search(r'parent after wait: fd=\d+ offset=(\d+)', output)
    parent = re.search(r'parent: fd=\d+ n=\d+ data="(.*?)"', output)
    comparison_rows.append(f"| {description} | {child[1]} | {waited[1]} | {parent[1]} |")
checks = {
    "compilation_and_runs_passed": json.loads((art / "verification.json").read_text())["passed"],
    "no_detached_c_fragments": len(blocks) == 0,
    "experiment_sources_unchanged": all(hashlib.sha256((art / name).read_bytes()).hexdigest() == previous["sha256"][name] for name in ["fork_fd.c", "fd_example.h", "sample.txt"]),
    "output_survives_html": normalize((art / "shared-output.txt").read_text()) in normalize(soup.get_text()),
    "actual_output_matches": (art / "shared-output.txt").read_text().strip() in md,
    "comparison_table_matches_outputs": all(row in md for row in comparison_rows),
    "environment_limit_present": "未在 Linux 主机实测" in md and "未在 Linux 主机实测" in soup.get_text(),
    "continuous_narrative": not soup.find_all(["h2", "h3"]) and "layout: narrative" in md,
    "three_images_exist": len(images) == 3 and all((art / img["src"]).is_file() for img in images),
    "cover_size": Image.open(art / "cover-36-fd.png").size == (900, 383),
    "no_pygments_classes": not re.search(r'class="(?:kt|n|o|s|k|p)"', html),
    "no_style_blocks": soup.find("style") is None,
    "no_template_guide": "这篇文章怎么读" not in md + soup.get_text(),
    "no_template_chapters": not re.search(r"第[一二三四]章|mode ==|REOPENED|wait_success|read_and_show", md + soup.get_text()),
    "single_footer": soup.get_text().count("本文为公众号「理解力笔记」原创。转载请联系作者，并保留出处。") == 1,
    "no_placeholders": not any(p in md + html for p in ["[配图", "CODEBLOCK", "TODO", "Lorem ipsum"]),
}
result = {"passed": all(checks.values()), "checks": checks,
          "sha256": {name: hashlib.sha256((art / name).read_bytes()).hexdigest()
                     for name in ["正文.md", "wechat.html", "fork_fd.c", "fd_example.h", "sample.txt", "cover-36-fd.png", "img-fd-shared-ai.png", "img-fd-reopen-ai.png"]}}
(art / "article-verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(result, ensure_ascii=False, indent=2))
raise SystemExit(0 if result["passed"] else 1)
