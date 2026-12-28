import pickle,numpy as np
D,_,_=pickle.load(open('deco.pkl','rb')); import guion1 as G,guion2,anim,rig
for n in G.ORD:
    q=G.TO[n](D); anim.hornea(q['act'])
    for a in q['act']:
        if getattr(a,'fondo',0): continue
        for m,h,s in(('bd','manod',-1),('bi','manoi',1)):
            c=[];b=[]
            for i,(_,W) in enumerate(a.R):
                T=W['torso']; l=T[:3,:3].T@(W[h]-T[:3,3])/rig.PX; e=T[:3,:3].T@(W[m+'I'][:3,3]-W[m+'S'][:3,3])/rig.PX
                if l[0]*s<-3.2: c.append(i/30)
                if e[2]<-2.6: b.append(i/30)
            if len(c)>5: print(n,a.skins[0][1],m,'cruza el pecho',c[0],'-',c[-1],len(c))
            if len(b)>8: print(n,a.skins[0][1],m,'codo muy atrás',b[0],'-',b[-1],len(b))
