# rueda2.py h|v ancho spp paso carpeta escenas...
from prueba import *; from plan import *
if __name__=='__main__':
    v=sys.argv[1]=='v'; W,spp,paso,C=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),'/home/claude/t2/'+sys.argv[5]; D=Rodaje(W,(W*16//9 if v else W*9//16)//2*2,spp)
    for n in sys.argv[6:]:
        os.makedirs(f'{C}/{n}',exist_ok=True); F=[i for i in range(0,CUA[n],paso) if not os.path.exists(f'{C}/{n}/{i+1:04d}.png')]
        if not F: print('ya',n,flush=True); continue
        T=monta(n,v); D.decorado(T); t0=time.time()
        for j,i in enumerate(F):
            f=f'{C}/{n}/{i+1:04d}'; D.cuadro(T,ENT[n]+i/24,f+'.tmp.png'); os.replace(f+'.tmp.png',f+'.png')
            if j%12==11: print(n,i,CUA[n],round((time.time()-t0)/(j+1),1),flush=True)
        print('LISTA',n,flush=True)
