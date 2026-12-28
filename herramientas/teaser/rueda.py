# Render completo: cada toma en su carpeta de cuadros (se puede cortar y seguir) y luego a su propio mp4
import sys,os,time,subprocess
from ver import *
FPS_V=24; W,H=1536,644
# toma: (desde, hasta) del trozo que se usa
CORTE={'t01':(0,4.0),'t02':(.2,3.4),'t03':(.25,4.95),'t04':(0,2.7),'t05':(.15,3.0),'t06a':(.35,1.45),'t06b':(.05,1.35),'t07':(0,1.3),'t08':(0,2.0),'t09':(.2,2.75),'t10':(.1,3.0),'t11':(.1,5.4),'t12':(0,3.3),'t13':(0,3.7)}
VC=['-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-r','24','-video_track_timescale','12288']
def codifica(n):
    os.makedirs('mp4',exist_ok=True); subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',f'cuadros/{n}/%04d.png','-vf','scale=1920:804:flags=lanczos,unsharp=5:5:0.35:5:5:0,vignette=PI/7,noise=alls=5:allf=t,pad=1920:1080:0:138:black',*VC,f'mp4/{n}.tmp.mp4'],check=True); os.replace(f'mp4/{n}.tmp.mp4',f'mp4/{n}.mp4')
if __name__=='__main__':
    spp=int(sys.argv[1]); D=None
    for n in sys.argv[2:]:
        a,b=CORTE[n]; N=int(round((b-a)*FPS_V)); os.makedirs(f'cuadros/{n}',exist_ok=True); fal=[i for i in range(N) if not os.path.exists(f'cuadros/{n}/{i+1:04d}.png')]
        if fal:
            if D is None: D=Rodaje(W,H,spp)
            T=prepara(TT[n]()); D.decorado(T); t0=time.time()
            for j,i in enumerate(fal):
                f=f'cuadros/{n}/{i+1:04d}'; D.cuadro(T,a+i/FPS_V,f+'.tmp.png'); os.replace(f+'.tmp.png',f+'.png')
                if j%12==0: print(n,i,N,round((time.time()-t0)/(j+1),1),flush=True)
        codifica(n); print('LISTA',n,flush=True)
