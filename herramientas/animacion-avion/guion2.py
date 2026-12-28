from guion1 import *
import guion1 as G1,mundo
def lat(a,t): i=min(a.n-1,max(0,int(round(t*FPS)))); m=a.A0[i][1]['torso']; return m[:3,0]/np.linalg.norm(m[:3,0]),m[:3,1]/np.linalg.norm(m[:3,1]),m[:3,2]/np.linalg.norm(m[:3,2])
def agarra(z,v,w,alto=-.10,sep=.25,frente=.02,esp=1,sep_=True):
    """manos de z en los hombros de v (cara a cara)"""
    def f(s):
        def g(t): x,y,k=lat(v,t); return v.w(t,'cuello')+x*sep*s*esp+y*alto+k*frente
        return g
    z.ik('bd',f(1),w); z.ik('bi',f(-1),w)
    if sep_: separa(z,v)
def empuja(v,z,w,alto=.12,sep=.13,al='pecho'):
    def f(s):
        def g(t): x,y,k=lat(z,t); return z.w(t,al)+x*sep*s+y*alto+k*.03
        return g
    v.ik('bd',f(1),w); v.ik('bi',f(-1),w)
def osc(a,t0,t1,**k):
    """vaivén de fuerza: param=(amplitud, hz, fase)"""
    def f(t,p):
        if t0<t<t1:
            e=min(1,(t-t0)*4)*min(1,(t1-t)*4)
            for n,(am,hz,fa) in k.items(): p[n]+=am*e*(math.sin(6.283*hz*t+fa)+.45*math.sin(6.283*hz*2.3*t+fa*2))
    return a.capa(f)
def rojo(t,cx,**x): return cab(t,cx,'rojo',1.12,**x)
def golpe(*ts,k=.10,d=5.): return lambda t:sum(k*math.exp(-(t-a)*d) for a in ts if t>=a)
Rn=random.Random
@toma
def s13(D):
    d=1.9; v=Actor('s1494:b','normal',d,x=75.45,y=-1,z=.55,yaw=0,tp=-8,bds=24,bis=26,bde=40,bie=40,andar=.5)
    z=zombi('s1798',d,'zcorre',x=75.5,y=-1,z=3.55,yaw=180,hp=-2,tp=16)
    z.k(.12,tp=24).k(.55,'i',z=1.22,tp=14).k(1.05,z=.36).k(1.8,z=.24); v.k(.18,bds=24).k(.5,'o',bds=86,bis=92,bde=30,bie=30,tp=-14,hp=-12).k(.62,z=.42).k(1.05,'i',z=-.52).k(1.2,'r',tp=8,hp=6)
    agarra(z,v,[(.3,0),(.58,1)]); empuja(v,z,[(.45,0),(.7,1)])
    return S(d,'cab',[v,z]+publico(d,62,66),cam([(0,(72.6,.62,-.2),(75.5,.34,1.3),52,2),(.6,(72.8,.55,.0),(75.4,.34,.7),50,-3),(d,(72.9,.42,.35),(75.4,.24,-.1),48,4)],.03,14,1.6,golpe(.55,1.05,k=.09)),lambda t:cab(t,75,'falla',.9,luces=cabina(t,75,'falla',.9)[:13]+[((75.5,1.4,3.4),(.7,.10,.06),3)]),pr=lambda t:[puerta(-100+6*math.sin(t*9)*math.exp(-t*2))])
@toma
def s14(D):
    d=6.6; v=Actor('s1494:b','correr',d,x=75.4,y=-1,z=-.55,yaw=0,tp=2,hp=-6,andar=0,pds=10,pdk=14,pis=-8,pik=8); z=zombi('s1798',d,'zcorre',x=75.45,y=-1,z=.36,yaw=180,tp=12,pds=16,pdk=20,pis=-12,pik=6,andar=0)
    osc(v,0,3.4,z=(.04,.75,0),yaw=(12,.6,1),tp=(5,.8,0),hy=(22,.95,.5),hr=(7,.9,2),hp=(6,1.2,0),x=(.05,.5,1),tr=(6,.7,0)); osc(z,0,3.4,z=(.04,.75,0.2),yaw=(12,.6,1.2),tp=(6,.8,2.8),hp=(9,1.5,1),x=(.05,.5,1.2),tr=(7,.7,.4))
    for a in(.9,1.9,2.8): z.k(a-.22,hp=-16,tp=6).k(a,'i',hp=14,tp=22,z=.27).k(a+.25,hp=-4,tp=12,z=.36); v.k(a-.1,hp=-6).k(a,'o',hp=-20,hr=14).k(a+.35,hp=-4,hr=0)
    agarra(z,v,[(0,1),(3.45,1),(3.62,0),(4.85,0),(5.15,.8),(6.6,.8)]); empuja(v,z,[(0,1),(3.3,1),(3.6,0)])
    # patada, huida y placaje por la espalda
    v.k(3.2,pds=10,pdk=14).k(3.42,'i',pds=78,pdk=80,tp=-10).k(3.58,'o',pds=74,pdk=6,tp=-14).k(3.92,pds=0,pdk=4,pis=0,pik=4,tp=6,yaw=0,z=-.40).k(4.02,andar=0).k(4.12,andar=1).k(4.0,yaw=0).k(4.38,yaw=-90,hp=0,tp=8,z=.15,x=75.05).k(5.32,'l',x=72.9,z=.5)
    z.k(3.5,z=.36,andar=0).k(3.85,'o',z=1.55,tp=-14,bds=110,bis=95).k(4.2,tp=22,pds=0,pdk=4,pis=0,pik=4,andar=1).k(4.35,yaw=180,x=75.45).k(4.7,'l',yaw=236,x=75.2,z=.8).k(5.0,yaw=268).k(5.3,'l',x=74.0,z=.55,tp=26)
    v.k(4.9,hp=0,tp=8).k(5.25,'i',tp=16,hp=-20,bds=60,bis=60).k(5.35,lean=0,hipy=0,ap=1,andar=1).k(5.85,'i',lean=82,hipy=-9.5,ap=0,tp=0,x=72.35,hp=-26,bds=150,bis=140,bde=40,bie=40,pds=4,pdk=10,pis=-4,pik=16,andar=0).k(6.0,'r',hipy=-9.6)
    z.k(5.3,lean=0,hipy=0,ap=1,andar=1).k(5.9,'i',lean=74,hipy=-8.6,ap=0,andar=0,pds=20,pdk=30,pis=4,pik=40,x=73.55,z=.5,tp=0,hp=-24)
    for m,s_ in(('bd',1),('bi',-1)): fn=z.iks[m][0]; z.iks[m]=((lambda fn,s_:lambda t:fn(t) if t<4.5 else v.w(t,'pelvis')+np.array((.05,.12,.17*s_)))(fn,s_),z.iks[m][1],z.iks[m][2])
    return S(d,'cab',[v,z]+publico(d,50,66),cam([(0,(72.7,.42,.75),(75.4,.24,-.1),45,3),(1.7,(72.9,.7,-.45),(75.45,.30,.0),43,-3),(3.3,(72.7,.35,.95),(75.4,.20,.1),47,2),(4.0,(72.2,.35,1.1),(75.2,.1,.4),50,0),(5.2,(69.9,-.05,.95),(73.2,-.05,.5),50,-2),(5.9,(69.6,-.35,1.15),(72.4,-.6,.5),48,-4),(d,(69.7,-.4,1.1),(72.3,-.68,.5),46,-3)],.030,15,1.5,golpe(.02,.9,1.9,2.8,3.55,5.88,k=.05)),lambda t:cab(t,75 if t<4.5 else 73,'falla',.95,luces=cabina(t,75 if t<4.5 else 73,'falla',.95)[:14]+[((75.5,1.2,3.0),(.35,.05,.03),2.6)]),pr=lambda t:[puerta(-104)])
# ---------- cabina de pilotos ----------
def pil(d,t0=0,**k): return Actor('piloto','normal',d,**{**SIT,'x':5.33,'y':-1.09,'z':-1.5,'yaw':-90,'bds':44,'bis':44,'bde':34,'bie':34,**k})
def cop(d,**k): return Actor('copiloto','normal',d,**{**SIT,'x':5.33,'y':-1.09,'z':2.5,'yaw':-90,'bds':44,'bis':44,'bde':34,'bie':34,**k})
def mandos(t,ladeo=0,emp=0):
    q=rig.rz(0)@giro(-90,emp,ladeo); return [('mando',T(4.42-emp*.004,-.12,z,q)) for z in(-1.5,2.5)]
def yug(a,z,f=lambda t:0,w=[(0,1)],m='di'):
    for k,s in(('d',-1),('i',1)):
        if k in m: a.ik('b'+k,lambda t,s=s:np.array((4.42,-.02+.10*s*0,z+.2*s*(-1 if False else 1)*(-1)*-1))+np.array((-f(t)*.004,0,0)),w)
def cockpit(t,modo='noche',k=1.):
    if modo=='noche': L=[((3.0,.25,z),(.30,.62,.95),2.7) for z in(-1.5,2.5)]+[((3.4,-.1,.5),(1.0,.62,.28),2.4),((6.4,1.9,.5),(.30,.26,.24),4.2)]
    else: p=.25+.75*max(0,math.sin(t*7.5))**2; L=[((6.3,2.3,.5),(5.2*p,.42*p,.25*p),7),((4.2,1.5,.5),(2.2*p,.2*p,.1*p),4.5),((3.0,.25,-1.5),(.3,.62,.95),2.4),((3.0,.25,2.5),(1.2*p,.25,.2),2.4),((8.6,.9,.5),(.9,.7,.5),3.2)]
    return dict(luces=L,amb=((.045,.055,.095),(.035,.038,.055)),luz=((-.5,1,.1),(.10,.12,.2),(5.5,0,.5),6),niebla=((.01,.014,.03),.012),borde=(.35,.5,1.) if modo=='noche' else (1.,.3,.25),cielo={**NOCHE},lamp=1.15,post=dict(EXP=1.9))
@toma
def s15(D):
    d=5.; a=pil(d,hp=6); b=cop(d,hp=4)
    a.ik('bd',lambda t:np.array((4.42,.0,-1.7)),[(0,1)]).ik('bi',lambda t:np.array((4.42,.0,-1.3))+(np.array((3.95,-.30,-.45))-np.array((4.42,.0,-1.3)))*pista([(0,0.,'j'),(.4,0.,'j'),(.9,1.,'j'),(1.7,1.,'j'),(2.3,0.,'j')],t),[(0,1),(3.2,1),(3.6,.4)]); a.k(.5,hy=0).k(.9,hy=-34,hp=22).k(1.8,hy=-30).k(2.3,hy=0,hp=4).k(3.25,hy=0).k(3.6,'o',hy=-68,ty=-22).k(4.7,hy=-60,hp=0)
    taza=lambda t:np.array((4.75,-.18,2.9))+pista([(0,np.array((0,0,0)),'j'),(.6,np.array((0,.0,0)),'j'),(1.3,np.array((.20,.50,-.28)),'j'),(2.3,np.array((.20,.52,-.28)),'j'),(3.0,np.array((0,.08,0)),'j')],t)
    b.ik('bi',taza,[(0,1),(3.1,1)]).ik('bd',lambda t:np.array((4.42,0,2.3)),[(0,1)]); b.k(.8,hp=4).k(1.4,hp=-14).k(2.2,hp=-18).k(2.8,hp=4).k(3.3,hy=0).k(3.55,'o',hy=64,ty=20).k(4.4,hy=40).k(4.9,hy=66)
    return S(d,'cab',[a,b],cam([(0,(3.35,.80,-2.55),(5.65,.24,-.35),58,0),(d,(3.45,.72,-2.2),(5.7,.24,-.2),54,0,'l')],.010,16,.5,golpe(3.18,k=.02,d=8)),lambda t:cockpit(t),pr=lambda t:mandos(t,2*math.sin(t))+[('puertap',T(8.0,-1,.5)),('vaso',T(*(pm(b,t,'i',.03,(0,.03,0)))))])
@toma
def s16(D):
    d=3.8; c=sentado('copixts',58,-2,d,hp=20,hy=4); n=sentado('anne',58,-3,d,hp=12,hy=-6); c.k(.55,hp=20).k(.8,'o',hp=-4).k(1.5,hy=48,ty=16,hp=-2).k(1.9,hy=48).k(2.6,ap=0,yaw=-60,hy=62,ty=30,tp=8,hipy=1.4).k(3.4,hy=74); c.ik('bi',lambda t:np.array((58.68,.2,-1.0)),[(1.9,0),(2.5,1)]); c.cara(2.9,'copixts:b')
    n.k(.7,hp=12).k(.95,'o',hp=-3).k(1.7,hy=66,ty=26).k(2.5,hy=40,hp=2).k(3.1,hy=74,ty=30).cara(2.7,'anne:b')
    return S(d,'cab',[c,n]+publico(d,28,56)+fijos(d,30,56,('cop','anne')),cam([(0,(60.15,.80,-.75),(58.3,.38,-1.85),44,0),(1.6,(60.0,.78,-.85),(58.3,.38,-1.9),42,0),(d,(59.7,.74,-1.0),(58.35,.46,-1.9),40,1)],.013,17,.7,golpe(.5,1.75,k=.015)),lambda t:cab(t,58,'falla' if t>1.7 else 'noche',1.))
@toma
def s17(D):
    """desde los ojos de la víctima: lo empuja con las dos manos, no aguanta más, y el mordisco va a negro"""
    d=5.8; F=-1; v=Actor('s1494:b','normal',d,x=72.6,y=F,z=.5,yaw=-90,lean=-84,hipy=-9.6,ap=0,andar=0,bds=80,bis=80,bde=30,bie=30,pds=30,pdk=60,pis=14,pik=40,hp=6)
    z=zombi('s1798',d,x=72.35,y=F,z=.5,yaw=90,lean=46,hipy=-3.6,ap=0,andar=0,tp=16,hp=-26); z.piso=-9
    for m,s_ in(('pd',1),('pi',-1)): z.ik(m,(lambda s_:lambda t:np.array((71.98,-1.,.5+.30*s_)))(s_),[(0,1)],{'pd':(-.5,-.3,1),'pi':(.5,-.3,1)}[m])
    osc(v,0,3.4,hy=(14,.9,0),pds=(20,1.3,0),pis=(20,1.3,2.6),pdk=(24,1.3,.8),pik=(24,1.3,3.2)); osc(z,0,3.3,lean=(4,.8,0),tr=(7,.8,1),hy=(16,1.1,0),z=(.03,.8,1))
    for a in(.75,1.6,2.45): z.k(a-.2,hp=-30,lean=40).k(a,'i',hp=-8,lean=46).k(a+.25,hp=-24,lean=41+a)
    z.k(3.16,lean=42,hp=-30).k(3.46,'i',lean=72,hp=10,tp=30,x=72.5).k(4.6,lean=74,hipy=-5.4).k(4.85,hp=-6).k(5.05,'i',hp=16); z.capa(lambda t,p:p.update(hy=p['hy']+(10*math.sin(t*22) if 3.7<t<4.8 else 0),hr=p['hr']+(8*math.sin(t*19) if 3.7<t<4.8 else 0)))
    agarra(z,v,[(0,1)],alto=-.10,sep=.27,frente=.10,sep_=False); empuja(v,z,[(0,1),(3.3,1),(3.8,.6),(4.4,0)],alto=.26,sep=.20)
    v.k(3.4,hy=0).k(3.9,'o',hy=-50,pds=50,pdk=74).k(4.4,bds=60,bis=70,pis=30,pik=60).k(5.1,bds=20,bis=16,bda=50,bia=62,bde=12,bie=22,pds=6,pdk=14,pis=2,pik=8,hy=-60,hp=0); v.cara(5.1,'s1494:c')
    P=Part(); r=Rn(3)
    for q in(3.75,3.95,4.25): sangre(P,r,q,(73.35,-.62,.62),(0,.7,.5),22,.75)
    fa=lambda t:1. if t<3.33 or t>3.78 else (max(0,1-(t-3.33)/.06) if t<3.6 else (t-3.6)/.18)
    return S(d,'cab',[v,z]+publico(d,50,66),cam([(0,(73.62,-.36,.50),(72.7,.22,.5),74,-4),(2.9,(73.78,-.42,.48),(72.8,.14,.5),68,5),(3.44,(73.8,-.44,.5),(73.0,.05,.5),62,0,'i'),(3.60,(70.0,-.42,1.95),(72.7,-.52,.55),44,2,'s'),(d,(70.35,-.52,1.8),(72.8,-.6,.55),42,3)],.026,18,1.5,golpe(.75,1.6,2.45,3.4,k=.03)),lambda t:cab(t,73,'falla',1.0,luces=cabina(t,73,'falla',1.)[:15]+[((74.0,.5,.5),(.8,.62,.5),2.6)],post=dict(EXP=2.3,FADE=fa(t))),part=P)
@toma
def s18(D):
    """se transforma en el suelo y se levanta apoyando los pies: rodillas dobladas, espalda encorvada y la cabeza al final"""
    d=6.; F=-1; v=Actor('s1494:c','zombi',d,vivo=.2,x=72.6,y=F,z=.5,yaw=-90,lean=-84,hipy=-9.6,ap=0,andar=0,bds=26,bis=16,bda=50,bia=56,bde=12,bie=22,pds=4,pdk=8,pis=2,pik=6,hy=-46)
    tw=lambda t:pista([(0,0.,'j'),(.7,.2,'j'),(1.6,.7,'j'),(2.5,1.,'j'),(3.1,.3,'j'),(6,.2,'j')],t); r=[ruido(i,5.5) for i in range(8)]
    v.capa(lambda t,p:[p.__setitem__(k,p[k]+a*tw(t)*r[i](t)) for i,(k,a) in enumerate((('hy',18),('bds',24),('bis',24),('tr',7),('bde',24),('hr',12)))])
    v.k(1.7,tp=0,hp=0).k(2.45,tp=-13,hp=-34,bds=40,bis=36,bde=60,bie=64,hy=0).k(2.95,'i',tp=0,hp=10); v.cara(1.75,'s1494:z').cara(1.85,'s1494:c').cara(2.1,'s1494:z')
    v.k(3.0,lean=-84,x=72.6).k(3.7,'i',lean=4,tp=34,hp=30,bds=24,bis=30,bda=10,bia=10,bde=16,bie=16,x=72.55).k(4.05,hr=26,lean=16).k(4.25,hipy=-9.4).k(4.35,'o',hr=-22).k(5.15,hipy=-1.0,lean=14,tp=36,x=72.05,bds=34,bis=26).k(5.35,hp=30,hr=10).k(5.75,'o',hipy=-.2,lean=2,tp=12,hp=-10,hr=16,bds=64,bis=50)
    for m,s_ in(('pd',-1),('pi',1)): v.ik(m,(lambda s_:lambda t:np.array((pista([(0,71.8,'j'),(3.0,71.8,'j'),(3.7,71.92,'j')],t)+.05*s_,-1.,.5+.13*s_)))(s_),[(2.6,0),(3.3,1)],{'pd':(-.25,.4,1),'pi':(.25,.4,1)}[m])
    z=zombi('s1798',d,x=73.7,y=F,z=1.0,yaw=-90); z.k(.2,x=73.7).k(4.6,'l',x=70.2,z=1.3)
    return S(d,'cab',[v,z]+publico(d,50,66),cam([(0,(70.9,-.55,-.35),(73.0,-.72,.45),46,2),(2.6,(70.7,-.58,-.1),(72.9,-.70,.5),42,-2),(3.6,(70.1,-.50,.35),(72.7,-.10,.5),47,0),(4.3,(69.6,-.45,.45),(72.5,.05,.5),47,0),(d,(69.2,-.32,.5),(72.2,.34,.5),46,0)],.012,19,.8,golpe(3.6,k=.03)),lambda t:cab(t,72,'falla',.85))
@toma
def s19(D):
    d=3.8; h=Actor('azafata','normal',d,x=66.2,y=-1,z=.35,yaw=90,hp=2); h.k(1.5,'l',x=69.6,z=.4).k(.9,hy=0).k(1.4,bds=0).k(1.95,bds=52,bde=24,tp=10).k(2.25,'o',bds=20,tp=-14,hp=-8).cara(2.2,'azafata:b').k(2.3,x=69.6).k(2.75,'o',x=68.9,bds=95,bis=95,bde=40,bie=40).k(3.6,'i',x=67.7,tp=-22)
    v=zombi('s1494',d,x=71.0,y=-1,z=.55,yaw=90,tp=30,hp=26,bds=20,bis=14,bda=8,bia=8,hr=16); v.k(1.75,yaw=90).k(2.1,'o',hy=-60,hp=0,hr=30).k(2.35,'o',yaw=-90,hy=0,tp=16,bds=86,bis=80,hr=8).k(2.4,x=71.0).k(2.85,'i',x=69.75).k(3.7,x=68.6,tp=30,hp=14)
    agarra(v,h,[(2.6,0),(2.9,1)]); empuja(h,v,[(2.75,0),(3.0,1)])
    return S(d,'cab',[h,v]+publico(d,50,66,((66,3),)),cam([(0,(69.4,.62,-2.55),(69.7,.18,.5),52,0),(1.8,(69.9,.55,-2.1),(70.4,.2,.5),46,0),(d,(68.9,.45,-1.9),(69.1,.14,.5),48,-3)],.018,20,1.,golpe(2.9,k=.05)),lambda t:cab(t,70,'falla',1.))
@toma
def s20(D):
    d=4.8; a=dormido('s161',64,-2,d,2); a.cara(1.95,'s161:b'); a.k(1.8,hp=-24).k(2.05,'o',hp=6,tp=10,hy=-30,bds=100,bis=90,bde=40,bie=40).k(4.2,bds=70,bis=60).k(4.7,hp=30,bds=20,bis=20,hy=0); osc(a,2.,4.3,hy=(24,1.3,0),pds=(18,2,0),pis=(18,2,3),tr=(8,1.1,0))
    z=zombi('s1798',d,x=66.6,y=-1,z=.2,yaw=-92); z.k(1.1,'l',x=64.75,z=-.2).k(1.0,yaw=-92).k(1.5,yaw=-142,tp=22,z=-.42,x=64.62,hp=6).k(1.75,tp=16,hp=-18).k(1.98,'i',tp=52,hp=18,z=-.62).k(4.6,tp=54); z.capa(lambda t,p:p.update(hy=p['hy']+(9*math.sin(t*21) if 2<t<4.4 else 0)))
    agarra(z,a,[(1.2,0),(1.7,.9),(2.0,1)],sep=.22,alto=-.08)
    b=dormido('s1905v',64,-3,d,1); b.cara(2.35,'s1905v').cara(2.6,'s1905v:b').k(2.3,hr=26,hp=12).k(2.6,'o',hr=0,hp=-4,hy=52,ty=20).k(3.1,'o',z=-3.3,yaw=-50,tp=-12,hy=70,bds=70,bis=74,bde=70,bie=70,hipy=2)
    P=Part(); r=Rn(5)
    for q in(2.0,2.2,2.6): sangre(P,r,q,(64.5,.33,-1.25),(-.6,.7,.3),20,.8)
    return S(d,'cab',[a,b,z],cam([(0,(62.2,.85,.0),(64.5,.35,-1.6),44,0),(1.9,(62.4,.8,-.15),(64.4,.32,-1.7),40,0),(d,(62.5,.72,-.45),(64.4,.3,-1.9),40,3)],.014,21,.8,golpe(2.0,k=.05)),lambda t:cab(t,64,'falla',1.),part=P)
@toma
def s21(D):
    d=2.9; n=sentado('s1279',56,-3,d,hp=8,hy=-20); n.k(.35,hy=-10).k(.7,'o',hy=66,ty=24,hp=-4).cara(.75,'s1279:b').k(1.1,'o',ap=0,hipy=5,tp=-8,bds=118,bis=122,bde=96,bie=96,bdg=20,big=20).k(1.7,ap=1,hipy=0,pds=0,pdk=4,pis=0,pik=4,y=-1,x=56.1,yaw=-20,hy=40); osc(n,1.1,2.9,hr=(5,3.1,0),tr=(4,2.7,0),hp=(4,3.3,0))
    m=dormido('s1866v',56,-4,d,1); m.cara(1.2,'s1866v').cara(1.5,'s1866v:b').k(1.1,hr=26).k(1.5,'o',hr=0,hp=-6,hy=64,ty=24)
    return S(d,'cab',[n,m]+publico(d,30,54)+fijos(d,30,54),cam([(0,(58.9,.88,-.8),(56.2,.40,-2.7),42,0),(d,(58.5,1.05,-1.0),(56.2,.62,-2.6),42,2)],.02,22,1.2,golpe(1.0,k=.02)),lambda t:cab(t,56,'falla' if t<1.9 else 'rojo',1.))
def corredor(sk,d,x0,z0,t0,x1,v=4.6,z1=None,cae=None,est='correr'):
    a=Actor(sk+':b',est,d,x=x0,y=-1,z=z0,yaw=-90,hp=-4,bda=10,bia=10); T1=t0+(x0-x1)/v; a.k(t0,'l',x=x0,z=z0); r=Rn(x0*7+z0); n=6
    for i in range(1,n+1): q=i/n; a.k(t0+(T1-t0)*q,'l',x=x0+(x1-x0)*q,z=(z1 if z1 is not None else .5)+r.uniform(-.55,.55) if i>1 else z0*.4+.3)
    a.k(t0-.4,yaw=90,hp=0).k(t0-.05,'o',yaw=-90); m=t0+(T1-t0)*.45; a.k(m,hy=0).k(m+.25,'o',hy=r.choice([-1,1])*70).k(m+.7,hy=0); return a
@toma
def s22(D):
    d=7.; A=[]
    for sk,x0,z0,t0 in(('s1905',44,.9,.0),('s1282v',47,-.1,.25),('s1833',48.5,1.1,.5),('s1277',51,.2,.85),('s162v',52.5,.9,1.3),('s1290',46,.3,1.0),('s1948v',55,-.1,1.7),('s1286v',57,1.0,2.1),('s1343v',54,.5,2.6)): A.append(corredor(sk,d,x0,z0,t0,30,Rn(int(x0*3)).uniform(4.3,5.6)))
    c=corredor('s1912',d,50,.5,.7,42.6,4.8); tc=.7+(50-42.6)/4.8-.25; c.k(tc,tp=0,hp=-4).k(tc+.35,'i',lean=82,hipy=-9.6,ap=0,bds=150,bis=140,bde=30,bie=30,hp=-34,andar=0).k(tc+1.0,'l',x=42.4).k(tc+3.6,'l',x=41.2,z=.7); osc(c,tc+.6,7,bds=(30,.8,0),bis=(30,.8,3),pds=(14,.8,0),pis=(14,.8,3),tr=(8,.8,0)); A.append(c)
    zs=[]
    for sk,x0,z0,t0,x1,v,e in(('s1798',58,.4,.6,45.0,2.9,'zombi'),('s1494',60,1.1,.4,41.0,3.5,'zcorre'),('azafata',62,-.1,.6,43.4,3.6,'zcorre'),('s161',63,.8,1.2,44.5,3.4,'zcorre'),('s1861',61,.1,2.0,42.5,3.9,'zcorre'),('s1863',64,.9,2.3,45.5,3.4,'zcorre'),('s1275',66,.3,2.8,47,3.5,'zcorre')):
        z=zombi(sk,d,e,x=x0,y=-1,z=z0,yaw=-90); T1=t0+(x0-x1)/v; r=Rn(x0*3+z0*10); z.k(t0,'l',x=x0,z=z0)
        for i in range(1,6): z.k(t0+(T1-t0)*i/5,'l',x=x0+(x1-x0)*i/5,z=(.5+r.uniform(-.7,.7)) if i<5 else (.55 if sk=='s1494' else .5+r.uniform(-.6,.6)))
        if sk=='s1494': z.k(T1-.2,tp=10,hp=-6).k(T1+.3,'i',lean=52,hipy=-5,ap=0,pds=46,pdk=92,pis=40,pik=90,x=x1+.35,hp=16,tp=20); z.ik('bd',lambda t:c.w(t,'pied')+np.array((-.1,.05,0)),[(T1-.1,0),(T1+.3,1)]).ik('bi',lambda t:c.w(t,'pecho')+np.array((.25,.15,.15)),[(T1,0),(T1+.4,1)])
        zs.append(z)
    # forcejeos en los asientos
    for (u,w,sk,zk,s) in((44,3,'s1864','s1866v',1),(40,-2,'s1284','s1278v',-1),(48,-3,'s1195','s1912v',-1)):
        a=sentado(sk+':b',u,w,d,hp=-8,tp=-6,bds=80,bis=80,yaw=-90-s*24); z=zombi(zk,d,x=u-.42,y=-1,z=w+.5-s*.55,yaw=90-s*46,tp=34,hp=8); osc(a,0,7,hy=(28,.9,u),tr=(9,.8,0),pds=(22,1.4,0),pis=(22,1.4,3),tp=(8,.7,1)); osc(z,0,7,tp=(9,.8,u),hp=(12,1.3,1),tr=(8,.7,0)); agarra(z,a,[(0,1)]); empuja(a,z,[(0,1)]); A+=[a,z]
    P=Part(); r=Rn(9)
    for q in(1.2,2.,3.1,4.2): sangre(P,r,q,(43.8,.3,2.9),(0,.6,-.4),14,.7)
    return S(d,'cab',A+zs+caos(d,38,66,((44,3),(40,-2),(48,-3),(38,-2),(38,-3),(38,-4),(40,-3),(40,-4)),1),cam([(0,(37.2,1.35,-1.75),(46,.0,.7),54,-2),(3.6,(36.7,1.2,-1.7),(43.5,-.1,.6),52,-3),(d,(37.6,.85,-1.35),(42.2,-.45,.6),46,3)],.040,23,1.6,golpe(.9,2.2,3.4,4.6,k=.03)),lambda t:rojo(t,44),part=P)
@toma
def s23(D):
    """Copixts agarra una maleta del asa, toma impulso con todo el cuerpo y le pega en la cara (el golpe va en cámara lenta)"""
    d=6.6; dA=6.2; TG=1.22                                          # TG: instante del golpe (tiempo de la animación)
    tw=lambda t:t if t<TG-.07 else TG-.07+(t-TG+.07)*.30 if t<TG+.63 else t-.49
    c=Actor('copixts','correr',dA,x=33.55,y=-1,z=.5,yaw=90,tp=6,bds=30,bis=52,bde=20,bie=50,andar=0,pds=8,pdk=12,pis=-8,pik=10,res=1) if False else Actor('copixts','correr',dA,x=33.55,y=-1,z=.5,yaw=90,tp=6,bds=30,bis=52,bde=20,bie=50,andar=0,pds=8,pdk=12,pis=-8,pik=10)
    for k in('ty','yaw','tr'): c.res[k]=(6.5,.8)
    for k in('x','lean','tp'): c.res[k]=(5.,.85)
    th=[(0,38.,'j'),(.35,46.,'j'),(1.0,112.,'j'),(1.08,114.,'j'),(TG,2.,'i'),(TG+.13,-48.,'l'),(TG+.30,-74.,'o')]; ph=[(0,-62.,'j'),(.35,-58.,'j'),(1.0,14.,'j'),(TG,20.,'j'),(TG+.3,12.,'j')]
    def dir_(t): a,b=(90-pista(th,t))*rig.G,pista(ph,t)*rig.G; return np.array((math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)))
    hom=lambda t:c.w(t,'bdS'); mano=lambda t:hom(t)+dir_(t)*.545
    c.ik('bd',mano,[(0,1),(TG+.32,1),(TG+.6,0)],(-.5,-1,-.2))
    c.k(.5,yaw=90,ty=0).k(1.02,yaw=62,ty=-30,tp=-6,hy=26,lean=-4,x=33.45,pds=-10,pdk=26,pis=26,pik=20,bis=80,bie=30,bia=20).k(TG,'i',yaw=112,ty=28,tp=20,hy=-14,lean=6,x=33.86,pds=-24,pdk=18,pis=44,pik=40,bis=20,bie=60,bia=34).k(TG+.3,'o',yaw=124,ty=32,tp=26,hy=-20).k(2.1,yaw=90,ty=0,tp=8,hy=0,lean=0,pds=6,pdk=12,pis=-6,pik=10,bis=60,bie=50,bia=4,x=33.8); c.cara(1.0,'copixts:b').cara(1.9,'copixts')
    TL=TG+.30                                                       # suelta la maleta
    def maleta(t):
        q=min(t,TL); u=dir_(q); a=(90-pista(th,q))*rig.G; tg=np.array((-math.cos(a),0,math.sin(a))); y=-u; z_=tg-y*(tg@y); z_/=np.linalg.norm(z_); R=np.stack([np.cross(y,z_),y,z_],1); p=mano(q)+u*.27
        if t>TL: e=t-TL; p=p+np.array((-.3,1.2,-3.4))*e-np.array((0,4.9*e*e,0)); p[1]=max(p[1],-.15); p[2]=max(p[2],-3.0); R=rig.ry(min(e,.8)*5)@rig.rx(min(e,.8)*-6)@R
        return T(*p,R)
    a=zombi('s1861',dA,'zcorre',x=39.2,y=-1,z=.45,yaw=-90); a.k(TG+.02,'l',x=34.88,z=.5).k(TG-.02,tp=14,hp=-8,hr=8,hy=0,roll=0,lean=0,ap=1,hipy=0,andar=1,y=-1); a.piso=-9
    for k in('hr','hy','tr','roll','yaw'): a.res[k]=(13.,.75)
    a.k(TG+.05,'o',hr=30,hy=62,tr=22,tp=-8,roll=10,z=.36).k(TG+.10,'o',bds=120,bis=60).k(TG+.06,'j',y=-1,andar=0).k(TG+.26,'o',roll=36,z=-.22,y=-.70,ap=0,hipy=0,yaw=-120).k(TG+.62,'l',roll=80,z=-1.35,y=-.62,x=35.3,hipy=0,yaw=-150,bds=150,bis=40,pds=40,pdk=30,pis=-16,pik=50).k(TG+.85,'i',roll=100,z=-1.95,y=-.95).k(TG+1.1,hy=0,tr=8)
    b=zombi('s1494',dA,'zcorre',x=42.6,y=-1,z=.75,yaw=-90); b.k(1.0,'l',x=41.6).k(2.32,'l',x=34.72,z=.55).k(3.7,x=34.62); b.k(3.82,x=34.62,tp=10,lean=0,hipy=0,ap=1,andar=1).k(4.15,'o',x=35.7,tp=-14,bds=110,bis=120,hp=-20).k(4.75,'i',lean=-82,hipy=-9.6,ap=0,x=36.3,andar=0,tp=0,bds=60,bis=70,hp=0)
    c.k(2.2,x=33.8).k(2.6,'o',x=33.7,tp=-8,pds=-14,pdk=22,pis=18,pik=22); osc(c,2.5,3.7,tp=(5,.9,0),yaw=(11,.8,0),hy=(20,1.,1),tr=(7,.8,0)); osc(b,2.5,3.7,tp=(6,.9,2.6),yaw=(11,.8,.2),hp=(10,1.5,0),tr=(7,.8,.3)); agarra(b,c,[(2.1,0),(2.42,1),(3.82,1),(4.0,0)])
    def fz(s):
        def f(t): x,y,k=lat(b,t); return b.w(t,'pecho')+x*.15*s+y*.12+k*.03
        return f
    f0=c.iks['bd'][0]; w2=[(2.1,0.,'j'),(2.45,1.,'j'),(3.75,1.,'j'),(4.0,0.,'j')]
    c.iks['bd']=(lambda t:f0(t) if t<2.05 else fz(1)(t),[(0,1.,'j'),(TG+.32,1.,'j'),(TG+.6,0.,'j')]+w2,c.iks['bd'][2]); c.ik('bi',fz(-1),[(q,v) for q,v,_ in w2])
    c.k(3.45,pds=-10,pdk=14,tp=-4).k(3.68,'i',pds=84,pdk=84,tp=-10).k(3.82,'o',pds=80,pdk=4,tp=-14).k(4.2,pds=0,pdk=4,pis=0,pik=4,tp=8,yaw=90,x=33.6,andar=0).k(4.55,'o',yaw=-88,andar=1,x=33.5).k(4.4,x=33.6,z=.5).k(6.0,'l',x=26.6,z=.45); c.cara(2.3,'copixts:b')
    n=Actor('anne:b','correr',dA,x=31.7,y=-1,z=1.05,yaw=90,bds=60,bis=60,bde=80,bie=80,tp=6); n.manos=None; n.k(4.2,yaw=90).k(4.5,'o',yaw=-88).k(4.3,x=31.7).k(6.0,'l',x=25.2,z=.6)
    n.ik('bd',n.loc('cabeza',-2.4,1.6,5.2),[(0,1),(4.2,1),(4.5,0)]).ik('bi',n.loc('cabeza',2.4,1.6,5.2),[(0,1),(4.2,1),(4.5,0)])
    P=Part(); sangre(P,Rn(4),TG+.01,(34.75,.60,.45),(.5,.8,-1.6),26,.9)
    r=Rn(6)
    for _ in range(16): P.echa(TG,(34.7,.55,.5),(r.gauss(.3,.8),r.gauss(.8,.7),r.gauss(-1.6,.8)),r.uniform(.5,1.),r.uniform(.03,.06),.02,(.5,.33,.2),(.3,.2,.12),1,0,7,0,r.uniform(-9,9))
    qt=[(u,w) for u in range(26,38,2) for w in(2,3,4)]+[(34,-2),(36,-2),(34,-3),(36,-3),(32,-2)]
    K=cam([(0,(35.3,.80,2.95),(34.3,.22,.5),52,-1),(1.0,(35.0,.74,2.75),(34.2,.28,.6),50,-3),(TG-.07,(34.85,.70,2.62),(34.35,.36,.5),46,-2),(TG+.14,(34.75,.66,2.45),(34.6,.38,.3),43,3),(1.95,(34.8,.75,2.8),(34.5,.15,.2),50,1),(3.5,(34.95,.70,2.7),(34.2,.22,.5),44,-2),(4.3,(34.6,.72,2.95),(34.5,.05,.5),50,1),(4.65,(34.0,.76,2.95),(33.3,.10,.5),52,0),(dA,(26.9,.84,2.95),(26.0,.12,.5),54,0,'l')],.024,24,1.5,golpe(TG,2.42,3.82,k=.07))
    return S(d,'cab',[c,a,b,n]+caos(dA,28,56,qt,3),K,lambda t:rojo(t,35,luces=cabina(t,35,'rojo',1.12)[:14]+[((34.2,1.55,2.5),(4.4,3.2,2.7),4.6),((31.6,1.3,2.2),(2.2,1.3,1.),4.)]),pr=lambda t:[('maleta',maleta(t))],part=P,tw=tw)
@toma
def s24(D):
    d=4.2; A=[]; prs=[]
    for i,(u,w,sk,zk,s) in enumerate(((56,2,'s1864v','s1905v',1),(56,-2,'s1277','s1286v',-1),(60,3,'s1948','s1343v',1),(60,-3,'s1912v','s162v',-1),(64,2,'s1284v','s1195',1),(52,-3,'s1833','s1864',-1))):
        a=sentado(sk+(':b' if i%3 else ':c'),u,w,d,hp=-8,tp=-6,bds=70,bis=70,yaw=-90-s*24); z=zombi(zk,d,x=u-.42,y=-1,z=w+.5-s*.5,yaw=90-s*46,tp=38,hp=12); f=1. if i%3 else .15; osc(a,-1,9,hy=(28*f,.9,u),tr=(9*f,.8,0),tp=(8*f,.7,1)); osc(z,-1,9,tp=(9,.8,u),hp=(12,1.3,1)); agarra(z,a,[(0,1)]); (empuja(a,z,[(0,1)]) if i%3 else None); A+=[a,z]
    for i,(sk,x,z0) in enumerate((('s1798',61.5,.2),('azafata',57.5,1.0),('s161',66,.9),('s1494',69,.1),('s1861',64,.5),('s1863',71,1.0),('s1275',54.6,.0),('s1278',68,.6),('s1279',73,.4))): z=zombi(sk,d,x=x,y=-1,z=z0,yaw=-90+Rn(i).uniform(-25,25)); z.k(d,'l',x=x-3.6-Rn(i).random(),z=z0+Rn(i+5).uniform(-.3,.3)); A.append(z)
    A+=caos(d,50,66,((56,2),(56,-2),(60,3),(60,-3),(64,2),(52,-3)),2,.34)
    return S(d,'cab',A,cam([(0,(50.0,1.75,.5),(58,-.2,.5),54,0),(d,(47.6,1.35,.5),(56,-.1,.5),50,0,'l')],.018,25,.7),lambda t:rojo(t,57))
@toma
def s25(D):
    d=4.8; z=zombi('s1866',d,'zcorre',x=37,y=-1,z=.4,yaw=-90); K=[(0,37,.4),(.8,33.2,.9),(1.35,30.6,1.35),(1.75,29.2,.8),(2.05,28.3,.35),(2.45,27.7,.4),(2.8,26.6,.6),(3.4,22.6,.1),(4.0,18.0,.7),(4.8,11.2,.45)]
    for t,x,q in K[1:]: z.k(t,'l',x=x,z=q)
    z.k(1.15,roll=0,tr=0).k(1.4,'o',roll=12,tr=22,hr=-20).k(1.8,'o',roll=-8,tr=-12,hr=16).k(1.85,ap=1,hipy=0,tp=10,lean=0).k(2.2,'i',hipy=-4.5,tp=44,lean=22,bds=70,bis=30,hp=-30).k(2.55,hipy=-5,tp=40).k(2.95,'o',hipy=0,tp=22,lean=6,hp=-14,bds=95,bis=90,roll=0,tr=0).k(4.3,tp=26,lean=8)
    z.ik('bi',lambda t:np.array((27.3,-.95,.15)),[(1.95,0),(2.2,1),(2.55,1),(2.8,0)])
    b=zombi('s1279',d,'zcorre',x=42,y=-1,z=.8,yaw=-90); b.k(d,'l',x=20,z=.6); e=zombi('azafata',d,'zcorre',x=44,y=-1,z=.2,yaw=-90); e.k(d,'l',x=23.5,z=.8)
    f=lambda t:z.w(t,'pecho')
    def K2(t):
        x=pista([(0,33.6,'j'),(2.,25.6,'l'),(2.9,23.6,'l'),(4.8,8.9,'l')],t); h=mano_cam(26,.045,2.)(t); p=f(t); return np.array((x,-.05+.25*math.sin(t*.8),.95-.25*t*.3))+h[0],np.array((p[0],p[1]-.02,p[2]))+h[0]*.5,52.,h[1]+3*math.sin(t*2.2)
    return S(d,'cab',[z,b,e]+caos(d,12,46,(),4,.3),K2,lambda t:rojo(t,f(t)[0]-1))
BG=(.45,1.05,1.6,2.05,2.5,2.9,3.3)
def ab(t): return sum((.05+.018*i)*math.exp(-(t-b)*6)*math.cos((t-b)*38) for i,b in enumerate(BG) if t>=b)
@toma
def s26(D):
    d=3.7; a=pil(d); b=cop(d); a.k(.4,hy=0).k(.6,'o',hy=-60,ty=-22).k(1.4,hy=-20).k(1.7,'o',hy=-74,ty=-30,hp=-4).cara(2.1,'piloto:b').k(2.6,hy=-78); b.k(.45,hy=0).k(.62,'o',hy=62,ty=24).k(1.7,ap=0,hipy=0,yaw=-90).k(2.5,yaw=-20,hy=76,ty=30,hipy=4,tp=6).cara(2.3,'copiloto:b')
    a.ik('bi',lambda t:np.array((4.42,.0,-1.3)),[(0,1)]).ik('bd',lambda t:np.array((4.42,.0,-1.7)),[(0,1),(1.3,1),(1.7,0)]); b.ik('bd',lambda t:np.array((4.42,0,2.3)),[(0,1),(1.5,1),(1.9,0)]); b.ik('bi',lambda t:np.array((5.75,.1,2.05)),[(1.8,0),(2.4,1)])
    P=Part(); r=Rn(2)
    for q in BG:
        for _ in range(10): P.echa(q,(7.95,r.uniform(-.9,1),r.uniform(0,1)),(r.uniform(-1.4,-.2),r.uniform(-.2,.8),r.uniform(-.5,.5)),r.uniform(.4,.9),.03,.02,(.35,.35,.37),(.2,.2,.2),.9,0,4)
    abo=lambda t:sum(.022*(i+1) for i,q in enumerate(BG) if t>=q)*.55
    return S(d,'cab',[a,b],cam([(0,(3.25,.95,.55),(7.6,.12,.5),66,0),(1.6,(3.4,.85,.5),(7.8,.1,.5),58,0),(d,(4.1,.62,.5),(8,.05,.5),50,2)],.014,27,.9,golpe(*BG,k=.030,d=7)),lambda t:cockpit(t,'noche' if t<2 else 'rojo'),pr=lambda t:mandos(t,3*math.sin(t*2))+[('puertap',T(8.0-abs(ab(t))-abo(t)*.3,-1,.5,giro(ab(t)*70,0,0)@rig.rz(abo(t)*.22)))],part=P)
@toma
def s27(D):
    d=1.8; a=pil(d,hy=-78,ty=-30); b=cop(d,hy=70,ty=30,yaw=-20,hipy=4); a.cara(0,'piloto:b'); b.cara(0,'copiloto:b'); a.k(.2,bds=44).k(.45,'o',bds=120,bis=110,bde=60,bie=60)
    z=zombi('s1866',d,'zcorre',x=9.6,y=-1,z=.5,yaw=-90,tp=26); z.k(.12,x=9.6).k(.6,'l',x=7.2,z=.4).k(1.25,'l',x=6.45,z=-.5).k(.75,yaw=-90).k(1.2,yaw=-118,tp=20); z2=zombi('s1279',d,'zcorre',x=12.5,y=-1,z=.6,yaw=-90); z2.k(d,'l',x=7.4,z=.9)
    def dp(t):
        q=max(0,t-.12); x=8-min(q*7.5,2.6)+(.0 if q<.35 else 0); g=min(88,q*250); return T(x,-1+max(0,.35*math.sin(min(1,q*2.6)*math.pi))+.06,.5,rig.rz(g*rig.G)@rig.ry(q*.5))
    P=Part(); r=Rn(7)
    for _ in range(90): P.echa(.12+r.uniform(0,.08),(7.9,r.uniform(-.9,1),r.uniform(0,1)),(r.uniform(-6,-1),r.uniform(-.5,3),r.uniform(-1.6,1.6)),r.uniform(.6,1.4),r.uniform(.03,.10),.03,(.32,.32,.35),(.2,.2,.2),1,0,8,0,r.uniform(-9,9))
    for _ in range(26): P.echa(.12,(7.8,r.uniform(-.8,1),r.uniform(0,1)),(r.uniform(-2,-.4),r.uniform(0,.8),r.uniform(-.8,.8)),r.uniform(.8,1.6),.2,.9,(.12,.12,.13),(.05,.05,.06),.35,0,0,1.5)
    return S(d,'cab',[a,b,z,z2],cam([(0,(4.35,-.1,1.25),(8,.12,.45),56,3),(d,(4.2,.1,1.2),(6.6,.15,-.3),58,-5)],.03,28,1.8,golpe(.12,.5,k=.13)),lambda t:cockpit(t,'rojo'),pr=lambda t:mandos(t,4)+[('puertap',dp(t))],part=P)
@toma
def s28(D):
    d=6.8; a=pil(d,hy=-60,ty=-24,bds=110,bis=100); a.cara(0,'piloto:b'); z=zombi('s1866',d,'zombi',x=6.45,y=-1,z=-.75,yaw=-125,tp=20); z.k(.3,x=6.15,z=-1.05,yaw=-100,tp=30).k(.75,'i',tp=48,hp=16,hipy=2).k(3.4,tp=50); osc(z,.7,4.6,hy=(12,1.5,0),tp=(5,1.,1),tr=(6,.9,0),hp=(8,2.1,0)); agarra(z,a,[(.1,0),(.45,1)],esp=-1,frente=.1,alto=-.12)
    osc(a,.4,3.6,hy=(26,1.1,0),tr=(10,.9,0),tp=(8,1.,2),pds=(16,1.7,0),pis=(16,1.7,3)); a.k(.8,hy=-10,hp=-20,tp=-8).k(3.4,bds=100,bis=90).k(3.9,'i',tp=44,hp=34,bds=60,bis=64,bde=10,bie=14,hy=0,ty=0,hr=14).cara(3.8,'piloto:c').k(5.6,tp=52,hp=40)
    a.ik('bi',lambda t:z.w(t,'cara')+np.array((-.12,-.02,-.08)),[(.7,0),(1.,1),(3.1,1),(3.6,0)]); 
    b=cop(d,hy=70,ty=26,yaw=-10,hipy=4); b.cara(0,'copiloto:b'); b.k(.5,ap=0,x=5.33,z=2.5,y=-1.09).k(1.1,ap=1,pds=0,pdk=4,pis=0,pik=4,hipy=0,y=-1,x=5.7,z=1.55,yaw=-178,hy=0,ty=0,tp=16).k(1.9,x=5.9,z=.15,yaw=-190,tp=20)
    b.ik('bd',lambda t:z.w(t,'cuello')+np.array((.05,-.12,.24)),[(1.6,0),(1.95,1),(3.2,1),(3.45,0)]).ik('bi',lambda t:z.w(t,'cuello')+np.array((.2,-.2,.24)),[(1.6,0),(1.95,1),(3.2,1),(3.45,0)]); osc(b,1.9,3.2,tp=(9,1.4,0),z=(.05,1.4,0)); osc(z,1.9,3.2,z=(.05,1.4,.2))
    c=zombi('s1279',d,'zcorre',x=8.2,y=-1,z=.8,yaw=-90); c.k(1.6,x=8.2).k(2.9,'l',x=6.75,z=.55).k(3.3,yaw=-110,tp=26,x=6.45); c.k(3.45,tp=20).k(3.7,'i',tp=44,hp=22); agarra(c,b,[(2.9,0),(3.25,1)],esp=-1); osc(c,3.6,6.8,hy=(12,1.6,0),tp=(5,1.1,0))
    b.k(3.3,yaw=-190,tp=20,hp=0).k(3.6,'o',tp=-18,hp=-26,bds=120,bis=120).k(5.2,'i',hipy=-6,ap=0,pds=40,pdk=100,pis=30,pik=94,tp=10,x=5.95).k(6.4,hipy=-6.5,tp=24,hp=20,bds=30,bis=30)
    c.k(3.8,hipy=0).k(5.2,hipy=-3,tp=56)
    L=lambda t:pista([(0,0.,'j'),(3.8,3.,'j'),(5.4,20.,'j'),(6.8,34.,'j')],t); P=Part(); r=Rn(8)
    for q in(.8,1.1,1.7,2.4): sangre(P,r,q,(5.35,.45,-1.2),(-.7,.6,.3),16,.7)
    for q in(3.7,4.0,4.4): sangre(P,r,q,(6.1,.45,.35),(-.6,.6,.2),16,.7)
    def env(t):
        e=cockpit(t,'rojo'); g=L(t)*rig.G; m=np.array(NOCHE['MD']); m=rig.rx(g)@m; e['cielo']={**NOCHE,'MD':tuple(m)}; return e
    return S(d,'cab',[a,z,b,c],cam([(0,(3.3,.72,.95),(6.0,.2,-.7),58,-4),(2.4,(3.25,.8,.75),(5.9,.15,-.4),60,3),(3.9,(3.25,.85,.4),(5.7,.0,-.4),62,8),(d,(3.2,.8,.3),(5.6,-.15,-.3),64,27)],.03,29,1.5,golpe(.75,3.7,4.6,k=.05)),env,pr=lambda t:mandos(t,L(t)*1.6,min(20,L(t)))+[('puertap',T(5.6,-.93,.9,rig.rz(1.5708)@rig.ry(.4)))],part=P)
# ---------- caída ----------
@toma
def s29(D):
    d=4.6; ro=lambda t:pista([(0,6.,'j'),(1.6,26.,'j'),(4.6,74.,'j')],t); pi=lambda t:pista([(0,2.,'j'),(1.4,6.,'j'),(4.6,34.,'j')],t); y=lambda t:-pista([(0,0.,'j'),(1.6,3.,'j'),(4.6,64.,'i')],t); P=Part(); r=Rn(6)
    Mv=lambda t:T(-t*3,y(t),0,rig.rz(pi(t)*rig.G)@rig.rx(-ro(t)*rig.G)); t=.7
    while t<d: 
        t+=.012; p=(Mv(t)@np.array((-4,-5.5,14,1)))[:3]; P.echa(t,tuple(p+np.array([r.gauss(0,.5) for _ in range(3)])),(34+r.gauss(0,2),r.gauss(1,1),r.gauss(0,1)),r.uniform(.5,1.),2.4,.6,(8,3.6,.8),(3,.5,.05),1,1); 
        if r.random()<.7: P.echa(t+.1,tuple(p),(34,r.gauss(2,1.2),r.gauss(0,1.2)),r.uniform(1.5,2.6),2.,7.5,(.05,.045,.045),(.03,.032,.045),.5,0)
    def env(t):
        ob,pr,Lz=nave(D,t,Mv(t)); f=(Mv(t)@np.array((-4,-5.5,16,1)))[:3]; return cielo_env(t,obj=ob+nubes(t+4,48,-24)+tierra(t+9,34,-150),pr=pr,luces=Lz+([(tuple(f),(16+5*math.sin(t*30),7,1.6),34)] if t>.7 else []),vid=[('ext_v',Mv(t))],gem=1.25*(.3 if math.sin(t*27)>.4 else 1),post=dict(EXP=1.2))
    return S(d,'cielo',[],cam([(0,(-46,14,58),(-4,0,0),46,0),(1.6,(-42,12,56),(-6,-2,0),46,3),(d,(-30,-4,56),(-18,-52,0),52,8,'i')],.35,30,.9,golpe(.7,k=.8,d=3)),env,part=P)
@toma
def s30(D):
    d=5.; A=[]; inc=lambda t:pista([(0,8.,'j'),(1.,20.,'j'),(5.,44.,'j')],t); r0=Rn(12)
    for i,(sk,z,u,w,t0) in enumerate((('s1905',0,40,.6,.5),('s1861',1,44,.0,.9),('s1277',0,46,1.1,1.3),('azafata',1,48,.4,1.9),('s1343v',0,50,.8,2.3),('s161',1,42,1.3,2.8),('s162v',0,52,.2,3.),('s1494',1,54,.9,3.4))):
        a=(zombi(sk,d,x=u,y=-1,z=w,yaw=-90) if z else Actor(sk+':b','correr',d,x=u,y=-1,z=w,yaw=-90,bds=60,bis=70)); a.piso=-9; v0=7+i*.4; dur=(u-24)/v0; a.k(t0,x=u,y=-1,lean=0,roll=0,ap=1,andar=1,z=w); a.k(t0+.35,'i',lean=40,ap=0,andar=0,bds=140,bis=120); a.k(t0+dur,'i',x=24,y=-.4+r0.uniform(0,1.3),z=w+r0.uniform(-1,-.2),lean=r0.uniform(120,300)*r0.choice([1,1,-1]),roll=r0.uniform(-160,160),pds=60,pis=20,pdk=60,pik=30); a.ver=(lambda q:lambda t:t<q)(t0+dur+.02); A.append(a)
    for i,(u,w,sk) in enumerate(((36,-2,'copixts'),(36,2,'anne'),(38,3,'s1912'),(34,-3,'s1286'))):
        a=sentado(sk+':b',u,w,d,tp=20,hp=-10,bds=90,bis=86,bde=20,bie=20); a.ik('bd',lambda t,u=u,w=w:np.array((u-1.32,.1,w+.28)),[(0,1)]).ik('bi',lambda t,u=u,w=w:np.array((u-1.32,.1,w+.72)),[(0,1)]); osc(a,-1,9,hy=(20,1.2,i),tr=(9,1.6,i),tp=(8,1.3,0),pds=(12,2,0),pis=(12,2,2)); a.k(3.,hr=0).k(4.6,tr=14,hr=14); A.append(a)
    def pr(t):
        L=[]; g=inc(t)*rig.G
        for u in range(30,50,2):
            for w in(-3.1,-2.0,3.2,4.1):
                c=min(1,max(0,(t-.35-(u%5)*.05)*5)); s=math.sin(t*6+u*2+w)*.16; L.append(('mascara',T(u-.1,2.1+(1-c)*1.2-1.35*c+.0,w,rig.rz(-.55-s)@rig.rx(-g*.8+s))@T(0,0,0)))
        for i in range(9): q=(t*1.0-.4-i*.42); 
        for i in range(9):
            q=t-.5-i*.4
            if 0<q<1.6: L.append(('maleta',T(48-q*(9+i%3),1.6-2.2*q*q+1.6*q-(i%2)*.8,-2.4+(i*1.9)%5.4-q,giro(q*200+i*50,q*240,i*40))))
        return L
    A+=caos(d,32,58,((36,-2),(36,2),(38,3),(34,-3),(34,-2),(34,2)),5,.18)
    P=Part(); r=Rn(3)
    for _ in range(260): t=r.uniform(.2,5); P.echa(t,(r.uniform(40,50),r.uniform(-.8,2.2),r.uniform(-3,4)),(r.uniform(-12,-6),r.uniform(-1,1.5),r.uniform(-1.5,0)),r.uniform(.8,1.6),r.uniform(.05,.13),.05,(.55,.55,.6),(.4,.4,.45),.9,0,0,0,r.uniform(-6,6))
    return S(d,'cab',A,cam([(0,(31.4,.62,.4),(40,.1,.5),60,-6),(d,(31.8,.75,.6),(40,.25,.3),64,-38)],.07,31,2.4,lambda t:.035),lambda t:rojo(t,38,niebla=((.07,.05,.06),.03)),pr=pr,part=P)
AMAN=dict(ZC=(.030,.055,.14),HC=(.62,.27,.13),MD=tuple(np.array((-.70,.13,-.70))/np.linalg.norm((-.70,.13,-.70))),MC=(9,4.6,1.9),ST=.35,MS=.055)
def isla_env(t,noche=1.,**k):
    c=dict(NOCHE); c['MD']=tuple(np.array((-.55,.42,-.72))/np.linalg.norm((-.55,.42,-.72)))
    d=dict(luces=[],amb=((.060,.085,.165),(.028,.036,.055)),luz=(c['MD'],(.42,.5,.78),(0,0,0),75),niebla=((.012,.024,.06),.0036),cielo=c,obj=[('isla',E4),('lejos',E4)],agua_y=-4.4,gem=.2,lamp=1.2,lejos=900,post=dict(EXP=1.45)); d.update(k); return d
def ruta(t):
    """picada hasta el choque (t=0 lejos). impacto en t=2.15"""
    if t<2.15: q=t/2.15; x=170-118*q; y=70-62*q**1.12; p=30-14*q; r=-34+30*q
    else: q=min(1,(t-2.15)/1.7); e=1-(1-q)**2.3; x=52-46*e; y=8-2.6*e; p=16-12*e; r=-4-5*e
    return T(x,y,.0,rig.rz(p*rig.G)@rig.rx(-r*rig.G))
def estela(P,r,f,t0,t1,n=.02):
    t=t0
    while t<t1:
        t+=n; p=(f(t)@np.array((-4,-5.5,14,1)))[:3]; P.echa(t,tuple(p+np.array([r.gauss(0,.5) for _ in range(3)])),(r.gauss(0,2),r.gauss(2,1),r.gauss(0,1)),r.uniform(.5,1.1),2.6,.7,(8,3.6,.8),(3,.5,.05),1,1); P.echa(t+.1,tuple(p),(r.gauss(0,1.2),r.gauss(2,1),r.gauss(0,1.2)),r.uniform(2.5,4),2.,8,(.045,.04,.04),(.035,.036,.05),.55,0)
@toma
def s31(D):
    d=3.4; f=lambda t:T(330-52*t,168-29*t-1.*t*t,-6+1.8*t,rig.rz((26+2*t)*rig.G)@rig.rx((44-8*t)*rig.G)); P=Part(); estela(P,Rn(3),f,-1.2,d)
    def K(t): p=(f(t)@np.array((0,0,0,1)))[:3]; h=mano_cam(32,.5,1.6)(t); return p+np.array((74-6*t,52-3*t,-46+4*t))+h[0],p+np.array((-34,-20,4))+h[0]*.5,54.,-8+h[1]*.3
    def env(t): ob,pr,L=nave(D,t,f(t)); return isla_env(t,obj=ob+[('isla',E4),('lejos',E4),('llano',E4),('pueblos',E4)]+[('nubes',T(330-308,104,-308+308))],pr=pr,luces=L+[(tuple((f(t)@np.array((-4,-5.5,16,1)))[:3]),(18+5*math.sin(t*30),8,1.8),36)],vid=[('ext_v',f(t))],luz=(isla_env(0)['cielo']['MD'],(.42,.5,.78),tuple((f(t)@np.array((0,0,0,1)))[:3]),60),niebla=((.012,.024,.06),.0024),gem=.7)
    return S(d,'cielo',[],K,env,part=P)
@toma
def s32(D):
    d=5.2; P=Part(); r=Rn(21); estela(P,r,ruta,0,2.6,.016); q=r.uniform
    def bola(t0,c,n,v,tam,k=1.):
        for _ in range(n):
            a=q(0,6.283); e=math.asin(q(0,1)); s=v*q(.25,1.); u=(math.cos(a)*math.cos(e)*s,math.sin(e)*s*1.1,math.sin(a)*math.cos(e)*s); P.echa(t0+q(0,.18),tuple(np.array(c)+np.array(u)*.04),u,q(.7,1.5),tam*.35,tam*q(.7,1.3),(14*k,8*k,2.6*k),(4,.7,.08),1,1,0,2.4,q(-1,1)); P.echa(t0+q(.15,.5),tuple(np.array(c)+np.array(u)*.10),(u[0]*.8,u[1]*.9+3,u[2]*.8),q(2.6,5),tam*.5,tam*2.2,(.07,.055,.05),(.05,.045,.05),.62,0,-.3,1.5,q(-.4,.4))
        for _ in range(n//2): a=q(0,6.283); P.echa(t0,tuple(c),(math.cos(a)*q(6,24),q(8,26),math.sin(a)*q(6,24)),q(1.6,3.4),q(.25,1.),.3,r.choice([(.5,.5,.52),(.1,.1,.11),(.35,.22,.12),(.07,.09,.3)]),(.08,.07,.07),1,0,13,0,q(-8,8)); P.echa(t0,tuple(c),(math.cos(a)*q(6,20),q(8,24),math.sin(a)*q(6,20)),q(1.,2.4),.3,.06,(12,6,1.6),(5,1,.1),1,1,10,0)
    for i in range(150): t=2.12+q(0,1.6); x=ruta(t)[0,3]+q(-20,30); P.echa(t,(x,.4,q(-9,9)),(q(-7,5),q(4,15),q(-8,8)),q(1.2,2.4),q(.3,.95),.3,r.choice([(.20,.14,.08),(.11,.18,.06),(.25,.2,.12)]),(.1,.08,.05),1,0,12,0,q(-7,7)); P.echa(t,(x,.6,q(-9,9)),(q(-3,3),q(1,5),q(-4,4)),q(2,3.4),1.4,6,(.12,.10,.08),(.07,.065,.06),.42,0,0,1)
    bola(2.16,(40,3,12),90,20,5); bola(2.75,(18,4,0),200,34,9,1.2); bola(3.2,(0,4,-4),150,30,8)
    def env(t):
        Mv=ruta(t); ob,pr,L=nave(D,t,Mv); pr=pr if t<2.7 else []; b=max(0,(t-2.16)); ex=[]
        if t<2.7: ex.append((tuple((Mv@np.array((-4,-5.5,16,1)))[:3]),(18+5*math.sin(t*30),8,1.8),36))
        if t>2.16: I=9*math.exp(-b*1.0)+3+1.2*math.sin(t*21); ex=[((38,9,10),(4*I,1.9*I,.5*I),90),((10,9,0),(5*I if t>2.75 else .1,2.3*I if t>2.75 else .1,.6*I),110)]
        fl=(max(0,1-abs(t-2.78)*6)*1.3+max(0,1-abs(t-2.18)*9)*.7); return isla_env(t,obj=(ob if t<3.4 else [])+[('isla',E4),('lejos',E4),('llano',E4)],pr=pr if t<3 else [],luces=(L[:2] if t<2.2 else [])+ex,vid=[('ext_v',Mv)] if t<3.0 else [],post=dict(EXP=1.45,FL=(fl*1.4,fl*1.1,fl*.8),FADE=1 if t<4.2 else max(0,1-(t-4.2)/.75)))
    return S(d,'cielo',[],cam([(0,(-38,6.2,38),(80,40,0),52,0),(1.6,(-38,5.8,37),(58,12,0),52,-1),(2.4,(-39,5.6,37),(30,6,2),54,1),(d,(-44,6.0,40),(6,11,2),60,2)],.12,33,1.2,lambda t:golpe(2.16,k=.5,d=2.2)(t)+golpe(2.78,k=1.1,d=1.5)(t)),env,part=P)
# ---------- después del choque ----------
def suelo(D,x,z):
    """altura del suelo y si hay sitio libre"""
    X,Z=int(math.floor(x))+56,int(math.floor(z))+32; RT=D['RT']; m=-1
    for y in range(0,8):
        if (X,y,Z) in RT and mundo.formas(*RT[(X,y,Z)]) is None: m=y
        elif m>=0: break
    return m+1-4
def claro(D,x,z,r=1.6):
    y=suelo(D,x,z)
    for a in np.arange(-r,r+.1,1):
        for b in np.arange(-r,r+.1,1):
            X,Z=int(math.floor(x+a))+56,int(math.floor(z+b))+32
            if any((X,yy,Z) in D['RT'] for yy in range(y+4,y+7)) or suelo(D,x+a,z+b)!=y: return False
    return True
def busca(D,x,z,r=1.6):
    B=sorted(((a*a+b*b,x+a,z+b) for a in range(-14,15) for b in range(-12,13)),key=lambda q:q[0])
    for _,a,b in B:
        if claro(D,a+.5,b+.5,r): return a+.5,b+.5,suelo(D,a+.5,b+.5)
    return x,z,0
FU=None
def fuegos(D,t0,t1,k=1.,sem=1,extra=()):
    P=Part(); r=Rn(sem)
    for (x,y,z) in list(D['fuegos'])+list(extra): fuego(P,r,x,y,z,t0-6,t1,1.35*k,11,(.085,.07,.075))
    for _ in range(140): t=r.uniform(t0-6,t1); P.echa(t,(r.uniform(-46,46),r.uniform(.2,8),r.uniform(-16,16)),(r.uniform(.2,1.),r.uniform(.05,.5),r.uniform(-.3,.3)),r.uniform(3,7),.055,.04,(3.2,1.3,.3),(1.6,.4,.05),.9,1)
    return P
def alba(t,D,foco=(0,0,0),k=1.,**x):
    F=sorted(D['fuegos'],key=lambda f:(f[0]-foco[0])**2+(f[2]-foco[2])**2)[:9]; L=[((a,b+1.1,c),tuple(q*(1+.22*math.sin(t*17+i*3)+.15*math.sin(t*31+i)) for q in(4.6,2.0,.5)),11) for i,(a,b,c) in enumerate(F)]
    d=dict(luces=L,amb=((.13,.15,.26),(.10,.065,.055)),luz=(AMAN['MD'],(2.1,1.0,.42),(foco[0],0,foco[2]),x.pop('rs',30)),niebla=((.24,.125,.085),.0052),cielo=AMAN,obj=[('isla',E4),('lejos',E4),('roto',E4)],vid=[('roto_v',E4)],agua_y=-4.4,gem=0.,lamp=1.,borde=(1.,.5,.25),lejos=700,post=dict(EXP=1.15*k,SAT=1.1)); d.update(x); return d
def tirado(sk,d,x,y,z,yaw,boca=1,**k): return Actor(sk+':c','cojo',d,vivo=.4,**{**dict(x=x,y=y,z=z,yaw=yaw,lean=84*boca,hipy=-9.6,ap=0,andar=0,bds=120 if boca>0 else 20,bis=30,bda=26,bia=30,bde=30,bie=20,pds=6,pdk=20,pis=-2,pik=6,hy=40),**k})
@toma
def s33(D):
    d=6.8; P=fuegos(D,0,d); A=[]
    for i,(sk,x,z) in enumerate((('s1912',-7,10.6),('s1905',14,14.2),('copixts',-22,9.6))): A.append(tirado(sk,d,x,0,z,(24,60,-14)[i],1))
    return S(d,'x',A,cam([(0,(-15,2.6,21),(-3,2.4,3),50,0),(d,(-40,15,44),(0,4.5,0),52,0)],.05,34,.3),lambda t:alba(t,D,(0,0,0),rs=62,post=dict(EXP=1.0,SAT=1.12,FADE=min(1,max(0,t-.5)/1.8))),part=P)
def arrastra(a,x,z,y,yaw,d):
    """se arrastra, intenta levantarse, falla, y lo logra con mucho esfuerzo"""
    f=np.array((math.sin(yaw*rig.G),0,math.cos(yaw*rig.G))); p0=np.array((x,y,z)); s=np.array((f[2],0,-f[0]))
    a.k(.6,hy=40,hp=0).k(1.2,hy=0,hp=-34).k(1.5,bds=150,bde=20).k(2.3,'j',x=x+f[0]*.35,z=z+f[2]*.35,bds=60,bis=150,tr=8).k(2.5,tr=8).k(3.3,'j',x=x+f[0]*.62,z=z+f[2]*.62,bds=130,bis=70,tr=-8,pis=30,pik=60).k(3.6,tr=0)
    h=p0+f*1.05; a.ik('bd',lambda t:h-s*.27+np.array((0,.03,0)),[(3.1,0),(3.6,1),(6.6,1),(7.1,0)]).ik('bi',lambda t:h+s*.27+np.array((0,.03,0)),[(3.1,0),(3.6,1),(6.2,1),(6.6,0)])
    a.k(3.5,lean=84,hipy=-9.6).k(4.15,lean=66,hipy=-7,hp=-30,pds=24,pdk=54).k(4.45,lean=67).k(4.75,'i',lean=86,hipy=-9.7,hp=20,pds=8,pdk=20).k(5.15,hp=24).k(6.05,lean=62,hipy=-6.2,hp=-24,pds=62,pdk=108,pis=40,pik=92,tp=6)
    a.k(6.9,lean=24,hipy=-5.6,pds=84,pdk=98,pis=22,pik=100,tp=16,hp=8,bds=20,bis=20,bda=8,bia=8,x=x+f[0]*.7,z=z+f[2]*.7)
    r=[ruido(a.sem+i,4.2) for i in range(4)]; e=lambda t:pista([(0,.2,'j'),(3.4,.4,'j'),(4.1,1.,'j'),(4.6,1.,'j'),(5.,.3,'j'),(6.,1.,'j'),(7.4,1.,'j'),(8.6,.4,'j')],t)
    a.capa(lambda t,p:p.update(tp=p['tp']+2.4*e(t)*r[0](t)+2.2*math.sin(t*4.2),hp=p['hp']+3.*e(t)*r[1](t),hr=p['hr']+3*e(t)*r[2](t),lean=p['lean']+1.3*e(t)*r[3](t)))
@toma
def s34(D):
    d=8.4; x,z,y=-7.,10.6,0.; a=tirado('s1912',d,x,y,z,24,1); a.cara(.9,'s1912').cara(2.,'s1912:b').cara(3.4,'s1912').cara(4.,'s1912:b').cara(4.8,'s1912:c').cara(5.5,'s1912:b').cara(7.,'s1912'); arrastra(a,x,z,y,24,d)
    a.k(7.0,ap=0).k(7.9,ap=1,hipy=0,lean=6,pds=6,pdk=12,pis=-4,pik=10,tp=26,hp=14,bds=10,bis=10).k(8.3,tp=18)
    f=np.array((math.sin(24*rig.G),0,math.cos(24*rig.G))); c=np.array((x,y,z)); s=np.array((f[2],0,-f[0])); P=fuegos(D,0,d,1,2,((x+3.6,y,z-2.6),))
    return S(d,'x',[a],cam([(0,tuple(c+f*3.7+s*.6+(0,.42,0)),tuple(c+f*.8+(0,.42,0)),44,0),(4.8,tuple(c+f*3.5+s*1.0+(0,.5,0)),tuple(c+f*.8+(0,.5,0)),44,2),(d,tuple(c+f*3.9+s*1.2+(0,.62,0)),tuple(c+f*.8+(0,1.05,0)),50,0)],.012,35,.6),lambda t:alba(t,D,(x,0,z),rs=14,luces=alba(t,D,(x,0,z))['luces']+[((x+3.6,y+1.2,z-2.6),(6+math.sin(t*19),2.6,.6),10)]),part=P)
@toma
def s35(D):
    d=6.2; x,z,y=14.,14.2,0.; a=Actor('s1905:c','cojo',d,vivo=1.6,x=x,y=y,z=z,yaw=0,ap=0,hipy=-9.5,lean=-14,pds=82,pdk=30,pis=78,pik=20,tp=24,hp=34,bds=10,bis=12,andar=0); n=Actor('anne','cojo',d,vivo=1.6,x=x+.15,y=y,z=z+2.3,yaw=180); n.k(1.5,'l',x=x+.05,z=z+1.02).k(1.6,tp=6).k(2.1,tp=40,hp=-6,pds=14,pdk=30,pis=-6,pik=16).k(3.0,tp=30).k(3.7,tp=-10,z=z+1.22).k(4.6,tp=4,pds=0,pdk=4,pis=0,pik=4).k(5.4,yaw=250,hy=20)
    a.cara(1.7,'s1905').cara(2.9,'s1905:b').cara(4.6,'s1905'); a.k(1.4,hp=34).k(1.9,hp=-16,hy=4).k(2.6,tp=14)
    M=lambda t,k:(a.w(t,'pecho')+n.w(t,'pecho'))/2+np.array((k*.12,.02,0)); w=[(1.9,0),(2.5,1),(3.9,1),(4.4,0)]; a.ik('bd',lambda t:M(t,-1),w).ik('bi',lambda t:M(t,1),w); n.ik('bd',lambda t:M(t,1),w).ik('bi',lambda t:M(t,-1),w)
    a.k(2.8,hipy=-9.5,lean=-14,pds=82,pdk=30,pis=78,pik=20).k(3.15,hipy=-7.2,lean=4,pds=92,pdk=88).k(3.4,'i',hipy=-9.2,lean=-12).k(4.25,ap=1,hipy=0,lean=0,pds=20,pdk=36,pis=6,pik=22,tp=30,hp=6,z=z+.1).k(5.0,tp=16,pds=0,pdk=6,pis=0,pik=6,andar=1).k(5.6,hy=-50,hp=-6)
    osc(a,3.0,4.3,tr=(4,3.1,0),hp=(4,3.7,0)); osc(n,2.9,4.2,tp=(3,3.3,0)); P=fuegos(D,0,d,1,3,((x-2.6,y,z-2.8),))
    return S(d,'x',[a,n],cam([(0,(x-2.9,y+.75,z+3.1),(x+.1,y+.85,z+.5),46,0),(d,(x-2.5,y+1.1,z+3.6),(x+.1,y+1.15,z+.5),46,0,'l')],.012,36,.6),lambda t:alba(t,D,(x,0,z),rs=14,luces=alba(t,D,(x,0,z))['luces']+[((x-2.6,y+1.2,z-2.8),(6+math.sin(t*19),2.6,.6),10)]),part=P)
@toma
def s36(D):
    d=9.2; x,z,y=-22.,9.6,0.; Y=-14; a=tirado('copixts',d,x,y,z,Y,1); a.cara(1.0,'copixts').cara(4.0,'copixts:b').cara(4.8,'copixts:c').cara(5.6,'copixts:b').cara(6.9,'copixts'); arrastra(a,x,z,y,Y,d); f=np.array((math.sin(Y*rig.G),0,math.cos(Y*rig.G))); s=np.array((f[2],0,-f[0]))
    a.k(7.0,ap=0).k(7.75,ap=1,hipy=0,lean=4,pds=10,pdk=20,pis=-4,pik=12,tp=26,hp=10,andar=1).k(8.3,tp=12,hp=-8,pds=0,pdk=4,pis=0,pik=4).k(7.9,x=x+f[0]*.7,z=z+f[2]*.7).k(9.2,'j',x=x+f[0]*1.7,z=z+f[2]*1.7); a.ik('bi',lambda t:a.w(t,'pelvis')+s*.05+f*.17+np.array((0,.30,0)),[(6.9,0),(7.6,1)]) if False else a.k(7.7,bis=24,bie=96,big=52,bia=4)
    c=np.array((x,y,z)); P=fuegos(D,0,d,1,4,((x+3.4,y,z+2.6),))
    return S(d,'x',[a],cam([(0,tuple(c+f*3.5-s*1.0+(0,.36,0)),tuple(c+f*.8+(0,.40,0)),42,0),(5.0,tuple(c+f*3.6-s*.9+(0,.42,0)),tuple(c+f*.8+(0,.48,0)),43,-2),(7.6,tuple(c+f*4.0-s*.8+(0,.55,0)),tuple(c+f*.9+(0,1.05,0)),46,0),(d,tuple(c+f*4.6-s*.7+(0,.65,0)),tuple(c+f*1.5+(0,1.25,0)),44,0)],.012,37,.6),lambda t:alba(t,D,(x,0,z),rs=14,luces=alba(t,D,(x,0,z))['luces']+[((x+3.4,y+1.2,z+2.6),(6+math.sin(t*19),2.6,.6),10)]),part=P)
@toma
def s37(D):
    d=4.6; A=[]; o=np.array((-2.2+1,0,1.0)); y=3.25
    for i,(sk,x,z,t0) in enumerate((('s1798',5.0,.8,.5),('s1494',6.6,2.6,1.1),('azafata',7.2,-1.2,1.5),('s1866',9.,1.2,1.9),('s1279',8.6,3.6,2.2),('s161',10.4,-.6,2.4))): a=zombi(sk,d,x=x-1,y=y,z=z,yaw=-90,tp=16,hp=24); a.k(t0,hp=24,x=x-1).k(t0+.35,'o',hp=-6); a.k(d,'l',x=x-3.6 if i else x-4.6); A.append(a)
    P=fuegos(D,0,d,1,5)
    return S(d,'x',A,cam([(0,(-7.5,4.3,1.0),(6,4.5,1.0),40,0),(d,(-5.0,4.35,1.0),(6,4.55,1.0),38,0,'l')],.02,38,.6),lambda t:alba(t,D,(0,0,0),rs=26,post=dict(EXP=1.15,FADE=1 if t<4.2 else max(0,1-(t-4.2)/.35))),part=P)
@toma
def s38(D):
    d=10.6; return S(d,'x',[],cam([(0,(0,0,0),(1,0,0),50,0)],0),lambda t:cielo_env(t,post=dict(FADE=0.)),txt=[(0,10.6,'titulo')])
