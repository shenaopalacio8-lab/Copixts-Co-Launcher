# Motor de render: Blender 5.1 (Cycles). Cada cuadro del teaser sale de aquí.
import bpy,numpy as np,math,time,os
import rig
C3=np.array([[1,0,0],[0,0,-1],[0,1,0.]])      # Y arriba -> Z arriba
def b3(p): p=np.asarray(p,float); return (p[...,0],-p[...,2],p[...,1])
class Blender:
    def __init__(s,W=1536,H=644,spp=8,ARR=None,brillo=True):
        bpy.ops.wm.read_factory_settings(use_empty=True); S=s.S=bpy.context.scene; R=S.render; R.engine='CYCLES'; R.resolution_x,R.resolution_y,R.resolution_percentage=W,H,100
        k=S.cycles; k.device='CPU'; k.samples=spp; k.use_adaptive_sampling=False; k.use_denoising=True; k.denoiser='OPENIMAGEDENOISE'; k.denoising_input_passes='RGB_ALBEDO_NORMAL'; k.denoising_prefilter='FAST'; k.denoising_quality='BALANCED'
        k.max_bounces=2; k.diffuse_bounces=1; k.glossy_bounces=0; k.transmission_bounces=0; k.volume_bounces=0; k.transparent_max_bounces=32; k.min_transparent_bounces=32; k.sample_clamp_indirect=3; k.sample_clamp_direct=0; k.caustics_reflective=k.caustics_refractive=False; k.use_light_tree=True; R.use_persistent_data=True; k.pixel_filter_type='BLACKMAN_HARRIS'
        R.image_settings.file_format='PNG'; R.image_settings.color_mode='RGB'; R.image_settings.compression=5; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; R.film_transparent=False
        s.cd=bpy.data.cameras.new('Camara'); s.cd.sensor_fit='VERTICAL'; s.cd.sensor_height=24; s.cd.clip_start=.03; s.cd.clip_end=3000; s.cam=s.ob('Camara',s.cd); S.camera=s.cam; s.cam.rotation_mode='QUATERNION'
        s.fog=[]; s.luces=[]; sl=bpy.data.lights.new('Sol','SUN'); s.sol=s.ob('Sol',sl); s.sol.rotation_mode='QUATERNION'; sl.angle=.02
        s.mundo_cielo(); s.ARR=ARR
        if ARR is not None: s.mskin=s.mat_textura('Skins',s.atlas('skins',ARR,64),alfa=True,emis=True)
        s.mcol=s.mat_color('Cubos'); s.mlej=s.mat_color('Lejos',False); s.mhumo=s.mat_velo('Humo',False); s.mhaz=s.mat_velo('Haz',True); s.din={}; s.est={}; s.focos=[]
        if brillo: s.compositor()
    def ob(s,n,d): o=bpy.data.objects.new(n,d); s.S.collection.objects.link(o); return o
    def atlas(s,n,A,t):
        c=int(math.ceil(math.sqrt(len(A)))); f=int(math.ceil(len(A)/c)); a=np.zeros((f*t,c*t,4),'f4'); a[...,3]=1
        for i,q in enumerate(A): y,x=(i//c)*t,(i%c)*t; a[y:y+t,x:x+t,:q.shape[2]]=q.astype('f4')/255
        im=bpy.data.images.new(n,c*t,f*t,alpha=True); im.pixels.foreach_set(a[::-1].ravel()); im.pack(); im.update(); s.__dict__['g_'+n]=(c,f); return im
    def niebla(s,N,L,sh):
        """niebla barata: mezcla con el color del horizonte según la distancia a la cámara"""
        lp=N.new('ShaderNodeLightPath'); cd=N.new('ShaderNodeCameraData'); m=N.new('ShaderNodeMath'); m.operation='MULTIPLY'; d=N.new('ShaderNodeValue'); L.new(cd.outputs['View Distance'],m.inputs[0]); L.new(d.outputs[0],m.inputs[1])
        e=N.new('ShaderNodeMath'); e.operation='EXPONENT'; ng=N.new('ShaderNodeMath'); ng.operation='MULTIPLY'; ng.inputs[1].default_value=-1; L.new(m.outputs[0],ng.inputs[0]); L.new(ng.outputs[0],e.inputs[0]); u=N.new('ShaderNodeMath'); u.operation='SUBTRACT'; u.inputs[0].default_value=1; L.new(e.outputs[0],u.inputs[1])
        k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(u.outputs[0],k.inputs[0]); L.new(lp.outputs['Is Camera Ray'],k.inputs[1]); em=N.new('ShaderNodeEmission'); mx=N.new('ShaderNodeMixShader'); L.new(k.outputs[0],mx.inputs[0]); L.new(sh,mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); s.fog.append((d,em)); return mx.outputs[0]
    def mat(s,n): m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); return m,N,m.node_tree.links,N.new('ShaderNodeOutputMaterial')
    def mat_textura(s,n,im,alfa=False,emis=False,brillo=0.):
        m,N,L,o=s.mat(n); t=N.new('ShaderNodeTexImage'); t.image=im; t.interpolation='Closest'; b=N.new('ShaderNodeBsdfDiffuse'); L.new(t.outputs['Color'],b.inputs['Color']); sh=b.outputs[0]
        if emis:
            at=N.new('ShaderNodeAttribute'); at.attribute_name='em'; e=N.new('ShaderNodeEmission'); L.new(t.outputs['Color'],e.inputs['Color'])
            # los ojos de los infectados llevan alfa 250: brillan solos
            c=N.new('ShaderNodeMath'); c.operation='COMPARE'; c.inputs[1].default_value=250/255; c.inputs[2].default_value=.004; L.new(t.outputs['Alpha'],c.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=s_ojos; L.new(c.outputs[0],q.inputs[0]); L.new(at.outputs['Fac'],q.inputs[2]); L.new(q.outputs[0],e.inputs['Strength']); a=N.new('ShaderNodeAddShader'); L.new(sh,a.inputs[0]); L.new(e.outputs[0],a.inputs[1]); sh=a.outputs[0]
        sh=s.niebla(N,L,sh)
        if alfa: tr=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.5; L.new(t.outputs['Alpha'],g.inputs[0]); L.new(g.outputs[0],x.inputs[0]); L.new(tr.outputs[0],x.inputs[1]); L.new(sh,x.inputs[2]); sh=x.outputs[0]
        L.new(sh,o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
    def mat_velo(s,n,haz):
        m,N,L,o=s.mat(n); a=N.new('ShaderNodeAttribute'); a.attribute_name='col'; e_=N.new('ShaderNodeAttribute'); e_.attribute_name='em'; e=N.new('ShaderNodeEmission'); L.new(a.outputs['Color'],e.inputs['Color']); L.new(e_.outputs['Fac'],e.inputs['Strength']); tr=N.new('ShaderNodeBsdfTransparent'); al=a.outputs['Alpha']
        if haz:
            lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; u=N.new('ShaderNodeMath'); u.operation='SUBTRACT'; u.inputs[0].default_value=1; L.new(lw.outputs['Facing'],u.inputs[1]); p=N.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=2.2; L.new(u.outputs[0],p.inputs[0]); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(p.outputs[0],q.inputs[0]); L.new(al,q.inputs[1]); al=q.outputs[0]; sh=e.outputs[0]
            mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(al,mu.inputs[0]); L.new(e_.outputs['Fac'],mu.inputs[1]); lp=N.new('ShaderNodeLightPath'); m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY'; L.new(mu.outputs[0],m2.inputs[0]); L.new(lp.outputs['Is Camera Ray'],m2.inputs[1]); L.new(m2.outputs[0],e.inputs['Strength']); ad=N.new('ShaderNodeAddShader'); L.new(tr.outputs[0],ad.inputs[0]); L.new(sh,ad.inputs[1]); L.new(ad.outputs[0],o.inputs[0])
        else:
            ad=e; x=N.new('ShaderNodeMixShader'); L.new(al,x.inputs[0]); L.new(tr.outputs[0],x.inputs[1]); L.new(s.niebla(N,L,ad.outputs[0]),x.inputs[2]); L.new(x.outputs[0],o.inputs[0])
        m.cycles.emission_sampling='NONE'; return m      # humo = solo emisión: así Cycles no mete grano
    def mat_color(s,n,nieb=True):
        m,N,L,o=s.mat(n); a=N.new('ShaderNodeAttribute'); a.attribute_name='col'; e_=N.new('ShaderNodeAttribute'); e_.attribute_name='em'; b=N.new('ShaderNodeBsdfDiffuse'); L.new(a.outputs['Color'],b.inputs['Color']); e=N.new('ShaderNodeEmission'); L.new(a.outputs['Color'],e.inputs['Color']); L.new(e_.outputs['Fac'],e.inputs['Strength']); q=N.new('ShaderNodeAddShader'); L.new(b.outputs[0],q.inputs[0]); L.new(e.outputs[0],q.inputs[1]); L.new(s.niebla(N,L,q.outputs[0]) if nieb else q.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
    def mundo_cielo(s):
        w=bpy.data.worlds.new('Cielo'); s.S.world=w; w.use_nodes=True; N=w.node_tree.nodes; N.clear(); L=w.node_tree.links; o=N.new('ShaderNodeOutputWorld'); tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0])
        p=N.new('ShaderNodeMath'); p.operation='POWER'; mx=N.new('ShaderNodeMath'); mx.operation='MAXIMUM'; mx.inputs[1].default_value=0; L.new(sp.outputs['Z'],mx.inputs[0]); L.new(mx.outputs[0],p.inputs[0]); p.inputs[1].default_value=.55; c=N.new('ShaderNodeMix'); c.data_type='RGBA'; L.new(p.outputs[0],c.inputs['Factor']); a=N.new('ShaderNodeBackground'); L.new([x for x in c.outputs if x.type=='RGBA'][0],a.inputs[0])
        b=N.new('ShaderNodeBackground'); lp=N.new('ShaderNodeLightPath'); m=N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'],m.inputs[0]); L.new(b.outputs[0],m.inputs[1]); L.new(a.outputs[0],m.inputs[2]); L.new(m.outputs[0],o.inputs[0]); R=[x for x in c.inputs if x.type=='RGBA']; s.ci=(R[0],R[1],b); w.cycles.sampling_method='NONE' if False else 'AUTOMATIC'
    def compositor(s):
        S=s.S; g=bpy.data.node_groups.new('Comp','CompositorNodeTree'); S.compositing_node_group=g; S.render.use_compositing=True; g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); N,L=g.nodes,g.links; r=N.new('CompositorNodeRLayers'); gl=N.new('CompositorNodeGlare'); o=N.new('NodeGroupOutput'); s.gl=gl
        for k,v in (('Type','Bloom'),('Quality','Medium'),('Threshold',1.1),('Smoothness',.4),('Strength',.55),('Size',.55),('Saturation',1.)):
            if k in gl.inputs:
                try: gl.inputs[k].default_value=v
                except Exception as e: print('glare',k,e)
        L.new(r.outputs['Image'],gl.inputs['Image']); L.new(gl.outputs['Image'],o.inputs[0])
    # ---- geometría ----
    def pon_malla(s,me,V,nq,uv=None,mats=()):
        """V: (nq*4,3) en ejes del juego. Reutiliza la malla si no cambia el número de caras"""
        if len(me.polygons)!=nq:
            me.clear_geometry(); me.vertices.add(nq*4); me.loops.add(nq*4); me.loops.foreach_set('vertex_index',np.arange(nq*4,dtype='i4')); me.polygons.add(nq); me.polygons.foreach_set('loop_start',np.arange(0,nq*4,4,dtype='i4'))
            if not me.materials: [me.materials.append(m) for m in mats]
        co=np.empty((nq*4,3),'f4'); co[:,0]=V[:,0]; co[:,1]=-V[:,2]; co[:,2]=V[:,1]; me.vertices.foreach_set('co',co.ravel())
        if uv is not None: l=me.uv_layers.get('UV') or me.uv_layers.new(name='UV'); l.data.foreach_set('uv',uv.astype('f4').ravel())
    def escenario(s,n,Q,U,I):
        if n in s.est: return s.est[n]
        im=s.atlas('t_'+n,I,16); c,f=s.__dict__['g_t_'+n]; t=U[...,0].astype(int); e=.02; u=(t%c+np.clip(U[...,1],e,1-e))/c; v=1-(t//c+np.clip(U[...,2],e,1-e))/f; me=bpy.data.meshes.new(n); s.pon_malla(me,Q.reshape(-1,3),len(Q),np.stack([u,v],-1).reshape(-1,2),[s.mat_textura(n,im)]); me.update(); s.est[n]=s.ob(n,me); return s.est[n]
    def dinamica(s,n,V,nq,uv=None,col=None,em=None,mat=None):
        if n not in s.din: me=bpy.data.meshes.new(n); s.din[n]=s.ob(n,me)
        o=s.din[n]; me=o.data; o.hide_render=nq==0
        if nq==0: return
        s.pon_malla(me,V,nq,uv,[mat])
        if em is not None:
            a=me.attributes.get('em') or me.attributes.new('em','FLOAT','FACE'); a.data.foreach_set('value',em.astype('f4'))
        if col is not None:
            a=me.attributes.get('col') or me.attributes.new('col','FLOAT_COLOR','FACE'); a.data.foreach_set('color',(col if col.shape[1]==4 else np.c_[col,np.ones(len(col))]).astype('f4').ravel())
        me.update()
    def actores(s,L):
        """L: [(matrices 17x4x4, skin, delgado, brillo)]: los cuerpos se deforman con el esqueleto"""
        if not hasattr(s,'cu'):
            s.cu=[]
            for d in(False,True):
                V,I=rig.malla(d); q=I.reshape(-1,6)[:,[0,1,2,5]]; s.cu.append(V[q.ravel()])
            c,f=s.g_skins; s.cf=(c,f)
        VV=[];UU=[];EE=[]; c,f=s.cf
        for A,k,d,g in L:
            V=s.cu[int(d)]; A=np.asarray(A)[:,:3,:]; a,b,w=V[:,8].astype(int),V[:,9].astype(int),V[:,10:11]; p=np.c_[V[:,:3],np.ones(len(V))]; q=np.einsum('nij,nj->ni',A[a],p)*(1-w)+np.einsum('nij,nj->ni',A[b],p)*w; VV.append(q); UU.append(np.stack([(k%c+V[:,6])/c,1-(k//c+V[:,7])/f],1)); EE.append(np.full(len(V)//4,g))
        n=sum(len(v) for v in VV)//4; s.dinamica('Actores',np.concatenate(VV) if n else None,n,np.concatenate(UU) if n else None,None,np.concatenate(EE) if n else None,s.mskin)
    _CU=np.array([[(-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)],[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],[(1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)],[(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)],[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[(1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)]],float)*.5
    def cubos(s,n,M,col,em,mat=None):
        """M: (n,3,4) matriz de cada cubo; col rgb lineal; em brillo"""
        if len(M)==0: return s.dinamica(n,None,0)
        q=s._CU.reshape(-1,3); V=np.einsum('nij,kj->nki',M[:,:,:3],q)+M[:,None,:,3]; s.dinamica(n,V.reshape(-1,3),len(M)*6,None,np.repeat(col,6,0),np.repeat(em,6),mat or s.mcol)
    def haces(s,L):
        """conos de luz en el aire: (origen, dirección, largo, r0, r1, rgb, fuerza)"""
        VV=[];CC=[];EE=[]; ns,na=56,26
        for o,d,l,r0,r1,c,f in L:
            o,d=np.array(o,float),np.array(d,float); d/=np.linalg.norm(d); u=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0)); u/=np.linalg.norm(u); v=np.cross(d,u); an=np.linspace(0,2*np.pi,ns+1); an=np.stack([np.cos(an),np.sin(an)],1)@np.stack([u,v]); q=np.linspace(0,1,na+1)
            for i in range(na):
                a=o+d*l*q[i]+an*(r0+(r1-r0)*q[i]); b=o+d*l*q[i+1]+an*(r0+(r1-r0)*q[i+1]); VV.append(np.stack([a[:-1],a[1:],b[1:],b[:-1]],1).reshape(-1,3)); m=(q[i]+q[i+1])/2; CC.append(np.tile((*c,(1-m)**1.6/(1+3.*m)),(ns,1))); EE.append(np.full(ns,f))
        n=sum(len(v) for v in VV)//4; s.dinamica('Haces',np.concatenate(VV) if n else None,n,None,np.concatenate(CC) if n else None,np.concatenate(EE) if n else None,s.mhaz)
    # ---- luz, cámara y render ----
    def pon_focos(s,L):
        """(origen, dirección, rgb, energía, ángulo, radio)"""
        from mathutils import Vector
        while len(s.focos)<len(L): l=bpy.data.lights.new('Foco','SPOT'); q=s.ob('Foco',l); q.rotation_mode='QUATERNION'; s.focos.append(q)
        for i,o in enumerate(s.focos):
            o.hide_render=i>=len(L)
            if i<len(L): p,d,c,e,a,r=L[i]; o.location=b3(p); o.rotation_quaternion=Vector(b3(d)).to_track_quat('-Z','Y'); o.data.color=c; o.data.energy=e; o.data.spot_size=math.radians(a); o.data.spot_blend=.45; o.data.shadow_soft_size=r
    def camara(s,o,g,fov,roll=0,foco=None,f=None):
        o,g=np.array(o,float),np.array(g,float); z=o-g; z/=np.linalg.norm(z); x=np.cross((0,1,0),z); x/=np.linalg.norm(x); y=np.cross(z,x); r=math.radians(roll); x,y=x*math.cos(r)+y*math.sin(r),y*math.cos(r)-x*math.sin(r); R=C3@np.stack([x,y,z],1); from mathutils import Matrix; s.cam.location=b3(o); s.cam.rotation_quaternion=Matrix(R.tolist()).to_quaternion(); s.cd.lens=12/math.tan(math.radians(fov)/2); s.cd.dof.use_dof=bool(f)
        if f: s.cd.dof.focus_distance=foco; s.cd.dof.aperture_fstop=f
    def pon_luces(s,L):
        while len(s.luces)<len(L): l=bpy.data.lights.new('Luz','SPOT' if False else 'POINT'); s.luces.append(s.ob('Luz',l))
        for i,o in enumerate(s.luces):
            o.hide_render=i>=len(L)
            if i<len(L):
                p,c,e=L[i][:3]; r=L[i][3] if len(L[i])>3 else .15; o.location=b3(p); o.data.color=c; o.data.energy=e; o.data.shadow_soft_size=r
    def ambiente(s,horizonte,cenit,luz,fuerza,niebla,dens,sol=None):
        s.ci[0].default_value=(*horizonte,1); s.ci[1].default_value=(*cenit,1); s.ci[2].inputs[0].default_value=(*luz,1); s.ci[2].inputs[1].default_value=fuerza
        for d,e in s.fog: d.outputs[0].default_value=dens; e.inputs[0].default_value=(*niebla,1)
        s.sol.hide_render=sol is None
        if sol: from mathutils import Vector; d,c,e,a=sol; s.sol.rotation_quaternion=Vector(b3(d)).to_track_quat('Z','Y'); s.sol.data.color=c; s.sol.data.energy=e; s.sol.data.angle=a
    def render(s,f):
        s.S.cycles.seed=(s.S.cycles.seed+1)%10000; s.S.render.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True)
s_ojos=9.
