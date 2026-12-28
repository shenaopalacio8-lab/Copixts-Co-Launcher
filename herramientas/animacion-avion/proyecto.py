# Proyecto .blend: decorados, 37 tomas, personajes con esqueleto, cámara, luces, objetos y sonido
import bpy,sys,os,json,math,numpy as np,time
sys.argv=['x']; import pickle; D,TX,OBJ=pickle.load(open('deco.pkl','rb')); import mundo; mundo.TEX.update(TX); mundo.BASE['nube']=(214,222,236)
import guion1 as G,guion2,anim,rig,skins1; from mathutils import Matrix
OUT=sys.argv[1] if len(sys.argv)>1 else 'Animacion_avion_Biohazard.blend'
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=30; S.render.resolution_x,S.render.resolution_y=1920,1080
C4=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]]); Ci=np.linalg.inv(C4); C3=C4[:3,:3]
def col(n,p=None): c=bpy.data.collections.new(n); (p or S.collection).children.link(c); return c
cD,cP,cO,cL,cC,cPas=[col(n) for n in('Decorados','Personajes','Objetos','Luces','Camara','Pasajeros')]
def imagen(n,a):
    h,w=a.shape[:2]; im=bpy.data.images.new(n,w,h,alpha=True); im.pixels.foreach_set((a[::-1].astype('f4')/255).ravel()); im.pack(); return im
MT={}
def material(n):
    if n in MT: return MT[n]
    m=bpy.data.materials.new(n); 
    try: m.use_nodes=True
    except Exception: pass
    N=m.node_tree.nodes; Lk=m.node_tree.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); t=N.new('ShaderNodeTexImage'); t.interpolation='Closest'; t.image=imagen('tex_'+n,mundo.tex(n)); Lk.new(t.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9
    if n in mundo.VIDRIO: b.inputs['Alpha'].default_value=.3; m.surface_render_method='BLENDED'
    if mundo.LUZ.get(n): Lk.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=2.2
    MT[n]=m; return m
INV={v:k for k,v in mundo.TEX.items()}
def malla(n,a):
    P=a[:,:3]@C3.T; tri=len(a)//3; me=bpy.data.meshes.new(n); 
    # vuelve a caras de 4 (cada 6 vértices son un cuadrado)
    q=a.reshape(-1,6,11); d=np.array([0,1,2,5]); V=(q[:,d,:3].reshape(-1,3)@C3.T).astype('f4'); nq=len(q); me.vertices.add(nq*4); me.vertices.foreach_set('co',V.ravel()); me.loops.add(nq*4); me.loops.foreach_set('vertex_index',np.arange(nq*4)); me.polygons.add(nq); me.polygons.foreach_set('loop_start',np.arange(nq)*4)
    uv=me.uv_layers.new(name='UV'); u=q[:,d,6:8].reshape(-1,2).copy(); u[:,1]=1-u[:,1]; uv.data.foreach_set('uv',u.astype('f4').ravel()); cap=q[:,0,8].astype(int); us=sorted(set(cap)); 
    for c in us: me.materials.append(material(INV[c]))
    me.polygons.foreach_set('material_index',np.searchsorted(us,cap)); me.update(); me.validate(); return me
ME={k:malla(k,v) for k,v in {**{k:v for k,v in D.items() if hasattr(v,'shape') and v.ndim==2 and v.shape[1]==11},**OBJ}.items()}
# ---- animación rápida ----
class Accion:
    def __init__(s,ob,tipo='OBJECT'):
        s.ob=ob; ad=ob.animation_data_create(); s.a=bpy.data.actions.new(ob.name); s.sl=s.a.slots.new(tipo,ob.name); st=s.a.layers.new('Capa').strips.new(type='KEYFRAME'); s.cb=st.channelbag(s.sl,ensure=True); s.ad=ad; ad.action=s.a
        if ad.action_slot is None: ad.action_slot=s.sl
    def curva(s,ruta,i,fr,v,cte=False,grupo=''):
        v=np.asarray(v,'f8'); fr=np.asarray(fr,'f8')
        if np.ptp(v)<1e-5: fr,v=fr[:1],v[:1]
        f=s.cb.fcurves.new(ruta,index=i); f.keyframe_points.add(len(fr)); f.keyframe_points.foreach_set('co',np.stack([fr,v],1).ravel()); f.keyframe_points.foreach_set('interpolation',np.full(len(fr),0 if cte else 1,'i4')); f.update(); return f
def visible(ac,a,b):
    for r in('hide_render','hide_viewport'): ac.curva(r,0,[0,a,b],[1,0,1],True)
def quat(M):
    q=np.array([list(Matrix(m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0)).to_quaternion()) for m in M]); 
    for i in range(1,len(q)): 
        if (q[i]@q[i-1])<0: q[i]*=-1
    return q
def a_blender(M): return C4@np.asarray(M)@Ci
# ---- personajes ----
PAD={'torso':'pelvis','cabeza':'torso','bdS':'torso','bdI':'bdS','biS':'torso','biI':'biS','pdS':'pelvis','pdI':'pdS','piS':'pelvis','piI':'piS','cin':'pelvis','cdo':'bdS','cio':'biS','rdo':'pdS','rio':'piS'}
ORDH=['pelvis','torso','cabeza','bdS','bdI','biS','biI','pdS','pdI','piS','piI','cin','cdo','cio','rdo','rio']; JR={'cin':'torso','cdo':'bdI','cio':'biI','rdo':'pdI','rio':'piI'}; MS={}
def matskin(n):
    if n in MS: return MS[n]
    at=np.concatenate([skins1.T[n+x] for x in('',':c',':b',':z')],0); m=bpy.data.materials.new('skin_'+n); 
    try: m.use_nodes=True
    except Exception: pass
    N=m.node_tree.nodes; L=m.node_tree.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); t=N.new('ShaderNodeTexImage'); t.interpolation='Closest'; t.image=imagen('skin_'+n,at); u=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); at_=N.new('ShaderNodeAttribute'); at_.attribute_type='OBJECT'; at_.attribute_name='cara'; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=-.25; mu.inputs[2].default_value=0; cx=N.new('ShaderNodeCombineXYZ')
    L.new(at_.outputs['Fac'],mu.inputs[0]); L.new(mu.outputs[0],cx.inputs['Y']); L.new(cx.outputs[0],mp.inputs['Location']); L.new(u.outputs['UV'],mp.inputs['Vector']); L.new(mp.outputs[0],t.inputs['Vector']); L.new(t.outputs['Color'],b.inputs['Base Color']); L.new(t.outputs['Alpha'],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.85; MS[n]=m; return m
MP={}
def cuerpo(n):
    if n in MP: return MP[n]
    V,I=rig.malla(n=='anne'); nq=len(V)//4; me=bpy.data.meshes.new('cuerpo_'+n); me.vertices.add(len(V)); me.vertices.foreach_set('co',(V[:,:3]@C3.T).astype('f4').ravel()); me.loops.add(len(V)); me.loops.foreach_set('vertex_index',np.arange(len(V))); me.polygons.add(nq); me.polygons.foreach_set('loop_start',np.arange(nq)*4); uv=me.uv_layers.new(name='UV'); u=V[:,6:8].copy(); u[:,1]=.75+.25*(1-u[:,1]); uv.data.foreach_set('uv',u.ravel()); me.materials.append(matskin(n)); me.update(); me.validate(); MP[n]=(me,V); return MP[n]
ARM=None
def armadura():
    global ARM
    a=bpy.data.armatures.new('Esqueleto'); o=bpy.data.objects.new('tmp',a); S.collection.objects.link(o); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT')
    for h in ORDH:
        b=a.edit_bones.new(h); j=C3@(np.array(rig.J[JR.get(h,h)],float)*rig.PX); l=C3@np.array((0,(5 if h in('pelvis','torso') else 7 if h=='cabeza' else 1.5 if h=='cin' else -1.5 if h in JR else -5.6),0.))*rig.PX; b.head=j; b.tail=j+l
        if h in PAD: b.parent=a.edit_bones[PAD[h]]
    bpy.ops.object.mode_set(mode='OBJECT'); a.display_type='STICK'; RS={h:np.array(a.bones[h].matrix_local) for h in ORDH}; bpy.data.objects.remove(o); ARM=(a,RS)
armadura(); VAR=['',':c',':b',':z']
def mat(a,t):
    x=t*30; i=int(x+1e-6); f=x-i; p=np.asarray(a.R[min(i,a.n-1)][0])
    return p if f<.02 else p*(1-f)+np.asarray(a.R[min(i+1,a.n-1)][0])*f
FIJ={}; FIJR={}
def estatua(act,f0,N):
    """pasajero dormido del fondo: una malla ya posada, la misma en todas las tomas (así el proyecto va ligero)"""
    k=act.clave; FIJR.setdefault(k,[]).append((f0,f0+N))
    if k in FIJ: return
    base=act.skins[0][1].split(':')[0]; me,V=cuerpo(base); A=np.asarray(act.R[0][0]); b=V[:,8].astype(int); Q=np.einsum('nij,nj->ni',A[b][:,:3,:],np.c_[V[:,:3],np.ones(len(V))]); m=me.copy(); m.vertices.foreach_set('co',(Q@C3.T).astype('f4').ravel()); m.update(); o=bpy.data.objects.new('pasajero_%s_%d_%d'%k,m); cPas.objects.link(o); o['cara']=float(VAR.index(act.skins[0][1][len(base):])); FIJ[k]=o
def personaje(n,act,f0,N,cl,num,tw=lambda t:t):
    base=act.skins[0][1].split(':')[0]; me,V=cuerpo(base); a,RS=ARM; ob=bpy.data.objects.new(f'{n}_{num:02d}_{base}',a); cl.objects.link(ob); mo=bpy.data.objects.new(ob.name+'_cuerpo',me); cl.objects.link(mo); mo.parent=ob
    inv={v:k for k,v in rig.B.items()}
    for h in ORDH: mo.vertex_groups.new(name=h)
    gi={h:i for i,h in enumerate(ORDH)}
    for hb in range(1,rig.NB):
        for c,w in ((8,V[:,10]),(9,1-V[:,10])):
            k=np.nonzero((V[:,c]==hb)&(w>.001))[0]
            for val in np.unique(np.round(w[k],3)): mo.vertex_groups[gi[inv[hb]]].add([int(x) for x in k[np.abs(w[k]-val)<.0006]],float(val),'ADD')
    md=mo.modifiers.new('Esqueleto','ARMATURE'); md.object=ob
    st=10 if getattr(act,'fondo',0) else 2; ix=sorted(set(list(range(0,N,st))+[N-1])); fr=[f0+i for i in ix]; W={h:np.stack([a_blender(mat(act,tw(i/30))[rig.B[h]]) for i in ix]) for h in ORDH}; bpy.context.view_layer.update(); ac=Accion(ob); visible(ac,f0,f0+N); am=Accion(mo); visible(am,f0,f0+N)
    for h in ORDH:
        R=RS[h]; Ri=np.linalg.inv(R); M=np.array([Ri@(np.linalg.inv(W[PAD[h]][k]) if h in PAD else np.eye(4))@W[h][k]@R for k in range(len(ix))]); q=quat(M); ob.pose.bones[h].rotation_mode='QUATERNION'; p=f'pose.bones["{h}"].'
        for i in range(4): ac.curva(p+'rotation_quaternion',i,fr,q[:,i])
        if h in JR:
            sc=np.linalg.norm(M[:,:3,:3],axis=1)
            for i in range(3): ac.curva(p+'scale',i,fr,sc[:,i])
        if h=='pelvis' or np.abs(M[:,:3,3]).max()>.004:
            for i in range(3): ac.curva(p+'location',i,fr,M[:,i,3])
    mo['cara']=0.; ks=[(f0,VAR.index(act.skins[0][1][len(base):]))]+[(f0+int(round(t*30)),VAR.index(x[len(base):])) for t,x in act.skins[1:]]; am.curva('["cara"]',0,[k[0] for k in ks],[k[1]+1e-9*i for i,k in enumerate(ks)],True)
# ---- cámara, luces, sol, cielo ----
cd=bpy.data.cameras.new('Camara'); cd.sensor_fit='VERTICAL'; cd.sensor_height=24; cam=bpy.data.objects.new('Camara',cd); cC.objects.link(cam); S.camera=cam
LUZ=[]; 
for i in range(18): l=bpy.data.lights.new(f'Luz{i+1:02d}','POINT'); l.shadow_soft_size=.25; o=bpy.data.objects.new(l.name,l); cL.objects.link(o); LUZ.append(o)
sl=bpy.data.lights.new('LunaSol','SUN'); sol=bpy.data.objects.new('LunaSol',sl); cL.objects.link(sol)
w=bpy.data.worlds.new('Cielo'); S.world=w
try: w.use_nodes=True
except Exception: pass
bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND')
KC=[]; KL=[[] for _ in range(18)]; KS=[]; KW=[]; DEC={}; f=1; TI=json.load(open('tiempos.json')) if os.path.exists('tiempos.json') else None
only=os.environ.get('SOLO','').split(',') if os.environ.get('SOLO') else None
for n in G.ORD:
    q=G.TO[n](D); N=int(round(q['dur']*30)); f0=f; f+=N; S.timeline_markers.new(n.upper(),frame=f0)
    if only and n not in only: continue
    if n=='s38': 
        KC.append((f0,np.array((0,-5000,0.)),np.array((1,0,0,0.)),40.)); continue
    anim.hornea(q['act']); cl=col(n.upper(),cP)
    tw=q.get('tw',lambda t:t)
    for i,a in enumerate(q['act']):
        if hasattr(a,'clave'): estatua(a,f0,N)
        else: personaje(n,a,f0,N,cl,i+1,tw)
    M0={}
    for i in range(N):
        t=tw(i/30); o,g,fov,roll=q['cam'](t); m=motor_m=None
        z=np.array(o)-np.array(g); z/=np.linalg.norm(z); x=np.cross((0,1,0),z); x/=np.linalg.norm(x); y=np.cross(z,x); r=math.radians(roll); x,y=x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r); R=C3@np.stack([x,y,z],1); KC.append((f0+i,C3@np.array(o),np.array(list(Matrix(R).to_quaternion())),12/math.tan(math.radians(fov)/2)))
        if i%3 and i!=N-1: continue
        e=q['env'](t); ob=list(e.get('obj',[])); vid=list(e.get('vid',[])); pr=list(e.get('pr',[])); X=q.get('pr'); pr+=X(t) if callable(X) else []
        if q['deco']=='cab': ob=[('cab',np.eye(4)),('cab_v',np.eye(4))]+ob
        if e.get('agua_y') is not None: ob.append(('agua',rig.M(None,(0,e['agua_y'],0))))
        cu={}
        for k,m in ob+vid+pr: j=cu.get(k,0); cu[k]=j+1; M0.setdefault((k,j),[]).append((f0+i,a_blender(m)))
        L=e['luces'][:18]
        for j in range(18):
            if j<len(L): p,c,rd=L[j][:3]; I=max(c); KL[j].append((f0+i,C3@np.array(p,float),np.array(c)/max(I,1e-6),I*(rd**1.15)*4.2))
            else: KL[j].append((f0+i,np.array((0,0,-999.)),np.ones(3),0.))
        kd,kc=np.array(e['luz'][0],float),e['luz'][1]; I=max(kc); KS.append((f0+i,np.array(list(Matrix.Identity(3).to_quaternion())) if False else np.array(list((C3@(kd/np.linalg.norm(kd))).tolist())),np.array(kc)/I,I*2.6)); am=np.array(e['amb'][0]); KW.append((f0+i,am/am.max(),am.max()*1.6))
    for (k,j),L in M0.items(): DEC.setdefault((k,j),[]).append((f0,N,L))
for k,o in FIJ.items():
    fv=[0]; vv=[1]
    for a,b in sorted(FIJR[k]):
        if fv[-1]==a: vv[-1]=0
        else: fv.append(a); vv.append(0)
        fv.append(b); vv.append(1)
    ac=Accion(o)
    for r_ in('hide_render','hide_viewport'): ac.curva(r_,0,fv,vv,True)
for (k,j),B in DEC.items():
    ob=bpy.data.objects.new(k+(f'_{j+1}' if j else ''),ME[k]); (cO if k in OBJ or k=='fan' else cD).objects.link(ob); ob.rotation_mode='QUATERNION'; ac=Accion(ob); fr=[x[0] for _,_,L in B for x in L]; M=np.array([x[1] for _,_,L in B for x in L]); qn=quat(M)
    for i in range(3): ac.curva('location',i,fr,M[:,i,3])
    for i in range(4): ac.curva('rotation_quaternion',i,fr,qn[:,i])
    fv=[0]; vv=[1]
    for f0,N,L in B:
        if fv[-1]==f0: fv[-1]=f0; vv[-1]=0
        else: fv.append(f0); vv.append(0)
        fv.append(L[-1][0]+(1 if L[-1][0]>=f0+N-1 else 3)); vv.append(1)
    for r in('hide_render','hide_viewport'): ac.curva(r,0,fv,vv,True)
ac=Accion(cam); al=Accion(cd,'CAMERA'); cam.rotation_mode='QUATERNION'; fr=[k[0] for k in KC]; q=np.array([k[2] for k in KC])
for i in range(3): ac.curva('location',i,fr,[k[1][i] for k in KC])
for i in range(4): ac.curva('rotation_quaternion',i,fr,q[:,i],True)
al.curva('lens',0,fr,[k[3] for k in KC],True); cd.clip_start=.04; cd.clip_end=2500
for o,K in zip(LUZ,KL):
    a=Accion(o); b=Accion(o.data,'LIGHT'); fr=[k[0] for k in K]
    for i in range(3): a.curva('location',i,fr,[k[1][i] for k in K],True); b.curva('color',i,fr,[k[2][i] for k in K],True)
    b.curva('energy',0,fr,[k[3] for k in K],True)
sol.rotation_mode='QUATERNION'; from mathutils import Vector
a=Accion(sol); b=Accion(sl,'LIGHT'); fr=[k[0] for k in KS]; q=np.array([list(Vector(k[1]).to_track_quat('Z','Y')) for k in KS])
for i in range(4): a.curva('rotation_quaternion',i,fr,q[:,i],True)
for i in range(3): b.curva('color',i,fr,[k[2][i] for k in KS],True)
b.curva('energy',0,fr,[k[3] for k in KS],True); b=Accion(w.node_tree,'NODETREE'); pth=f'nodes["{bg.name}"].inputs'
for i in range(3): b.curva(pth+'[0].default_value',i,fr,[k[1][i] for k in KW],True)
b.curva(pth+'[1].default_value',0,fr,[k[2] for k in KW],True)
S.frame_start=1; S.frame_end=f-1; S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=16; S.view_settings.view_transform='AgX'; S.view_settings.exposure=1.0
S.render.image_settings.media_type='VIDEO' if hasattr(S.render.image_settings,'media_type') else None; S.render.image_settings.file_format='FFMPEG'; S.render.ffmpeg.format='MPEG4'; S.render.ffmpeg.codec='H264'; S.render.ffmpeg.constant_rate_factor='HIGH'; S.render.ffmpeg.audio_codec='AAC'; S.render.filepath='//Render Blender/animacion'
if os.path.exists('mezcla.mp3'):
    se=S.sequence_editor_create(); st=(se.strips if hasattr(se,'strips') else se.sequences).new_sound('Sonido',os.path.abspath('mezcla.mp3'),1,1); st.sound.pack()
    S.render.use_sequencer=True
for sc in bpy.data.screens:
    for ar in sc.areas:
        for sp in ar.spaces:
            if sp.type=='VIEW_3D':
                sp.shading.type='SOLID'; sp.shading.color_type='TEXTURE'; sp.shading.light='STUDIO'; sp.region_3d.view_perspective='CAMERA'; sp.overlay.show_overlays=False; sp.clip_end=3000; sp.clip_start=.03
S.sync_mode='AUDIO_SYNC'
S.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT),compress=True); print('ok',f-1,'cuadros',len(bpy.data.objects),'objetos',round(os.path.getsize(OUT)/1e6,1),'MB')
