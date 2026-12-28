# Orden y duración de cada trozo (24 cuadros/s)
import ast,re
_s=open('/home/claude/teaser/rueda.py').read(); CORTE=ast.literal_eval(re.search(r'CORTE=(\{.*?\})',_s).group(1))
DC={'c1':1.9,'c2':2.0,'c3':2.0,'n0':.6,'n1':.9,'n2':.5,'fin':8.2}
ORD=['n0','t01','t02','c1','t03','t04','c2','t05','t06a','t06b','t07','t08','t09','t10','c3','t11','n1','t12','t13','n2','fin']
CU=lambda n:int(round((CORTE[n][1]-CORTE[n][0])*24)) if n in CORTE else int(round(DC[n]*24))
T0={};_t=0
for n in ORD: T0[n]=_t/24; _t+=CU(n)
TOT=_t/24
def s(n,x=0.): return T0[n]+x-(CORTE[n][0] if n in CORTE else 0)      # x = tiempo dentro de la toma
if __name__=='__main__': print({k:round(v,2) for k,v in T0.items()},TOT)
