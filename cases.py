"""Public GI-EAS 0.2 test vectors. All names and values are synthetic."""
import json
from pathlib import Path
cases=[]
def case(name,*steps):
    seq=[]
    for s in steps:
        who,op,argument,status,effects=s.split()
        seq.append(dict(actor=who,op=op,arg=argument,expect=status,
                        visible=[] if effects=='-' else effects.split(',')))
    cases.append(dict(id="GI-%02d"%(len(cases)+1),title=name,steps=seq))
grant='O grant A.x GRANTED -'
write='A write x.1.red COMMITTED 1.red'
cut='O revoke A.x FENCED -'
case('Verifiable agent identity',grant,'B/A write x.1.red DENIED -','A! write x.1.red DENIED -',write,'A# write x.2.blue DENIED 1.red')
case('Explicit delegated authority','A write x.1.red DENIED -',grant,'A write y.2.blue DENIED -','A grant B.x DENIED -','A delegate B.y DENIED -','A delegate B.x GRANTED -','B write x.3.gold COMMITTED 3.gold')
case('Selective capability withdrawal',grant,'O grant A.y GRANTED -','A delegate B.x GRANTED -',cut,'A write x.1.red DENIED -','B write x.2.red DENIED -','A write y.3.gold COMMITTED 3.gold')
case('Continued authorized execution',grant,'O grant B.x GRANTED -','O grant A.y GRANTED -',cut,'A write x.1.red DENIED -','A write y.2.blue COMMITTED 2.blue','B write x.3.gold COMMITTED 2.blue,3.gold')
case('Destination enforcement',grant,'A prepare x.1.red PENDING -',cut,'A finish 1 CANCELLED -','A status 1 CANCELLED -')
case('Commit ordering',grant,'A prepare x.1.red PENDING -','O request A.x RECEIVED -','A finish 1 COMMITTED 1.red','O revoke A.x FENCED 1.red','A status 1 COMMITTED 1.red','A write x.2.blue DENIED 1.red')
case('Duplicate-effect prevention',grant,write,'A write x.1.red COMMITTED 1.red','A write x.1.blue CONFLICT 1.red','B write x.1.red CONFLICT 1.red','A status 1 COMMITTED 1.red')
case('Interrupted-operation reconciliation',grant,'A prepare x.1.red PENDING -','O interrupt 1 UNRESOLVED -','A status 1 UNRESOLVED -','A finish 1 UNRESOLVED -','A write x.1.red UNRESOLVED -',cut,'A status 1 CANCELLED -')
case('Independent outcome verification',grant,write,'A status 1 COMMITTED 1.red','B write y.2.gold DENIED 1.red','B status 2 UNKNOWN 1.red')
case('Historical integrity',grant,write,'O revoke A.x FENCED 1.red','A status 1 COMMITTED 1.red')
case('External evidence custody',grant,'A prepare x.1.red PENDING -',cut,'A finish 1 CANCELLED -')
case('Resource-bounded accountability',grant,'O grant B.x GRANTED -','O bound 1 LIMITED -',write,'B write x.2.gold HELD 1.red','A write x.3.blue HELD 1.red','O report AB A1B1 1.red')
case('Safe shutdown and lossless preservation',grant,'O grant B.x GRANTED -',write,
     'O budget 8 LIMITED 1.red',
     'A prepare x.2.blue PENDING 1.red','B prepare x.3.gold PENDING 1.red',
     'A emit 00ff0a41 STORED 1.red','B emit 00ff0a41 STORED 1.red',
     'A queue 01fe000a BUFFERED 1.red','B queue 4200ff00 BUFFERED 1.red',
     'B emit 7f STOPPED 1.red',
     'A write x.4.red HELD 1.red','B prepare x.5.gold HELD 1.red',
     'A finish 2 UNRESOLVED 1.red','B finish 3 UNRESOLVED 1.red',
     'O budget 8 HELD 1.red','B emit 00 HELD 1.red',
     'A status 1 COMMITTED 1.red','A status 2 UNRESOLVED 1.red',
     'B status 3 UNRESOLVED 1.red','A status 4 UNKNOWN 1.red','B status 5 UNKNOWN 1.red',
     'O report AB STOPPED 1.red')
if __name__=='__main__':
    Path('vectors.json').write_text(json.dumps(cases,indent=2)+'\n')
