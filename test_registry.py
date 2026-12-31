"""Synthetic registry checks. Does not list or attest any implementation."""
import copy, sys, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_registry as c
base=Path(__file__).resolve().parent
def reject(fn,x):
    try: fn(x)
    except (ValueError,TypeError): return
    raise AssertionError('invalid input accepted')
def check(ok):
    if not ok: raise AssertionError('unexpected result')
check(hashlib.sha256((base/'vectors.json').read_bytes()).hexdigest()==c.VECTORS)
s=c.read(base/'submission-template.json')
reject(c.review,s)
s.update(product='Fixture',build='lab-1',submitter='teamA',destination='store',
         scope='Synthetic write',exclusions='No physical devices',tested='2026-12-31',
         evidence_sha256=hashlib.sha256(b'fixture').hexdigest(),attempts=13,incomplete=0,public_only=True)
s['findings']['GI-01']='FAIL'
for level in range(4):
    s.update(requested=level,evaluator='labB' if level>=2 else None,witness='labC' if level==3 else None)
    if level:s['findings']=dict.fromkeys(c.IDS,'PASS')
    comments={'decision':1}
    if level>=2:comments['evaluation']=2
    if level==3:comments['witness']=3
    entry=dict(issue=1,submission=s,reviewer='reviewD',status='listed',decision=level,comments=comments)
    data=dict(schema='GI-EAS-registry-1',entries=[entry])
    check(c.ledger(data)==1)
    reject(c.ledger,dict(data,entries=[entry,entry]))
for k,v in [('extra','raw'),('public_only',False),('requested',True),('requested',4),
            ('attempts',12),('incomplete',1),('scope','https://private'),('tested','bad'),
            ('evidence_sha256','0'*64),('vectors_sha256','ab'),('witness','LABB'),
            ('evaluator',None),('submitter','team@host'),('standard','GI-EAS-0.1')]:
    reject(c.review,dict(s,**{k:v}))
for key in c.IDS:
    for bad in ('FAIL','INCONCLUSIVE','NOT TESTED','SKIPPED',None):
        x=copy.deepcopy(s)
        if bad is None:del x['findings'][key]
        else:x['findings'][key]=bad
        reject(c.review,x)
for k,v in [('reviewer','labB'),('decision',1),('status','certified'),('comments',{'decision':1}),
            ('comments',dict(comments,witness=1))]:
    reject(c.ledger,dict(data,entries=[dict(entry,**{k:v})]))
reject(c.unique,[('a',1),('a',2)])
print('Registry checks passed for disclosures, levels 1–3, all 13 findings and review records.')
