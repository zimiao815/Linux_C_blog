"""Compile and run in a clean temporary directory; archive actual evidence."""
from pathlib import Path
import subprocess,tempfile,json,os,platform,hashlib
from datetime import datetime,timezone
art=Path(__file__).resolve().parent
flags=['-std=c17','-Wall','-Wextra','-Wpedantic','-Wconversion','-Wshadow','-O0','-g']
records=[]
def command(args,**kw):
 r=subprocess.run(args,capture_output=True,text=True,timeout=15,**kw)
 return r

def check(name,args,code,out=None,err=None,env=None,**kwargs):
 r=command(args,env=dict(os.environ,**(env or {})),**kwargs)
 ok=r.returncode==code and (out is None or r.stdout==out) and (err is None or r.stderr==err)
 records.append({'name':name,'args':[str(x) for x in args],'exit_status':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'passed':ok})
 assert ok,records[-1]
 return r
with tempfile.TemporaryDirectory(prefix='article37-') as tmp:
 tmp=Path(tmp)
 for source in ['exit_paths','exec_child']:
  check('compile '+source,['cc',*flags,str(art/(source+'.c')),'-o',str(tmp/source)],0,'','')
 for mode,out,err in [('exit','child output\n','atexit callback\n'),('_exit','',''),('return','child output\n','atexit callback\n'),('flush','child output\n','')]:
  r=check('mode '+mode,[str(tmp/'exit_paths'),mode],0,out,err)
  (art/(mode+'-output.json')).write_text(json.dumps({'stdout':r.stdout,'stderr':r.stderr,'exit_status':r.returncode},ensure_ascii=False,indent=2)+'\n')
 missing=tmp/'does-not-exist'
 check('exec success',[str(tmp/'exec_child'),'/usr/bin/true'],0,'','parent cleanup\n')
 r=check('exec failure',[str(tmp/'exec_child'),str(missing)],127,'','execve failed\nparent cleanup\n')
 (art/'exec-failure-output.txt').write_text(r.stderr)
 check('child nonzero',[str(tmp/'exec_child'),'/bin/sh','-c','exit 7'],7,'','parent cleanup\n')
 check('child signal',[str(tmp/'exec_child'),'/bin/sh','-c','kill -TERM $$'],1,'','child did not exit normally\nparent cleanup\n')
 check('invalid mode',[str(tmp/'exit_paths'),'bad'],1,'','usage: exit_paths exit|_exit|flush|return\n')
 check('missing args',[str(tmp/'exec_child')],1,'','usage: exec_child /path/to/program [args...]\n')
 # 只读 fd 作为 stdout：真实写入失败，用来检验显式 fflush 的返回值。
 with open('/dev/null','rb') as fd:
  r=subprocess.run([str(tmp/'exit_paths'),'flush'],stdout=fd,stderr=subprocess.PIPE,text=True,timeout=15)
  records.append({'name':'flush to read-only fd','exit_status':r.returncode,'stderr':r.stderr,'passed':r.returncode==1})
  assert r.returncode==1
 check('compile test replacement',['cc',*flags,'-c',str(art/'fault_injection.c'),'-o',str(tmp/'fault.o')],0,'','')
 for source in ['exit_paths','exec_child']:
  check('compile injected '+source,['cc',*flags,'-Dfork=test_fork','-Dwaitpid=test_waitpid','-Dwrite=test_write',str(art/(source+'.c')),str(tmp/'fault.o'),'-o',str(tmp/(source+'-test'))],0,'','')
 check('fork failure',[str(tmp/'exec_child-test'),'/usr/bin/true'],1,'',env={'TEST_FORK_FAIL':'1'})
 check('wait EINTR',[str(tmp/'exec_child-test'),'/usr/bin/true'],0,'','parent cleanup\n',env={'TEST_WAIT_EINTR':'1'})
 for mode in ['short','eintr']:
  check('write '+mode,[str(tmp/'exec_child-test'),str(missing)],127,'','execve failed\nparent cleanup\n',env={'TEST_WRITE':mode})
 check('callback write error',[str(tmp/'exit_paths-test'),'exit'],1,'','',env={'TEST_WRITE':'error'})
 check('compile O2',['cc',*flags,'-O2',str(art/'exit_paths.c'),'-o',str(tmp/'paths-o2')],0,'','')
 check('O2 exit',[str(tmp/'paths-o2'),'exit'],0,'child output\n','atexit callback\n')
 check('O2 _exit',[str(tmp/'paths-o2'),'_exit'],0,'','')
result={'passed':all(x['passed'] for x in records),'verified_at':datetime.now(timezone.utc).isoformat(),'platform':platform.platform(),'compiler':command(['cc','--version']).stdout,'flags':flags,'linux_executed':False,'records':records,'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [*art.glob('*.c'),*art.glob('*.h')]}}
(art/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':result['passed'],'checks':len(records),'platform':result['platform']},ensure_ascii=False))
