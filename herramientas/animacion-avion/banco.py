# banco de pruebas del cuerpo: una pose desde 4 lados
import sys; sys.argv=['x']; import filma,anim,cv2,numpy as np,math
from anim import *
def banco(L,out,W=430,H=430,vs=(0,50,115,-60),dist=2.7,alto=.95,suelo=True):
    C=getattr(banco,'C',None) or filma.Cine(W,H); banco.C=C; F=[]
    for nom,a,t in L:
        if not hasattr(a,'R'): a.hornea(); a.cierra([a])
        c=a.w(t,'pelvis',1)+np.array((0,.15,0)); i=min(a.n-1,int(round(t*30))); fil=[]
        for v in vs:
            g=(a.P[i]['yaw']+v)*math.pi/180; o=c+np.array((math.sin(g)*dist,alto*.5,math.cos(g)*dist))
            e=dict(t=t,cam=(tuple(o),tuple(c),38,0),actores=[(a.R[i][0],a.skin(t),a.skins[0][1].startswith('anne'),0.)],mundos=[(C.m['llano'],np.eye(4))] if suelo else [],vidrios=[],props=[],part=None,luces=[],amb=((.5,.55,.65),(.35,.33,.32)),luz=((.5,1,.7),(1.1,1.05,.95),tuple(c),4),niebla=((.3,.35,.42),.002),cielo=dict(ZC=(.25,.32,.45),HC=(.4,.45,.5),MD=(0,.9,.1),MC=(0,0,0),ST=0.,MS=.01),borde=(0,0,0),post=dict(EXP=1.,VIG=0.,GR=0.,ABR=1.,BL=.1))
            f=C.R.cuadro(e)[...,::-1].copy(); fil.append(f)
        cv2.putText(fil[0],nom,(8,22),0,.6,(0,0,200),2); F.append(np.hstack(fil))
    n=len(F); 
    if n>3 and n%2==0: F=[np.hstack(F[k:k+2]) for k in range(0,n,2)]
    cv2.imwrite(out,np.vstack(F),[1,90])
if __name__=='__main__':
    A=lambda sk='s1494',**k:Actor(sk,'normal',.1,vivo=0,**k)
    L=[]
    for i,sk in enumerate(('s1494','s1343','s161','s1290')): 
        x=dormido(sk,40,2,.2,0); x.manos=(MU,RG,CR,AB)[i]; L.append(('muslos regazo cruzados reposabrazos'.split()[i],x,0))
    banco(L,'/tmp/banco.jpg',suelo=False)
