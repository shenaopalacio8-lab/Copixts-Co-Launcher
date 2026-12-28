# Logo de la sala de espera: 14x6 mapas de Minecraft (map_20000 a map_20083), mismos colores y formato que poner-imagen.ps1
# uso: python3 mapas-logo.py leer <carpeta> salida.png   |   python3 mapas-logo.py hacer imagen_1792x768.png <carpeta>
import gzip,sys,os,re,struct,numpy as np
from PIL import Image
A=os.path.dirname(os.path.abspath(__file__)); t=open(os.path.join(A,'..','servidor-minecraft','poner-imagen.ps1'),encoding='utf-8-sig').read()
B=[int(x,16) for x in re.findall(r'0x([0-9A-F]{6})',t[t.index('int[] Base'):t.index('int[] Mult')])]; M=(180,220,255,135)
PAL=np.zeros((256,3),int)
for b in range(1,len(B)):
    for m in range(4): PAL[b*4+m]=[((B[b]>>s)&255)*M[m]//255 for s in(16,8,0)]
NC,NR,ID=14,6,20000
def leer(d):
    o=np.zeros((NR*128,NC*128,3),'u1')
    for i in range(NC*NR):
        q=gzip.decompress(open(f'{d}/map_{ID+i}.dat','rb').read()); k=q.index(b'\x07\x00\x06colors')+9; n=struct.unpack('>i',q[k:k+4])[0]; c=np.frombuffer(q[k+4:k+4+n],'u1').reshape(128,128); y,x=divmod(i,NC); o[y*128:y*128+128,x*128:x*128+128]=PAL[c]
    return o
def hacer(im,d):
    # solo grises de la paleta (el logo es blanco y negro: así el brillo no sale verdoso) y difuminado Floyd-Steinberg
    a=np.asarray(im.convert('L').resize((NC*128,NR*128),Image.LANCZOS)).astype(float); H,W=a.shape
    G=[i for i in range(4,len(B)*4) if PAL[i].max()-PAL[i].min()<=3]; g=PAL[G].mean(1); o=np.argsort(g); G=np.array(G)[o]; g=g[o]; near=[int(np.abs(g-v).argmin()) for v in range(256)]; gl=g.tolist(); c=np.zeros((H,W),'u1'); L=a.tolist()+[[0]*W]
    for y in range(H):
        f=L[y]; n=L[y+1]
        for x in range(W):
            v=f[x]; k=near[max(0,min(255,int(v+.5)))]; c[y,x]=G[k]; e=v-gl[k]
            if v>=250 or v<=13: continue
            if x+1<W: f[x+1]+=e*.4375; n[x+1]+=e*.0625
            if x: n[x-1]+=e*.1875
            n[x]+=e*.3125
    os.makedirs(d,exist_ok=True)
    nom=lambda t,n:bytes([t])+struct.pack('>H',len(n))+n.encode(); ent=lambda v:struct.pack('>i',v)
    for i in range(NC*NR):
        y,x=divmod(i,NC); k=c[y*128:y*128+128,x*128:x*128+128].tobytes(); dm=b'minecraft:overworld'
        b=nom(10,'')+nom(10,'data')+nom(1,'scale')+b'\0'+nom(8,'dimension')+struct.pack('>H',len(dm))+dm+nom(1,'trackingPosition')+b'\0'+nom(1,'unlimitedTracking')+b'\0'+nom(1,'locked')+b'\1'+nom(3,'xCenter')+ent(0)+nom(3,'zCenter')+ent(0)+nom(9,'banners')+b'\0'+ent(0)+nom(9,'frames')+b'\0'+ent(0)+nom(7,'colors')+ent(len(k))+k+b'\0'+nom(3,'DataVersion')+ent(3465)+b'\0'
        open(f'{d}/map_{ID+i}.dat','wb').write(gzip.compress(b,9,mtime=0))
if __name__=='__main__':
    if sys.argv[1]=='leer': Image.fromarray(leer(sys.argv[2])).save(sys.argv[3])
    else: hacer(Image.open(sys.argv[2]),sys.argv[3])
