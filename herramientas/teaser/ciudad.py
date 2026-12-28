# Ciudad REAL del mapa del evento -> malla (cada cara con su textura en un atlas)
import numpy as np,pickle,re,zlib
KEY=[('grass_block',(98,132,62),'hierba'),('moss',(92,112,48),'ruido'),('leaves',(58,88,36),'hojas'),('azalea',(92,112,48),'hojas'),('sandy_dirt',(150,120,84),'ruido'),('sandstone',(212,198,150),'losa'),('sand',(214,202,156),'ruido'),('silt',(136,112,86),'ruido'),('coarse_dirt',(112,80,54),'ruido'),('mud_brick',(134,102,78),'ladrillo'),('mud',(110,86,70),'ruido'),('dirt',(122,86,60),'ruido'),
('stone_brick',(118,118,118),'sillar'),('deepslate_brick',(66,66,70),'sillar'),('deepslate_tile',(52,52,56),'sillar'),('polished_deepslate',(70,70,74),'pulido'),('cobbled_deepslate',(76,76,80),'canto'),('deepslate',(78,78,82),'ruido'),('bricks',(150,92,76),'ladrillo'),('brick',(150,92,76),'ladrillo'),
('quartz',(228,222,212),'pulido'),('bone',(222,216,192),'pulido'),('calcite',(214,214,208),'ruido'),('diorite',(186,186,188),'ruido'),('granite',(148,102,86),'ruido'),('andesite',(134,134,136),'ruido'),('smooth_basalt',(70,70,76),'ruido'),('basalt',(78,78,84),'ruido'),('smooth_stone',(158,158,158),'pulido'),('gravel',(126,122,120),'canto'),('cobblestone',(122,122,122),'canto'),('ore',(124,124,124),'ruido'),
('green_terracotta',(78,86,44),'ruido'),('white_terracotta',(206,176,158),'ruido'),('gray_terracotta',(58,42,36),'ruido'),('terracotta',(150,94,68),'ruido'),('dark_prismarine',(52,88,76),'losa'),('prismarine',(98,154,146),'losa'),
('dark_oak',(68,44,22),'tabla'),('mangrove',(118,54,50),'tabla'),('jungle',(160,116,82),'tabla'),('spruce',(114,84,50),'tabla'),('birch',(192,174,122),'tabla'),('oak',(160,130,80),'tabla'),('acacia',(168,90,50),'tabla'),('warped',(44,104,100),'tabla'),('crimson',(104,50,72),'tabla'),
('barrel',(134,100,58),'tabla'),('chest',(150,106,48),'tabla'),('loom',(144,116,84),'tabla'),('bookshelf',(130,98,58),'tabla'),('mushroom_stem',(202,196,182),'ruido'),('red_mushroom',(196,44,40),'ruido'),('brown_mushroom',(148,112,82),'ruido'),
('tinted_glass',(34,30,38),'vidrio'),('glass',(58,72,84),'vidrio'),('iron',(196,196,196),'metal'),('chain',(60,64,74),'metal'),('anvil',(70,70,70),'metal'),('rail',(120,104,84),'metal'),('copper',(176,100,76),'metal'),('cauldron',(66,66,70),'metal'),('hopper',(70,70,74),'metal'),('smoker',(96,86,74),'metal'),('furnace',(104,104,104),'metal'),('lantern',(110,90,60),'metal'),('campfire',(80,58,38),'tabla'),
('white',(214,218,220),'liso'),('light_gray',(140,140,134),'liso'),('gray',(62,66,70),'liso'),('black',(20,21,26),'liso'),('red',(148,40,36),'liso'),('orange',(214,98,20),'liso'),('yellow',(232,178,32),'liso'),('green',(84,102,40),'liso'),('lime',(104,178,30),'liso'),('cyan',(28,130,146),'liso'),('light_blue',(62,150,204),'liso'),('blue',(52,56,154),'liso'),('purple',(110,40,160),'liso'),('pink',(214,120,150),'liso'),('brown',(104,70,44),'liso'),
('obsidian',(18,12,28),'ruido'),('blackstone',(44,38,46),'ruido'),('tuff',(106,106,100),'ruido'),('dripstone',(134,108,92),'ruido'),('nether',(70,34,36),'ruido'),('water',(34,72,130),'liso'),('stone',(124,124,124),'ruido')]
FUERA=re.compile('air$|grass$|fern|flower|tulip|poppy|dandelion|button|lever|torch|bark_mushroom|redstone_wire|tripwire|string|cobweb|twig|rocks?$|pebble|fallen|sign|banner|skull|head$|pot|candle|sapling|dead_bush|vine|roots$|item_frame|short_grass|clover|sprouts|lichen|pickle|kelp|seagrass|light$|barrier|structure|bush|nettle|reeds|cattail|mushroom$|wall_fan|coral|spawner|shell')
def pinta(rgb,tipo,sem):
    r=np.random.default_rng(sem); a=np.ones((16,16,3))*np.array(rgb,float); g=lambda s:r.normal(0,s,(16,16,1)); y,x=np.mgrid[0:16,0:16]
    if tipo in('ruido','hierba'): b=r.normal(0,1,(8,8)).repeat(2,0).repeat(2,1)[...,None]; a*=1+.055*b+.05*g(1)
    elif tipo=='canto': b=r.normal(0,1,(5,5)).repeat(4,0).repeat(4,1)[:16,:16,None]; a*=1+.10*b+.06*g(1); a[(x%4==0)|(y%4==0)]*=.82
    elif tipo=='ladrillo': f=y//4; ln=(y%4==3)|((x+f%2*4)%8==7); a*=1+.06*r.normal(0,1,(4,16))[f,x][...,None]*0+.05*g(1)+.07*r.normal(0,1,(4,4))[f,((x+f%2*4)//8)%4][...,None]; a[ln]=np.array((172,158,146))*.86*np.mean(rgb)/106
    elif tipo=='sillar': f=y//8; ln=(y%8==7)|((x+f*8)%16==15); a*=1+.05*g(1); a[ln]*=.62; a[(y%8==0)&~ln]*=1.12
    elif tipo=='tabla': f=y//4; a*=1+.05*r.normal(0,1,(4,16))[f,x][...,None]+.03*g(1); a[y%4==3]*=.66; a[(x==(f*5+3)%16)&(y%4!=3)]*=.8
    elif tipo=='losa': a*=1+.035*g(1); a[(y%8==7)]*=.86; a[(y%8==0)]*=1.05
    elif tipo=='pulido': a*=1+.02*g(1); a[(x==15)|(y==15)]*=.82; a[(x==0)|(y==0)]*=1.06
    elif tipo=='metal': a*=1+.04*g(1); a[(x%8==7)|(y==15)]*=.7; a[(x%8==0)]*=1.1
    elif tipo=='vidrio': a*=1+.03*g(1); a[(x==0)|(y==0)|(x==15)|(y==15)]*=1.5; a[(x+y==9)|(x+y==10)]*=1.5
    elif tipo=='hojas': a*=np.clip(1+.34*g(1),.25,1.6)
    else: a*=1+.022*g(1)
    return a.clip(0,255).astype('u1')
def busca(n):
    n=n.split(':')[1]
    for k,c,t in KEY:
        if k in n:
            if t=='tabla' and ('log' in n or 'wood' in n) : t='tronco'
            return c,t
    return (128,122,116),'ruido'
class Ciudad:
    def __init__(s,pkl):
        s.V,s.L,s.o=pickle.load(open(pkl,'rb')); s.T={}; s.im=[]; s.quads=[]; s.uvt=[]
        s.fuera=np.array([bool(FUERA.search(n.split(':')[1])) for n,_ in s.L]); s.V[s.fuera[s.V]]=0
    def tile(s,n,cara='lado'):
        c,t=busca(n); k=(c,t,cara)
        if k not in s.T:
            s.T[k]=len(s.im); sem=zlib.crc32(str(k).encode())%9999
            if t=='tronco': a=pinta(c,'liso',sem); a=(a*np.where(np.arange(16)%3==0,.72,1.)[None,:,None]).astype('u1')
            elif t=='hierba' and cara=='lado': a=pinta((122,86,60),'ruido',sem); a[:4]=pinta(c,'ruido',sem+1)[:4]
            elif t=='hierba' and cara=='abajo': a=pinta((122,86,60),'ruido',sem)
            else: a=pinta(c,'ruido' if t=='hierba' else t,sem)
            s.im.append(a)
        return s.T[k]
    def solido(s,n):
        q=n.split(':')[1]; return not any(k in q for k in('slab','stairs','wall','fence','pane','bars','carpet','door','bed','rail','button','pressure','chain','ladder','layer','pile','hopper','anvil','campfire','lantern','cauldron'))
    def formas(s,n,p):
        q=n.split(':')[1]; P=dict(a.split('=') for a in p.split(',') if '=' in a); f=P.get('facing','north'); W=(0,0,0,1,1,1)
        if 'slab' in q: t=P.get('type','bottom'); return [W] if t=='double' else [(0,.5,0,1,1,1)] if t=='top' else [(0,0,0,1,.5,1)]
        if 'stairs' in q:
            top=P.get('half')=='top'; b=(0,.5,0,1,1,1) if top else (0,0,0,1,.5,1); y0,y1=(0,.5) if top else (.5,1); h={'north':(0,y0,0,1,y1,.5),'south':(0,y0,.5,1,y1,1),'west':(0,y0,0,.5,y1,1),'east':(.5,y0,0,1,y1,1)}[f]; return [b,h]
        if 'trapdoor' in q:
            if P.get('open')=='true': return [{'north':(0,0,.81,1,1,1),'south':(0,0,0,1,1,.19),'west':(.81,0,0,1,1,1),'east':(0,0,0,.19,1,1)}[f]]
            return [(0,.81,0,1,1,1) if P.get('half')=='top' else (0,0,0,1,.19,1)]
        if 'door' in q: return [{'north':(0,0,.81,1,1,1),'south':(0,0,0,1,1,.19),'west':(.81,0,0,1,1,1),'east':(0,0,0,.19,1,1)}[f]]
        if any(k in q for k in('carpet','rail','pressure','layer','pile')): return [(0,0,0,1,.06,1)]
        if 'bed' in q: return [(0,.15,0,1,.55,1)]
        if 'gate' in q: return [(0,.3,.42,1,.95,.58) if f in('north','south') else (.42,.3,0,.58,.95,1)]
        if any(k in q for k in('pane','bars','fence','wall')):
            w=.06 if ('pane' in q or 'bars' in q) else .12 if 'fence' in q else .25; h=1; r=[(.5-w,0,.5-w,.5+w,h,.5+w)]; hh=(.0,1) if w<.1 else (.35,.95) if w<.2 else (0,.86); e=w if w<.1 else w*.7
            si=lambda k:P.get(k,'false') not in('false','none')
            if si('north'): r.append((.5-e,hh[0],0,.5+e,hh[1],.5))
            if si('south'): r.append((.5-e,hh[0],.5,.5+e,hh[1],1))
            if si('west'): r.append((0,hh[0],.5-e,.5,hh[1],.5+e))
            if si('east'): r.append((.5,hh[0],.5-e,1,hh[1],.5+e))
            return r
        if any(k in q for k in('chain','ladder')): return [(.42,0,.42,.58,1,.58)]
        return [(.1,0,.1,.9,.8,.9)]
    def malla(s,recorte=None):
        V=s.V; H,D,A=V.shape; x0,y0,z0=s.o; sol=np.array([s.solido(n) for n,_ in s.L]); sol[0]=False; S=sol[V]
        S2=S.copy(); Q=[];U=[]
        ca=[((0,1,0),[(0,1,1),(1,1,1),(1,1,0),(0,1,0)],'arriba'),((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)],'abajo'),((1,0,0),[(1,0,1),(1,0,0),(1,1,0),(1,1,1)],'lado'),((-1,0,0),[(0,0,0),(0,0,1),(0,1,1),(0,1,0)],'lado'),((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)],'lado'),((0,0,-1),[(1,0,0),(0,0,0),(0,1,0),(1,1,0)],'lado')]
        tl={c:np.array([s.tile(n,c) if i and sol[i] else 0 for i,(n,_) in enumerate(s.L)]) for c in('arriba','abajo','lado')}
        for (dx,dy,dz),ps,cn in ca:
            N=np.zeros_like(S); sl=lambda d,n:(slice(max(0,-d),n-max(0,d)),slice(max(0,d),n+min(0,d)))
            (a0,b0),(a1,b1),(a2,b2)=sl(dy,H),sl(dz,D),sl(dx,A); N[a0,a1,a2]=S[b0,b1,b2]
            if dy==-1: N[0]=True
            if dx or dz:
                if dx==1: N[:,:,-1]=True
                if dx==-1: N[:,:,0]=True
                if dz==1: N[:,-1]=True
                if dz==-1: N[:,0]=True
            y,z,x=np.nonzero(S&~N); b=np.stack([x+x0,y+y0,z+z0],1).astype('f4'); Q.append(b[:,None]+np.array(ps,'f4')[None]); t=tl[cn][V[y,z,x]]; U.append(np.concatenate([np.repeat(t[:,None],4,1)[...,None],np.tile(np.array([(0,1),(1,1),(1,0),(0,0)],'f4')[None],(len(t),1,1))],2))
        y,z,x=np.nonzero((V>0)&~S); C={}
        for Y,Z,X in zip(y,z,x):
            i=V[Y,Z,X]
            if i not in C: n,p=s.L[i]; C[i]=(s.formas(n,p),s.tile(n))
            fs,t=C[i]
            for b in fs:
                for (dx,dy,dz),ps,cn in ca:
                    P=np.array([(X+x0+b[0]+(b[3]-b[0])*q[0],Y+y0+b[1]+(b[4]-b[1])*q[1],Z+z0+b[2]+(b[5]-b[2])*q[2]) for q in ps],'f4'); 
                    if dy: uv=[(p[0]%1 if abs(p[0]%1)>1e-6 or q[0]==0 else 1,p[2]%1 if abs(p[2]%1)>1e-6 or q[2]==0 else 1) for p,q in zip(P,ps)]
                    else: k=2 if dx else 0; uv=[(b[k]+(b[k+3]-b[k])*q[k],1-(b[1]+(b[4]-b[1])*q[1])) for q in ps]
                    Q.append(P[None]); U.append(np.array([[(t,*w) for w in uv]],'f4'))
        return np.concatenate(Q),np.concatenate(U).astype('f4'),np.stack(s.im)
if __name__=='__main__':
    import time; t=time.time(); c=Ciudad('centro.pkl'); Q,U,I=c.malla(); print(Q.shape,I.shape,round(time.time()-t,1)); np.savez('centro.npz',Q=Q,U=U,I=I)
