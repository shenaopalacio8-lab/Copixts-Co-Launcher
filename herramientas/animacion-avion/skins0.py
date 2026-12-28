import glob,os,numpy as np
from PIL import Image
D='/tmp/claude-tool-results/7b0cf64b-b38d-5e33-8294-b434519279f3/'
def saca(f,x0,y0,w,h,css):
    im=np.array(Image.open(f).convert('RGB')).astype(float); k=css*1211/1024; o=np.zeros((h,w,4),'uint8')
    for j in range(h):
        for i in range(w):
            cx=(x0+i+.5)*k; cy=(y0+j+.5)*k; r=max(.8,k*.22)
            b=im[int(cy-r+.5):int(cy+r+.5)+1,int(cx-r+.5):int(cx+r+.5)+1].reshape(-1,3).mean(0)
            t=b[0]>190 and b[1]<75 and b[2]>190
            o[j,i]=(0,0,0,0) if t else (*b.astype(int),255)
    return o
ids=[1275,1282,1284,1286,1279,1278,1494,1585,1861,1863,1864,1866,1905,1912,1948,1833,1195,161,162,1343,1290,1798,1834,1277]
F=[glob.glob(D+'*%s*'%q)[0] for q in ('8eq7ma','9uppu5','4jaduy','ek8rbc')]; f2=glob.glob(D+'*549hbu*')[0]
def a64(s):
    o=np.zeros((64,64,4),'uint8'); o[:32]=s
    def esp(sx,sy,dx,dy):   # pierna/brazo izquierdo = espejo del derecho
        b=s[sy:sy+16,sx:sx+16]
        top=b[0:4,4:8][:,::-1]; bot=b[0:4,8:12][:,::-1]; R=b[4:,0:4][:,::-1]; F=b[4:,4:8][:,::-1]; L=b[4:,8:12][:,::-1]; B=b[4:,12:16][:,::-1]
        n=np.zeros((16,16,4),'uint8'); n[0:4,4:8]=top; n[0:4,8:12]=bot; n[4:,0:4]=L; n[4:,4:8]=F; n[4:,8:12]=R; n[4:,12:]=B; o[dy:dy+16,dx:dx+16]=n
    esp(0,16,16,48); esp(40,16,32,48); return o
os.makedirs('skins',exist_ok=True)
for i,n in enumerate(ids): 
    s=saca(F[i//6],((i%6)%2)*64,((i%6)//2)*32,64,32,8); Image.fromarray(a64(s)).save(f'skins/s{n}.png')
Image.open('/mnt/user-data/uploads/Biohazard/CustomSkinLoader/caches/86556f0cc6de5e562c760137d67ed2f58e13a320').convert('RGBA').save('skins/anne.png')
Image.open('/home/claude/render/skin_copixts.png').convert('RGBA').save('skins/copixts.png')
import math
L=['copixts','anne']+['s%d'%i for i in ids]
W=Image.new('RGB',(9*170,3*230),(80,84,100))
from PIL import ImageDraw; d=ImageDraw.Draw(W)
for i,n in enumerate(L):
    s=Image.open(f'skins/{n}.png'); print(n,s.size,end=' ') if s.size!=(64,64) else 0
    f=s.crop((8,8,16,16)); h=s.crop((40,8,48,16)); f=f.convert('RGBA'); f.alpha_composite(h); f=f.resize((160,160),0); W.paste(f,((i%9)*170+4,(i//9)*230+4))
    for k in range(9): d.line([((i%9)*170+4,(i//9)*230+4+k*20),((i%9)*170+164,(i//9)*230+4+k*20)],fill=(0,0,0)); d.line([((i%9)*170+4+k*20,(i//9)*230+4),((i%9)*170+4+k*20,(i//9)*230+164)],fill=(0,0,0))
    d.text(((i%9)*170+8,(i//9)*230+170),n,fill=(255,255,255))
W.save('/tmp/caras.png')
