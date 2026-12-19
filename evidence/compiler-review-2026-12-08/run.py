from pathlib import Path
import subprocess,json,hashlib,os
R=Path(__file__).resolve().parent
records=[]
def run(cmd,name):
 p=R/(name+'.log')
 with p.open('w') as f:
  f.write('cwd: '+str(R)+'\ncommand: '+json.dumps(list(map(str,cmd)))+'\n');f.flush()
  r=subprocess.run(list(map(str,cmd)),cwd=R,stdout=f,stderr=subprocess.STDOUT,timeout=120)
  f.write('\nexit_code: '+str(r.returncode)+'\n')
 records.append({'name':name,'command':list(map(str,cmd)),'exit_code':r.returncode})
 print(name,r.returncode,flush=True)
 return r.returncode
assert run(['gcc','-c','-g','-o',R/'alloc_probe.o',R/'alloc_probe.c'],'alloc-probe-build')==0
for compiler in ['dmd-2.111.0','ldc-1.43.0']:
 c=Path.home()/'.local/bin'/compiler
 run([c,'--version'],compiler+'-version')
 for version in ['head','base']:
  dest=R/(compiler+'-'+version); dest.mkdir(exist_ok=True)
  dirs=[R/version/'source',R/'deps/containers-d/source',R/'deps/error-d/source']
  files=[f for d in dirs for f in sorted(d.rglob('*.d'))]
  cmd=[c,'-g','-w',*[('-I'+str(d)) for d in dirs],R/'consumer.d',*files,R/'alloc_probe.o','-L=--wrap=posix_memalign','-of='+str(dest/'consumer')]
  if run(cmd,compiler+'-'+version+'-build')==0:
   run([dest/'consumer'],compiler+'-'+version+'-consumer')
   if version=='head':run([dest/'consumer','fault'],compiler+'-'+version+'-fault')
(R/'results.json').write_text(json.dumps(records,indent=2)+'\n')
