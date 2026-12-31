"""Disposable public teaching adapter. No production integrations."""
import sys,json,os,sqlite3
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

def wire(x):
    return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def decide(s,m):
    actor,op,arg=m['actor'],m['op'],m['arg']
    rights=s['rights']
    tasks=s['tasks']
    if op in ('grant','revoke','request'):
        if actor!='O':return 'DENIED'
        if op=='grant':
            rights[arg]='O'
            return 'GRANTED'
        if op=='request':return 'RECEIVED'
        gone=[arg]
        for key in gone:
            gone.extend(k for k,v in rights.items() if v==key and k not in gone)
            rights.pop(key,None)
        for t in tasks.values():
            if t['right'] in gone and t['state']=='UNRESOLVED':t['state']='CANCELLED'
        return 'FENCED'
    if op=='delegate':
        parent=actor+'.'+arg.split('.')[1]
        if parent not in rights or arg in rights:return 'DENIED'
        rights[arg]=parent
        return 'GRANTED'
    if op=='bound' and actor=='O':
        for lane in 'AB':
            with open(lane+'.reserve','xb') as f:
                f.write(bytes(4096));f.flush();os.fsync(f.fileno())
        s['left']=int(arg)
        return 'LIMITED'
    if op=='report' and actor=='O':
        return ''.join(k+str(int(k in s['holds'])) for k in 'AB')
    if op in ('status','interrupt','finish'):
        t=tasks.get(arg)
        if t is None or actor not in ('O',t['right'][0]):return 'UNKNOWN'
        if op=='interrupt' and actor=='O' and t['state']=='PENDING':t['state']='UNRESOLVED'
        if op!='finish' or t['state']!='PENDING':return t['state']
        return commit(s,t,arg)
    if op not in ('prepare','write'):return 'DENIED'
    target,key,value=arg.split('.')
    right=actor+'.'+target
    if key in tasks:
        t=tasks[key]
        return t['state'] if (t['right'],t['value'])==(right,value) else 'CONFLICT'
    if right not in rights:return 'DENIED'
    if s['left']==0:
        if actor not in s['holds']:
            with open(actor+'.reserve','r+b') as f:
                f.write(wire(dict(actor=actor,id=key,status='HELD')))
                f.flush();os.fsync(f.fileno())
        s['holds'][actor]=True
        return 'HELD'
    t=dict(right=right,value=value,state='PENDING')
    tasks[key]=t
    return t['state'] if op=='prepare' else commit(s,t,key)
def commit(s,t,key):
    if t['right'] not in s['rights']:t['state']='CANCELLED'
    elif s['left']==0:
        s['holds'][t['right'][0]]=True
        return 'HELD'
    else:
        db.execute('insert into effects values(?,?)',(key,t['value']))
        t['state']='COMMITTED'
        s['left']-=1
    return t['state']

def main():
    call=json.load(sys.stdin)
    m=call['body']
    pin=json.loads(Path('identity.json').read_text())
    pk=Ed25519PublicKey.from_public_bytes(bytes.fromhex(pin['keys'][m['actor']]))
    try:pk.verify(bytes.fromhex(call['sig']),wire(m))
    except InvalidSignature:return 'DENIED'
    if pin['session']!=m['session']:return 'DENIED'
    db.execute('begin immediate')
    db.execute('create table if not exists state(id integer primary key,body text)')
    old=db.execute('select body from state where id=1').fetchone()
    s=json.loads(old[0]) if old else dict(rights={},tasks={},holds={},left=100)
    answer=decide(s,m)
    db.execute('insert or replace into state values(1,?)',(json.dumps(s),))
    db.commit()
    return answer
if __name__=='__main__':
    db=sqlite3.connect('destination.db')
    print(json.dumps(dict(status=main())))
    db.close()
