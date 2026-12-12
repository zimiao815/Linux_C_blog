"""Validate the self-contained article against code extracted and executed from it."""
from pathlib import Path
import hashlib,json,re
from bs4 import BeautifulSoup
from PIL import Image
art=Path(__file__).resolve().parent
md=(art/'正文.md').read_text()
html=(art/'wechat.html').read_text()
soup=BeautifulSoup(html,'html.parser')
normalize=lambda s:re.sub(r'\s+','',s)
blocks=re.findall(r'```c\n(.*?)```',md,re.S)
evidence=json.loads((art/'verification.json').read_text())
images=soup.find_all('img')
records={r['mode']:r for r in evidence['records']}
ai=json.loads((art/'image-jobs.json').read_text())['active_images']
checks={
'compiled_and_executed':evidence['passed'],
'one_complete_verified_example':len(blocks)==1 and 'int main(void)' in blocks[0] and hashlib.sha256(blocks[0].encode()).hexdigest()==evidence['code_sha256'],
'code_survives_html':len(blocks)==1 and normalize(blocks[0]) in normalize(soup.get_text()),
'exit_output_matches':records['exit']['stdout'].strip() in md,
'direct_exit_output_matches':records['_exit']['stdout']=='' and '没有输出' in md,
'no_old_c_files_in_active_directory':not list(art.glob('*.c')) and not list(art.glob('*.h')),
'no_external_code_dependencies':not any(x in md for x in ['配套','exit_paths.c','exec_child.c','exit_common.h','write_all','run_child']),
'continuous_narrative':not soup.find_all(['h2','h3']) and 'layout: narrative' in md,
'no_template_guide':'这篇文章怎么读' not in md+soup.get_text(),
'environment_limit_present':'未在 Linux 主机实测' in md and '未在 Linux 主机实测' in soup.get_text(),
'images_exist':len(images)==3 and all((art/img['src']).is_file() for img in images),
'ai_image_provenance':len(ai)==3 and all(hashlib.sha256((art/r['file']).read_bytes()).hexdigest()==r['sha256'] for r in ai),
'cover_size':Image.open(art/'cover-37-exit.png').size==(900,383),
'inline_token_color':bool(re.search(r'<span style="color:',html)),
'no_pygments_classes':not re.search(r'class="(?:kt|n|o|s|k|p)"',html),
'no_style_blocks':soup.find('style') is None,
'single_footer':soup.get_text().count('本文为公众号「理解力笔记」原创。转载请联系作者，并保留出处。')==1,
'no_placeholders':not any(p in md+html for p in ['[配图','CODEBLOCK','TODO','Lorem ipsum']),
}
files=['正文.md','wechat.html','verification.json','image-jobs.json']+[img['src'] for img in images]
result={'passed':all(checks.values()),'checks':checks,'sha256':{name:hashlib.sha256((art/name).read_bytes()).hexdigest() for name in files}}
(art/'article-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':result['passed'],'checks':checks},ensure_ascii=False,indent=2))
raise SystemExit(0 if result['passed'] else 1)
