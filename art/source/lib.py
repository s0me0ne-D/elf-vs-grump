import bpy, numpy as np, math
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes
import warnings; warnings.filterwarnings('ignore')
rng=np.random.default_rng(7)
V=lambda *a:np.array(a,float)
# ---------- signed distance sculpting ----------
def ell(p,c,r,rot=None):
    q=p-V(*c)
    if rot is not None: q=q@np.array(rot)
    r=V(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)+1e-9
    return k0*(k0-1)/k1
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb
    a=V(*a);b=V(*b);ab=b-a; h=np.clip(((p-a)@ab)/(ab@ab),0,1)
    return np.linalg.norm(p-a-h[...,None]*ab,axis=-1)-(ra+(rb-ra)*h)
def rbox(p,c,h,r,rot=None):
    q=p-V(*c)
    if rot is not None: q=q@np.array(rot)
    q=np.abs(q)-(V(*h)-r)
    return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def chain(p,pts,rs,k=.02):
    d=None
    for i in range(len(pts)-1):
        e=cap(p,pts[i],pts[i+1],rs[i],rs[i+1]); d=e if d is None else su(d,e,k)
    return d
def su(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ss(a,b,k): # a minus b
    return -su(-a,b,k)
def rotm(ax,deg): return np.array(Matrix.Rotation(math.radians(deg),3,ax))
def sculpt(name,f,lo,hi,step,mat=None,smooth=1):
    ax=[np.arange(lo[i],hi[i]+step,step) for i in range(3)]
    out=np.empty([len(a) for a in ax],np.float32)
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i,x in enumerate(ax[0]):
        out[i]=f(np.stack([np.full_like(Y,x),Y,Z],-1))
    v,t,_,_=marching_cubes(out,0,spacing=(step,)*3)
    v=v+np.array(lo)
    ob=mesh(name,v,t[:,::-1],mat)
    # orient normals outward
    me=ob.data; 
    a=v[t[:,0]];b=v[t[:,1]];c=v[t[:,2]]
    if np.einsum('ij,ij->',a,np.cross(b,c))>0:
        me.flip_normals()
    if smooth:
        m=ob.modifiers.new('s','SMOOTH');m.iterations=smooth*3;m.factor=.5
    return ob
def link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob
def mesh(name,v,f,mat=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name,me))
def tube(pts,rs,mat,name='tube',seg=16,closed=False,smooth_pts=8):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=seg//4;cu.use_fill_caps=True;cu.resolution_u=smooth_pts
    s=cu.splines.new('BEZIER' if False else 'NURBS'); s.points.add(len(pts)-1)
    if np.isscalar(rs): rs=[rs]*len(pts)
    for q,p,r in zip(s.points,pts,rs): q.co=(*p,1);q.radius=r
    s.use_endpoint_u=not closed;s.use_cyclic_u=closed;s.order_u=min(4,len(pts))
    if mat: cu.materials.append(mat)
    return link(bpy.data.objects.new(name,cu))
def box(c,h,mat,bev=.01,rot=None,name='box'):
    c=V(*c);h=V(*h)
    v=[(sx*h[0],sy*h[1],sz*h[2]) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    ob=mesh(name,v,f,mat,False); ob.location=c
    if rot: ob.rotation_euler=[math.radians(a) for a in rot]
    if bev:
        m=ob.modifiers.new('b','BEVEL');m.width=min(bev,min(h)*.9);m.segments=3
        ob.data.polygons.foreach_set('use_smooth',[True]*6)
        ob.modifiers.new('wn','WEIGHTED_NORMAL')
    return ob
def lathe(prof,mat,loc=(0,0,0),n=40,name='lathe',scale=1):
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n):
            k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    ob=mesh(name,v,f,mat);ob.location=loc;ob.scale=(scale,)*3
    return ob
def ball(c,r,mat,name='ball',seg=32):
    ob=lathe([(max(1e-4,math.sin(a)),-math.cos(a)) for a in np.linspace(0,math.pi,seg//2+1)],mat,c,seg,name)
    ob.scale=(r,)*3 if np.isscalar(r) else r
    return ob
# ---------- strands ----------
def strands(name,roots,dirs,length,rad,mat,bend=None,n=5,tip=.15):
    N=len(roots); t=np.linspace(0,1,n)[None,:,None]
    L=np.broadcast_to(np.asarray(length,float),(N,))[:,None,None]
    P=roots[:,None,:]+dirs[:,None,:]*t*L
    if bend is not None: P=P+bend[:,None,:]*(t**2)*L
    h=bpy.data.hair_curves.new(name); h.add_curves([n]*N)
    h.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel())
    at=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')
    R=(np.broadcast_to(np.asarray(rad,float),(N,))[:,None]*(1-(1-tip)*np.linspace(0,1,n)[None,:]**1.5)).astype(np.float32)
    at.data.foreach_set('value',R.ravel())
    h.materials.append(mat)
    return link(bpy.data.objects.new(name,h))
def sample(ob,N):
    dg=bpy.context.evaluated_depsgraph_get(); me=ob.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
    v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; cr=np.cross(b-a,c-a);ar=np.linalg.norm(cr,axis=1)
    i=rng.choice(len(t),N,p=ar/ar.sum()); u=rng.random((N,2));m=u.sum(1)>1;u[m]=1-u[m]
    p=a[i]+u[:,:1]*(b-a)[i]+u[:,1:]*(c-a)[i]; n=cr[i]/(ar[i,None]+1e-12)
    return p,n
def nz(p,f,s=0): # cheap smooth vector noise
    p=p*f+s; return np.stack([np.sin(p[:,1]*1.7+np.sin(p[:,2]*2.3)+s),np.sin(p[:,2]*1.9+np.sin(p[:,0]*2.1)+2+s),np.sin(p[:,0]*1.6+np.sin(p[:,1]*2.6)+4+s)],1)
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def fur(name,ob,N,L,rad,mat,mask=None,down=.9,swirl=.35,clump=.5,cs=.05):
    p,n=sample(ob,N)
    if mask is not None: k=mask(p,n); p,n=p[k],n[k]
    g=np.array([0,0,-1.]); g=g-n*(n@g)[:,None]
    d=unit(n*.75+g*down+nz(p,7)*swirl+nz(p,23,1)*swirl*.6+rng.normal(0,.09,p.shape))
    l=(L(p) if callable(L) else np.full(len(p),L))*rng.uniform(.65,1.1,len(p))
    # clumping: pull tips towards a shared grid point
    cell=np.round(p/cs+nz(p,9,3)*.3)*cs; pull=(cell-p); pull-=n*(pull*n).sum(1)[:,None]
    b=pull*clump/l[:,None]+g*.25
    return strands(name,p-n*.004,d,l,rad,mat,b,6,.1)
# ---------- materials ----------
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
class M:
    def __init__(s,name,col='#888888',rough=.5,**k):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=s.t.nodes['Principled BSDF']
        s.b.inputs['Base Color'].default_value=lin(col);s.b.inputs['Roughness'].default_value=rough
        for a,v in k.items():
            s.b.inputs[a.replace('_',' ')].default_value=lin(v) if isinstance(v,str) else v
    def n(s,t,**k):
        q=s.t.nodes.new('ShaderNode'+t)
        for a,v in k.items():
            if a in q.bl_rna.properties: setattr(q,a,v)
            else: q.inputs[a.replace('_',' ')].default_value=v
        return q
    def l(s,a,b): s.t.links.new(a,b)
    def co(s,scale=(1,1,1),kind='Object',rot=(0,0,0)):
        c=s.n('TexCoord');m=s.n('Mapping');m.inputs['Scale'].default_value=scale;m.inputs['Rotation'].default_value=rot;s.l(c.outputs[kind],m.inputs[0]);return m.outputs[0]
    def ramp(s,fac,stops):
        r=s.n('ValToRGB');e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p;q.color=lin(c) if isinstance(c,str) else (c,c,c,1)
        s.l(fac,r.inputs[0]);return r.outputs[0]
    def bump(s,h,st=.3,d=.02,prev=None):
        b=s.n('Bump',Strength=st,Distance=d);s.l(h,b.inputs['Height'])
        if prev: s.l(prev,b.inputs['Normal'])
        s.l(b.outputs[0],s.b.inputs['Normal']);return b.outputs[0]
    def noise(s,co,sc=5,det=6,ro=.55,dist=0):
        q=s.n('TexNoise',Scale=sc,Detail=det,Roughness=ro,Distortion=dist);s.l(co,q.inputs['Vector']);return q.outputs[0]
def hairmat(name,col,rough=.35,rand=.25,radial=.6):
    m=M(name);h=m.n('BsdfHairPrincipled');h.inputs['Color'].default_value=lin(col)
    h.inputs['Roughness'].default_value=rough;h.inputs['Radial Roughness'].default_value=radial;h.inputs['Random Roughness'].default_value=.2
    i=m.n('HairInfo') if hasattr(bpy.types,'ShaderNodeHairInfo') else None
    if i:
        c=np.array(lin(col)[:3]); g=lambda k:tuple(np.clip(c*k,0,1))+(1,)
        r=m.n('ValToRGB');r.color_ramp.elements[0].color=g(1-rand*1.6);r.color_ramp.elements[1].color=g(1+rand*1.6)
        m.l(i.outputs['Random'],r.inputs[0]);m.l(r.outputs[0],h.inputs['Color'])
    m.l(h.outputs[0],m.t.nodes['Material Output'].inputs[0]);return m.m
def emis(name,col,st):
    m=M(name,'#000000');m.b.inputs['Emission Color'].default_value=lin(col);m.b.inputs['Emission Strength'].default_value=st;return m.m
def wood(name,a,b,scale=(1,8,8),rough=.45,coat=.15):
    m=M(name,rough=rough,Coat_Weight=coat,Coat_Roughness=.25)
    c=m.co(scale); f=m.noise(c,2.2,8,.6,1.2); m.l(m.ramp(f,[(.3,a),(.5,b),(.62,a),(.75,b)]),m.b.inputs['Base Color'])
    m.bump(m.noise(c,14,4),.25,.01);return m.m
def knit(name,a,b=None,sc=70,stripe=0,axis='Z'):
    # rows of small V stitches from two phase-shifted waves
    m=M(name,a,.85,Sheen_Weight=.5,Sheen_Roughness=.4)
    c=m.co(); s=m.n('SeparateXYZ');m.l(c,s.inputs[0])
    at=m.n('Math',operation='ARCTAN2');m.l(s.outputs[1],at.inputs[0]);m.l(s.outputs[0],at.inputs[1])
    def mth(op,x,y=None):
        q=m.n('Math',operation=op)
        for i,z in enumerate((x,y)):
            if z is None: continue
            if isinstance(z,(int,float)): q.inputs[i].default_value=z
            else: m.l(z,q.inputs[i])
        return q.outputs[0]
    u=mth('MULTIPLY',at.outputs[0],sc*.32); tri=mth('PINGPONG',u,.5)
    w=mth('ADD',mth('MULTIPLY',s.outputs[2],sc),tri)
    h=mth('MULTIPLY',mth('PINGPONG',w,.5),mth('ADD',mth('PINGPONG',mth('MULTIPLY',u,2),.5),.35))
    m.bump(h,.9,.02)
    if stripe:
        k=mth('GREATER_THAN',mth('PINGPONG',mth('MULTIPLY',s.outputs[2],stripe),1),.5)
        x=m.n('Mix',data_type='RGBA');m.l(k,x.inputs[0]);x.inputs[6].default_value=lin(a);x.inputs[7].default_value=lin(b);m.l(x.outputs[2],m.b.inputs['Base Color'])
    return m.m
def group(name,obs,loc=(0,0,0),rz=0,s=1):
    e=link(bpy.data.objects.new(name,None))
    for o in obs:
        if o.parent is None: o.parent=e
    e.location=loc;e.rotation_euler=(0,0,math.radians(rz));e.scale=(s,)*3
    return e
def area(loc,to,size,power,col,name='area'):
    l=bpy.data.lights.new(name,'AREA');l.size=size;l.energy=power;l.color=lin(col)[:3]
    o=link(bpy.data.objects.new(name,l));o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def point(loc,power,col,r=.06):
    l=bpy.data.lights.new('pt','POINT');l.energy=power;l.color=lin(col)[:3];l.shadow_soft_size=r
    o=link(bpy.data.objects.new('pt',l));o.location=loc;return o
def setup(w,h,spp,cam,to,lens,out):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=spp;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.adaptive_threshold=.02
    c.max_bounces=7;c.diffuse_bounces=3;c.transparent_max_bounces=12;c.sample_clamp_indirect=6;c.caustics_reflective=False;c.caustics_refractive=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.threads_mode='AUTO'
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print('look',e)
    d=bpy.data.cameras.new('c');d.lens=lens;o=link(bpy.data.objects.new('c',d));o.location=cam;o.rotation_euler=(Vector(to)-Vector(cam)).to_track_quat('-Z','Y').to_euler();s.camera=o
    s.render.filepath=out;s.render.image_settings.file_format='PNG'
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
