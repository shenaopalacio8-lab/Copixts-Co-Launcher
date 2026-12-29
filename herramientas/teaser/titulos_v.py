# Letreros y final para pantalla vertical (dentro de la zona que TikTok y Shorts no tapan)
from titulos import *; import titulos as Q
W,H=720,1280
CV={'c1':['LA CIUDAD','CAYÓ'],'c2':['NADIE','VENDRÁ A','SALVARTE'],'c3':['¿CUÁNTO','VAS A','RESISTIR?']}
class CartelV:
    def __init__(s,W=W,H=H,spp=16):
        s.L=Letras(W,H,spp); s.P=brasas(150,3,3,3.2,y0=-5,y1=4.5); s.n={}
        for n,F in CV.items(): s.n[n]=[]; [(s.L.texto(f'{n}{i}',tx,.80,900,1.08,.07,(.78,.76,.72),0.,rug=.42),s.n[n].append(f'{n}{i}')) for i,tx in enumerate(F)]
    def cuadro(s,n,t,f):
        L=s.L; d=CARTEL[n][1]; q=t/d; k=min(1,t/.12)*min(1,(d-t)/.22); r=math.exp(-t*7)
        for m,F in s.n.items():
            for i,x in enumerate(F): L.muestra(x,0,((len(F)-1)/2-i)*1.04+.3,ver=m==n,esc=1.+.035*q+.05*r,em=.02*k)
        x=-5+9*q; L.tira(0,(x,2.4,3.4),(x*.4,0,0),(1,.93,.86),260*k*(1+2.2*r),(4,1.4)); L.tira(1,(4.2,-2.8,-1.8),(0,0,0),(1,.10,.05),480*k,(7,2)); L.tira(2,(-4.2,3,-1.8),(0,0,0),(1,.12,.06),300*k,(7,2)); pinta_part(L.B,s.P,t+1); j=.03*r; L.B.camara((math.sin(t*61)*j,math.cos(t*47)*j,8.6-.25*q),(0,0,0),50); L.B.render(f)
class FinalV:
    def __init__(s,W=W,H=H,spp=16):
        L=s.L=Letras(W,H,spp); s.P=brasas(300,8,9,3.4,(.35,.7),y0=-5.5,y1=4.5); L.silueta('logo','capa_todo.png',3.9,.08,(.86,.86,.86),0.,rug=.38)
        L.texto('tit','BIOHAZARD',.78,900,1.08,.07,(.62,.022,.015),0.,rug=.38); L.texto('sub','SOBREVIVE 3 DÍAS',.385,600,1.22,.025,(.85,.83,.80),0.); L.texto('f1','DESDE MEDIADOS',.40,900,1.14,.015,(.95,.62,.45),0.); L.texto('f2','DE FEBRERO DE 2027',.40,900,1.14,.015,(.95,.62,.45),0.)
    def cuadro(s,t,f):
        L=s.L; F=FIN; fin=1-suave((t-F['DUR']+.7)/.6); a=suave((t-F['LOGO'])/.5); m=suave((t-F['TIT']+.45)/.5); g=math.exp(-max(0,t-F['TIT'])*5)*(t>=F['TIT'])
        L.muestra('logo',0,.3*(1-m)+1.75*m,0,(1.03-.05*a+.02*t)*(1-.36*m),ver=t>F['LOGO'],em=(.03+.30*m)*a*fin,giro_=(1-a)*.5)
        T=max(0,t-F['TIT']); L.muestra('tit',0,.52,0,1.+.30*math.exp(-T*13)+.006*T,ver=t>=F['TIT'],em=(.75+2.2*g)*fin*(1 if T>.5 or int(T*30)%4!=1 else .3))
        S=suave((t-F['SUB'])/.45); L.muestra('sub',0,-.38,0,1,ver=S>0,em=1.0*S*fin,col=(.85*S,.83*S,.80*S)); C=suave((t-F['FEC'])/.5); g2=math.exp(-max(0,t-F['FEC'])*3)
        for n,y in(('f1',-1.28),('f2',-1.86)): L.muestra(n,0,y,0,1,ver=C>0,em=(.75+1.4*g2)*C*fin,col=(.95*C,.62*C,.45*C))
        x=-4+8*suave((t-F['LOGO'])/1.7); L.tira(0,(x,2.6,3.2),(x*.5,0,0),(1,.95,.9),(420*a*(1-m)+150*m+900*g)*fin,(4,1.4)); L.tira(1,(4.2,-2.6,-1.9),(0,.2,0),(1,.10,.05),(200*a+700*m+1500*g)*fin,(7,2)); L.tira(2,(-4.2,3,-1.9),(0,.2,0),(1,.12,.06),(260*a+600*m+1500*g)*fin,(7,2))
        pinta_part(L.B,s.P,t+1.5) if fin>.15 else L.B.dinamica('Cubos',None,0); L.B.camara((.05*g*math.sin(t*66),.06*g*math.cos(t*53),9.1-.05*t),(0,-.05,0),50); L.B.render(f)
if __name__=='__main__':
    c=CartelV(432,768,8); [c.cuadro(n,1.,f'/tmp/v_{n}.png') for n in CV]; c=FinalV(432,768,8); [c.cuadro(q,f'/tmp/v_fin_{q}.png') for q in(1.5,2.42,6.)]
