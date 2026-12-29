# Une la versión vertical: 1080x1920, sin el negro del comienzo
import subprocess,os,sys; from montaje import *
GAM={'t01':'1.05','t02':'1.10','t03':'1.28','t04':'1.28','t05':'1.20','t11':'1.14+0.12*t/5','t12':'1.15','t13':'1.12+0.34*min(1\\,t/2.4)'}; VC=['-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-r','24','-video_track_timescale','12288']; O='/mnt/user-data/outputs/teaser/Teaser Biohazard vertical.mp4'
os.makedirs('mp4_v',exist_ok=True); X=[n for n in ORD if n!='n0']
for n in X:
    N=CU(n); f=f'mp4_v/{n}.mp4'
    if n[0]=='n': subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=black:s=1080x1920:r=24','-frames:v',str(N),*VC,f],check=True); continue
    assert len([q for q in os.listdir(f'cuadros_v/{n}') if 'tmp' not in q])==N,n; t=n[0]!='t'; vf=f"eq=gamma={GAM.get(n,'1' if t else '1.14')}:contrast={1.0 if t else 1.06}:saturation={1.0 if t else 1.06}:eval=frame,scale=1080:1920:flags=lanczos"+('' if t else ',unsharp=5:5:0.45:5:5:0,vignette=PI/12,noise=alls=3:allf=t'); subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',f'cuadros_v/{n}/%04d.png','-vf',vf,*VC,f],check=True)
open('lista_v.txt','w').write(''.join(f"file 'mp4_v/{n}.mp4'\n" for n in X)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','lista_v.txt','-ss',str(T0['t01']),'-i','mezcla_musica.wav','-map','0:v','-map','1:a','-c:v','copy','-af','afade=in:d=0.12','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',O],check=True); print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size:stream=width,height,nb_frames','-of','csv=p=0',O],capture_output=True,text=True).stdout)
