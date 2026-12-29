# Color por toma, recodifica desde los cuadros y une con el sonido
import subprocess,os,sys; from montaje import *; from rueda import VC as _v; VC=[('17' if x=='14' else x) for x in _v]
GAM={'t01':'1.05','t02':'1.06','t03':'1.28','t04':'1.22','t11':'1.12+0.12*t/5','t12':'1.12','t13':'1.10+0.34*min(1\\,t/2.4)','c1':'1','c2':'1','c3':'1','fin':'1'}
def cod(n):
    N=CU(n); f=f'mp4/{n}.mp4'
    if n[0]=='n': subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=black:s=1920x1080:r=24','-frames:v',str(N),*VC,f'mp4/{n}.tmp.mp4'],check=True)
    else:
        assert len([q for q in os.listdir(f'cuadros/{n}') if q.endswith('.png') and 'tmp' not in q])==N,(n,N); g=GAM.get(n,'1.12'); t=n[0]!='t'
        vf=f"eq=gamma={g}:contrast={1.0 if t else 1.06}:saturation={1.0 if t else 1.06}:eval=frame,scale=1920:804:flags=lanczos"+("" if t else ",unsharp=5:5:0.35:5:5:0,vignette=PI/10,noise=alls=4:allf=t")
        if n=='t01': vf+=",fade=in:0:14"
        vf+=",pad=1920:1080:0:138:black"; subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',f'cuadros/{n}/%04d.png','-vf',vf,*VC,f'mp4/{n}.tmp.mp4'],check=True)
    os.replace(f'mp4/{n}.tmp.mp4',f)
if __name__=='__main__':
    for n in (sys.argv[1:] or ORD): cod(n)
    if len(sys.argv)==1 or all(os.path.exists(f'mp4/{n}.mp4') for n in ORD):
        open('lista.txt','w').write(''.join(f"file 'mp4/{n}.mp4'\n" for n in ORD)); O='/mnt/user-data/outputs/teaser/Teaser Biohazard.mp4'; subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','lista.txt','-i','mezcla.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',O],check=True); print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','csv=p=0',O],capture_output=True,text=True).stdout,TOT)
