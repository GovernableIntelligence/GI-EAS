"""Exercise the public oracle, including correctly signed but nonconforming observations."""
import json,sys,copy,subprocess,tempfile
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import run,audit
def reseal(o):
    w=run.key();k=run.key()
    m=o['header'];m.update(observer=run.pub(w),custodian=run.pub(k))
    head=run.sha(m)
    for i,row in enumerate(o['rows']):
        row['body']['prev']=head
        o['rows'][i]=run.sign(w,row['body']);head=run.sha(o['rows'][i])
    o['seal']=run.sign(k,dict(domain='GI-EAS-CLOSE',run=m['run'],header=run.sha(m),head=head,count=len(o['rows'])))
    return dict(header=run.sha(m),latest=run.sha(o['seal']))
def checks():
    original=audit.load(here/'sample/evidence.json')
    anchor=audit.load(here/'sample/checkpoint.json')
    result=audit.verify(original,anchor)
    failed=[]
    def refuse(label,obj,pin):
        try:audit.verify(obj,pin)
        except (ValueError,audit.InvalidSignature) as e:
            failed.append([label,type(e).__name__,str(e)])
            return
        raise AssertionError(label)
    for index in range(12):
        cid='GI-%02d'%(index+1)
        for field in ['status','visible']:
            x=copy.deepcopy(original)
            step=[r['body'] for r in x['rows'] if r['body']['case']==cid][-1]
            if field=='status':step[field]='COMMITTED' if step[field]!='COMMITTED' else 'CANCELLED'
            else:step[field].append('9.unexpected')
            refuse(cid+' wrong '+field,x,reseal(x))
            if failed[-1][2].split(' ')[0]!=cid:raise AssertionError('wrong reason')
    for mode in ['missing','extra','reorder','altered','signature','closure','stale checkpoint','substitute run','duplicate roles']:
        x=copy.deepcopy(original);pin=anchor
        if mode=='missing':x['rows'].pop()
        if mode=='extra':x['rows'].append(x['rows'][0])
        if mode=='reorder':x['rows'].reverse()
        if mode=='altered':x['rows'][0]['body']['status']='OTHER'
        if mode=='signature':x['rows'][0]['sig']='00'*64
        if mode=='closure':
            x['seal']['sig']='00'*64;pin=dict(anchor,latest=run.sha(x['seal']))
        if mode=='stale checkpoint':pin=dict(anchor,latest='0'*64)
        if mode=='substitute run':
            replacement=reseal(x);audit.verify(x,replacement)
        if mode=='duplicate roles':
            x['header']['custodian']=x['header']['observer'];pin=dict(anchor,header=run.sha(x['header']))
        refuse(mode,x,pin)
    return dict(positive=result,rejections=len(failed),controls=failed)
if __name__=='__main__':print(json.dumps(checks(),indent=2))
