# Junta las skins (comunidad CC, Copixts, Anne y las pintadas a mano) en un solo atlas
import numpy as np,skins1 as k,skins2 as q
BASES=['copixts','anne','s1798','s1343','s162','s1863','s1912','s1833','s1195','s1864','s1905','s1948']   # vivos/infectados de la comunidad usados de fondo
T={}
for n in BASES:
    a=k.base[n]; T[n]=a; T[n+':c']=k.cerrados(n,a); T[n+':b']=k.boca(n,a); T[n+':z']=k.zombi(n,a,len(n))
for n,f in q.VIVOS.items():
    a,oj=f(); k.OJ[n]=(4,4); T[n]=a; T[n+':c']=k.cerrados(n,a) if n!='soldado' else a; T[n+':b']=k.boca(n,a) if n!='soldado' else a
for n,f in q.ZOM.items():
    a=f(); T[n+':z']=a; T[n]=a
    b=a.copy(); m=(b[...,3]==250); b[m]=(28,14,12,255); T[n+':o']=b            # ojos apagados
def sucio(a,sem,s=.10,g=(96,10,8)):
    r=np.random.default_rng(sem); b=a.copy().astype(float)
    for y0,y1,x0,x1,p in((16,32,16,40,s),(20,32,40,56,s),(52,64,32,48,s),(20,32,0,16,s*.7),(52,64,16,32,s*.7)):
        m=(r.random((y1-y0,x1-x0))<p)&(b[y0:y1,x0:x1,3]>127); b[y0:y1,x0:x1][m,:3]=b[y0:y1,x0:x1][m,:3]*.4+np.array(g)*.6
    return b
c=sucio(T['copixts'],4,.08)                                              # Copixts herido: raspones y sangre
for y,x,col in((5,1,(150,30,26)),(6,1,(120,20,18)),(7,2,(140,34,30)),(3,6,(150,40,34)),(6,5,(170,120,100))): c[8+y,8+x,:3]=col; c[8+y,40+x]=0
T['copixts!']=np.clip(c,0,255).astype('uint8'); k.OJ['copixts!']=(5,6); T['copixts!:c']=k.cerrados('copixts',T['copixts!']); T['copixts!:b']=k.boca('copixts',T['copixts!'])
for n in BASES[2:]:                                                      # versión con los ojos apagados
    b=T[n+':z'].copy(); m=b[...,3]==250; b[m]=(28,14,12,255); T[n+':o']=b
NOM=list(T); IDX={n:i for i,n in enumerate(NOM)}; ARR=np.stack([T[n] for n in NOM]); k.IDX.clear(); k.IDX.update(IDX)
DELG={n for n in T if n.split(':')[0] in('anne','exploradora')and T[n][20,55,3]<128}
