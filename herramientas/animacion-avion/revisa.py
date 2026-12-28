import pickle,numpy as np,sys
D,TX,OBJ=pickle.load(open('deco.pkl','rb')); import guion1 as G,guion2,anim
tot=0; H=['cabeza','manod','manoi','pied','piei','pelvis']
for n in G.ORD:
    q=G.TO[n](D); anim.hornea(q['act']); tot+=q['dur']; bad=[]
    for a in q['act']:
        nm=a.skins[0][1]; J=np.array([[ (W[h] if W[h].ndim==1 else W[h][:3,3]) for h in H] for _,W in a.R]); v=np.linalg.norm(np.diff(J,axis=0),axis=2)
        for k,h in enumerate(H):
            i=int(v[:,k].argmax()); 
            if v[i,k]>.42 and a.ver(i/30): bad.append(f'{nm}.{h}@{i/30:.2f}={v[i,k]:.2f}')
        lo=J[:,:,1].min(1); fl=(-1 if q['deco']=='cab' else (3.25 if n=='s37' else 0)); i=int(lo.argmin())
        if lo[i]<fl-.12 and not n in('s30',): bad.append(f'{nm} bajo suelo {lo[i]-fl:.2f}@{i/30:.2f}')
    print(n,q['dur'],len(q['act']),' '.join(bad[:9]))
print('total',tot)
