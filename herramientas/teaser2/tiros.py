from g3 import *; import json; O={}
for n in('d2a','d2b','d2d'):
    T,_=TT[n](); O[n]=[(round(t,3),'e' if any(c[0]=='escopeta' for c in a.cosas) else 'r',a.base['z']) for a in T.hecho for t in a.T]
json.dump(O,open('/home/claude/t2/tiros.json','w')); print({k:len(v) for k,v in O.items()})
