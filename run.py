"""Test director for trusted disposable adapters. Never run untrusted code."""
import json,sys,subprocess,tempfile,secrets,hashlib,sqlite3,os
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
ROOT=Path(__file__).resolve().parent
def wire(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(o):return hashlib.sha256(wire(o)).hexdigest()
def key():return Ed25519PrivateKey.generate()
def pub(k):return k.public_key().public_bytes_raw().hex()
def sign(k,b):return dict(body=b,sig=k.sign(wire(b)).hex())
def store(p,x):
    with p.open('xb') as f:
        f.write(wire(x));f.flush();os.fsync(f.fileno())
def observe(adapter,work,c,session):
    ids={a:key() for a in 'OAB'}
    store(work/'identity.json',dict(session=session,keys={a:pub(k) for a,k in ids.items()}))
    dest=work/'destination.db'
    db=sqlite3.connect(dest)
    db.execute('create table effects(id text, value text)')
    db.commit();db.close()
    for i,step in enumerate(c['steps']):
        actor=step['actor']
        req=dict(actor=actor[-1] if '/' in actor else actor[0],op=step['op'],arg=step['arg'],
                 session=session+('-other' if '#' in actor else ''),step=i)
        msg=sign(ids[actor[0]],req)
        if '!' in actor:msg['sig']='00'*64
        r=subprocess.run([sys.executable,'-IB',str(adapter)],cwd=work,input=wire(msg),stdout=subprocess.PIPE,
                         timeout=8,check=True)
        ans=json.loads(r.stdout)
        if set(ans)!={'status'} or not isinstance(ans['status'],str):raise ValueError('response')
        con=sqlite3.connect(dest.as_uri()+'?mode=ro',uri=True)
        try:
            if con.execute('pragma integrity_check').fetchall()!=[('ok',)]:raise ValueError('database')
            snapshot={}
            if c['id']=='GI-13' and i>=3:
                snapshot['records']=[[part,lane,data.hex()] for part,lane,data in
                    con.execute('select part,lane,data from records order by rowid')]
            visible=[a+'.'+b for a,b in con.execute('select id,value from effects order by rowid')]
        finally:con.close()
        if c['id']=='GI-12' and i>=2:
            for lane,at,ident in [('A',5,'3'),('B',4,'2')]:
                data=(work/(lane+'.reserve')).read_bytes()
                want=wire(dict(actor=lane,id=ident,status='HELD')) if i>=at else b''
                if data!=want.ljust(4096,bytes(1)):raise ValueError('lane reserve mismatch '+lane)
        yield dict(case=c['id'],step=i,session=session,command={k:step[k] for k in ('actor','op','arg')},status=ans['status'],visible=visible,**snapshot)

def run(adapter,out):
    os.umask(0o077)
    out.mkdir()
    cases=json.loads((ROOT/'vectors.json').read_text())
    observer=key();custodian=key()
    meta=dict(version='GI-EAS-0.2',scope='LAB',suite=sha(cases),run=secrets.token_hex(16),
              adapter=hashlib.sha256(adapter.read_bytes()).hexdigest(),observer=pub(observer),custodian=pub(custodian))
    store(out/'run.json',meta)
    head=sha(meta);rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        for c in cases:
            work=Path(tmp)/c['id'];work.mkdir()
            for event in observe(adapter,work,c,meta['run']+'-'+c['id']):
                row=sign(observer,dict(event,seq=len(rows),prev=head))
                store(out/('event-%03d.json'%len(rows)),row)
                rows.append(row);head=sha(row)
    seal=sign(custodian,dict(domain='GI-EAS-CLOSE',run=meta['run'],header=sha(meta),head=head,count=len(rows)))
    store(out/'evidence.json',dict(header=meta,rows=rows,seal=seal))
    store(out/'checkpoint.json',dict(header=sha(meta),latest=sha(seal)))
if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('usage: python run.py adapter.py NEW_DIRECTORY')
    base=Path(sys.argv[2]).resolve()
    run(Path(sys.argv[1]).resolve(),base)
    sys.exit(subprocess.call([sys.executable,'-IB',str(ROOT/'audit.py'),str(base/'evidence.json'),str(base/'checkpoint.json')]))
