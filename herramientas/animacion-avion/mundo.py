import sys,types,math,random,re,numpy as np
SRC=open('/home/claude/copixts-co-launcher/herramientas/avion-blender.py',encoding='utf-8').read()
G={'__file__':'/home/claude/copixts-co-launcher/herramientas/avion-blender.py','__name__':'m'}
_a,_b=SRC.split('# ---------- AVIÓN INTACTO'); _av=sys.argv; sys.argv=['x','/tmp/avsal']
exec(_a,G); sys.argv=_av; BASE,LUZ,VIDRIO,textura0,formas,CARAS=G['BASE'],G['LUZ'],G['VIDRIO'],G['textura'],G['formas'],G['CARAS']
# ----- texturas -----
BASE.update(asiento=(38,58,92),asiento_l=(52,74,112),cabecero=(206,212,220),led=(96,150,255),pantalla=(120,190,255),mapa=(40,120,190),metal=(120,126,134),negro=(16,16,20),blanco=(225,228,232),papel=(236,226,196),rojo=(176,36,34),cafe=(74,46,28),amarillo=(240,196,40),naranja=(230,110,30),verde=(60,170,80),
  hierba=(94,138,56),hierba_l=(110,92,60),tierra=(121,86,58),piedra=(118,118,120),arena=(214,202,156),tronco=(92,70,42),hojas=(52,92,38),hojas2=(66,104,42),alfombra=(34,40,66),alfombra2=(46,54,86),faro=(255,250,235),luzroja=(255,40,30),luzverde=(60,255,90),boton1=(255,190,60),boton2=(90,255,140),boton3=(255,70,60),boton4=(120,190,255),quemado=(30,26,26),brasa=(255,110,30),wc=(60,220,120),nieve=(226,232,240))
LUZ.update(led=1,pantalla=1,mapa=1,faro=1,luzroja=1,luzverde=1,boton1=1,boton2=1,boton3=1,boton4=1,brasa=1,wc=1)
def tex(n):
    if n=='wc':
        a=np.zeros((16,16,4),'uint8'); a[...,3]=255; a[...,:3]=(14,26,20); c=(120,255,170)
        for y,x in [(5,2),(6,2),(7,2),(8,2),(9,3),(8,4),(7,4),(9,5),(8,6),(7,6),(6,6),(5,6)]+[(5,10),(5,11),(5,12),(6,9),(7,9),(8,9),(9,10),(9,11),(9,12)]: a[y,x,:3]=c
        return a
    if n=='mapa':
        a=np.zeros((16,16,4),'uint8'); a[...,3]=255; a[...,:3]=(12,46,96); a[3:7,2:6,:3]=a[8:13,3:5,:3]=a[3:9,9:14,:3]=(52,120,60)
        for i in range(5,12): a[12-i//2-2,i,:3]=(255,230,90)
        return a
    a=np.array(textura0(n)).copy(); r=np.random.default_rng(sum(map(ord,n)))
    if n in('asiento','asiento_l'): f=a[...,:3].astype(float); f[:,[0,15]]*=.6; f[[0,15]]*=.7; f[::4]*=.92; f[4:12,7:9]*=1.18; a[...,:3]=f.clip(0,255)
    if n=='hierba_l': a[:4,:,:3]=np.array(BASE['hierba'])+r.integers(-12,12,(4,16,1)); a[4,r.random(16)>.5,:3]=(86,126,50)
    if n in('hojas','hojas2'): f=a[...,:3]*r.uniform(.55,1.25,(16,16,1)); a[...,:3]=f.clip(0,255)
    if n in('hierba','tierra','arena','piedra'): a[...,:3]=(a[...,:3]*r.uniform(.86,1.1,(16,16,1))).clip(0,255)
    if n=='tronco': a[:,::3,:3]=a[:,::3,:3]*.72
    if n in('white_concrete','smooth_quartz','light_gray_concrete'): f=a[...,:3].astype(float); f[[15]]*=.86; f[:,[15]]*=.9; f[1,1::5]*=.8; a[...,:3]=f.clip(0,255)
    if n in('alfombra','alfombra2'): a[...,:3]=(a[...,:3]*r.uniform(.8,1.2,(16,16,1))).clip(0,255)
    if n in('metal','negro'): f=a[...,:3].astype(float); f[[0,15]]*=.7; a[...,:3]=f.clip(0,255)
    return a
TEX={}
def capa(n):
    if n not in TEX: TEX[n]=len(TEX)
    return TEX[n]
class Malla:
    def __init__(s): s.v=[]; s.g=[]          # pos3 nor3 uv2 capa ao emis
    def cara(s,ps,nor,uv,t,ao=(1,1,1,1)):
        L=s.g if t in VIDRIO else s.v; c=capa(t); e=LUZ.get(t,0)
        q=[(*p,*nor,*u,c,a,e) for p,u,a in zip(ps,uv,ao)]
        L.extend([q[0],q[1],q[2],q[0],q[2],q[3]] if ao[0]+ao[2]>=ao[1]+ao[3] else [q[1],q[2],q[3],q[1],q[3],q[0]])
    def caja(s,x0,y0,z0,x1,y1,z1,t,uvk=None,ao=None):
        """caja en metros; textura repetida por metro o estirada (uvk=1)"""
        c=(x0,y0,z0,x1,y1,z1); tt=t if isinstance(t,dict) else {}
        for i,(d,fn,ej) in enumerate(CARAS):
            ps=fn(c); u=[]
            for q in ps:
                a=(q[ej[0]]-c[ej[0]]),(c[ej[0]+3]-c[ej[0]]); b=(q[ej[1]]-c[ej[1]]),(c[ej[1]+3]-c[ej[1]])
                ua=a[0]/a[1] if uvk else a[0]; ub=b[0]/b[1] if uvk else b[0]
                if ej[2]<0: ua=(1 if uvk else a[1])-ua
                u.append((ua,(1-ub) if ej[1]==1 else ub))
            s.cara(ps,d,u,tt.get(i,tt.get('*',t)) if tt else t,(1,1,1,1) if ao is None else ao)
    def bloques(s,B,off=(0,0,0),luzext=None):
        sol={k for k,(n,p) in B.items() if formas(n,p) is None and n not in VIDRIO}
        for k,(n,p) in B.items():
            fs=formas(n,p)
            if fs is not None:
                for c in fs:
                    for d,fn,ej in CARAS:
                        ps=fn(c[:6]); s.cara([(k[0]+q[0]/16-off[0],k[1]+q[1]/16-off[1],k[2]+q[2]/16-off[2]) for q in ps],d,[((q[ej[0]]/16 if ej[2]>0 else 1-q[ej[0]]/16),(1-q[1]/16 if ej[1]==1 else q[2]/16)) for q in ps],c[6],(.92,)*4)
                continue
            for d,fn,ej in CARAS:
                nb=(k[0]+d[0],k[1]+d[1],k[2]+d[2])
                if nb in sol or (n in VIDRIO and nb in B and B[nb][0]==n): continue
                ps=fn((0,0,0,16,16,16)); ao=[]
                for q in ps:
                    ax=[i for i in range(3) if d[i]==0]; o1=[0,0,0]; o2=[0,0,0]; o1[ax[0]]=1 if q[ax[0]] else -1; o2[ax[1]]=1 if q[ax[1]] else -1
                    a=(nb[0]+o1[0],nb[1]+o1[1],nb[2]+o1[2]) in sol; b=(nb[0]+o2[0],nb[1]+o2[1],nb[2]+o2[2]) in sol; e=(nb[0]+o1[0]+o2[0],nb[1]+o1[1]+o2[1],nb[2]+o1[2]+o2[2]) in sol
                    ao.append((.42,.6,.8,1.)[0 if a and b else 3-(a+b+e)])
                t=n
                if n=='hierba': t='hierba' if d[1]>0 else ('tierra' if d[1]<0 else 'hierba_l')
                s.cara([(k[0]+q[0]/16-off[0],k[1]+q[1]/16-off[1],k[2]+q[2]/16-off[2]) for q in ps],d,[((q[ej[0]]/16 if ej[2]>0 else 1-q[ej[0]]/16),(1-q[1]/16 if ej[1]==1 else q[2]/16)) for q in ps],t,ao)
    def arr(s): return np.array(s.v,'f4').reshape(-1,11),np.array(s.g,'f4').reshape(-1,11)
# ----- avión para la película: ventanillas a la altura de los ojos, asientos con tela, pantallas, wc -----
s2='# ---------- AVIÓN INTACTO'+_b.split('techo = {k: v')[0]
G['OUT']='/tmp/avsal'; exec(s2,G)
P,casco,PISO,sec,L=dict(G['P']),set(G['casco']),G['PISO'],G['s'],88
def peli():
    B=dict(P)
    for k in casco:                                   # franja y ventanillas de película
        u,v,w=k
        if k not in B or not 9<=u<=79: continue
        n=B[k][0]
        if n in('blue_concrete','light_gray_stained_glass') or v in(0,1,2,-1):
            if n=='iron_block': continue
            c=v-round(sec.centro_v(u)); b='white_concrete'
            if c==-1: b='blue_concrete'
            if c in(0,1) and u%2==0 and abs(w)>=5: b='light_gray_stained_glass'
            B[k]=(b,{})
    asientos=[]; 
    for k in list(B):
        n,p=B[k]
        if n in('dark_prismarine_stairs','quartz_stairs') and k[0]>9: asientos.append(k); del B[k]
        elif n in('blue_carpet','red_carpet'): B[k]=('__alf',{})
        elif n=='redstone_lamp' and k[1]>=4: B[k]=('lampara',{})
        elif n=='lantern' : del B[k]
        elif n=='iron_door': del B[k]
        elif n=='polished_blackstone_stairs': del B[k]
    for k in list(B):
        if 2<=k[0]<=5 and k not in casco and k[1]>PISO+1: del B[k]
        elif k[0]==3 and k[1]==PISO+1 and k not in casco: del B[k]
    return B,asientos
BASE.update(lampara=(255,236,200),__alf=(34,40,66)); LUZ['lampara']=1
_f0=formas
def formas(n,p):
    if n=='__alf': return [(0,0,0,16,1,16,'alfombra')]
    return _f0(n,p)
def asiento(m,u,w,pant=True,x=None,y=None,z=None,al=1.):
    X,Y,Z=(u,PISO+1,w) if x is None else (x,y,z); t='asiento'
    m.caja(X+.02,Y+.18,Z+.06,X+.62,Y+.5,Z+.94,t,1); m.caja(X+.55,Y+.18,Z+.05,X+.8,Y+1.16*al,Z+.95,t,1); m.caja(X+.53,Y+.86*al,Z+.14,X+.83,Y+1.2*al,Z+.86,'cabecero',1)
    for zz in (Z,Z+.94): m.caja(X+.05,Y+.6,zz,X+.6,Y+.68,zz+.07,'metal',1); m.caja(X+.5,Y+.18,zz,X+.6,Y+.6,zz+.07,'metal',1)
    m.caja(X+.1,Y,Z+.1,X+.2,Y+.18,Z+.9,'metal',1); m.caja(X+.6,Y,Z+.1,X+.7,Y+.18,Z+.9,'metal',1)
    if pant: m.caja(X+.8,Y+.68,Z+.28,X+.825,Y+.94,Z+.72,'mapa' if (u*7+w*3)%5==0 else ('pantalla' if (u*5+w)%7==0 else 'negro'),1)
def interior(B,asientos,quitar=()):
    m=Malla(); m.bloques(B)
    for (u,v,w) in asientos:
        if (u,w) not in quitar: asiento(m,u,w)
    for lado in (-1,1):                                  # tiras de luz bajo los maleteros
        z=-3.02 if lado<0 else 4.0
        m.caja(11,2.0,z-.02,69,2.06,z+.04,'led')
    for lado in(-1,1):                                    # letrero del baño y marcos
        z=2.0 if lado>0 else -1.0
        m.caja(74.95,2.05,z-.05 if lado>0 else z,76.05,2.35,z+.02 if lado>0 else z+.06,'metal',1)
    m.caja(73.86,2.2,.1,73.9,2.9,.9,'wc',1); m.caja(73.9,2.15,.05,73.98,2.95,.95,'negro',1)
    # cabina de pilotos: asientos, consola, instrumentos, mandos
    for w in(-2,2): asiento(m,5,w,False,al=1.05)
    r=random.Random(4)
    for w in range(-3,4):
        for i in range(3):
            for k in range(4): 
                t=r.choice(['boton1','boton2','boton3','boton4','negro','negro'])
                m.caja(2.985+0*i,-.82+.24*i,w+.08+.23*k,3.03,-.7+.24*i,w+.2+.23*k,t,1)
        m.caja(2.2,.0,w+.08,2.9,.5,w+.92,'negro',1); m.caja(2.9,.06,w+.14,2.93,.44,w+.86,'mapa' if w in(-2,2) else 'pantalla' if w%2 else 'negro',1)
    m.caja(3.2,-1,.2,5.6,-.45,.8,'metal'); 
    for i in range(6): m.caja(3.4+.3*i,-.45,.3+.1*(i%3),3.5+.3*i,-.36,.4+.1*(i%3),['boton1','boton3','boton2'][i%3],1)
    return m
def exterior():
    alas,cola,mot=({},{},{}); return None
s3=_b[_b.index("alas, colaP, mot"):_b.index("C = (L / 2")]
exec(s3,G); ALAS,COLA,MOT,TREN,FAN=G['alas'],G['colaP'],G['mot'],G['tren'],G['fan']
