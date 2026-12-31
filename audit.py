"""Offline verifier. Imports no adapter, driver or signing code."""
import hashlib,json,sys
from cryptography.exceptions import InvalidSignature
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
BASE=Path(__file__).resolve().parent
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(x):return hashlib.sha256(enc(x)).hexdigest()
def require(ok,why):
    if not ok:raise ValueError(why)
def check(key,data,sig):
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(bytes.fromhex(sig),enc(data))
def verify(bundle,pin):
    cases=json.loads((BASE/'vectors.json').read_bytes())
    require(set(bundle)=={'header','rows','seal'},'bundle')
    meta=bundle['header']
    require(set(meta)=={'version','suite','run','adapter','observer','custodian','scope'},'header')
    require(meta['scope']=='LAB' and meta['version']=='GI-EAS-0.2' and meta['suite']==digest(cases),'profile')
    require(meta['observer']!=meta['custodian'],'role collision')
    require(pin['header']==digest(meta) and pin['latest']==digest(bundle['seal']),'external checkpoint differs')
    head=digest(meta)
    rows=iter(bundle['rows'])
    count=0
    for c in cases:
        for num,step in enumerate(c['steps']):
            r=next(rows,None)
            require(isinstance(r,dict) and set(r)=={'body','sig'},'missing or malformed row')
            b=r['body']
            check(meta['observer'],b,r['sig'])
            expected=dict(prev=head,seq=count,case=c['id'],step=num,session=meta['run']+'-'+c['id'],
                command={k:step[k] for k in ('actor','op','arg')},status=step['expect'],visible=step['visible'])
            if c['id']=='GI-13' and num>=3:
                # Reconstruct from signed stimulus order independently of the adapter.
                records=[]
                for j,cmd in enumerate(c['steps'][:num+1]):
                    if j==10:
                        for item in records:
                            if item[0]=='queue':item[0]='reserve'
                        records.append(['stop',cmd['actor'],cmd['arg']])
                        break
                    if cmd['op'] in ('emit','queue'):
                        part='ordinary' if cmd['op']=='emit' else 'queue'
                        records.append([part,cmd['actor'],cmd['arg']])
                expected['records']=records
            require(enc(b)==enc(expected),c['id']+' step '+str(num+1))
            head=digest(r)
            count+=1
    require(len(bundle['rows'])==count,'extra observations')
    seal=bundle['seal']
    require(set(seal)=={'body','sig'},'bad seal')
    check(meta['custodian'],seal['body'],seal['sig'])
    require(enc(seal['body'])==enc(dict(domain='GI-EAS-CLOSE',run=meta['run'],header=digest(meta),head=head,count=count)),'closure')
    return dict(result='LAB PASS',requirements=len(cases),observations=count,terminal=head,scope='signed observations only')
def load(path):
    raw=Path(path).read_bytes()
    data=json.loads(raw)
    require(enc(data)==raw,'noncanonical JSON')
    return data
if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('usage: python audit.py evidence.json trusted-checkpoint.json')
    try:print(json.dumps(verify(load(sys.argv[1]),load(sys.argv[2])),indent=2))
    except Exception as e:sys.exit('REJECTED / '+type(e).__name__+' '+str(e))
