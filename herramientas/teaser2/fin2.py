# Final: título, fecha y cómo unirse, en letras 3D de Blender. fin2.py h|v escala spp carpeta [cuadros]
import os,sys; A=sys.argv[1:]; sys.argv=['x']; os.chdir('/home/claude/teaser'); sys.path[:0]=['/home/claude/teaser','/home/claude/t2']
from titulos import *; import time
V=A[0]=='v'; E_=float(A[1]); W,H=(720,1280) if V else (1536,864); W,H=int(W*E_)//2*2,int(H*E_)//2*2
R1,R2=(.62,.022,.015),(.95,.50,.22)
class Fin:
    def __init__(s,spp):
        L=s.L=Letras(W,H,spp); s.P=brasas(300,8,13,3.4 if V else 8,(.4,.65),y0=-5.5 if V else -3.6,y1=4.5 if V else 3.0); T=L.texto; q=dict(rug=.38)
        if V:
            T('tit','BIOHAZARD',.80,900,1.06,.09,R1,**q)
            for i,x in enumerate(('3 DÍAS','2 VIDAS','50 JUGADORES')): T(f's{i}',x,(.62,.62,.50)[i],900,1.08,.05,(.86,.84,.80),**q)
            T('f0','EMPIEZA EL',.34,600,1.25,.02,(.85,.83,.80)); T('f1','1 DE FEBRERO',.62,900,1.04,.05,(.90,.88,.84),**q); T('f2','DE 2027',.62,900,1.04,.05,(.90,.88,.84),**q); T('f3','8:00 P. M. (COLOMBIA)',.32,900,1.10,.004,R2)
            T('c0','INSCRÍBETE',.66,900,1.04,.06,(.90,.88,.84),**q); T('c1','GRATIS',.66,900,1.04,.06,(.90,.88,.84),**q); T('c2','EN EL DISCORD',.34,600,1.18,.02,(.85,.83,.80)); T('c3','discord.gg/kaXSKQ5ZnJ',.40,900,1.02,.004,R2); T('c4','SOLO 50 CUPOS',.40,900,1.10,.006,R1)
        else:
            T('tit','BIOHAZARD',1.42,900,1.12,.11,R1,**q); T('s0','3 DÍAS   ·   2 VIDAS   ·   50 JUGADORES',.44,900,1.10,.008,(.86,.84,.80),**q)
            T('f0','EMPIEZA EL',.34,600,1.4,.02,(.85,.83,.80)); T('f1','1 DE FEBRERO DE 2027',.80,900,1.05,.06,(.90,.88,.84),**q); T('f3','8:00 P. M. (COLOMBIA)',.42,900,1.12,.004,R2)
            T('c0','INSCRÍBETE GRATIS',.90,900,1.05,.07,(.90,.88,.84),**q); T('c2','EN EL DISCORD',.34,600,1.4,.02,(.85,.83,.80)); T('c3','discord.gg/kaXSKQ5ZnJ',.64,900,1.03,.005,R2); T('c4','SOLO 50 CUPOS',.40,900,1.16,.005,R1)
        L.silueta('logo','capa_todo.png',2.0 if V else 1.9,.05,(.86,.86,.86),0.,rug=.4)
        r=Rn(5); s.oj=[]
        for i in range(110 if not V else 80):
            z=r.uniform(-15,-5); a=(8.4-z)*math.tan((23 if V else 15.5)*math.pi/180); nx,ny=r.uniform(-1,1),r.uniform(-.95,.9)
            while (abs(nx)<.76 and abs(ny)<.84) if not V else (ny>-.66 and not(abs(nx)>.88 and ny<.55)): nx,ny=r.uniform(-1,1),r.uniform(-.95,.9)
            x,y=nx*a*(W/H),ny*a; s.oj.append((x,y,z,2.0+8.2*r.random()**.8,r.uniform(0,9)))
    def cuadro(s,t,f):
        L=s.L; ap=1-suave((t-11.55)/.10)*1.; par=1 if t<11.2 else (0 if int(t*30)%3==0 else 1); lz=ap*par
        def pon(n,x,y,t0,t1,em=.75,esc=1.,golpe=.30,col=None):
            e=t-t0
            if e<0 or t>=t1: return L.muestra(n,ver=False)
            sal=1-suave((t-t1+.18)/.18); g=math.exp(-e*13); g2=math.exp(-e*4); L.muestra(n,x,y,0,esc*(1+golpe*g+.004*e),em=(em+1.6*em*g2)*sal*lz,ver=True); L.s=0
        A1,A2=3.55,6.55; B=99
        # 1. título
        if t<A1: pon('tit',0,(1.15 if V else .42),0,B,.80,1.,.45)
        else:
            m=suave((t-A1)/.35); y0,y1=(1.15,3.05) if V else (.42,1.80); L.muestra('tit',0,y0+(y1-y0)*m,0,1-(.30 if V else .50)*m,em=.80*lz,ver=True)
        if V: [pon(f's{i}',0,-.10-.78*i,1.0+.5*i,A1,.55) for i in range(3)]
        else: pon('s0',0,-.98,1.0,A1,.60,1,.12)
        # 2. fecha
        if V: pon('f0',0,1.45,A1+.15,A2,.55,1,.1); pon('f1',0,.62,A1+.45,A2,.65); pon('f2',0,-.18,A1+.45,A2,.65); pon('f3',0,-1.0,A1+1.25,A2,.75,1,.12)
        else: pon('f0',0,.86,A1+.15,A2,.55,1,.1); pon('f1',0,.02,A1+.45,A2,.65); pon('f3',0,-.98,A1+1.25,A2,.75,1,.12)
        # 3. unirse
        if V: pon('c0',0,1.55,A2+.10,B,.65); pon('c1',0,.74,A2+.10,B,.65); pon('c2',0,-.02,A2+.75,B,.55,1,.1); pon('c3',0,-.66,A2+1.0,B,.95,1,.16); pon('c4',0,-1.55,A2+2.45,B,1.0,1,.25); L.muestra('logo',0,-2.55,0,1,ver=t>A2+.75,em=.30*suave((t-A2-.75)/.4)*lz)
        else: pon('c0',0,.56,A2+.10,B,.65); pon('c2',0,-.30,A2+.75,B,.55,1,.1); pon('c3',0,-.92,A2+1.0,B,.95,1,.16); pon('c4',0,-1.52,A2+2.45,B,1.0,1,.25); L.muestra('logo',0,-2.10,0,.52,ver=t>A2+.75,em=.30*suave((t-A2-.75)/.4)*lz)
        g=sum(math.exp(-max(0,t-q)*5)*(t>=q) for q in(0,A1+.45,A2+.10)); X=-6+12*((t*.16)%1)
        L.tira(0,(X,2.6,3.4),(X*.4,0,0),(1,.95,.9),(190+500*g)*lz,(5,1.4)); L.tira(1,(5.5,-2.6,-1.9),(0,.2,0),(1,.10,.05),(560+900*g)*lz,(9,1.8)); L.tira(2,(-5.5,3,-1.9),(0,.2,0),(1,.12,.06),(480+800*g)*lz,(9,1.8))
        # ojos que se van encendiendo en la oscuridad, y brasas
        p=s.P.en(t+1.5).astype(float); m=np.zeros((len(p),3,4)); c,s_=np.cos(p[:,8]),np.sin(p[:,8]); m[:,0,0]=c;m[:,0,2]=s_;m[:,2,0]=-s_;m[:,2,2]=c;m[:,1,1]=1; m[:,:,:3]*=p[:,3][:,None,None]; m[:,:,3]=p[:,:3]; mx=np.maximum(p[:,4:7].max(1),1.); M=[m]; C=[p[:,4:7]/mx[:,None]]; EM=[mx*p[:,7]*lz]
        for x,y,z,t0,fa in s.oj:
            if t<t0 or t>11.55 or (t+fa)%3.1<.10: continue
            e=min(1,(t-t0)*6); d=.13
            for k in(-1,1): q=np.zeros((1,3,4)); q[0,0,0],q[0,1,1],q[0,2,2]=.085,.085,.02; q[0,:,3]=(x+k*d,y,z); M.append(q); C.append(np.array([[1,.05,.03]])); EM.append(np.array([5.5*e*(.55+.45*(z+15)/10)]))
        L.B.cubos('Cubos',np.concatenate(M),np.concatenate(C),np.concatenate(EM)); L.B.camara((.05*g*math.sin(t*66),.06*g*math.cos(t*53),(9.1 if V else 8.4)-.03*t),(0,-.05,0),46 if V else 32.5); L.B.render(f)
if __name__=='__main__':
    C=A[3]; F=Fin(int(A[2])); Q=[int(x) for x in A[4].split(',')] if len(A)>4 else range(288); os.makedirs(C,exist_ok=True); t0=time.time(); n=0
    for i in Q:
        f=f'{C}/{i+1:04d}'
        if os.path.exists(f+'.png') and len(A)<5: continue
        F.cuadro(i/24,f+'.tmp.png'); os.replace(f+'.tmp.png',f+'.png'); n+=1
        if n%24==0: print('fin',i,round((time.time()-t0)/n,2),flush=True)
    print('LISTA fin',round((time.time()-t0)/max(1,n),2))
