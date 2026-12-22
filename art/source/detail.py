"""Detail helpers: scanned materials, clumped fur, real knitting, hewn wood."""
from extras import *
from scipy.ndimage import map_coordinates
import glob
PH=os.environ.get('POLYHAVEN',os.path.expanduser('~/ext/ph'))
_img={}
def teximg(tex,k):
    f=glob.glob(f'{PH}/{tex}/2k/{tex}_{k}_2k.jpg') or glob.glob(f'{PH}/{tex}/2k/*_{ {"diff":"col"}.get(k,k)}_*2k.jpg')
    if not f: return None
    if f[0] not in _img:
        im=bpy.data.images.load(f[0]); im.colorspace_settings.name='sRGB' if k=='diff' else 'Non-Color'; _img[f[0]]=im
    return _img[f[0]]
def meanlin(tex):
    f=teximg(tex,'diff').filepath; a=np.asarray(Image.open(bpy.path.abspath(f)).convert('RGB').resize((64,64)),float)/255
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).reshape(-1,3).mean(0)
def pbr(name,tex,size=1.,tint=None,desat=0.,bump=.6,dist=.01,rot=(0,0,0),vary=0.,grime=.5,wear=0.,wearcol='#d8b98c',rough=1.,sheen=0.,var=.25,gain=1.,ao=.12,**k):
    m=M(name,rough=.7,**k);c=m.n('TexCoord').outputs['Object']
    if vary:
        oi=m.n('ObjectInfo');cb=m.n('CombineXYZ')
        for i,f in enumerate((7.3,3.1,5.7)): q=m.n('Math',operation='MULTIPLY');q.inputs[1].default_value=f*vary;m.l(oi.outputs['Random'],q.inputs[0]);m.l(q.outputs[0],cb.inputs[i])
        ad=m.n('VectorMath',operation='ADD');m.l(c,ad.inputs[0]);m.l(cb.outputs[0],ad.inputs[1]);c=ad.outputs[0]
    mp=m.n('Mapping');mp.inputs['Scale'].default_value=(1/size,)*3 if np.isscalar(size) else tuple(1/s for s in size);mp.inputs['Rotation'].default_value=[math.radians(a) for a in rot];m.l(c,mp.inputs[0]);co=mp.outputs[0]
    def tx(kk):
        im=teximg(tex,kk)
        if im is None: return None
        t=m.n('TexImage');t.image=im;t.projection='BOX';t.projection_blend=.25;m.l(co,t.inputs[0]);return t.outputs[0]
    col=tx('diff')
    if desat: h=m.n('HueSaturation');h.inputs['Saturation'].default_value=1-desat;m.l(col,h.inputs['Color']);col=h.outputs[0]
    if tint is not None or gain!=1:
        g=np.array(lin(tint)[:3])/np.maximum(meanlin(tex) if not desat else (meanlin(tex)*(1-desat)+meanlin(tex)@[.2126,.7152,.0722]*desat),.004) if tint is not None else np.ones(3)
        v=m.n('VectorMath',operation='MULTIPLY');v.inputs[1].default_value=tuple(g*gain);m.l(col,v.inputs[0]);col=v.outputs[0]
    def mul(col,f,fac=1.,colr=None):
        x=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');x.inputs[0].default_value=fac;m.l(col,x.inputs[6]);m.l(f,x.inputs[7]);return x.outputs[2]
    raw=m.n('TexCoord').outputs['Object']
    if var: col=mul(col,m.ramp(m.noise(raw,2.3/np.max(size),7,.65,.5),[(.3,1-var*1.6),(.65,1+var*.5)]))
    if wear:
        bv=m.n('Bevel',samples=4);bv.inputs[0].default_value=.018;ge=m.n('NewGeometry');dt=m.n('VectorMath',operation='DOT_PRODUCT');m.l(bv.outputs[0],dt.inputs[0]);m.l(ge.outputs['Normal'],dt.inputs[1])
        e=m.ramp(dt.outputs['Value'],[(.90,1.),(.995,0.)]);n=m.ramp(m.noise(raw,24,6,.7),[(.42,0.),(.6,1.)]);q=m.n('Math',operation='MULTIPLY');m.l(e,q.inputs[0]);m.l(n,q.inputs[1]);q2=m.n('Math',operation='MULTIPLY');q2.inputs[1].default_value=wear;m.l(q.outputs[0],q2.inputs[0])
        x=m.n('Mix',data_type='RGBA');m.l(q2.outputs[0],x.inputs[0]);m.l(col,x.inputs[6]);x.inputs[7].default_value=lin(wearcol);col=x.outputs[2]
    if grime:
        a=m.n('AmbientOcclusion',samples=6);a.inputs['Distance'].default_value=ao;gr=m.ramp(a.outputs['AO'],[(.25,'#3a2a1e'),(.85,'#ffffff')]);col=mul(col,gr,grime)
    m.l(col,m.b.inputs['Base Color'])
    r=tx('rough')
    if r is not None:
        q=m.n('Math',operation='MULTIPLY');q.inputs[1].default_value=rough;m.l(r,q.inputs[0]);sm=m.n('Math',operation='ADD');sm.inputs[1].default_value=-.08;m.l(m.ramp(m.noise(raw,5,6,.7),[(.35,0.),(.65,.16)]),sm.inputs[0]);q3=m.n('Math',operation='ADD',use_clamp=True);m.l(q.outputs[0],q3.inputs[0]);m.l(sm.outputs[0],q3.inputs[1]);m.l(q3.outputs[0],m.b.inputs['Roughness'])
    d=tx('disp')
    if d is not None and bump: m.nrm=m.bump(d,bump,dist*(1 if np.isscalar(size) else 1))
    if sheen: m.b.inputs['Sheen Weight'].default_value=sheen
    m.colsock=col;return m
def worn_cloth(ob,nap=.5,folds=.012):
    """rubbed nap, dirt in the corners and soft creases on a scanned upholstery material"""
    for mm in {m_ for o in ob.children for m_ in o.data.materials}:
        t=mm.node_tree;N=t.nodes;l=t.links.new;b=[n for n in N if n.type=='BSDF_PRINCIPLED'][0];co=N.new('ShaderNodeTexCoord').outputs['Object']
        def noise(s,d=8,r=.65): q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=d;q.inputs['Roughness'].default_value=r;q.inputs['Distortion'].default_value=.6;l(co,q.inputs['Vector']);return q.outputs[0]
        def rng_(f,a,b_,c,d): q=N.new('ShaderNodeMapRange');[setattr(q.inputs[i],'default_value',v) for i,v in zip((1,2,3,4),(a,b_,c,d))];l(f,q.inputs[0]);return q.outputs[0]
        def mul(x,y): q=N.new('ShaderNodeMath');q.operation='MULTIPLY';l(x,q.inputs[0]);l(y,q.inputs[1]);return q.outputs[0]
        ao=N.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.16;f=mul(mul(rng_(noise(4.5),.32,.68,1-nap,1+nap*.7),rng_(noise(38,9,.75),.3,.7,.72,1.2)),rng_(ao.outputs['AO'],.3,.95,.30,1.05))
        s=b.inputs['Base Color'];v=N.new('ShaderNodeVectorMath');v.operation='SCALE';l(s.links[0].from_socket,v.inputs[0]);l(f,v.inputs['Scale']);l(v.outputs[0],s);b.inputs['Sheen Weight'].default_value=.45;b.inputs['Sheen Roughness'].default_value=.4
        src=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
        for sc,di,st in((7,folds,.8),(260,.0012,.6)):
            q=N.new('ShaderNodeBump');q.inputs['Distance'].default_value=di;q.inputs['Strength'].default_value=st;l(noise(sc,5,.55),q.inputs['Height']);src and l(src,q.inputs['Normal']);src=q.outputs[0]
        l(src,b.inputs['Normal'])
# ---------- strands with per-strand colour ----------
def attrhair(name,rough=.38,root=.42,tip=1.12,rand=.22,radial=.6):
    m=M(name);h=m.n('BsdfHairPrincipled');h.inputs['Roughness'].default_value=rough;h.inputs['Radial Roughness'].default_value=radial;h.inputs['Random Roughness'].default_value=.25
    a=m.n('Attribute',attribute_name='col');i=m.n('HairInfo')
    g=m.ramp(i.outputs['Intercept'],[(0,root),(.4,.92),(1,min(tip,1.))]);r=m.n('MapRange');r.inputs['To Min'].default_value=1-rand;r.inputs['To Max'].default_value=1+rand;m.l(i.outputs['Random'],r.inputs[0])
    q=m.n('Math',operation='MULTIPLY');m.l(g,q.inputs[0]);m.l(r.outputs[0],q.inputs[1]);v=m.n('VectorMath',operation='SCALE');m.l(a.outputs['Color'],v.inputs[0]);m.l(q.outputs[0],v.inputs['Scale']);m.l(v.outputs[0],h.inputs['Color'])
    m.l(h.outputs[0],m.t.nodes['Material Output'].inputs[0]);return m.m
def yarnmat(name,rough=.9):
    m=M(name,rough=rough,Sheen_Weight=.35,Sheen_Roughness=.5);a=m.n('Attribute',attribute_name='col');i=m.n('HairInfo');r=m.n('MapRange');r.inputs['To Min'].default_value=.72;r.inputs['To Max'].default_value=1.2;m.l(i.outputs['Random'],r.inputs[0]);v=m.n('VectorMath',operation='SCALE');m.l(a.outputs['Color'],v.inputs[0]);m.l(r.outputs[0],v.inputs['Scale']);m.l(v.outputs[0],m.b.inputs['Base Color']);return m.m
def curvesP(name,P,R,mat,col=None):
    N,n=P.shape[:2];h=bpy.data.hair_curves.new(name);h.add_curves([n]*N);h.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel())
    at=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');at.data.foreach_set('value',np.broadcast_to(R,(N,n)).astype(np.float32).ravel())
    if col is not None:
        a=h.attributes.new('col','FLOAT_COLOR','CURVE');c=np.ones((N,4),np.float32);c[:,:3]=col;a.data.foreach_set('color',c.ravel())
    h.materials.append(mat);return link(bpy.data.objects.new(name,h))
def L3(h): return np.array(lin(h)[:3])
def fur2(name,ob,N,L,rad,mat,colf,mask=None,down=.9,swirl=.5,clump=.82,per=42,curl=.07,stray=.1,lift=.6,n=8,frizz=.02):
    """hair that grows in locks: every strand leans to the axis of its nearest guide hair"""
    p,nr=sample(ob,N);gp,gn=sample(ob,max(4,N//per))
    if mask is not None: k=mask(p,nr);p,nr=p[k],nr[k];k=mask(gp,gn);gp,gn=gp[k],gn[k]
    i=cKDTree(gp).query(p)[1];G=len(gp);dn=np.array([0,0,-1.]);gt=dn-gn*(gn@dn)[:,None]
    gd=unit(gn*lift+gt*down+nz(gp,6)*swirl+nz(gp,19,1)*swirl*.6+rng.normal(0,.12,gp.shape));gl=rng.uniform(.7,1.25,G);e1=unit(np.cross(gd,rng.normal(0,1,gp.shape)));e2=np.cross(gd,e1);ph=rng.uniform(0,6.28,G);cu=rng.uniform(.3,1.6,G)*curl
    M_=len(p);l=(L(p) if callable(L) else np.full(M_,L))*gl[i]*rng.uniform(.72,1.08,M_);st=rng.random(M_)<stray;cl=np.where(st,rng.uniform(0,.3,M_),clump*rng.uniform(.8,1.1,M_).clip(0,1.05));l=np.where(st,l*rng.uniform(.8,1.25,M_),l)
    t=np.linspace(0,1,n)[None,:,None];a=ph[i][:,None,None]+t*5.;off=(e1[i][:,None]*(np.sin(a)-np.sin(ph[i])[:,None,None])+e2[i][:,None]*(np.cos(a)-np.cos(ph[i])[:,None,None]))*(cu[i]*l)[:,None,None]
    P=gp[i][:,None]+gd[i][:,None]*t*l[:,None,None]+gt[i][:,None]*(t**2)*(.35*l)[:,None,None]+off+(p-gp[i])[:,None]*(1-cl[:,None,None]*t**1.2)+(nr-gn[i])[:,None]*t*(.5*l)[:,None,None]+np.cumsum(rng.normal(0,frizz,(M_,n,3)),1)*t*l[:,None,None]
    P-=nr[:,None]*.004;R=rad*(1-.88*np.linspace(0,1,n)[None,:]**1.6)*rng.uniform(.7,1.2,(M_,1));return curvesP(name,P,R,mat,colf(p,nr))
# ---------- knitting: every stitch is a loop of three-ply yarn ----------
def knitted(name,surf,nst,nrow,yr,mat,colf,mask=None,fuzz=1.5,fmat=None,m=20,depth=1.0):
    J,I=np.meshgrid(np.arange(nrow),np.arange(nst),indexing='ij');I=I.ravel();J=J.ravel()
    if mask is not None: k=mask((I+.5)/nst,(J+.5)/nrow);I,J=I[k],J[k]
    t=np.linspace(-.12,2*np.pi+.12,m)[None,:];jx=rng.normal(0,.05,(len(I),1));jy=rng.normal(0,.05,(len(I),1))
    su=(I[:,None]+t/(2*np.pi)+.20*np.sin(2*t)+jx*np.sin(t/2)**2)/nst;sv=(J[:,None]+.5+(.98+jy)*np.cos(t))/nrow;of=yr*depth*np.cos(2*t)
    e=1e-3;P=surf(su,sv);A=surf(su+e,sv)-surf(su-e,sv);B=surf(su,sv+e)-surf(su,sv-e);Nn=unit(np.cross(A,B));P=P+Nn*of[...,None]
    T=unit(np.gradient(P,axis=1));Bn=np.cross(T,Nn);cols=colf(I,J);out=[]
    tw=(I[:,None]*2*np.pi+t)*1.5
    PP=np.concatenate([P+(np.cos(tw+q)[...,None]*Nn+np.sin(tw+q)[...,None]*Bn)*yr*.5 for q in(0,2.0944,4.1888)]);CC=np.concatenate([cols]*3)
    out.append(curvesP(name,PP,np.full((1,m),yr*.58),mat,CC))
    if fuzz:
        n=int(len(I)*m*fuzz);i=rng.integers(0,len(I),n);j=rng.integers(0,m,n);d=unit(Nn[i,j]*.8+rng.normal(0,.8,(n,3)));l=yr*rng.uniform(1.,2.8,n);tt=np.linspace(0,1,4)[None,:,None];b=rng.normal(0,.6,(n,3))
        out.append(curvesP(name+'f',P[i,j][:,None]+d[:,None]*(yr*.8+tt*l[:,None,None])+b[:,None]*tt**2*l[:,None,None],np.full((1,4),yr*.035),fmat or mat,cols[i]*1.15))
    return out
def tubesurf(pts,rad,flat=(1,1),up=(0,0,1),phase=0):
    """surface around a smooth path, for knitting socks and scarves; u runs around, v along"""
    pts=np.array(pts,float);from_=np.linspace(0,1,len(pts));from scipy.interpolate import make_interp_spline
    s=make_interp_spline(from_,pts,k=min(3,len(pts)-1));q=np.linspace(0,1,200);C=s(q);T=unit(np.gradient(C,axis=0));F=[unit(np.cross(T[0],np.array(up,float)+1e-3))]
    for i in range(1,200): f=F[-1]-T[i]*(F[-1]@T[i]);F.append(f/np.linalg.norm(f))
    F=np.array(F);B=np.cross(T,F);R=np.interp(q,np.linspace(0,1,len(rad)),rad) if not np.isscalar(rad) else np.full(200,rad)
    def f(u,v):
        i=np.clip(v,0,1)*199;g=lambda X:np.stack([np.interp(i,np.arange(200),X[:,k]) for k in range(3)],-1);r=np.interp(i,np.arange(200),R)[...,None];ex=(np.minimum(v,0)+np.maximum(v-1,0))[...,None]
        a=(2*np.pi*u+phase)[...,None];return g(C)+(np.cos(a)*g(F)*flat[0]+np.sin(a)*g(B)*flat[1])*r+g(T)*ex*np.linalg.norm(pts[-1]-pts[0])
    f.length=np.linalg.norm(np.diff(C,axis=0),axis=1).sum();return f
def rope(pts,r,mat,col,ply=3,tw=None,closed=True,fuzz=6,seg=400):
    """twisted cord along a path"""
    pts=np.array(pts,float)
    if closed: pts=np.vstack([pts,pts[:1]])
    from scipy.interpolate import make_interp_spline
    s=make_interp_spline(np.linspace(0,1,len(pts)),pts,k=min(3,len(pts)-1),bc_type='periodic' if closed else None);C=s(np.linspace(0,1,seg));T=unit(np.gradient(C,axis=0));ref=np.array([.3,.2,.93]);A=unit(np.cross(T,ref));B=np.cross(T,A);Ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];a=Ls/(r*3.2)*(1 if tw is None else tw)
    P=np.stack([C+(np.cos(a+q)[:,None]*A+np.sin(a+q)[:,None]*B)*r*.52 for q in np.arange(ply)*2*np.pi/ply]);o=[curvesP('rope',P,np.full((1,seg),r*.58),mat,np.tile(L3(col),(ply,1)))]
    n=seg*fuzz
    if n: i=rng.integers(0,seg,n);d=unit(rng.normal(0,1,(n,3)));o.append(curvesP('ropef',C[i][:,None]+d[:,None]*(r*.8+np.linspace(0,1,3)[None,:,None]*r*rng.uniform(.5,1.6,(n,1,1))),np.full((1,3),r*.03),mat,np.tile(L3(col)*1.15,(n,1))))
    return o
# ---------- worn, hand-made solids ----------
def hewn(c,h,mat,amp=.008,seg=.035,rot=None,ch=.12,seed=None):
    """axe-cut timber: a box with wandering faces, chipped edges"""
    h=V(*h);n=[max(3,int(2*x/seg)) for x in h];vs=[];fs=[];s=rng.uniform(0,50) if seed is None else seed;off=0
    for ax in range(3):
        u,v=[a for a in range(3) if a!=ax]
        for sg in(-1,1):
            a=np.linspace(-1,1,n[u]);b=np.linspace(-1,1,n[v]);A,B=np.meshgrid(a,b);q=np.zeros(A.shape+(3,));q[...,ax]=sg*h[ax];q[...,u]=A*h[u];q[...,v]=B*h[v];nn=q.reshape(-1,3);vs.append(nn);idx=np.arange(len(nn)).reshape(A.shape)+off;f=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4);fs.append(f if (sg>0)==(ax!=1) else f[:,::-1]);off+=len(nn)
    v=np.concatenate(vs);r=min(h)*ch;q=np.abs(v)-(h-r);o=np.maximum(q,0);cnt=(q>0).sum(1);ln=np.linalg.norm(o,axis=1);k=cnt>=2;vv=v.copy();chip=1+.9*np.clip(nz(v,8,s)[:,0],-1,1);scale=np.where(k,np.minimum(1,r*(1)/np.maximum(ln,1e-6)),1.);w=np.sign(v)*(np.minimum(np.abs(v),h-r)+o*(1-(1-scale)*np.clip(chip,.2,1.9))[:,None]);w=np.where(k[:,None],w,v)
    L=int(np.argmax(h));st=np.ones(3)*5;st[L]=1.6;w=w+nz(w*st,1.7,s)*amp*np.where(np.arange(3)==L,.2,1)+nz(w*st,6.,s+3)*amp*.4*np.where(np.arange(3)==L,.1,1)
    ob=mesh('hewn',w,np.concatenate(fs),mat);ob.location=c
    m=ob.modifiers.new('w','WELD');m.merge_threshold=.0015
    if rot: ob.rotation_euler=[math.radians(a) for a in rot]
    return ob
def stitchline(pts,mat,L=.012,gap=.009,r=.0016,lift=.0):
    """running stitch along a polyline"""
    pts=np.array(pts,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];o=[];s=0;P=[]
    f=lambda x:np.array([np.interp(x,d,pts[:,k]) for k in range(3)])
    while s+L<d[-1]: P.append([f(s+L*t) for t in np.linspace(0,1,4)]);s+=L+gap
    return curvesP('stitch',np.array(P),np.full((1,4),r),mat) if P else None
_mod={}
def model(name,loc=(0,0,0),rz=0,s=1.,pick=None,rot=None,tint=None,sat=None):
    """place a scanned model; pick keeps only the parts whose name contains it"""
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=glob.glob(f'{PH}/{name}/2k/*.gltf')[0]);new=[o for o in bpy.data.objects if o not in before]
    keep=[o for o in new if o.type=='MESH' and (pick is None or pick in o.name)]
    if pick is not None and not keep: print('parts of',name,[o.name for o in new])
    for o in keep: mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw
    for o in new:
        if o not in keep: bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    pts=np.array([o.matrix_world@Vector(c) for o in keep for c in o.bound_box]);lo,hi=pts.min(0),pts.max(0);cen=Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]))
    for o in keep: o.matrix_world=Matrix.Translation(-cen)@o.matrix_world
    if tint or sat is not None:
        for o in keep:
            for mm in o.data.materials:
                b=[n for n in mm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];sk=b.inputs['Base Color']
                if not sk.links: continue
                src=sk.links[0].from_socket;h=mm.node_tree.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=1 if sat is None else sat;mm.node_tree.links.new(src,h.inputs['Color']);v=mm.node_tree.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=tint or (1,1,1);mm.node_tree.links.new(h.outputs[0],v.inputs[0]);mm.node_tree.links.new(v.outputs[0],sk)
    e=link(bpy.data.objects.new(name,None))
    for o in keep: mw=o.matrix_world.copy();o.parent=e;o.matrix_world=mw
    e.location=loc;e.rotation_euler=tuple(math.radians(a) for a in (rot or (0,0,rz)));e.scale=(s,)*3;e['size']=[float(x) for x in hi-lo];return e
