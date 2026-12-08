from pathlib import Path
import subprocess,json,runpy
R=Path(__file__).resolve().parent
records=[]
def run(cmd,name):
 with (R/(name+'.log')).open('w') as f:
  f.write('cwd: '+str(R)+'\ncommand: '+json.dumps(list(map(str,cmd)))+'\n');f.flush()
  result=subprocess.run(list(map(str,cmd)),cwd=R,stdout=f,stderr=subprocess.STDOUT,timeout=120)
  f.write('\nexit_code: '+str(result.returncode)+'\n')
 records.append({'name':name,'command':list(map(str,cmd)),'exit_code':result.returncode})
 print(name,result.returncode,flush=True)
 return result.returncode
for name in ['dmd-2.111.0','ldc-1.43.0']:
 c=Path.home()/'.local/bin'/name
 dest=R/(name+'-head')
 if run([c,'-g','-w',R/'arithmetic.d','-of='+str(dest/'arithmetic')],name+'-arithmetic-build')==0:
  run([dest/'arithmetic',R/'arithmetic-cases.tsv'],name+'-arithmetic')
 # Compile repository tests only with unittests, like new DUB fixture: dependencies/production compiled separately without -unittest.
 dirs=[R/'head/source',R/'deps/containers-d/source',R/'deps/error-d/source']
 flags=['-I'+str(d) for d in dirs]
 library=dest/'production.a'
 files=[f for d in dirs for f in sorted(d.rglob('*.d'))]
 if run([c,'-g','-w',*flags,*files,'-lib','-of='+str(library)],name+'-contracts-library')==0:
  (R/'contract_main.d').write_text('void main() {}\n')
  cmd=[c,'-g','-w','-unittest',*flags,R/'head/tests/consumer_probe.d',R/'head/tests/transport_test.d',R/'contract_main.d',library,'-of='+str(dest/'contracts')]
  if run(cmd,name+'-contracts-build')==0:run([dest/'contracts'],name+'-contracts')
(R/'extra-results.json').write_text(json.dumps(records,indent=2)+'\n')
