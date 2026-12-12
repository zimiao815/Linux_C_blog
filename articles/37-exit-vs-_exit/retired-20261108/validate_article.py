"""Verify article text, experiment evidence and the exact publishable files."""
from pathlib import Path
import hashlib,json,re
from bs4 import BeautifulSoup
from PIL import Image
art=Path(__file__).resolve().parent
md=(art/'正文.md').read_text()
html=(art/'wechat.html').read_text()
soup=BeautifulSoup(html,'html.parser')
normalize=lambda s:re.sub(r'\s+','',s)
sources=['exit_paths.c','exec_child.c','exit_common.h']
code=normalize('\n'.join((art/n).read_text() for n in sources))
blocks=re.findall(r'```c\n(.*?)```',md,re.S)
images=soup.find_all('img')
rows=[]
for mode in ['exit','_exit','return','flush']:
 result=json.loads((art/(mode+'-output.json')).read_text())
 out=result['stdout'].strip() or '无'
 err=result['stderr'].strip() or '无'
 rows.append(f"| `{mode}` | {out} | {err} | {result['exit_status']} |")
evidence=json.loads((art/'verification.json').read_text())
checks={
'compilation_and_runs_passed':evidence['passed'],
'experimental_sources_unchanged':all(hashlib.sha256((art/n).read_bytes()).hexdigest()==digest for n,digest in evidence['sha256'].items()),
'three_real_c_blocks':len(blocks)==3 and all(normalize(b) in code for b in blocks),
'code_survives_html':all(normalize(b) in normalize(soup.get_text()) for b in blocks),
'four_comparison_rows_match':all(row in md for row in rows),
'exec_failure_output_matches':(art/'exec-failure-output.txt').read_text().strip() in md,
'environment_limit_present':'未在 Linux 主机实测' in md and '未在 Linux 主机实测' in soup.get_text(),
'four_h2_sections':len(soup.find_all('h2'))==4,
'images_exist':len(images)==3 and all((art/img['src']).is_file() for img in images),
'cover_size':Image.open(art/'cover-37-exit.png').size==(900,383),
'inline_token_color':bool(re.search(r'<span style="color:',html)),
'no_pygments_classes':not re.search(r'class="(?:kt|n|o|s|k|p)"',html),
'no_style_blocks':soup.find('style') is None,
'single_guide':soup.get_text().count('这篇文章怎么读')==1,
'single_footer':soup.get_text().count('本文为公众号「理解力笔记」原创。转载请联系作者，并保留出处。')==1,
'no_placeholders':not any(p in md+html for p in ['[配图','CODEBLOCK','TODO','Lorem ipsum']),
}
files=['正文.md','wechat.html',*sources,'verification.json','exit-output.json','_exit-output.json','return-output.json','flush-output.json','exec-failure-output.txt']+[img['src'] for img in images]
result={'passed':all(checks.values()),'checks':checks,'sha256':{name:hashlib.sha256((art/name).read_bytes()).hexdigest() for name in files}}
(art/'article-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':result['passed'],'checks':checks},ensure_ascii=False,indent=2))
raise SystemExit(0 if result['passed'] else 1)
