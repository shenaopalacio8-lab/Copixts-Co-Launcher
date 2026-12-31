import os,sys; os.chdir('/home/claude/teaser'); sys.path[:0]=['/home/claude/teaser','/home/claude/t2']
import numpy as np, todo, skins1 as k1
def solo_brazos(a,guante=None):
    b=np.array(a).copy(); al=b[...,3].copy(); b[...,3]=0
    for y0,y1,x0,x1 in((16,48,40,56),(48,64,32,64)): b[y0:y1,x0:x1,3]=al[y0:y1,x0:x1]
    return b
for n,o in(('tu','exploradora'),('tu2','motera')): todo.T[n]=solo_brazos(todo.T[o])
_r=np.random.default_rng(4)
for x0,y0 in((40,16),(40,32),(32,48),(48,48)):          # mano al descubierto (guante cortado) para que se vea en primera persona
    b=todo.T['tu']; q=b[y0+4+9:y0+16,x0:x0+16]; m=q[...,3]>127; q[m,:3]=np.clip(np.array((222,168,132))*_r.uniform(.94,1.04,(int(m.sum()),1)),0,255); 
    q=b[y0:y0+4,x0+8:x0+12]; m=q[...,3]>127; q[m,:3]=(214,160,124)
import colorsys
def tinte(a,dh,ds,dv,sem):
    """misma ropa pintada a mano, otro color: más variedad de infectados sin usar skins de nadie"""
    from matplotlib.colors import rgb_to_hsv,hsv_to_rgb
    b=np.array(a).copy(); m=np.ones((64,64),bool); m[:16]=False; h=rgb_to_hsv(b[...,:3]/255.); piel=(h[...,0]>.16)&(h[...,0]<.36)&(h[...,1]<.45); san=((h[...,0]<.03)|(h[...,0]>.96))&(h[...,1]>.6); k=m&~piel&~san&(b[...,3]!=250); h[k,0]=(h[k,0]+dh)%1; h[k,1]=np.clip(h[k,1]*ds,0,1); h[k,2]=np.clip(h[k,2]*dv,0,1); b[...,:3]=(hsv_to_rgb(h)*255).astype('u1'); return b
PRO2=list(guion_PRO) if 'guion_PRO' in globals() else ['z_obrero','z_traje','z_policia','z_paciente','z_enfermero','z_corredor']; VAR=[]
for n,L in dict(z_obrero=[(.52,.7,.8),(.08,.5,.9)],z_traje=[(.0,.2,1.7),(.45,1.6,1.1)],z_policia=[(.35,.7,1.1)],z_paciente=[(.45,2.2,.8),(.1,1.8,.75)],z_enfermero=[(.5,1.0,.9)],z_corredor=[(.3,.9,.9),(.62,.8,.8)]).items():
    for i,q in enumerate(L):
        v=f'{n}{i+2}'; VAR.append(v)
        for suf in('',':z',':o'): todo.T[v+suf]=tinte(todo.T[n+suf],*q,i)
for suf in('',':c',':b'):
    a=np.array(todo.T['medico'+suf]).copy(); m=a[...,3]==250; a[m]=(70,72,78,255); todo.T['medoff'+suf]=a       # médico con la linterna apagada
todo.NOM[:]=list(todo.T); todo.IDX.clear(); todo.IDX.update({n:i for i,n in enumerate(todo.NOM)}); todo.ARR=np.stack([todo.T[n] for n in todo.NOM]); k1.IDX.clear(); k1.IDX.update(todo.IDX)
if 'exploradora' in todo.DELG: todo.DELG.add('tu')
import anim; anim.IDX=k1.IDX
import guion; from guion import *
from guion import PRO,COM
import ver; from ver import prepara
from props import prop
TODOS=PRO2+VAR; guion.PRO[:]=TODOS[:]; guion.COM[:]=VAR
def zn(i,r=None): return TODOS[(i*7+3)%16]
guion.zn=zn
# solo personajes propios : este video no necesita créditos
OC=np.load('/home/claude/t2/ocup.npy')
def libre(x,z,r=.4): return all(abs(OC[int(math.floor(z+b))-150,int(math.floor(x+a))+100]-76)<.13 for a in(-r,r) for b in(-r,r))
import props
props.PUESTO['medoff']=[('torso','t_medico')]
for v in VAR:
    b=v[:-1]
    if b in props.PUESTO: props.PUESTO[v]=props.PUESTO[b]

def fuego(P,rng,x,y,z,t0,t1,k=1.,ritmo=16,ambiente=None):
    """hoguera: llamas, humo del color del ambiente y chispas"""
    t=t0-2.5; q=rng.uniform; am=ambiente or (.10,.09,.09); a0=tuple(c*.45 for c in am)
    while t<t1:
        t+=rng.expovariate(ritmo*1.6); P.echa(t,(x+q(-.42,.42)*k,y+q(0,.25),z+q(-.42,.42)*k),(q(-.2,.2),q(1.0,2.6)*k**.5,q(-.2,.2)),q(.35,.8),q(.16,.27)*k,.04*k,(2.3,.62,.05),(1.3,.10,.01),1,1)
        if rng.random()<.16: P.echa(t+.3,(x+q(-.3,.3)*k,y+1.3*k,z+q(-.3,.3)*k),(q(.3,.8),q(1.5,2.4),q(-.3,.3)),q(3,5),.35*k,1.7*k,a0,am,.15,0,0,.1,q(-.5,.5))
        if rng.random()<.12: P.echa(t,(x,y+.6*k,z),(q(-.8,.8),q(2,4),q(-.8,.8)),q(1,2.4),.05,.02,(6,2.4,.5),(4,.8,.1),1,1,.6,.3)
guion.fuego=fuego
