# Efectos (grabaciones de dominio público y sonidos del propio Minecraft) + mezcla final con la música
import os,sys,json; sys.path[:0]=['/home/claude/t2','/home/claude/peli']; os.chdir('/home/claude/peli')
import audio as A; from audio import *; from plan import s as S,INI; import soundfile as sf
CC=json.load(open('/home/claude/t2/cc0.json')); _l=A.lee
def lee(n):
    if n[1:2]==':' : assert n in CC,('no es de dominio público',n)
    return _l(n)
A.lee=lee; r=random=__import__('random').Random(5); P=Pista(60.); P.rv=np.zeros(P.n)
G_='c:speech/zombie/speech_zombie_groan'; SAY=['mob_zombie_say1','mob_zombie_say2','mob_zombie_say3','mob_husk_idle1','mob_husk_idle2',G_,G_+'_1',G_+'_4']; PAS=['c:plmove/walk_t_rock_floor_%d'%i for i in(1,2,3,4)]+['c:plmove/walk_t_gravel_%d'%i for i in(2,4,6)]
FL=['c:melee_hit_flesh/default/unarmed_hit_flesh_%d'%i for i in range(1,6)]; SB=['c:melee_hit_flesh/small_bash/small_bash_flesh_%d'%i for i in(1,2,3,4)]; BI=['c:mon_bite/bite_hit/bite_hit_%d'%i for i in range(1,6)]
def pon(n,t,g=1.,v=1.,pan=0.,**k): P.pon(n,max(0,t),g,v,pan,**k)
def norma(a): return a/max(1e-6,np.abs(a).max())
def grito(t,g,v=.8,pan=0.,n=None,rev=.3,**k):
    """rugido de infectado: el de Minecraft y uno grabado, a la vez y más graves"""
    n=n or r.choice(SAY[:3]); pon(n,t,g,v,pan,rev=rev,bus='voz',**k); pon(r.choice(SAY[5:]),t+.02,g*.55,v*.82,pan,rev=rev,bus='voz')
def pasos(t0,t1,dt,g,v=(.9,1.1),w=.3,**k):
    t=t0
    while t<t1: pon(r.choice(PAS),t+r.uniform(-.015,.015),g*r.uniform(.7,1.1),r.uniform(*v),r.uniform(-w,w),**k); t+=dt
_t={}
def disparo(t,k='r',g=1.,pan=0.):
    """tiro hecho con un estallido corto, un bombazo grave y la cola de la calle"""
    if k not in _t:
        a=lee('c:explosion/small/explosion_small'); b=lee('c:explosion/huge/explosion_huge_2'); n=int(.62*SR); x=np.zeros(n)
        def m(q,g,i=0): q=q[:n-i]; x[i:i+len(q)]+=q*g
        if k=='r': m(filt(tono(a[int(.026*SR):],1.25),300),1.0); m(filt(tono(b[int(.03*SR):],1.9),70,1500)[:int(.16*SR)]*np.exp(-np.arange(int(.16*SR))/SR*26),1.0); m(filt(tono(b[int(.05*SR):],1.3),500,3600)[:int(.5*SR)]*np.exp(-np.arange(int(.5*SR))/SR*11),.30)
        else: m(filt(tono(a[int(.026*SR):],.82),160),1.0); m(filt(tono(b[int(.03*SR):],1.25),45,1300)[:int(.3*SR)]*np.exp(-np.arange(int(.3*SR))/SR*13),1.5); m(filt(tono(b[int(.05*SR):],.95),350,3200)*1.,.4)
        x=np.tanh(x*2.2); x[-2400:]*=np.linspace(1,0,2400); _t[k]=norma(x)
    P.mete(tono(_t[k],r.uniform(.94,1.07))*g*(.62 if k=='r' else .95),t,pan,'fx',.16)
def bum(t,g=1.,v=.9,dur=3.,rev=.25):
    a=lee('c:explosion/huge/explosion_huge_1'); b=lee('c:explosion/huge/explosion_huge_2'); i=int(.15*SR); q=filt(tono(a[i:],v),28)[:int(dur*SR)].copy(); kk=min(len(q),SR//2); q[-kk:]*=np.linspace(1,0,kk); P.mete(q*g,t,0,'fx',rev); P.mete(tono(b[int(.03*SR):],v*.8)[:int(dur*SR)]*g*.8,t,0,'fx',rev); P.mete(tono(lee('random_explode1'),.7)[:int(dur*SR)]*g*.5,t,0,'fx',rev)
# --- capa de horda: muchos infectados a la vez
def capa_horda(d,sem):
    q=np.random.default_rng(sem); o=np.zeros((int(d*SR)+SR*3,2))
    for _ in range(int(d*9)): a=tono(lee(SAY[q.integers(len(SAY))]),q.uniform(.55,.95)); a=filt(a,90,3200); i=int(q.uniform(0,d)*SR); p=q.uniform(0,1); m=min(len(a),len(o)-i); o[i:i+m,0]+=a[:m]*np.cos(p*1.57)*q.uniform(.3,1); o[i:i+m,1]+=a[:m]*np.sin(p*1.57)*q.uniform(.3,1)
    return o[:int(d*SR)]/np.sqrt((o**2).mean())*.10
HO=capa_horda(14,7)
def horda(t0,t1,g0,g1=None,fi=.08,fo=.05,ini=0.):
    i,n=int(t0*SR),int((t1-t0)*SR); a=np.take(HO,range(int(ini*SR),int(ini*SR)+n),axis=0,mode='wrap')*np.linspace(g0,g1 if g1 is not None else g0,n)[:,None]; k=int(fi*SR); a[:k]*=np.linspace(0,1,k)[:,None]; k=int(fo*SR); a[-k:]*=np.linspace(1,0,k)[:,None]; P.b['voz'][i:i+n]+=a[:P.n-i]; P.rv[i:i+n]+=a[:P.n-i].mean(1)*.3
# ================= 1. GANCHO =================
grito(0.,1.15,.78,.0,'mob_zombie_say2',rev=.2); grito(.42,1.0,.72,.1,'mob_zombie_say3',rev=.2); horda(0,2.72,.55,1.35,.02,.03); pasos(0,1.9,.085,.30,w=.8)
pon('c:speech/ferals/male_scared_heavy_breathing_2',.05,.55,1.05,bus='voz'); pon('c:speech/ferals/male_scared_heavy_breathing_1',1.02,.6,1.1,bus='voz')
for t in(.10,.35,.62): pon(r.choice(['step_cloth1','step_cloth3','step_cloth4']),t,.7,.9)
pon('c:melee_swing/big_bash/big_bash_swing_1',.90,.6,1.); pon(FL[1],.93,1.0,.8,rev=.15); pon(SB[2],.94,.7,.8); pon('mob_zombie_hurt1',.95,.7,.8,rev=.2,bus='voz')
grito(1.36,1.2,.8,.35,'mob_zombie_say1',rev=.2); pon(FL[3],1.44,1.,.75); pon(BI[2],1.46,1.3,.8); pon('c:deal_damage/hurt_m/hurt_m_1',1.47,.85,.95,bus='voz',rev=.1); pon('damage_fallbig',1.98,1.1,.7,rev=.15); pon('c:deal_damage/hurt_m/hurt_m_4',2.0,.8,.92,bus='voz')
for t,n,v,p in((2.0,'mob_zombie_say3',.75,-.5),(2.16,'mob_zombie_villager_say1',.72,.5),(2.34,'mob_zombie_say2',.68,0.)): grito(t,.95,v,p,n,rev=.15)
for t in(2.15,2.32,2.48,2.62): pon(r.choice(BI),t,1.2,r.uniform(.75,.95),r.uniform(-.5,.5)); pon(r.choice(FL),t+.02,.6,.8)
pon('c:deal_damage/hurt_m/hurt_m_2',2.45,.9,.9,bus='voz')
for t in(3.0,3.72): pon('mob_warden_heartbeat_2',t,1.1,.8,rev=.1)
pon('c:smash_success/glass/smash_success_glass_1',2.99,.40,.85,rev=.4); pon('c:smash_fail/ceramic/smash_fail_ceramic',2.98,.5,.8,rev=.3)
# ================= 2. DÍA 1 =================
P.cama('e:3-117504-B',4.,7.6,.055,.8,200,2600,fi=.5,fo=.2); pon('c:speech/ferals/male_scared_heavy_breathing_1',4.05,.30,.95,bus='voz',rev=.2); pon(FL[4],4.0+1.38,.75,.9,rev=.1); pon('step_cloth2',4.0+1.36,.8,.9); pon('step_cloth3',4.0+1.75,.7,.9)
for q in(2.0,2.35,2.75,3.0): pon(r.choice(PAS),4.+q,.4,.9,r.uniform(-.3,.3))
C=S('c1'); 
for q in(.12,.26): pon('c:smash_fail/door_wood/door_smash_fail_2',C+q,.45,1.2,rev=.05,hi=2500)
pon('c:open_door/door_fence/open_door_fence',C+.30,.7,.8,rev=.1); pon('c:vehicle_open/trunk/open_car_trunk',C+.36,.55,.8); pon('c:reload/default',C+1.55,1.5,1.1,.2); pon('step_cloth4',C+1.25,.7,1.,-.2); pon('c:fire_gun/empty_1',C+2.2,.6,.9)
K=S('k1'); P.cama('e:4-186962-A',K-.05,K+3.1,.36,1.25,55,3800,fi=.04,fo=.2,env=[(K,.7),(K+1.2,1.),(K+2.2,1.25),(K+3.,1.1)]); P.cama('e:5-243773-A',K-.05,K+3.1,.16,.8,40,900,fi=.04,fo=.2); P.cama('e:3-117504-A',K,K+3.,.07,1.4,500,5000,fi=.1,fo=.1); horda(K,K+3,.55,.6); pasos(K,K+3,.10,.16,w=.8)
for q in(.42,1.18,2.12): disparo(K+q,'e',.95,.1)
grito(K+1.45,.95,.8,.3,'mob_zombie_say1'); pon('c:smash_fail/metal/smash_fail_metal',K+1.62,.7,.7,.2,rev=.1); pon('mob_zombie_hurt2',K+2.15,.8,.8,.3,rev=.3,bus='voz'); pon('c:mon_death/zombie_gibbed/zombie_gibbed_1',K+2.14,.7,.9,.2)
# ================= 3. SI HABLAS TE OYEN =================
X=S('v1'); P.cama('c:environment/ambient/underground',X,X+3.0,.10,.8,50,1800,fi=.3,fo=.02); P.cama('c:humming/machinery',X,X+3.6,.03,.7,60,900,fi=.2,fo=.02)
for i,q in enumerate((.25,.75,1.25,1.75,2.2)): pon(r.choice(PAS),X+q,.17,.75,(-.6,.5)[i%2],rev=.6,hi=2200); 
pon(G_+'_1',X+.55,.17,.62,-.5,rev=1.,hi=1400,bus='voz'); pon('mob_husk_idle1',X+1.05,.15,.65,.5,rev=1.,hi=1500,bus='voz')
pon('c:speech/ferals/female_anguish_heavy_breathing_1',X+.15,.24,1.05,.25,bus='voz',rev=.05,dur=1.3); pon('c:speech/ferals/male_mumbling_1',X+1.55,.42,1.05,-.25,bus='voz',rev=.12); pon('c:menu_move',X+1.5,.0) if False else None
for q in(.4,1.15,1.9,2.5): pon('mob_warden_heartbeat_2',X+q,.55,.95)
Y=X+3.02; P.b['amb'][int((X+2.42)*SR):int(Y*SR)]*=.12; grito(Y+.02,.9,.7,0,'mob_zombie_say2',rev=.5); grito(Y+.14,.7,.78,-.4,'mob_husk_idle2',rev=.5); horda(Y+.05,X+4.5,.6,1.3,.2,.03,3.)
pasos(Y+.45,X+4.5,.09,.32,w=.6); Z=X+3.66; grito(Z,1.35,.82,.05,'mob_zombie_villager_say2',rev=.25); grito(Z+.05,1.1,.7,0,'mob_zombie_say3',rev=.25); pon('c:smash_success/wood_furn/smash_success_wood',Z+.02,.9,.8,rev=.2); pon('c:deal_damage/hurt_m/hurt_m_2',Z+.18,.85,1.05,-.2,bus='voz',rev=.2); pon('c:deal_damage/hurt_f/hurt_f_1',Z+.24,.6,1.05,.3,bus='voz',rev=.2)
for q in(.02,.16,.30,.44): pon('c:fire_gun/empty_1',Z+q,.35,1.3,hi=6000)
B=S('a1'); pon('damage_fallbig',B+.02,.9,.8,rev=.2); pon('c:deal_damage/hurt_m/hurt_m_4',B+.28,.9,.95,bus='voz',rev=.3); pon('c:deal_damage/hurt_m/hurt_m_1',B+.75,.85,.9,bus='voz',rev=.6); pon('c:deal_damage/hurt_m/hurt_m_2',B+1.2,.55,.85,bus='voz',rev=1.1); horda(B,B+1.9,.9,.25,.02,.4,5.)
P.cama('c:plmove/clear_obstacle/clear_obstacle_3',B+.3,B+1.9,.13,.9,150,4500,fi=.05,fo=.5,env=[(B+.3,.5),(B+.75,1.),(B+1.9,.25)]); [pon('c:plmove/clear_obstacle/clear_obstacle_2',B+q,.5,.9,rev=.3) for q in(.28,.72)]
for q in(.25,.5,.7,.85,1.0,1.15): pon(r.choice(SB),B+q,.35,1.3,rev=.2)
pon('mob_zombie_say3',B+1.1,.55,.6,0,rev=1.,bus='voz')
# ================= 4. DÍA 2 =================
TI=json.load(open('/home/claude/t2/tiros.json')); H=S('d2a'); horda(H,H+3.,1.0,1.55,.01,.03,1.); pasos(H,H+3,.04,.22,w=.9); P.cama('fire_fire',H,H+3.1,.10,.8,80,3500); P.cama('c:environment/ambient/alarm',H,H+2.6,.035,.8,200,1500,fi=.05,fo=.6)
for t,k,z in TI['d2a']: disparo(H+t,k,.20+.13*t,(281-z)/9)
for q,n,p in((.3,'mob_zombie_say1',-.5),(1.1,'mob_zombie_say3',.5),(1.9,'mob_zombie_villager_say1',-.2),(2.5,'mob_zombie_say2',.3)): grito(H+q,.75,.72,p,n)
W=S('d2b'); horda(W,W+2.5,1.0,1.1,.01,.02,4.); 
for t,k,z in TI['d2b']: c=272.6+4.2*t; disparo(W+t,k,max(.28,.95-abs(z-c)*.09),max(-.8,min(.8,(z-c-3)/7)))
for t0 in(.42,.98,1.17,1.56,2.13): pon(r.choice(FL),W+t0+.02,.7,.8); pon(r.choice(['mob_zombie_hurt1','mob_zombie_hurt2']),W+t0+.03,.6,r.uniform(.75,.9),r.uniform(-.3,.3),bus='voz',rev=.2); pon('c:mon_death/zombie_death/zombie_death_%d'%r.choice((3,4)),W+t0+.06,.6,.8,bus='voz',rev=.2)
for q in(.3,.7,1.1,1.5,1.9,2.3): pon('mob_zombie_metal%d'%r.randint(1,3),W+q-.1,.30,.8,r.uniform(-.5,.5))
E=S('d2c'); TB=.96; horda(E,E+TB,1.1,1.2,.01,.02,7.); pasos(E,E+TB,.075,.5,w=.4); pon('c:speech/ferals/male_scared_heavy_breathing_2',E+.1,.45,1.1,bus='voz'); grito(E+.35,.9,.8,-.3)
bum(E+TB,1.45,.85,4.2,.4); pon('random_explode3',E+TB,.8,.6,rev=.3); [pon('c:smash_success/concrete/smash_success_concrete',E+TB+q,.4,v,p,rev=.4) for q,v,p in((.35,.6,-.5),(.8,.55,.5),(1.25,.6,-.2))]; P.cama('fire_fire',E+TB+.2,E+3.1,.22,.6,60,2500,fi=.3,fo=.2)
lento=[pon(r.choice(PAS),E+TB+q,.5,.5,rev=.3,hi=1500) for q in(.45,1.0)]; pasos(E+2.4,E+3.,.15,.5); pon('mob_zombie_hurt1',E+TB+.4,.5,.45,.3,rev=.8,bus='voz')
M=S('d2d'); 
for i,q in enumerate((.38,.92,1.46)): bum(M+q,.55+.1*i,.55,.9,.15); pon('damage_fallbig',M+q,.9,.45,rev=.3); pon('c:smash_success/concrete/smash_success_concrete',M+q+.03,.45,.6,r.uniform(-.3,.3),rev=.2)
P.cama('fire_fire',M,M+3.5,.12,.7,60,2500)
for t,v,g,n in((1.60,.42,1.5,'mob_zombie_say2'),(1.66,.36,1.4,'mob_zombie_say3'),(1.62,.5,1.0,'mob_zombie_villager_say2'),(1.64,.45,1.0,G_)): pon(n,M+t,g,v,0,rev=.6,bus='voz',hi=5200)
for t,k,z in TI['d2d']: disparo(M+t,k,.72,(z-281)/6)
pon('c:melee_swing/big_bash/big_bash_swing_1',M+2.16,.9,.5,rev=.2); [pon(n,M+2.30,g,v,rev=.35) for n,g,v in(('random_anvil_land',.5,.45),('mob_irongolem_damage1',1.,.5),('c:smash_fail/metal/smash_fail_metal',1.,.55),('c:smash_success/glass/smash_success_glass_1',.7,.8),('c:vehicle_close/trunk/close_car_trunk',1.,.5))]; bum(M+2.30,.7,.7,1.4)
pon('item_elytra_elytra_loop',M+2.4,.5,.8,dur=.9,fi=.5,fo=.2); [pon('c:smash_fail/metal/smash_fail_metal',M+q,.4,v,p) for q,v,p in((2.62,.8,-.3),(2.85,.65,.2),(3.1,.5,0))]; pon('c:deal_damage/hurt_m/hurt_m_3',M+2.42,.7,.9,.2,bus='voz')
# ================= 5. DÍA 3 =================
D3=S('d3a'); P.cama('e:3-117504-B',D3,D3+10.4,.10,.65,120,1700,fi=1.2,fo=.6); P.cama('fire_fire',D3,D3+10.4,.05,.8,100,3000,fi=1.,fo=.5)
for i,q in enumerate((.35,.95,1.55,2.15,2.75,3.3)): pon(r.choice(PAS),D3+q,.42,.8+.05*(i%2),rev=.25)
pon('ambient_cave_cave13',D3+.3,.16,.8,rev=.8) ; pon('c:speech/ferals/male_heavy_breathing_1',D3+2.3,.26,.95,bus='voz',rev=.15)
Q3=S('d3b'); pon('c:fire_gun/empty_1',Q3+.22,1.1,.9,rev=.15); pon('c:fire_gun/empty_1',Q3+.50,1.1,.95,rev=.15); pon('c:smash_fail/metal/smash_fail_metal',Q3+1.06,.55,1.2,rev=.25); pon('mob_zombie_metal2',Q3+1.08,.4,1.3)
for q,n,p in((1.42,'mob_zombie_say1',-.5),(1.64,'mob_husk_idle2',.5),(1.96,'mob_zombie_say3',0.)): grito(Q3+q,.42,.66,p,n,rev=.9)
horda(Q3+1.9,Q3+7,.18,.62,.9,.3,2.); pon('c:melee_swing/small_stabbing/small_stabbing_swing_2',Q3+2.2,.6,.9,rev=.3); pon('c:tool/axe_1',Q3+2.24,.0) if False else None
O=S('d3c'); pon('step_cloth3',O+.9,.6,.9); pon('step_cloth1',O+2.2,.7,.9); pon(FL[2],O+2.26,.55,1.1); pon('step_wood2',O+2.26,.6,.9); [pon(r.choice(PAS),O+q,.4,.9) for q in(2.95,3.2,3.5,3.75)]; pon('mob_warden_heartbeat_2',O+.6,.7,.85); pon('mob_warden_heartbeat_2',O+1.5,.7,.9)
# ================= 6. LA CARGA =================
R=S('d3d'); pasos(R,R+4.45,.036,.42,w=.9); horda(R,R+2,.35,.6,.05,.05); horda(R+2,R+4.48,.9,1.7,.05,.02,6.)
for q,n,v,p in((.05,'c:deal_damage/hurt_m/hurt_m_1',.72,0.),(.28,'c:deal_damage/hurt_m/hurt_m_2',.8,-.4),(.5,'c:deal_damage/hurt_f/hurt_f_1',.8,.4),(.7,'c:deal_damage/hurt_m/hurt_m_4',.75,.3),(1.0,'c:deal_damage/hurt_m/hurt_m_1',.8,-.3),(1.3,'c:deal_damage/hurt_f/hurt_f_3',.85,.2),(1.6,'c:deal_damage/hurt_m/hurt_m_2',.7,0.),(2.1,'c:deal_damage/hurt_m/hurt_m_4',.7,-.2),(2.7,'c:deal_damage/hurt_m/hurt_m_1',.7,.2),(3.3,'c:deal_damage/hurt_m/hurt_m_2',.72,-.1),(3.9,'c:deal_damage/hurt_m/hurt_m_1',.68,0.)): pon(n,R+q,.55,v,p,rev=.4,bus='voz')
for q in(2.2,2.8,3.4,3.9): grito(R+q,.8,.7,r.uniform(-.6,.6))
bum(R+4.42,.9,.9,.4,.1); [pon(n,R+4.42,1.,.8) for n in(FL[0],SB[1],'damage_hit2')]
# ================= 7. FINAL =================
F=S('fin'); bum(F,.8,.6,3.,.3); [pon('c:menu_error/menu_error',F+q,.0) for q in()]
P.cama('e:3-117504-B',F+.5,F+11.5,.05,.6,100,1500,fi=1.,fo=.1); horda(F+3.,F+11.5,.04,.40,2.,.02,1.)
for q in(1.2,2.7,5.0,7.6): pon('mob_warden_heartbeat_2',F+q,.55,.85)
for q in(11.2,11.27,11.36,11.5): pon('c:fire_gun/empty_1',F+q,.7,1.2); pon('e:5-233605-A' if 'e:5-233605-A' in CC else 'c:fire_gun/empty_1',F+q,.0)
V=S('z1'); grito(V+.02,1.3,.8,0.,'mob_zombie_say1',rev=.1); grito(V+.10,1.2,.7,0.,'mob_zombie_villager_say1',rev=.1); pon('c:speech/ferals/male_scared_heavy_breathing_1',F+11.62,.35,1.2,bus='voz')
# ================= mezcla =================
def env(x,a): return np.convolve(np.abs(x).max(1),np.ones(int(a*SR))/int(a*SR),'same')
q=np.random.default_rng(4); n=int(2.2*SR); ir=q.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR*4.2)[:,None]; ir=np.stack([filt(ir[:,c],250,5000) for c in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); W=np.stack([fftconvolve(P.rv,ir[:,c])[:P.n] for c in(0,1)],1)
for a,b in((2.735,2.98),(19.45,19.98),(46.99,47.49)): i,j=int(a*SR),int(b*SR); w=np.ones(P.n); w[i:j]=.10; w=np.convolve(w,np.ones(600)/600,'same')[:,None]; W=W*w; [P.b.__setitem__(k,P.b[k]*w) for k in P.b]
fx=np.tanh(P.b['fx']*.9)/.9*.92+P.b['voz']*.60+P.b['amb']*.9+W*.42
mus=np.load('/home/claude/t2/mus.npy').astype(float); mus=mus/3.8*1.32
d=1/(1+.75*np.convolve(env(P.b['fx']*.9+P.b['voz']*.6,.05),np.ones(3600)/3600,'same')); mus=mus*np.maximum(.52,d)[:,None]
x=mus+fx*.80
def limita(x,te=.89):
    p=np.abs(x).max(1); k=int(.004*SR); from scipy.ndimage import maximum_filter1d as mf; g=np.minimum(1,te/np.maximum(mf(p,2*k+1),1e-6)); g=np.convolve(np.pad(g,(k,k),mode='edge'),np.hanning(2*k+1)/np.hanning(2*k+1).sum(),'valid'); return x*g[:,None]
def compr(x,th=.30,ra=2.2):
    e=np.sqrt(np.convolve((x**2).mean(1),np.ones(int(.06*SR))/int(.06*SR),'same')); g=np.where(e>th,(e/th)**(1/ra-1),1.); g=np.convolve(g,np.ones(int(.05*SR))/int(.05*SR),'same'); return x*g[:,None]
x=np.stack([filt(x[:,c],26) for c in(0,1)],1); x=x+np.stack([filt(x[:,c],2600,None,1) for c in(0,1)],1)*.42; x=compr(x); import pyloudnorm as pl; M=pl.Meter(SR)
for _ in range(6): x=limita(x*10**((-13.6-M.integrated_loudness(x))/20))
k=int(.004*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; sf.write('/home/claude/t2/mezcla.wav',x,SR,subtype='PCM_24')
fx_=[k for k in A.USO]; json.dump({k:(CC.get(k) or 'Minecraft') for k in fx_},open('/home/claude/t2/usados2.json','w'),indent=1,ensure_ascii=False)
print('LUFS',round(M.integrated_loudness(x),2),'pico',round(20*np.log10(np.abs(x).max()),2),'sonidos',len(fx_),'todos libres')
f,b=np.fft.rfftfreq(SR*60,1/SR),np.abs(np.fft.rfft(x[:SR*60].mean(1)))**2; tot=b.sum(); print('reparto dB:',{f'{lo}-{hi}':round(10*np.log10(b[(f>=lo)&(f<hi)].sum()/tot),1) for lo,hi in((20,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000))})
m1=np.sqrt(np.convolve((mus**2).mean(1),np.ones(SR//2)/(SR//2),'same'))[SR//4::SR//2]; m2=np.sqrt(np.convolve(((fx*.8)**2).mean(1),np.ones(SR//2)/(SR//2),'same'))[SR//4::SR//2]; e=np.sqrt(np.convolve((x**2).mean(1),np.ones(SR//2)/(SR//2),'same'))[SR//4::SR//2]; db=lambda v:' '.join(f'{20*np.log10(max(q,1e-5)):.0f}' for q in v); print('mus',db(m1)); print('fx ',db(m2)); print('mix',db(e))
