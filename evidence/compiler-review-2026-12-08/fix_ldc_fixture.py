from pathlib import Path
import subprocess,json
r=Path(__file__).resolve().parent
records=json.loads((r/'extra-results.json').read_text())
cmd=next(x['command'] for x in records if x['name']=='ldc-1.43.0-contracts-library')
cmd.insert(1,'-oq')
commands=[('ldc-1.43.0-contracts-library-qualified',cmd),('ldc-1.43.0-contracts-build',[str(Path.home()/'.local/bin/ldc-1.43.0'),'-g','-w','-unittest',*[('-I'+str(p)) for p in [r/'head/source',r/'deps/containers-d/source',r/'deps/error-d/source']],str(r/'head/tests/consumer_probe.d'),str(r/'head/tests/transport_test.d'),str(r/'contract_main.d'),str(r/'ldc-1.43.0-head/production.a'),'-of='+str(r/'ldc-1.43.0-head/contracts')]),('ldc-1.43.0-contracts',[str(r/'ldc-1.43.0-head/contracts')])]
results=[]
for name,cmd in commands:
 with (r/(name+'.log')).open('w') as f:
  f.write('cwd: '+str(r)+'\ncommand: '+json.dumps(cmd)+'\n');f.flush()
  result=subprocess.run(cmd,cwd=r,stdout=f,stderr=subprocess.STDOUT,timeout=120)
  f.write('\nexit_code: '+str(result.returncode)+'\n')
 results.append({'name':name,'command':cmd,'exit_code':result.returncode})
 print(name,result.returncode,flush=True)
 if result.returncode:break
(r/'ldc-fixture-results.json').write_text(json.dumps(results,indent=2)+'\n')
