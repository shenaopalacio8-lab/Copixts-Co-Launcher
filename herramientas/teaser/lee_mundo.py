# lee una zona del mapa del evento (copia generada) -> arreglo de ids + propiedades
import sys,numpy as np,pickle
W,x0,z0,x1,z1,y0,y1,out=sys.argv[1],*map(int,sys.argv[2:8]),sys.argv[8]
sys.argv=['x',W,'0','0','0','x']; exec(open('/home/claude/ver.py').read().split("if __name__")[0])
ids={('minecraft:air',''):0}; L=[('minecraft:air','')]; V=np.zeros((y1-y0,z1-z0,x1-x0),'u2')
for X in range(x0>>4,((x1-1)>>4)+1):
    for Z in range(z0>>4,((z1-1)>>4)+1):
        c=chunk(X,Z)
        if not c: print('falta',X,Z); continue
        for s in c['sections']:
            Y=s['Y']*16
            if Y+16<=y0 or Y>=y1 or 'block_states' not in s: continue
            b=s['block_states']; P=[]
            for q in b['palette']:
                k=(q['Name'],','.join(f'{a}={v}' for a,v in sorted(q.get('Properties',{}).items()) if a in('facing','half','type','axis','shape','open','layers','face','north','south','east','west','up','lit')))
                if k not in ids: ids[k]=len(L); L.append(k)
                P.append(ids[k])
            P=np.array(P,'u2')
            if 'data' in b: m=max(4,(len(P)-1).bit_length()); per=64//m; D=b['data'].astype('u8'); a=((D[:,None]>>(np.arange(per,dtype='u8')*np.uint64(m)))&np.uint64((1<<m)-1)).reshape(-1)[:4096]; a=P[a.astype(int)]
            else: a=np.full(4096,P[0],'u2')
            a=a.reshape(16,16,16); ax,az=X*16,Z*16
            sx0,sx1=max(x0,ax),min(x1,ax+16); sz0,sz1=max(z0,az),min(z1,az+16); sy0,sy1=max(y0,Y),min(y1,Y+16)
            V[sy0-y0:sy1-y0,sz0-z0:sz1-z0,sx0-x0:sx1-x0]=a[sy0-Y:sy1-Y,sz0-az:sz1-az,sx0-ax:sx1-ax]
pickle.dump((V,L,(x0,y0,z0)),open(out,'wb')); print(V.shape,len(L))
