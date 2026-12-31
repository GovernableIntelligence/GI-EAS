"""Fresh positive and intentionally incorrect disposable adapters."""
import sys,subprocess,tempfile,json
from pathlib import Path
root=Path(__file__).resolve().parent
def call(*args):
    return subprocess.run([sys.executable,'-IB',*args],cwd=root,capture_output=True,text=True)
def main():
    ctl=call('controls.py')
    if ctl.returncode or json.loads(ctl.stdout)!=json.loads((root/'sample/results.json').read_text()):raise ValueError('controls')
    print('47 transcript controls rejected')
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)
        good=call('run.py','example.py',dest/'good')
        if good.returncode or json.loads(good.stdout)['observations']!=95:raise ValueError(good.stderr)
        print('13 scenarios and 95 new observations verified')
        src=(root/'example.py').read_text()
        for name,pattern,other,expected in [
            ('lost-queue', "update records set part='reserve' where part='queue'", "delete from records where part='queue'", 'GI-13 step 11'),
            ('false-cancellation', "if t['state']=='PENDING':t['state']='UNRESOLVED'", "if t['state']=='PENDING':t['state']='CANCELLED'", 'GI-13 step 14'),
            ('reopen', "if s.get('stopped'):", "if s.get('stopped') and op!='write':", 'GI-13 step 12'),
            ('late-write',"if t['right'] not in s['rights']:","if False:",'GI-05 step 4'),
            ('lost-reserve',"f.write(wire(dict(actor=actor,id=key,status='HELD')))","f.write(bytes(1))",'lane reserve mismatch B')]:
            bad=dest/(name+'.py')
            bad.write_text(src.replace(pattern,other))
            result=call('run.py',bad,dest/name)
            if not result.returncode or expected not in result.stderr:raise ValueError(result.stderr)
            print(name,'refused at',expected)
if __name__=='__main__':main()
