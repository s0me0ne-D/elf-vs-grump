from chars import *
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFilter
import os
HERE=os.path.dirname(os.path.abspath(__file__))
def imgmat(name,arr,rough=.7,size=(1,1),axis='XZ',off=(0,0),nonc=None,**k):
    """material from a numpy image, mapped in object space (metres per tile = size)"""
    h,w=arr.shape[:2];im=bpy.data.images.new(name,w,h);px=np.ones((h,w,4),np.float32);px[...,:3]=arr[::-1];im.pixels.foreach_set(px.ravel());im.pack()
    m=M(name,rough=rough,**k);s=m.n('SeparateXYZ');m.l(m.co(),s.inputs[0]);c=m.n('CombineXYZ')
    for i,a in enumerate(axis):
        q=m.n('Math',operation='MULTIPLY_ADD');q.inputs[1].default_value=1/size[i];q.inputs[2].default_value=off[i];m.l(s.outputs['XYZ'.index(a)],q.inputs[0]);m.l(q.outputs[0],c.inputs[i])
    t=m.n('TexImage');t.image=im;m.l(c.outputs[0],t.inputs[0]);m.l(t.outputs[0],m.b.inputs['Base Color']);m.tex=t;return m
def paper_img(S=768):
    """hand-drawn tile: sprigs of holly on a striped ground, tone on tone"""
    A=2;im=Image.new('RGB',(S*A,S*A),(36,74,72));d=ImageDraw.Draw(im);W=S*A
    for i in range(0,W,W//4): d.rectangle((i,0,i+W//8,W),fill=(41,82,79))
    for i in range(0,W,W//4):
        for e in(0,W//8): d.line((i+e,0,i+e,W),fill=(112,100,66),width=5)
    def leaf(x,y,a,L,w,col):
        pts=[]
        for sd in(1,-1):
            r=[]
            for t in np.linspace(0,1,13):
                b=math.sin(math.pi*t)**.8*w*(1+.28*math.cos(t*6*math.pi*1.0));r.append((t*L,sd*b))
            pts+=r if sd>0 else r[::-1]
        c,s=math.cos(a),math.sin(a);d.polygon([(x+p*c-q*s,y+p*s+q*c) for p,q in pts],fill=col);d.line((x,y,x+L*.9*c,y+L*.9*s),fill=(36,70,68),width=4)
    def sprig(x,y,f):
        c1,c2=(98,122,92),(82,108,86)
        for k in range(3): leaf(x,y-f*20-k*f*78,-math.pi/2*f+.95,120-22*k,26-4*k,c1);leaf(x,y-f*20-k*f*78,-math.pi/2*f-.95,120-22*k,26-4*k,c2)
        d.line((x,y+f*70,x,y-f*190),fill=(138,120,76),width=7);leaf(x,y-f*180,-math.pi/2*f,90,20,c1)
        for a,b in((-16,0),(16,4),(0,-24)): d.ellipse((x+a-15,y+b-15,x+a+15,y+b+15),fill=(158,74,56));d.ellipse((x+a-9,y+b-10,x+a-2,y+b-3),fill=(206,140,104))
    for ox in(-W,0,W):
        for oy in(-W,0,W):
            for i in range(4): sprig(ox+W/16+i*W/4 ,oy+(W*.28 if i%2 else W*.78),1)
    im=im.resize((S,S),Image.LANCZOS);return np.asarray(im,np.float32)/255
def age(m,amount=.35):
    """dirt, fading and soft wear multiplied over any image material"""
    lk=m.b.inputs['Base Color'].links[0];src=lk.from_socket;c=m.co()
    a=m.ramp(m.noise(c,1.3,9,.65,.6),[(.28,1-amount),(.62,1.08)]);b=m.ramp(m.noise(c,38,5,.7),[(.3,.86),(.6,1.)])
    for f in(a,b):
        x=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');x.inputs[0].default_value=1;m.l(src,x.inputs[6]);m.l(f,x.inputs[7]);src=x.outputs[2]
    m.l(src,m.b.inputs['Base Color'])
def rubble(name,x0,x1,z0,z1,y,size=.2,hole=None,res=.008,depth=.085,seed=1,flat=1.45):
    """wall of rounded field stones from a relaxed voronoi pattern, really displaced"""
    g=np.random.default_rng(seed);n=int((x1-x0)*(z1-z0)/size**2*1.15);P=np.stack([g.uniform(x0-.1,x1+.1,n),g.uniform(z0-.1,z1+.1,n)],1);sc=V(1,flat)
    Q=np.stack([g.uniform(x0-.1,x1+.1,40000),g.uniform(z0-.1,z1+.1,40000)],1)
    for _ in range(5):
        i=cKDTree(P*sc).query(Q*sc)[1]
        for k in range(n):
            m=i==k
            if m.any(): P[k]=P[k]*.35+Q[m].mean(0)*.65
    xs=np.arange(x0,x1+res/2,res);zs=np.arange(z0,z1+res/2,res);X,Z=np.meshgrid(xs,zs);G=np.stack([X.ravel(),Z.ravel()],1)
    w=nz(np.stack([G[:,0],G[:,1],G[:,0]*0],1),9)[:,:2]*.010+nz(np.stack([G[:,0],G[:,1],G[:,0]*0],1),31)[:,:2]*.004
    D,I=cKDTree(P*sc).query((G+w)*sc,k=2);e=(D[:,1]-D[:,0])
    if hole is not None: e=np.minimum(e,np.clip(hole(G),0,None)*1.6)
    e=np.minimum(e,1.5*np.minimum(np.minimum(G[:,0]-x0,x1-G[:,0]),1));t=np.clip(e/.075,0,1);prof=np.sqrt(1-(1-t)**2)
    bulge=g.uniform(.45,1.,n)[I[:,0]];tilt=((G-P[I[:,0]])*g.uniform(-.12,.12,(n,2))[I[:,0]]).sum(1)
    q=np.stack([G[:,0]*1.,G[:,1],I[:,0]*3.],1);rough=nz(q,14).sum(1)*.0022+nz(q,37,1).sum(1)*.0014+nz(q,80,2).sum(1)*.0007
    H=depth*prof*bulge+(tilt+rough)*prof;v=np.stack([G[:,0],y-H,G[:,1]],1);nx=len(xs);N=len(G);idx=np.arange(N).reshape(len(zs),nx)
    f=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
    if hole is not None: ok=hole(G)>0;f=f[ok[f].all(1)]
    m=M(name+'m',rough=.88);ob=mesh(name,v,f,m.m);at=ob.data.color_attributes.new('col','FLOAT_COLOR','POINT')
    pal=np.array([lin(c)[:3] for c in('#8d8276','#a3937f','#77716c','#b3a48e','#6a6663','#94806a','#7f8488')]);col=pal[g.integers(0,len(pal),n)]*g.uniform(.75,1.2,(n,1));mor=np.array(lin('#4a433d')[:3]);k=np.clip((t-.05)/.35,0,1)[:,None]
    c4=np.ones((N,4),np.float32);c4[:,:3]=mor*(1-k)+col[I[:,0]]*k;at.data.foreach_set('color',c4.ravel())
    vc=m.n('VertexColor',layer_name='col');co=m.co();x=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');x.inputs[0].default_value=1;m.l(vc.outputs[0],x.inputs[6]);m.l(m.ramp(m.noise(co,16,9,.68),[(.3,.5),(.5,.95),(.72,1.2)]),x.inputs[7])
    # soot climbing from the fire
    s=m.n('SeparateXYZ');m.l(co,s.inputs[0]);so=m.ramp(m.noise(co,3,4),[(.3,.6),(.7,1.)]);y2=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');y2.inputs[0].default_value=.6;m.l(x.outputs[2],y2.inputs[6]);m.l(so,y2.inputs[7]);m.l(y2.outputs[2],m.b.inputs['Base Color'])
    m.bump(m.noise(co,60,9,.7),.6,.008);return ob
def text(s,mat,size,loc,ry=0,ext=.004):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.extrude=ext;c.bevel_depth=.0015;c.align_x='CENTER';c.align_y='CENTER';c.materials.append(mat)
    o=link(bpy.data.objects.new('t',c));o.location=loc;o.rotation_euler=(math.radians(90),math.radians(ry),0);return o
