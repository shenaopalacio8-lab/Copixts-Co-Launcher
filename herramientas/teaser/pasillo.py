# Pasillo de un supermercado/almacén abandonado (decorado propio con las mismas texturas de la ciudad)
import ciudad,numpy as np,random
def _c(V,L,o): 
    c=ciudad.Ciudad.__new__(ciudad.Ciudad); c.V=V;c.L=L;c.o=o;c.T={};c.im=[];c.quads=[];c.uvt=[]; return c
_m=None
def pasillo():
    global _m
    if _m: return _m
    L=[('minecraft:air',''),('m:smooth_stone',''),('m:stone_bricks',''),('m:gray_concrete',''),('m:spruce_planks',''),('m:barrel',''),('m:iron_bars','west=true,east=true'),('m:spruce_slab','type=top'),('m:red_concrete',''),('m:light_gray_concrete',''),('m:oak_planks',''),('m:cyan_terracotta',''),('m:spruce_trapdoor','half=bottom'),('m:deepslate_tiles',''),('m:gravel',''),('m:chain',''),('m:yellow_concrete',''),('m:white_wool','')]
    H,D,A=6,24,9; V=np.zeros((H,D,A),int); r=random.Random(4); V[0]=1                                   # x -4..4  y -1..4  z -4..19
    for z in range(D):
        for x in range(A):
            if r.random()<.18: V[0,z,x]=13
            V[4,z,x]=3 if not(3<z%7<6 and x in(3,4)) else 0; V[5,z,x]=13
        for x in(0,A-1):
            for y in(1,2,3): V[y,z,x]=2 if r.random()<.75 else 11
        for x in(1,A-2):                                       # estanterías
            if z%8==7: V[1:4,z,x]=3; continue
            V[1,z,x]=r.choice([5,5,10,0,17,7]); V[2,z,x]=r.choice([7,7,8,16,9,0]); V[3,z,x]=r.choice([7,0,0,5])
    V[1:4,D-1]=2; V[1,9,2]=12; V[1,13,6]=14
    for z,x in((3,3),(10,5),(17,4)): V[3,z,x]=15
    # x=2 y x=6 quedan libres salvo escombros; el pasillo mide 5 de ancho
    Q,U,I=_c(V,L,(-4,-1,-4)).malla(); Q=Q-np.array((.5,0,0),'f4'); _m=(Q,U,I); return _m
