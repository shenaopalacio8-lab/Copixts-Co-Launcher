import moderngl,numpy as np,math,time
from skins1 import ARR,IDX
import rig,mundo
VS_W='''#version 330
in vec3 p; in vec3 n; in vec2 uv; in float c; in float ao; in float e; uniform mat4 VP,MOD; uniform vec3 eye; out vec3 wp,wn,rp; centroid out vec2 vuv; flat out float lay; out float vao; flat out float em;
void main(){ vec4 w=MOD*vec4(p,1); wp=w.xyz; rp=wp-eye; wn=mat3(MOD)*n; vuv=uv; lay=c; vao=ao; em=e; gl_Position=VP*w; }'''
VS_A='''#version 330
in vec3 p; in vec3 n; in vec2 uv; in vec3 b; uniform mat4 VP; uniform sampler2D HU; uniform int base; uniform vec3 eye; out vec3 wp,wn,rp; centroid out vec2 vuv; flat out float lay; out float vao; flat out float em;
mat4 H(int i){ int x=i*3; int y=gl_InstanceID+base; vec4 a=texelFetch(HU,ivec2(x,y),0),c=texelFetch(HU,ivec2(x+1,y),0),d=texelFetch(HU,ivec2(x+2,y),0); return transpose(mat4(a,c,d,vec4(0,0,0,1))); }
void main(){ mat4 m=H(int(b.x))*(1-b.z)+H(int(b.y))*b.z; vec4 w=m*vec4(p,1); wp=w.xyz; rp=wp-eye; wn=mat3(m)*n; vuv=uv; lay=texelFetch(HU,ivec2(51,gl_InstanceID+base),0).x; vao=1; em=texelFetch(HU,ivec2(51,gl_InstanceID+base),0).y; gl_Position=VP*w; }'''
FS='''#version 330
in vec3 wp,wn,rp; centroid in vec2 vuv; flat in float lay; in float vao; flat in float em; uniform sampler2DArray T; uniform int modo; uniform sampler2DShadow SH; uniform mat4 SVP; uniform vec3 KD,KC,AU,AD,eye,FC,RC; uniform float FD,SHON,GEM,tiempo,LAMP,HF;
uniform int NL; uniform vec4 LP[18]; uniform vec3 LC[18]; uniform vec4 LD[18]; layout(location=0) out vec4 o;
void main(){ vec4 t=texture(T,vec3(vuv,lay)); if(modo==1&&t.a<.5) discard; vec3 al=pow(t.rgb,vec3(2.2)); vec3 N=normalize(wn); if(modo==1){ N=normalize(cross(dFdx(rp),dFdy(rp))); if(dot(N,eye-wp)<0.) N=-N; } vec3 V=normalize(eye-wp);
 if(modo==3){ // agua por pixeles
   vec2 g=floor(wp.xz*4.)/4.; float h=sin(g.x*.9+tiempo*1.3)*.5+sin(g.y*1.3-tiempo)*.5+sin((g.x+g.y)*2.1+tiempo*2.)*.35+sin(g.x*3.7-g.y*2.9+tiempo*1.7)*.3; float fd=exp(-length(eye-wp)*.012); N=normalize(vec3(cos(g.x*2.3+tiempo)*.12*fd,1,cos(g.y*2.7-tiempo)*.12*fd)); al=mix(vec3(.004,.018,.05),vec3(.015,.05,.10),h*.4*fd+.5); }
 float ao=vao; vec3 L=mix(AD,AU,N.y*.5+.5)*ao*ao; float s=1.;
 if(SHON>.5){ vec4 q=SVP*vec4(wp+N*.03,1); vec3 u=q.xyz*.5+.5; if(all(greaterThan(u.xy,vec2(0)))&&all(lessThan(u.xy,vec2(1)))){ s=0.; vec2 px=vec2(1./2048.); s+=texture(SH,vec3(u.xy+px*vec2(-.8,-.4),u.z-.0012)); s+=texture(SH,vec3(u.xy+px*vec2(.8,.4),u.z-.0012)); s+=texture(SH,vec3(u.xy+px*vec2(-.4,.8),u.z-.0012)); s+=texture(SH,vec3(u.xy+px*vec2(.4,-.8),u.z-.0012)); s*=.25; } }
 L+=KC*max(dot(N,KD),0.)*s*mix(.6,1.,ao);
 vec3 H=normalize(KD+V); vec3 sp=KC*s*pow(max(dot(N,H),0.),modo==3?90.:22.)*(modo==3?3.5:.07);
 for(int i=0;i<NL;i++){ vec3 d=LP[i].xyz-wp; float r=length(d); float a=1.-r/LP[i].w; if(a<=0.) continue; d/=r; float f=a*a/(1.+r*r*.35); if(LD[i].w>-1.){ float k=dot(-d,LD[i].xyz); f*=smoothstep(LD[i].w,LD[i].w+.12,k);} float nl=dot(N,d); L+=LC[i]*f*max(nl*.75+.25,0.)*mix(.7,1.,ao); }
 float fr=pow(1.-max(dot(N,V),0.),3.); vec3 c=al*L+sp; if(modo==1) c+=RC*fr*(al+.05);
 if(modo==1&&t.a>.95&&t.a<.995) c+=al*5.; if(modo==1&&em>0.) c=mix(c,vec3(1.,.05,.03),em);
 if(modo==0||modo==2) c+=al*em*LAMP; float A=1.;
 if(modo==2){ A=t.a*.5+fr*.35; c=c*A+vec3(1.,.72,.38)*GEM; A=min(1.,A+GEM*.7); }
 float D=length(eye-wp); float F=1.-exp(-pow(D*FD,1.35)); if(HF>0.) F=max(F,1.-smoothstep(0.,1.,(wp.y+HF*1.)/HF)); c=mix(c,FC*(modo==2?A:1.),F); o=vec4(c,A); }'''
VS_Q='''#version 330
in vec2 p; out vec2 u; void main(){u=p*.5+.5; gl_Position=vec4(p,.99999,1);}'''
FS_SKY='''#version 330
in vec2 u; uniform mat4 IVP; uniform vec3 eye,ZC,HC,MD,MC; uniform float ST,tiempo,MS; layout(location=0) out vec4 o;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
void main(){ vec4 a=IVP*vec4(u*2-1,1,1); vec3 d=normalize(a.xyz/a.w-eye); float t=clamp(d.y,0.,1.); vec3 c=mix(HC,ZC,pow(t,.45)); if(d.y<0.) c=mix(HC,HC*.35,min(1.,-d.y*3.));
 vec3 ad=abs(d); vec2 q; float f; if(ad.y>ad.x&&ad.y>ad.z){q=d.xz/ad.y;f=1.;}else if(ad.x>ad.z){q=d.yz/ad.x;f=2.;}else{q=d.xy/ad.z;f=3.;} vec2 g=q*70.; vec2 id=floor(g); float r=h(id+f*37.); vec2 l=fract(g)-.5; float s=step(.955,r)*step(max(abs(l.x),abs(l.y)),.07+.09*h(id+9.)); c+=ST*s*vec3(.8,.9,1.)*(.35+.65*h(id+3.))*(.75+.25*sin(tiempo*3.+r*400.))*smoothstep(-.02,.25,d.y);
 vec3 U=normalize(cross(vec3(0,1,0),MD)),W=cross(MD,U); float z=dot(d,MD); if(z>0.){ vec2 m=vec2(dot(d,U),dot(d,W))/z/MS; float k=max(abs(m.x),abs(m.y)); c+=MC*.10*exp(-k*.55); if(k<1.){ vec2 px=floor((m*.5+.5)*8.); float cr=h(px+3.)>.72?.72:1.; c=MC*cr; } }
 o=vec4(c,1); }'''
VS_P='''#version 330
in vec4 a; in vec4 c; in vec3 q; uniform mat4 VP; uniform vec3 X,Y; out vec4 col; void main(){ float s=sin(q.z),k=cos(q.z); vec2 r=vec2(q.x*k-q.y*s,q.x*s+q.y*k)*a.w; col=c; gl_Position=VP*vec4(a.xyz+X*r.x+Y*r.y,1);} '''
FS_P='''#version 330
in vec4 col; layout(location=0) out vec4 o; void main(){o=col;}'''
FS_AO='''#version 330
in vec2 u; uniform sampler2D D; uniform mat4 IP; uniform vec2 S; uniform float fy; out float o;
vec3 V(vec2 q){ float z=textureLod(D,q,0.).x; vec4 p=IP*vec4(q*2-1,z*2-1,1); return p.xyz/p.w; }
float h(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){ vec3 p=V(u); if(-p.z>90.){o=1.;return;} vec3 dx=V(u+vec2(1./S.x,0))-p,dy=V(u+vec2(0,1./S.y))-p,dx2=p-V(u-vec2(1./S.x,0)),dy2=p-V(u-vec2(0,1./S.y)); if(abs(dx2.z)<abs(dx.z))dx=dx2; if(abs(dy2.z)<abs(dy.z))dy=dy2; vec3 n=normalize(cross(dx,dy)); float R=.42; float r=R*fy/-p.z*.5; float a=h(gl_FragCoord.xy)*6.283; float s=0.; for(int i=0;i<10;i++){ float k=(float(i)+.6)/10.; float b=a+float(i)*2.4; vec2 q=u+vec2(cos(b)*S.y/S.x,sin(b))*r*k; vec3 d=V(q)-p; float l=length(d); s+=max(0.,dot(n,d)/max(l,1e-4)-.12)*smoothstep(R*1.6,R*.4,l);} o=clamp(1.-s*.17*1.5,0.,1.); }'''
FS_B='''#version 330
in vec2 u; uniform sampler2D A; uniform vec2 d; uniform float um; out vec4 o; void main(){ vec4 c=texture(A,u)*.227; c+=(texture(A,u+d*1.385)+texture(A,u-d*1.385))*.316; c+=(texture(A,u+d*3.23)+texture(A,u-d*3.23))*.0703; if(um>0.){ c=min(c,vec4(6.)); float l=max(c.r,max(c.g,c.b)); c*=smoothstep(um,um*2.2,l);} o=c; }'''
FS_F='''#version 330
in vec2 u; uniform sampler2D C,O,B1,B2,B3; uniform float EXP,VIG,FADE,GR,t,CA,BL,SAT,ABR; uniform vec3 TI,FL,SOM; out vec4 o;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+t)*43758.5453);}
void main(){ vec2 q=u-.5; vec3 c; float k=CA*dot(q,q); c.r=texture(C,u+q*k).r; c.g=texture(C,u).g; c.b=texture(C,u-q*k).b; float ao=(texture(O,u).r+texture(O,u+vec2(.0012,.0006)).r+texture(O,u+vec2(-.0006,.0018)).r+texture(O,u+vec2(-.0009,-.0014)).r)*.25; c*=mix(1.,ao,.9);
 c+=(texture(B1,u).rgb*.5+texture(B2,u).rgb*.6+texture(B3,u).rgb*.7)*BL; c+=FL; c*=EXP*TI; c+=SOM*.02; vec3 x=c; c=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,SAT); c*=1.-VIG*smoothstep(.25,.95,length(q*vec2(1.15,1.))*1.35); c+=(h(floor(u*vec2(960,540)))-.5)*GR; c*=FADE; float bar=(1.-ABR)*.5; if(u.y<bar||u.y>1.-bar) c=vec3(0); o=vec4(c,1); }'''
def persp(fy,asp,n,f):
    t=1/math.tan(fy/2); return np.array([[t/asp,0,0,0],[0,t,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]])
def mira(e,c,roll=0):
    e,c=np.array(e,float),np.array(c,float); f=c-e; f/=np.linalg.norm(f); s=np.cross(f,(0,1,0)); s/=np.linalg.norm(s); u=np.cross(s,f)
    if roll: cr,sr=math.cos(roll),math.sin(roll); s,u=s*cr+u*sr,u*cr-s*sr
    m=np.eye(4); m[0,:3]=s; m[1,:3]=u; m[2,:3]=-f; m[:3,3]=-m[:3,:3]@e; return m
def orto(r,n,f): return np.array([[1/r,0,0,0],[0,1/r,0,0],[0,0,-2/(f-n),-(f+n)/(f-n)],[0,0,0,1]])
b4=lambda m:np.asarray(m,'f4').T.tobytes()
class Motor:
    def __init__(s,W=1920,H=1080):
        s.W,s.H=W,H; c=s.c=moderngl.create_context(standalone=True,backend='egl'); P=c.program
        s.pw=P(VS_W,FS); s.pa=P(VS_A,FS); s.sky=P(VS_Q,FS_SKY); s.pp=P(VS_P,FS_P); s.pao=P(VS_Q,FS_AO); s.pb=P(VS_Q,FS_B); s.pf=P(VS_Q,FS_F)
        FSh='#version 330\ncentroid in vec2 vuv; flat in float lay; uniform sampler2DArray T; uniform int modo; void main(){ if(modo==1&&texture(T,vec3(vuv,lay)).a<.5) discard; }'
        s.sw=P(VS_W,FSh); s.sa=P(VS_A,FSh)
        s.ms=c.framebuffer([c.renderbuffer((W,H),4,samples=4,dtype='f2')],c.depth_renderbuffer((W,H),samples=4))
        s.col=c.texture((W,H),4,dtype='f2'); s.dep=c.depth_texture((W,H)); s.dep.compare_func=''; s.dep.filter=(moderngl.NEAREST,)*2; s.rs=c.framebuffer([s.col],s.dep)
        s.sh=c.depth_texture((2048,2048)); s.sh.compare_func='<='; s.sh.filter=(moderngl.LINEAR,)*2; s.fsh=c.framebuffer(depth_attachment=s.sh)
        def T(w,h,n=4,d='f2'): t=c.texture((w,h),n,dtype=d); t.repeat_x=t.repeat_y=False; return t,c.framebuffer([t])
        s.ao=T(W//2,H//2,1,'f1'); s.bl=[(T(W//k,H//k),T(W//k,H//k)) for k in(4,8,24)]; s.fin=c.framebuffer([c.texture((W,H),3)])
        q=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4')); s.q={p:c.vertex_array(p,[(q,'2f','p')]) for p in(s.sky,s.pao,s.pb,s.pf)}
        s.sk=c.texture_array((64,64,len(ARR)),4,ARR.tobytes()); s.sk.filter=(moderngl.NEAREST,)*2
        s.actv=[]
        for d in(False,True):
            V,I=rig.malla(d); vb=c.buffer(V.tobytes()); ib=c.buffer(I.tobytes()); f=[(vb,'3f 3f 2f 3f','p','n','uv','b')]; s.actv.append((c.vertex_array(s.pa,f,ib),c.vertex_array(s.sa,[(vb,'3f 12x 2f 3f','p','uv','b')],ib)))
        s.hu=c.texture((52,160),4,dtype='f4'); s.hu.filter=(moderngl.NEAREST,)*2; s.TX=None
        s.pbuf=c.buffer(reserve=1<<23,dynamic=True); s.pv=c.vertex_array(s.pp,[(s.pbuf,'4f 4f 3f','a','c','q')])
    def texturas(s):
        n=len(mundo.TEX); a=np.stack([mundo.tex(t) for t in mundo.TEX]); s.TX=s.c.texture_array((16,16,n),4,a.tobytes()); s.TX.build_mipmaps(); s.TX.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.NEAREST)
    def malla(s,arr):
        if len(arr)==0: return None
        b=s.c.buffer(arr.astype('f4').tobytes()); return s.c.vertex_array(s.pw,[(b,'3f 3f 2f 1f 1f 1f','p','n','uv','c','ao','e')]),s.c.vertex_array(s.sw,[(b,'3f 12x 2f 1f 8x','p','uv','c')])
    def set(s,p,**k):
        for n,v in k.items():
            if n in p: 
                if isinstance(v,(bytes,)): p[n].write(v)
                else: p[n].value=v
    def cuadro(s,e):
        c=s.c; W,H=s.W,s.H; ey,tg,fov,roll=e['cam']; Vw=mira(ey,tg,math.radians(roll)); Pr=persp(math.radians(fov),W/H,.04,e.get('lejos',900)); VP=Pr@Vw
        act=sorted(e['actores'],key=lambda a:a[2]); nN=sum(1 for a in act if not a[2])
        if act:
            h=np.zeros((160,52,4),'f4')
            for i,(A,k,d,g) in enumerate(act): h[i,:51]=np.asarray(A)[:,:3,:].reshape(51,4); h[i,51,:2]=(k,g)
            s.hu.write(h.tobytes())
        kd,kc,cen,rad=e['luz']; kd=np.array(kd,float); kd/=np.linalg.norm(kd); cen=np.array(cen,float)
        up=mira(cen+kd*rad*2.5,cen+np.array([1e-3,0,1e-3])); SVP=orto(rad,.1,rad*5)@up; s.TX.use(0); s.sk.use(1); s.hu.use(2); s.sh.use(3)
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); s.fsh.use(); s.fsh.clear(depth=1.)
        son=e.get('sombra',1)
        def actores(i,pr):
            s.set(pr,HU=2,modo=1)
            if nN: s.set(pr,base=0); s.actv[0][i].render(instances=nN)
            if len(act)>nN: s.set(pr,base=nN); s.actv[1][i].render(instances=len(act)-nN)
        if son:
            s.set(s.sw,VP=b4(SVP),T=0,modo=0)
            for m,mod in e['mundos']+e['props']:
                if m and not (len(m)>2): s.set(s.sw,MOD=b4(mod)); m[1].render()
            s.set(s.sa,VP=b4(SVP),T=1); 
            if act: actores(1,s.sa)
        s.ms.use(); s.ms.clear(0,0,0,1,depth=1.); IVP=np.linalg.inv(VP); sk=e['cielo']
        c.disable(moderngl.DEPTH_TEST); s.set(s.sky,IVP=b4(IVP),eye=tuple(ey),tiempo=e['t'],**sk); s.q[s.sky].render(moderngl.TRIANGLE_STRIP); c.enable(moderngl.DEPTH_TEST)
        L=e['luces'][:18]; LP=np.zeros((18,4),'f4'); LC=np.zeros((18,3),'f4'); LD=np.full((18,4),-2,'f4')
        for i,l in enumerate(L): LP[i]=(*l[0],l[2]); LC[i]=l[1]; LD[i]=l[3] if len(l)>3 else (0,0,0,-2)
        com=dict(VP=b4(VP),SVP=b4(SVP),KD=tuple(kd),KC=tuple(kc),AU=e['amb'][0],AD=e['amb'][1],eye=tuple(ey),FC=e['niebla'][0],FD=e['niebla'][1],SHON=float(bool(son)),RC=e.get('borde',(0,0,0)),NL=len(L),LP=LP.tobytes(),LC=LC.tobytes(),LD=LD.tobytes(),SH=3,GEM=e.get('gem',0.),LAMP=e.get('lamp',1.),tiempo=e['t'],HF=0.)
        s.set(s.pw,T=0,modo=0,**com)
        for m,mod in e['mundos']+e['props']:
            if m: s.set(s.pw,MOD=b4(mod)); m[0].render()
        if e.get('agua'): s.set(s.pw,modo=3,MOD=b4(e['agua'][1])); e['agua'][0][0].render()
        s.set(s.pa,T=1,**com)
        if act: actores(0,s.pa)
        c.enable(moderngl.BLEND); c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA); s.ms.depth_mask=False
        s.set(s.pw,modo=2)
        for m,mod in e.get('vidrios',[]):
            if m: s.set(s.pw,MOD=b4(mod)); m[0].render()
        pt=e.get('part')
        if pt is not None and len(pt):       # x y z tam r g b a rot
            d=((pt[:,:3]-np.array(ey))**2).sum(1); pt=pt[np.argsort(-d)]; q=np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,-.5],[.5,.5],[-.5,.5]],'f4'); n=len(pt)
            v=np.zeros((n,6,11),'f4'); v[:,:,:4]=pt[:,None,:4]; v[:,:,4:7]=(pt[:,4:7]*np.minimum(1,pt[:,7:8]+pt[:,9:10]))[:,None]; v[:,:,7]=pt[:,7:8]; v[:,:,8:10]=q; v[:,:,10]=pt[:,8:9]
            v=v[:min(n,30000)]; s.pbuf.orphan(); s.pbuf.write(v.tobytes()); s.set(s.pp,VP=b4(VP),X=tuple(Vw[0,:3]),Y=tuple(Vw[1,:3])); s.pv.render(vertices=len(v)*6)
        s.ms.depth_mask=True; c.disable(moderngl.BLEND); c.copy_framebuffer(s.rs,s.ms); c.disable(moderngl.DEPTH_TEST)
        s.dep.use(4); s.col.use(5); s.ao[1].use(); s.set(s.pao,D=4,IP=b4(np.linalg.inv(Pr)),S=(W/2,H/2),fy=1/math.tan(math.radians(fov)/2)); s.q[s.pao].render(moderngl.TRIANGLE_STRIP)
        src=s.col
        for i,((a,fa),(b,fb)) in enumerate(s.bl):
            src.use(6); fa.use(); s.set(s.pb,A=6,d=(1./a.width,0.),um=e.get('umbral',.9) if i==0 else 0.); s.q[s.pb].render(moderngl.TRIANGLE_STRIP)
            a.use(6); fb.use(); s.set(s.pb,d=(0.,1./a.height),um=0.); s.q[s.pb].render(moderngl.TRIANGLE_STRIP); src=b
        s.ao[0].use(7); [s.bl[i][1][0].use(8+i) for i in range(3)]; s.fin.use(); po=dict(EXP=1.,VIG=.55,FADE=1.,GR=.035,CA=.006,BL=.5,SAT=1.08,ABR=.8,TI=(1.,1.,1.),FL=(0.,0.,0.),SOM=(0.,0.,0.)); po.update(e.get('post',{}))
        s.set(s.pf,C=5,O=7,B1=8,B2=9,B3=10,t=float(e['t']%7),**po); s.q[s.pf].render(moderngl.TRIANGLE_STRIP)
        return np.frombuffer(s.fin.read(components=3,alignment=1),'u1').reshape(H,W,3)[::-1]
