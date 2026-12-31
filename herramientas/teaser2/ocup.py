import numpy as np
z=np.load('/home/claude/teaser/centro.npz'); Q=z['Q']; c=Q.mean(1); up=np.ptp(Q[:,:,1],axis=1)<1e-3
k=up&(c[:,1]>75.2)&(c[:,1]<79); H=np.full((270,260),0.); o=np.argsort(c[:,1]); 
for i in o[k[o]]: H[int(c[i,2])-150,int(np.floor(c[i,0]))+100]=max(H[int(c[i,2])-150,int(np.floor(c[i,0]))+100],c[i,1])
np.save('ocup.npy',H)
def ver(x0,x1,z0,z1):
    print('      '+''.join(str(abs(x)//10%10) if x%10==0 else ' ' for x in range(x0,x1)))
    for zz in range(z0,z1): print(zz,''.join('.' if abs(H[zz-150,x+100]-76)<.13 else '_' if H[zz-150,x+100]<75.9 else '-' if H[zz-150,x+100]<76.7 else '#' for x in range(x0,x1)))
ver(40,126,268,294); print(); ver(-60,34,206,224); print(); ver(-4,42,240,300)
