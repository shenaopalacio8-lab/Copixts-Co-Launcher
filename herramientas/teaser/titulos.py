# Letreros, logo y título final: letras en 3D dentro de Blender
from toma import *; import bpy,cv2; from guion import titila
from PIL import Image
class Letras:
    def __init__(s,W=1536,H=644,spp=16):
        s.B=B=bl.Blender(W,H,spp,None); s.o={}; s.W,s.H=W,H; s.F={w:bpy.data.fonts.load(os.path.abspath(f'mont{w}.ttf')) for w in(600,900)}; B.ambiente((0,0,0),(0,0,0),(.2,.25,.4),.03,(0,0,0),0.); s.areas=[]
        for i in range(3): l=bpy.data.lights.new('Tira','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=6,1.2; o=B.ob('Tira',l); o.rotation_mode='QUATERNION'; s.areas.append(o)
    def mat(s,n,col,em=0.,rug=.35,met=0.):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=met; b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=em; return m,b
    def texto(s,n,tx,alto,peso=900,sep=1.12,prof=.10,col=(.82,.80,.76),em=0.,**k):
        c=bpy.data.curves.new(n,'FONT'); c.body=tx; c.font=s.F[peso]; c.size=alto; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=prof; c.bevel_depth=alto*.008; c.space_character=sep; o=s.B.ob(n,c); m,b=s.mat(n,col,em,**k); c.materials.append(m); o.rotation_euler=(math.pi/2,0,0); s.o[n]=(o,b); return o
    def silueta(s,n,png,ancho,prof=.10,col=(.86,.86,.86),em=0.,**k):
        """convierte la imagen del logo en una pieza 3D"""
        a=np.asarray(Image.open(png).convert('RGBA'))[...,3]; a=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); C,_=cv2.findContours((a>127).astype('uint8'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); H,W=a.shape; c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; e=ancho/W
        for q in C:
            if cv2.contourArea(q)<60: continue
            q=cv2.approxPolyDP(q,1.1,True)[:,0].astype(float); p=c.splines.new('POLY'); p.points.add(len(q)-1); p.use_cyclic_u=True
            for i,(x,y) in enumerate(q): p.points[i].co=((x-W/2)*e,(H/2-y)*e,0,1)
        c.extrude=prof; c.bevel_depth=.004; o=s.B.ob(n,c); m,b=s.mat(n,col,em,**k); c.materials.append(m); o.rotation_euler=(math.pi/2,0,0); s.o[n]=(o,b); return o
    def muestra(s,n,x=0,y=0,z=0,esc=1.,em=None,ver=True,giro_=0.,col=None):
        o,b=s.o[n]; o.hide_render=not ver; o.location=(x,-z,y); o.scale=(esc,)*3; o.rotation_euler=(math.pi/2,0,giro_)
        if em is not None: b.inputs['Emission Strength'].default_value=em
        if col is not None: b.inputs['Base Color'].default_value=(*col,1)
    def tira(s,i,p,g,col,e,t=(6,1.2)):
        from mathutils import Vector
        o=s.areas[i]; o.hide_render=e<=0; o.location=bl.b3(p); v=R3(*g)-R3(*p); o.rotation_quaternion=Vector(bl.b3(v)).to_track_quat('-Z','Y'); o.data.color=col; o.data.energy=e; o.data.size,o.data.size_y=t
def brasas(n,sem,d,ancho=9.,v=(.5,.55),y0=-2.6,y1=2.4,tam=.018):
    P=Part(); r=Rn(sem)
    for _ in range(n): k=r.random(); P.echa(r.uniform(-7,d),(r.uniform(-ancho,ancho),r.uniform(y0,y1)-1,r.uniform(-1.5,3.4)),(v[0]*r.uniform(.4,1.4),v[1]*r.uniform(.3,1.4),r.uniform(-.1,.2)),r.uniform(3,7),tam*r.uniform(.5,1.6),.006,(4.,.95,.12),(1.6,.12,.02),1,1,0,0,r.uniform(-3,3))
    return P
Rn=random.Random
def pinta_part(B,P,t):
    p=P.en(t).astype(float)
    if not len(p): return B.dinamica('Cubos',None,0)
    m=np.zeros((len(p),3,4)); c,s_=np.cos(p[:,8]),np.sin(p[:,8]); m[:,0,0]=c;m[:,0,2]=s_;m[:,2,0]=-s_;m[:,2,2]=c;m[:,1,1]=1; m[:,:,:3]*=p[:,3][:,None,None]; m[:,:,3]=p[:,:3]; mx=np.maximum(p[:,4:7].max(1),1.); B.cubos('Cubos',m,p[:,4:7]/mx[:,None],mx*p[:,7])
CARTEL={'c1':('LA CIUDAD CAYÓ',1.9),'c2':('NADIE VENDRÁ A SALVARTE',2.0),'c3':('¿CUÁNTO VAS A RESISTIR?',2.0)}
class Cartel:
    def __init__(s,W=1536,H=644,spp=16):
        s.L=Letras(W,H,spp); s.P=brasas(150,3,3)
        for n,(tx,d) in CARTEL.items(): s.L.texto(n,tx,.74 if len(tx)<16 else .50,900,1.16,.06,(.78,.76,.72),0.,rug=.42)
    def cuadro(s,n,t,f):
        L=s.L; d=CARTEL[n][1]; q=t/d; k=min(1,t/.12)*min(1,(d-t)/.22); r=math.exp(-t*7)
        for m in CARTEL: L.muestra(m,ver=m==n,esc=1.+.035*q+.05*r,em=.02*k)
        x=-7+13*q; L.tira(0,(x,2.2,3.4),(x*.4,0,0),(1,.93,.86),260*k*(1+2.2*r),(5,1.)); L.tira(1,(5.5,-2.4,-1.8),(0,0,0),(1,.10,.05),520*k,(9,1.4)); L.tira(2,(-5.5,2.4,-1.8),(0,0,0),(1,.12,.06),300*k,(9,1.4)); pinta_part(L.B,s.P,t+1)
        j=.03*r; L.B.camara((math.sin(t*61)*j,math.cos(t*47)*j,7.6-.25*q),(0,0,0),26); L.B.render(f)
FIN=dict(LOGO=.55,TIT=2.35,SUB=3.35,FEC=4.15,DUR=8.2)
class Final:
    def __init__(s,W=1536,H=644,spp=16):
        L=s.L=Letras(W,H,spp); s.P=brasas(320,8,9,9,(.6,.6)); L.silueta('logo','capa_todo.png',5.2,.10,(.86,.86,.86),0.,rug=.38)
        L.texto('tit','BIOHAZARD',1.32,900,1.17,.09,(.62,.022,.015),0.,rug=.38); L.texto('sub','SOBREVIVE 3 DÍAS',.42,600,1.45,.03,(.85,.83,.80),0.); L.texto('fec','DESDE MEDIADOS DE FEBRERO DE 2027',.335,900,1.20,.015,(.95,.62,.45),0.)
    def cuadro(s,t,f):
        L=s.L; F=FIN; fin=1-suave((t-F['DUR']+.7)/.6); a=suave((t-F['LOGO'])/.5); m=suave((t-F['TIT']+.45)/.5); g=math.exp(-max(0,t-F['TIT'])*5)*(t>=F['TIT'])
        L.muestra('logo',0,.06*(1-m)+1.42*m,0,(1.05-.05*a+.02*t)*(1-.62*m),ver=t>F['LOGO'],em=(.03+.30*m)*a*fin,giro_=(1-a)*.5)
        T=max(0,t-F['TIT']); L.muestra('tit',0,.12,0,1.+.42*math.exp(-T*13)+.006*T,ver=t>=F['TIT'],em=(.75+2.2*g)*fin*(1 if T>.5 or int(T*30)%4!=1 else .3))
        S=suave((t-F['SUB'])/.45); L.muestra('sub',0,-.92,0,1,ver=S>0,em=1.0*S*fin,col=(.85*S,.83*S,.80*S)); C=suave((t-F['FEC'])/.5); g2=math.exp(-max(0,t-F['FEC'])*3); L.muestra('fec',0,-1.58,0,1,ver=C>0,em=(.75+1.4*g2)*C*fin,col=(.95*C,.62*C,.45*C))
        x=-6+12*suave((t-F['LOGO'])/1.7); L.tira(0,(x,2.4,3.2),(x*.5,0,0),(1,.95,.9),(420*a*(1-m)+150*m+900*g)*fin,(4,1.2)); L.tira(1,(5.5,-2.2,-1.9),(0,.2,0),(1,.10,.05),(200*a+700*m+1500*g)*fin,(10,1.5)); L.tira(2,(-5.5,2.6,-1.9),(0,.2,0),(1,.12,.06),(260*a+600*m+1500*g)*fin,(10,1.5))
        pinta_part(L.B,s.P,t+1.5) if fin>.15 else L.B.dinamica('Cubos',None,0); L.B.camara((.05*g*math.sin(t*66),.06*g*math.cos(t*53),7.7-.05*t),(0,-.08,0),29); L.B.render(f)
a=Image.open('capa_cubo.png').convert('RGBA'); a.alpha_composite(Image.open('capa_letras.png').convert('RGBA')); a.save('capa_todo.png')
if __name__=='__main__':
    c=Cartel(768,322,8); t=time.time(); [c.cuadro(n,q,f'/tmp/p_{n}_{q}.png') for n,q in(('c1',.15),('c1',.9),('c2',1.),('c3',1.2))]; print(time.time()-t); c=Final(768,322,8); [c.cuadro(q,f'/tmp/p_fin_{q}.png') for q in(1.2,2.0,2.42,3.6,5.5,7.0)]; print(time.time()-t)
