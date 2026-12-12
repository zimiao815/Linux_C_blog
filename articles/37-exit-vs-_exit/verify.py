"""Compile the complete code printed in the article, without companion C files."""
from pathlib import Path
import hashlib,json,platform,re,subprocess,tempfile
from datetime import datetime,timezone
art=Path(__file__).resolve().parent
blocks=re.findall(r'```c\n(.*?)```',(art/'正文.md').read_text(),re.S)
assert len(blocks)==1
code=blocks[0]
original='exit(0);  /* 改成 _exit(0)，对比结果。 */'
assert code.count(original)==1
variants={'exit':code,'_exit':code.replace(original,'_exit(0);  /* 对照：跳过回调和刷新。 */')}
flags=['-std=c17','-Wall','-Wextra','-Wpedantic','-Wconversion','-Wshadow','-O0','-g']
records=[]
with tempfile.TemporaryDirectory(prefix='article37-short-') as folder:
 tmp=Path(folder)
 for mode,source in variants.items():
  path=tmp/(mode+'.c');path.write_text(source)
  executable=tmp/mode
  build=subprocess.run(['cc',*flags,str(path),'-o',str(executable)],capture_output=True,text=True,timeout=30)
  assert build.returncode==0 and build.stderr=='',build.stderr
  result=subprocess.run([str(executable)],capture_output=True,text=True,timeout=10)
  expected='hello\ncleanup\n' if mode=='exit' else ''
  passed=result.returncode==0 and result.stdout==expected and result.stderr==''
  records.append({'mode':mode,'compiler_stderr':build.stderr,'stdout':result.stdout,'stderr':result.stderr,'exit_status':result.returncode,'passed':passed})
  assert passed,records[-1]
 # 真实只读 fd：验证正文明确指出的自动刷新错误不能由 exit 返回报告。
 with open('/dev/null','rb') as fd:
  failure=subprocess.run([str(tmp/'exit')],stdout=fd,stderr=subprocess.PIPE,text=True,timeout=10)
 assert failure.returncode==0
 evidence={'passed':True,'verified_at':datetime.now(timezone.utc).isoformat(),'platform':platform.platform(),'compiler':subprocess.run(['cc','--version'],capture_output=True,text=True).stdout,'flags':flags,'linux_executed':False,'code_sha256':hashlib.sha256(code.encode()).hexdigest(),'records':records,'automatic_flush_failure':{'setup':'stdout is a read-only /dev/null descriptor','exit_status':failure.returncode,'stderr':failure.stderr,'interpretation':'exit(0) does not report an internal flushing error to its caller'}}
(art/'verification.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(evidence,ensure_ascii=False,indent=2))
