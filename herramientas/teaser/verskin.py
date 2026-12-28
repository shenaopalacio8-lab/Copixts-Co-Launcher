import sys; from PIL import Image
def hoja(L,sal,k=6):
    W=Image.new('RGB',(len(L)*(34*k//1),33*k),(92,96,112))
    for i,(n,im) in enumerate(L):
        im=im.convert('RGBA'); slim=im.getpixel((55,20))[3]<128 or im.getpixel((54,20))[3]<128; a=3 if slim else 4
        for back in (0,1):
            o=Image.new('RGBA',(16,32)); f=[((8,8,8,8),(4,0)),((20,20,8,12),(4,8)),((44,20,a,12),(4-a,8)),((36,52,a,12),(12,8)),((4,20,4,12),(4,20)),((20,52,4,12),(8,20))] if not back else [((24,8,8,8),(4,0)),((32,20,8,12),(4,8)),((44+4+a,20,a,12),(12,8)),((36+4+a,52,a,12),(4-a,8)),((12,20,4,12),(8,20)),((28,52,4,12),(4,20))]
            f+= [((x+32,y,w,h),p) if y==8 else ((x,y+16,w,h),p) if y==20 else ((x+16,y,w,h),p) for (x,y,w,h),p in f]
            for (x,y,w,h),p in f: o.alpha_composite(im.crop((x,y,x+w,y+h)),p)
            o=o.resize((16*k,32*k),0); W.paste(o,(i*34*k+back*17*k,0),o)
    W.save(sal)
if __name__=='__main__': hoja([(f,Image.open(f)) for f in sys.argv[2:]],sys.argv[1])
