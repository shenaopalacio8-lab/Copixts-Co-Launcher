import sys; sys.argv=['x','h','/home/claude/t2/H','/home/claude/t2/FH','x.png','-','0','0','1']; import comp as C,cv2,numpy as np
F=C.lee('h1',11); F=np.clip(F,0,1)**(1/1.22); m=F.mean(2,keepdims=True); F=np.clip(m+(F-m)*1.22,0,1); F=np.clip((F-.5)*1.12+.5,0,1); F=np.roll(F,0,1)
x=np.linspace(0,1,1920)[None,:,None]; F=F*(1-.62*np.clip(1-x/.62,0,1)**.8)
M=cv2.warpAffine(F.astype('f4'),np.array([[1.04,0,330],[0,1.04,-30]],'f4'),(1920,1080),borderMode=cv2.BORDER_REPLICATE); M=M*(1-.55*np.clip(1-x/.45,0,1))
F=M.astype('f4').copy(); C.pega(F,C.letra('TIENES',150,C.BL,9,2),520,200,1.); C.pega(F,C.letra('2 VIDAS',224,C.RJ,9,0),520,390,1.); C.pega(F,C.corazon(216,1),405,690,1.,1); C.pega(F,C.corazon(216,2),640,690,1.,1); C.pega(F,C.letra('¿3 DÍAS?',150,C.BL,9,2),520,935,1.)
cv2.imwrite('/mnt/user-data/outputs/teaser2/Miniatura Teaser 2.jpg',cv2.resize((np.clip(F,0,1)*255).astype('u1'),(1280,720),interpolation=cv2.INTER_AREA),[1,93])
