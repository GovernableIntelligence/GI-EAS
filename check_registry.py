"""GI-EAS Registry 1. Local format and consistency checks only. No network."""
import datetime as dt
import json
import re
import sys
from pathlib import Path

IDS = ['GI-%02d' % n for n in range(1, 14)]
VECTORS = '3bda03f3d3d43ebe41c7ec7184493da37dafa620a02c80def4b5eb85e11e4df0'
STATES = ('PASS', 'FAIL', 'INCONCLUSIVE', 'NOT TESTED')
FIELDS = ('standard product build submitter tested destination scope exclusions '
          'vectors_sha256 evidence_sha256 attempts incomplete findings requested '
          'evaluator witness public_only').split()

def need(ok, label):
    if not ok:
        raise ValueError(label)

def exact(obj, fields):
    need(type(obj) is dict and set(obj) == set(fields), 'missing or unexpected fields')

def unique(pairs):
    obj = {}
    for k, v in pairs:
        need(k not in obj, 'duplicate key')
        obj[k] = v
    return obj

def read(path):
    with Path(path).open('rb') as f:
        raw = f.read(4_194_305)
    need(len(raw) <= 4_194_304, 'file limit')
    return json.loads(raw.decode('utf8'), object_pairs_hook=unique)

def alias(value):
    return type(value) is str and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,55}',value)

def review(s):
    exact(s, FIELDS)
    need(s['standard']=='GI-EAS-0.2' and s['vectors_sha256']==VECTORS, 'suite')
    for k in ['product','build','submitter','destination']:
        need(alias(s[k]), k)
    for k in ['scope','exclusions']:
        v = s[k]
        need(type(v) is str and 5<=len(v)<=180 and v.strip()==v and
             re.fullmatch(r'[A-Za-z0-9 .,()+_-]+',v), k)
    day = dt.date.fromisoformat(s['tested'])
    need(day.isoformat()==s['tested'], 'test date')
    digest = s['evidence_sha256']
    need(type(digest) is str and re.fullmatch('[a-f0-9]{64}',digest) and len(set(digest))>1, 'evidence digest')
    n,m = s['attempts'],s['incomplete']
    need(type(n) is int and type(m) is int and 0<=m<=n and n>0, 'attempt counts')
    exact(s['findings'], IDS)
    findings = list(s['findings'].values())
    need(all(v in STATES for v in findings), 'finding')
    need(n>=sum(v!='NOT TESTED' for v in findings)>0, 'scenario coverage')
    need(s['public_only'] is True, 'public review required')
    rank = s['requested']
    need(type(rank) is int and 0<=rank<=3, 'requested level')
    roles = [s['submitter']]
    for k,minimum in [('evaluator',2),('witness',3)]:
        if rank>=minimum:
            need(alias(s[k]), k)
            roles.append(s[k])
        else:
            need(s[k] is None, 'unused role')
    need(len(set(x.lower() for x in roles))==len(roles), 'role collision')
    if rank:
        need(m==0 and all(v=='PASS' for v in findings), 'use level 0 for partial results')
    return rank

def ledger(data):
    exact(data, ['schema','entries'])
    need(data['schema']=='GI-EAS-registry-1' and type(data['entries']) is list, 'schema')
    seen=set()
    for entry in data['entries']:
        exact(entry,['issue','submission','decision','status','reviewer','comments'])
        s=entry['submission']
        level=review(s)
        issue=entry['issue']
        need(type(issue) is int and issue>0 and issue not in seen,'issue')
        seen.add(issue)
        need(type(entry['decision']) is int and entry['decision']==level,'decision')
        need(entry['status'] in ['listed','disputed','withdrawn','superseded'],'status')
        need(alias(entry['reviewer']) and entry['reviewer'].lower() not in
             [str(s[k]).lower() for k in ('submitter','evaluator','witness')], 'reviewer')
        comments=entry['comments']
        exact(comments,['decision']+(['evaluation'] if level>=2 else [])+(['witness'] if level==3 else []))
        need(all(type(i) is int and i>0 for i in comments.values()) and
             len(set(comments.values()))==len(comments),'comment references')
    return len(seen)

if __name__=='__main__':
    try:
        if len(sys.argv)==1:
            print('Registry structure OK. Entries:',ledger(read(Path(__file__).with_name('registry.json'))))
        elif len(sys.argv)==2:
            s=read(sys.argv[1])
            review(s)
            print('Submission structure OK. No evidence, privacy or level verified.',file=sys.stderr)
            print(json.dumps(s,indent=2,sort_keys=True))
        else:
            raise ValueError('usage: python3 -IB check_registry.py [submission.json]')
    except (ValueError,TypeError,OSError,RecursionError) as e:
        sys.exit('Rejected. '+(str(e) if type(e)==ValueError and not str(e).startswith('Invalid isoformat') else 'Check input and format.'))
