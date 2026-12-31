# orden del video: (escena, primer cuadro, segundo de entrada, cuadros) a 24 por segundo. 1440 cuadros = 60 s
PLAN=[('h1',0,0,66),('n0',66,0,30),('r1',96,0,84),('c1',180,.05,60),('k1',240,0,72),('v1',312,0,108),('a1',420,0,48),('n1',468,0,12),('d2a',480,0,72),('d2b',552,0,60),('d2c',612,0,72),('d2d',684,0,84),('d3a',768,0,84),('d3b',852,0,72),('d3c',924,0,96),('d3d',1020,0,48),('d3e',1068,0,60),('n2',1128,0,12),('fin',1140,0,288),('z1',1428,0,12)]
f=0
for n,a,_,k in PLAN: assert a==f,(n,a,f); f+=k
assert f==1440; INI={n:a for n,a,_,_ in PLAN}; ENT={n:e for n,_,e,_ in PLAN}; CUA={n:k for n,_,_,k in PLAN}
def s(n,x=0.): return INI[n]/24+x-ENT[n]
