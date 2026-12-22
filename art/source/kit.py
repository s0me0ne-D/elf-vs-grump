"""Building blocks shared by the kitchen and the bedroom: walls, window, garlands, lights, small props."""
from detail import *
from chars import oldbrass,tuple_hex,bell
from room import crumple,gift
G=type('Kit',(),{})()
def materials(lit):
    """the timber, metal and wax of the house, the same as in the living room"""
    G.lit=lit
    G.dk=pbr('dk','wood_table_worn',1.1,'#4b2a18',.2,1.,.008,grime=.7,var=.5,wear=.6,wearcol='#a8774a',vary=1.).m
    k=dict(grime=.8,var=.5,wear=.5,wearcol='#a57d55',vary=1.);G.beam=pbr('beam','rough_wood',1.3,'#5d3d26',.6,1.4,.03,rot=(0,90,0),**k).m;G.beamy=pbr('beamy','rough_wood',1.3,'#5d3d26',.6,1.4,.03,rot=(90,0,0),**k).m;G.post=pbr('post','rough_wood',1.3,'#5d3d26',.6,1.4,.03,**k).m
    G.ceil=pbr('ceil','brown_planks_09',2.1,'#4d3320',.4,1.1,.02,grime=.8,var=.5,ao=.3).m;G.plank=pbr('plank','raw_plank_wall',1.4,'#8a6238',.3,1.4,.02,grime=.8,var=.6,wear=.6,wearcol='#cda46c',vary=1.).m
    i=M('iron','#232124',.55,Metallic=.8);i.bump(i.noise(i.co(),45,8,.7),.6,.006);G.iron=i.m;G.brass=oldbrass('brass','#b98a3a');G.copper=oldbrass('copper','#b5653a');G.ym=yarnmat('ryarn')
    w=M('wax','#e9d9b4',.45,Subsurface_Weight=.6,Subsurface_Scale=.04);w.bump(w.noise(w.co(),25,5),.3,.006);G.wax=w.m;G.seal=M('seal','#8e1f1c',.35,Coat_Weight=.4).m;G.mats=dict(yarn=G.ym,wax=G.seal)
    G.berry=M('berry','#a3161a',.18,Coat_Weight=.8).m;G.cone=pbr('cone','pine_bark',.10,'#6b452a',.2,1.,.006,vary=1.).m;G.flame=emis('cf','#ffc56a',22);G.tg=attrhair('needle',.38,.5,1.,.3);G.twig=attrhair('twigh',.6,.8,1.,.2)
    G.glow=[emis('b%d'%i,c,s*lit) for i,(c,s) in enumerate((('#ffc15c',7),('#ff5a2c',5),('#ffc15c',7),('#4fc9b8',3.5)))]
    c=M('cane','#f0e6d8',.18,Coat_Weight=.7);ws=c.n('TexWave',Scale=22.,Distortion=0.,bands_direction='DIAGONAL');c.l(c.co(),ws.inputs[0]);c.l(c.ramp(ws.outputs[1],[(.45,'#ece2d2'),(.5,'#a81d1b')]),c.b.inputs['Base Color']);G.cane=c.m
    p=M('paint','#e6d8b4',.85);p.l(p.ramp(p.noise(p.co(),75,8,.75),[(.36,0.),(.44,1.)]),p.b.inputs['Alpha']);G.paint=p.m;return G
def mix(m,f,a,b,kind='MIX',fac=None):
    x=m.n('Mix',data_type='RGBA',blend_type=kind)
    for v,s in((f if fac is None else fac,x.inputs[0]),(a,x.inputs[6]),(b,x.inputs[7])):
        if isinstance(v,str): s.default_value=lin(v)
        elif isinstance(v,(int,float)): s.default_value=v
        else: m.l(v,s)
    return x.outputs[2]
def plaster(name,col,dirt='#9a7d52',brick='#7a4a34',hole=.67):
    """old lime plaster: stains, hairline cracks, a few places where it came off"""
    m=M(name,col,.93);c=m.co();n=m.noise(c,1.5,8,.62,.8);base=m.ramp(n,[(.30,tuple_hex(col,.80)),(.52,col),(.75,tuple_hex(col,1.10))])
    st=m.ramp(m.noise(c,2.4,6,.62,1.6),[(.50,'#ffffff'),(.565,dirt),(.585,'#f3ead6'),(.85,'#e4d3b0')]);x=mix(m,.55,base,st,'MULTIPLY')
    d=m.n('VectorMath',operation='ADD');q=m.n('TexNoise',Scale=3.,Detail=6.);m.l(c,q.inputs['Vector']);s=m.n('VectorMath',operation='SCALE');s.inputs['Scale'].default_value=.5;m.l(q.outputs[1],s.inputs[0]);m.l(c,d.inputs[0]);m.l(s.outputs[0],d.inputs[1])
    v=m.n('TexVoronoi',Scale=1.6,feature='DISTANCE_TO_EDGE');m.l(d.outputs[0],v.inputs[0]);w=m.n('Math',operation='MULTIPLY_ADD');m.l(m.ramp(m.noise(c,1.1,3),[(.5,0.),(.62,1.)]),w.inputs[0]);w.inputs[1].default_value=-1.;w.inputs[2].default_value=1.;k=m.n('Math',operation='ADD',use_clamp=True);m.l(m.ramp(v.outputs[0],[(.0,0.),(.010,1.)]),k.inputs[0]);m.l(w.outputs[0],k.inputs[1]);crack=k.outputs[0]
    off=m.ramp(m.noise(c,1.9,9,.70,.3),[(hole,0.),(hole+.008,1.)]);under=m.ramp(m.noise(c,18,9,.7),[(.3,tuple_hex(brick,.6)),(.7,tuple_hex(brick,1.3))]);x=mix(m,crack,'#5b4630',x);x=mix(m,off,x,under)
    a=m.n('AmbientOcclusion',samples=6);a.inputs['Distance'].default_value=.3;x=mix(m,.75,x,m.ramp(a.outputs['AO'],[(.35,'#4a3622'),(.85,'#ffffff')]),'MULTIPLY');m.l(x,m.b.inputs['Base Color'])
    h=m.n('Math',operation='MULTIPLY_ADD');m.l(off,h.inputs[0]);h.inputs[1].default_value=-1.5;m.l(m.noise(c,38,9,.72),h.inputs[2]);g=m.n('Math',operation='MULTIPLY_ADD');m.l(crack,g.inputs[0]);g.inputs[1].default_value=.7;m.l(h.outputs[0],g.inputs[2]);b=m.bump(g.outputs[0],.6,.010);m.bump(m.noise(c,3.4,5),.8,.07,b);return m.m
def relief(name,tex,TS,tint,axis,a0,a1,z0,z1,fixed,sign,hole=None,res=.0065,depth=.10,off=(0,0),soot=None):
    """a wall whose scanned stones or bricks really stick out"""
    SD=np.asarray(Image.open(bpy.path.abspath(teximg(tex,'disp').filepath)).convert('L'),float)/255;n=SD.shape[0]-1;a=np.arange(a0,a1+res/2,res);z=np.arange(z0,z1+res/2,res);A,Z=np.meshgrid(a,z);h=map_coordinates(SD,[(1-((Z+off[1])/TS%1))*n,((A+off[0])/TS%1)*n],order=1,mode='wrap')*depth;e=np.minimum(np.minimum(A-a0,a1-A)/.05,1)
    if hole is not None: ho=hole(A,Z);e=np.minimum(e,np.clip(ho/.05,0,1))
    h=h*np.sqrt(np.clip(1-(1-np.clip(e,0,1))**2,0,1));P=np.stack([A,fixed+sign*h,Z] if axis=='x' else [fixed+sign*h,A,Z],-1).reshape(-1,3);i=np.arange(A.size).reshape(A.shape);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    if hole is not None: ok=(ho>0).ravel();f=f[ok[f].all(1)]
    m=M(name,rough=.9);s=m.n('SeparateXYZ');m.l(m.co(),s.inputs[0]);cb=m.n('CombineXYZ')
    for k,(so,of) in enumerate(((s.outputs[0 if axis=='x' else 1],off[0]),(s.outputs[2],off[1]))): q=m.n('Math',operation='MULTIPLY_ADD');m.l(so,q.inputs[0]);q.inputs[1].default_value=1/TS;q.inputs[2].default_value=of/TS;m.l(q.outputs[0],cb.inputs[k])
    t=m.n('TexImage');t.image=teximg(tex,'diff');m.l(cb.outputs[0],t.inputs[0]);g=m.n('VectorMath',operation='MULTIPLY');g.inputs[1].default_value=tuple(L3(tint)/meanlin(tex));m.l(t.outputs[0],g.inputs[0]);ao=m.n('AmbientOcclusion',samples=8);ao.inputs['Distance'].default_value=.09;x=mix(m,.85,g.outputs[0],m.ramp(ao.outputs['AO'],[(.25,'#241a12'),(.8,'#ffffff')]),'MULTIPLY')
    x=mix(m,.7,x,m.ramp(m.noise(m.co(),2.2,7,.65),[(.3,'#8a7a6c'),(.62,'#ffffff')]),'MULTIPLY')
    if soot: r=m.n('MapRange');[setattr(r.inputs[i],'default_value',v) for i,v in((1,soot[0]),(2,soot[1]),(3,.25),(4,1.))];m.l(s.outputs[2],r.inputs[0]);nn=m.n('Math',operation='MULTIPLY_ADD');m.l(m.noise(m.co(),2.2,7,.65),nn.inputs[0]);nn.inputs[1].default_value=.7;nn.inputs[2].default_value=-.35;aa=m.n('Math',operation='ADD',use_clamp=True);m.l(r.outputs[0],aa.inputs[0]);m.l(nn.outputs[0],aa.inputs[1]);x=mix(m,.8,x,m.ramp(aa.outputs[0],[(0,'#2b211a'),(.9,'#ffffff')]),'MULTIPLY')
    m.l(x,m.b.inputs['Base Color']);m.bump(m.noise(m.co(),75,9,.75),.7,.008);return mesh(name,P,f,m.m)
def floor(tex,size,tint,depth,X=3.4,Y=1.6,gain=1.,**k):
    m=pbr('floor',tex,size,tint,k.pop('desat',.2),.9,.012,grime=.75,var=k.pop('var',.5),ao=.35,gain=gain,**k);nx,ny=900,440;xs=np.linspace(-X,X,nx);ys=np.linspace(-1.72,Y,ny);GX,GY=np.meshgrid(xs,ys);D=np.asarray(Image.open(bpy.path.abspath(teximg(tex,'disp').filepath)).convert('L'),float)/255;n=D.shape[0]-1
    dz=map_coordinates(D,[(1-(GY/size%1))*n,(GX/size%1)*n],order=1,mode='wrap');P=np.stack([GX,GY,(dz-dz.mean())*depth+nz(np.stack([GX.ravel(),GY.ravel(),GX.ravel()*0],1),1.1).sum(1).reshape(GX.shape)*.0016],-1).reshape(-1,3);i=np.arange(nx*ny).reshape(ny,nx);return mesh('floor',P,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),m.m)
def boards(axis,a0,a1,fixed,sign,z1,mat,wid=(.085,.125),skip=None):
    """a run of upright planks along a wall"""
    x=a0
    while x<a1-.02:
        w=min(rng.uniform(*wid),(a1-x)/2);c=x+w
        if skip is None or not skip(c): hewn((c,fixed-sign*(.018+rng.uniform(-.004,.004)),z1/2) if axis=='x' else (fixed-sign*(.018+rng.uniform(-.004,.004)),c,z1/2),(w-.002,.018,z1/2) if axis=='x' else (.018,w-.002,z1/2),mat,.004,.03)
        x+=2*w
def beams(X,Y,H):
    hewn((0,-1.76,-.12),(X+.2,.06,.13),G.beam,.012,.05);hewn((0,Y-.07,H-.07),(X,.07,.08),G.beam,.014,.05);hewn((0,-1.72,H+.22),(X+.25,.07,.09),G.beam,.014,.06)
    for sg in(-1,1): hewn((sg*(X+.15),-.1,H/2),(.13,1.72,H/2+.15),G.beamy,.012,.09)
    for x in(-2.55,-.85,.85,2.55): hewn((x,0,H+.02),(.12,1.65,.13),G.beamy,.018,.05)
    mesh('ceil',[(-X-.2,-1.75,H+.15),(X+.2,-1.75,H+.15),(X+.2,Y,H+.15),(-X-.2,Y,H+.15)],[(0,1,2,3)],G.ceil,False)
def night(WX,Y,WZ,WW,WH,moon=None):
    """what is behind a window: frost on the glass, snowy hills, firs, falling flakes"""
    fr=M('frost','#dfeaff',.35,Coat_Weight=.5);c=fr.co();s=fr.n('SeparateXYZ');fr.l(c,s.inputs[0])
    def mt(op,a,b=None):
        q=fr.n('Math',operation=op)
        for i,z in enumerate((a,b)):
            if z is not None: fr.l(z,q.inputs[i]) if not isinstance(z,(int,float)) else setattr(q.inputs[i],'default_value',z)
        return q.outputs[0]
    ex=mt('DIVIDE',mt('ABSOLUTE',mt('PINGPONG',mt('ADD',s.outputs[0],-WX+WW),WW/2)),WW/2);ez=mt('DIVIDE',mt('ABSOLUTE',mt('SUBTRACT',s.outputs[2],WZ)),WH);f=mt('ADD',mt('MAXIMUM',mt('SUBTRACT',1.,ex),ez),mt('MULTIPLY',mt('SUBTRACT',fr.noise(c,11,10,.75,1.8),.5),.95));fr.l(fr.ramp(f,[(.62,.03),(.95,.55),(1.15,.85)]),fr.b.inputs['Alpha']);fr.bump(fr.noise(c,60,8,.8),.6,.004)
    mesh('glass',[(WX-WW,Y+.045,WZ-WH),(WX+WW,Y+.045,WZ-WH),(WX+WW,Y+.045,WZ+WH),(WX-WW,Y+.045,WZ+WH)],[(0,1,2,3)],fr.m,False)
    snow=M('snow','#eaf1ff',.65,Subsurface_Weight=.4,Subsurface_Scale=.05);snow.bump(snow.noise(snow.co(),30,8,.7),.5,.02);G.snow=snow.m;sky=M('sky','#000000');gr=sky.n('SeparateXYZ');sky.l(sky.co(),gr.inputs[0]);mr=sky.n('MapRange');mr.inputs[1].default_value=.8;mr.inputs[2].default_value=3.2;sky.l(gr.outputs[2],mr.inputs[0]);sky.l(mix(sky,sky.ramp(sky.noise(sky.co((.5,1,1.4)),1.1,8,.6),[(.45,0.),(.7,.55)]),sky.ramp(mr.outputs[0],[(0,'#8aa6dc'),(.35,'#4767ad'),(1,'#16234f')]),'#8b9cc6'),sky.b.inputs['Emission Color']);sky.b.inputs['Emission Strength'].default_value=.95
    mesh('sky',[(WX-6,7,-2),(WX+6,7,-2),(WX+6,7,7),(WX-6,7,7)],[(0,1,2,3)],sky.m,False)
    if moon: mm=M('moon','#000000');mm.l(mm.ramp(mm.noise(mm.co(),2.2,5,.6),[(.35,'#c9cfe0'),(.6,'#fff7df')]),mm.b.inputs['Emission Color']);mm.b.inputs['Emission Strength'].default_value=2.2;ball((WX+moon[0],6.6,WZ+moon[1]),(moon[2],.02,moon[2]),mm.m)
    def hill(cx,cy,w,h,sd): a=np.linspace(-1,1,60);A,B=np.meshgrid(a,a);Z=h*np.clip(1-A**2-B**2,0,1)**.6+nz(np.stack([A.ravel()*w,B.ravel(),A.ravel()*0+sd],1),2.2).sum(1).reshape(A.shape)*.05;i=np.arange(3600).reshape(60,60);mesh('hill',np.stack([cx+A*w,cy+B,Z+.7],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),snow.m)
    hill(WX-1.6,5.6,2.4,.42,1);hill(WX+.6,5.2,2.1,.30,5);nm=attrhair('pine',.5,.6,1.,.3)
    for x,yy,z,s in((-1.0,4.6,.85,.62),(.05,4.9,.80,.46),(-1.4,4.9,.95,.42),(.62,5.0,.86,.60)):
        n=2600;t=rng.random(n)**.7;a=rng.random(n)*6.283;R=(1-t)*.42*(.6+.4*np.abs(np.sin(t*24)))*s*1.6;p=np.stack([WX+x+R*np.cos(a)*rng.uniform(.4,1,n),yy+R*np.sin(a),z+t*2.*s],1);d=unit(np.stack([np.cos(a),np.sin(a),-.35+0*a],1));tt=np.linspace(0,1,3)[None,:,None];curvesP('pine',p[:,None]+d[:,None]*tt*.13*s,.016*s*(1-.8*np.linspace(0,1,3)[None]),nm,np.where((rng.random(n)<.42)[:,None],L3('#dfe9fb'),L3('#1f3c44')))
    fl=emis('flake','#dbe8ff',1.3)
    for i in range(130): ball((WX+rng.uniform(-1.2,1.2),rng.uniform(Y+.3,4.3),rng.uniform(WZ-1.2,WZ+1.2)),rng.uniform(.004,.014),fl,seg=8)
def window(WX,Y,WZ,WW,WH,mat):
    W=lambda c,h:hewn(c,h,mat,.004,.03,None,.18)
    for sg in(-1,1): W((WX+sg*(WW+.03),Y-.03,WZ),(.055,.07,WH+.08));W((WX,Y-.03,WZ+sg*(WH+.03)),(WW+.09,.07,.055))
    W((WX,Y+.03,WZ),(.022,.025,WH));W((WX,Y+.03,WZ+.12),(WW,.025,.022));W((WX,Y-.10,WZ-WH-.05),(WW+.14,.13,.03));night(WX,Y,WZ,WW,WH)
    for x,w,h in((WX-WW+.1,.24,.11),(WX,.30,.05),(WX+WW-.08,.20,.10)): ball((x,Y+.03,WZ-WH+.02),(w,.05,h),G.snow)
def cloth(x0,x1,z0,z1,y,mat,n=9,amp=.035,hem=0.,seed=0):
    """a hanging curtain with uneven folds; hem lets the lower edge wave"""
    nx,nz_=150,50;v=[];r=np.random.default_rng(seed);ph=r.uniform(0,6)
    for j in range(nz_+1):
        t=j/nz_
        for i in range(nx+1): q=i/nx;f=math.sin(q*n*6.283+ph+.9*math.sin(t*3+q*5));g=math.copysign(abs(f)**.75,f);v.append((x0+(x1-x0)*q+.006*math.sin(t*9+q*20)*t,y-amp*g*(.45+.55*t)-.010*math.sin(q*11+t*7),z1+(z0-z1)*t+hem*math.sin(q*n*6.283+ph)*(t>.97)))
    q=mesh('curtain',v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz_) for i in range(nx)],mat);q.modifiers.new('s','SOLIDIFY').thickness=.005;return q
def candle(x,y,z,h,r=.028,holder=True,light=1.5):
    o=[]
    if holder: o.append(lathe([(0,0),(.062,0),(.066,.010),(.05,.018),(.022,.024),(.018,.034),(.03,.042),(.046,.046),(.046,.056),(.032,.058),(0,.058)],G.brass,(x,y,z),40))
    z0=z+(.05 if holder else 0);nu,nv=48,40;a=np.linspace(0,6.283,nu,endpoint=False);ang=rng.uniform(0,6.283,7);ln=rng.uniform(.25,.95,7);vs=[]
    for j in range(nv):
        t=j/(nv-1);rr=np.full(nu,r*(1+.05*math.sin(t*9)))
        for A,Ln in zip(ang,ln):
            if t>1-Ln: rr=rr+.0065*np.exp(-((np.angle(np.exp(1j*(a-A))))/.20)**2)*(1.5 if abs(t-(1-Ln))<.06 else 1)
        vs.append(np.stack([x+rr*np.cos(a),y+rr*np.sin(a),np.full(nu,z0+h*t)+.006*np.sin(a*2+x*9)*(t>.99)],1))
    vs+=[np.stack([x+r*.72*np.cos(a),y+r*.72*np.sin(a),np.full(nu,z0+h-.007)],1),np.tile([[x,y,z0+h-.010]],(nu,1))];i=np.arange(nu*(nv+2)).reshape(nv+2,nu);o.append(mesh('wax',np.concatenate(vs),np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),G.wax))
    o+=[tube([(x,y,z0+h-.01),(x+.002,y,z0+h+.008),(x+.005,y,z0+h+.016)],.0022,G.iron),lathe([(.001,0),(.009,.012),(.0085,.028),(.004,.048),(.0005,.070)],G.flame,(x+.003,y,z0+h+.010),16)]
    if light: point((x,y-.02,z0+h+.05),light,'#ffb35c',.02)
    return o
def sprays(name,A,B,per,L,rad,snowy=0.):
    """needles in two combed ranks along every twig, like a real fir"""
    A=np.array(A);B=np.array(B);G1,G2,G3=L3('#2e5a35'),L3('#6d8f4a'),L3('#183522');i=np.repeat(np.arange(len(A)),per);N=len(i);u=rng.random(N);ax=unit(B-A)[i];sd=unit(np.cross(ax,V(0,0,1)+rng.normal(0,.02,3)));tp=np.cross(sd,ax);a=np.where(rng.random(N)<.5,1,-1)*rng.normal(1.25,.42,N);d=unit((sd*np.sin(a)[:,None]+tp*np.cos(a)[:,None])*.85+ax*rng.uniform(.45,.85,N)[:,None]);l=(L*rng.uniform(.65,1.1,N)*(1-.35*u))[:,None,None];t=np.linspace(0,1,4)[None,:,None];p=A[i]+(B-A)[i]*u[:,None]
    P=p[:,None]+d[:,None]*t*l+ax[:,None]*t**2*l*.25;tn=rng.random(len(A))[i];c=np.where((u>.72)[:,None],G2,G1)*(1-.5*tn[:,None])+G3*.5*tn[:,None];c=c*rng.uniform(.6,1.25,(N,1));k=rng.random(N)<snowy*(d[:,2]>-.2);c[k]=L3('#dfe8f5');o=curvesP(name,P,rad*np.array([[.9,1.,.85,.35]]),G.tg,c)
    n=len(A);T=np.linspace(0,1,4)[None,:,None];return [o,curvesP(name+'t',A[:,None]+(B-A)[:,None]*T,np.full((1,4),.0028),G.twig,np.tile(L3('#4a3220'),(n,1)))]
def pinecone(c,s,rx,rz,mat=None):
    vs=[];fs=[]
    for i in range(70): t=i/70;a=i*2.39996;R=.36*math.sin(math.pi*(t*.86+.10))**.75+.02;z=t*1.1;d=V(math.cos(a),math.sin(a),0);e=V(-math.sin(a),math.cos(a),0);w=.16*(1-t*.55);n=len(vs);vs+=[d*R*.35+e*w*.4+V(0,0,z),d*R*.35-e*w*.4+V(0,0,z),d*R-e*w*.75+V(0,0,z+.05),d*(R+.05)+V(0,0,z+.10),d*R+e*w*.75+V(0,0,z+.05)];fs.append((n,n+1,n+2,n+3,n+4))
    q=mesh('cone',np.array(vs)*s,fs,mat or G.cone,False);so=q.modifiers.new('s','SOLIDIFY');so.thickness=.035*s;q.location=c;q.rotation_euler=(math.radians(rx),0,math.radians(rz));return q
def garland(pts,dens,per=62,every=5,light=True,twigs=6,L=.10):
    """fir garland along a list of points, with cones, berries and small lights"""
    A=[];B=[]
    for p,q in zip(pts,pts[1:]):
        p,q=V(*p),V(*q);A.append(p);B.append(q+(q-p)*.4);u=unit(q-p)
        for k in range(twigs): d=unit(u*rng.uniform(.2,.6)*(1 if k%2 else .6)+rng.normal(0,.5,3));A.append(p);B.append(p+d*rng.uniform(.7,1.3)*L)
    sprays('garland',A,B,int(per*dens)+8,.038,.00125)
    for n,i in enumerate(range(3,len(pts)-1,every)):
        q=pts[i]
        if light: ball((q[0],q[1]-.05,q[2]+rng.uniform(-.045,.02)),.0145,G.glow[n%4],seg=16)
        if n%2: pinecone((q[0]+.07,q[1]-.05,q[2]-.01),.062,rng.uniform(60,130),rng.uniform(0,360))
        else: [ball((q[0]+.06+rng.normal(0,.012),q[1]-.06+rng.normal(0,.008),q[2]+rng.normal(0,.012)),.0095,G.berry,seg=16) for _ in range(5)]
LINE=[(-3.3,3.02),(-2.55,3.08),(-.85,3.08),(.85,3.08),(2.55,3.08),(3.3,3.02)]
def bulbs(LINE=LINE):
    """the string of coloured lights across the front beam: the same in every room, the game lights it part by part"""
    wire=M('wire','#1b2a1e',.7).m;cols=[];k=0
    for c in('#ffa62e','#ff3d1f','#1fb8a4','#ffc65c','#d92f5e'): m=M('bulb',c,.12,Coat_Weight=1.);m.b.inputs['Emission Color'].default_value=lin(c);m.b.inputs['Emission Strength'].default_value=1.7*G.lit;cols.append(m.m)
    for (x0,z0),(x1,z1) in zip(LINE,LINE[1:]):
        L=x1-x0;f=lambda t:(x0+L*t,-.98+.03*math.sin(x0*3+t*5),z0+(z1-z0)*t-.20*min(L,1.7)*4*t*(1-t)*.62);rope(np.array([f(t) for t in np.linspace(0,1,17)]),.0065,G.ym,'#22352a',2,1.4,False,0,200);n=max(2,int(L/.21))
        for j in range(n): x,y,z=f((j+.5)/n);tl=rng.normal(0,.22);group('bulb',[lathe([(0,.004),(.010,.004),(.0135,-.002),(.0135,-.028),(0,-.028)],wire,n=18),lathe([(.0005,-.090),(.007,-.083),(.014,-.070),(.0205,-.050),(.018,-.036),(.011,-.026)],cols[k%5],n=24)],(x,y,z-.004)).rotation_euler=(tl*.5,tl,0);k+=1
def many(name,places,pick=None,**k):
    """many copies of one scan: places = [(loc, rot in degrees, scale)]"""
    e=model(name,(0,0,0),0,1.,pick=pick,**k);out=[e]
    for loc,r,s in places[1:]:
        c=link(bpy.data.objects.new(name,None));out.append(c)
        for o in e.children: q=link(o.copy());q.parent=c;q.matrix_parent_inverse=o.matrix_parent_inverse.copy();q.matrix_basis=o.matrix_basis.copy()
    for c,(loc,r,s) in zip(out,places): c.location=loc;c.rotation_euler=[math.radians(a) for a in r];c.scale=(s,)*3
    return out
def tufted(I,cx,cy,hx,hy,N,tuft=(.022,.038),fringe='x'):
    """a rectangular rug whose every tuft takes its colour from the picture I"""
    a=np.stack([rng.uniform(-1,1,N),rng.uniform(-1,1,N)],1);px=((a[:,0]*.5+.5)*(I.shape[1]-1)).astype(int);py=((.5-a[:,1]*.5)*(I.shape[0]-1)).astype(int);c=I[py,px];c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);p=np.stack([cx+a[:,0]*hx,cy+a[:,1]*hy,np.zeros(N)],1);p[:,2]=.012+.014*np.clip(nz(p,2.4)[:,0],0,1)*np.clip(np.abs(a).max(1)-.6,0,1)*3;p[:,1]+=.018*np.sin(p[:,0]*2.1)
    w=np.clip(.6+.5*nz(p,1.5).sum(1)*.5,0,1)[:,None];c=c*(1-.28*w)+c.mean(1,keepdims=True)*.33*w;c=c*.66*rng.uniform(.68,1.18,(N,1))*(1-.25*np.clip(nz(p,5)[:,1:2],0,1));d=unit(np.stack([nz(p,3)[:,0]*.45+rng.normal(0,.28,N),nz(p,3.7,2)[:,1]*.45+rng.normal(-.08,.28,N),np.ones(N)],1));t=np.linspace(0,1,4)[None,:,None];l=rng.uniform(*tuft,N)[:,None,None];G.pile=attrhair('pile',.65,.42,1.,.15);curvesP('rug',p[:,None]+d[:,None]*t*l+rng.normal(0,.10,(N,3))[:,None]*t**2*l,.0021*np.array([[1.,1.,.95,.6]]),G.pile,c)
    g=np.linspace(-1,1,40);v=[(cx+x*hx*.997,cy+y*hy*.99+.018*math.sin((cx+x*hx)*2.1),.010) for y in(-1,1) for x in g];mesh('back',v,[(i,i+1,41+i,40+i) for i in range(39)],M('rb','#3a201b',.95).m,False)
    n=int(hy*110)*7;y=rng.uniform(-1,1,n);s=np.where(rng.random(n)<.5,1,-1);q=np.stack([cx+s*hx,cy+y*hy+.018*np.sin((cx+s*hx)*2.1),np.full(n,.016)],1);d=unit(np.stack([s,rng.normal(0,.35,n),0*s],1));t=np.linspace(0,1,6)[None,:,None];curvesP('fringe',q[:,None]+d[:,None]*t*rng.uniform(.045,.075,(n,1,1))+V(0,0,-.012)*t,np.full((1,6),.0019),G.pile,L3('#cdb98c')*rng.uniform(.6,1.1,(n,1)))
def web(c,sx,sz):
    c=V(*c);L=[c+V(sx*math.cos(a)*.42,-.10*math.sin(a*2),sz*math.sin(a)*.42) for a in np.linspace(.05,1.5,8)];wb=attrhair('web',.5,1.,1.,.1);Q=[[c+(q-c)*t for t in np.linspace(0,1,6)] for q in L]
    for r in(.25,.42,.6,.78,.95):
        for q0,q1 in zip(L,L[1:]): a,b=c+(q0-c)*r,c+(q1-c)*r;Q.append([a*(1-t)+b*t+(c-(a+b)/2)*.35*t*(1-t)*r for t in np.linspace(0,1,6)])
    curvesP('web',np.array(Q),np.full((1,6),.0007),wb,np.tile(L3('#cfd3d8'),(len(Q),1)))
def sack(c,s,mat,rz=0,seed=0,open_=False):
    f=lambda p:np.minimum(su(rbox(p,(0,0,.30),(.24,.17,.30),.12),ell(p,(0,0,.62),(.10,.08,.10)),.12),9.)+.014*np.sin(p[...,0]*23+seed+np.sin(p[...,2]*9))*np.clip(p[...,2]*2.2,0,1)+.010*np.sin(p[...,2]*17+p[...,0]*8+seed)
    o=[sculpt('sack',f,(-.36,-.3,-.05),(.36,.3,.86),.02,mat)];r=.105;v=[(r*(1+.55*t+.16*math.sin(a*7+seed)*t)*math.cos(a),r*.8*(1+.55*t+.16*math.sin(a*7+seed)*t)*math.sin(a),.66+.12*t) for t in np.linspace(0,1,5) for a in np.linspace(0,6.283,64,endpoint=False)];q=mesh('ruff',v,[(j*64+i,j*64+(i+1)%64,(j+1)*64+(i+1)%64,(j+1)*64+i) for j in range(4) for i in range(64)],mat);q.modifiers.new('s','SOLIDIFY').thickness=.008;o.append(q)
    o+=rope([(.115*math.cos(a),.095*math.sin(a),.665) for a in np.linspace(0,6.283,20,endpoint=False)],.012,G.ym,'#8c6a3a',3,1.2);return group('sack',o,c,rz,s)
def board(lines,w,h,size,loc,ry=0,z=-.0185):
    """a hanging plank with painted words"""
    s=[hewn((0,0,0),(w,.016,h),G.plank,.004,.02,None,.35)];n=len(lines);[s.append(text(t,G.paint,k,(0,-.0185,(h*2/n)*((n-1)/2-i)),rng.uniform(-1,1),.0012)) for i,(t,k) in enumerate(zip(lines,size))]
    for sx in(-1,1): s+=rope([(sx*w*.65,-.004,h*.9),(sx*w*.35,.0,h*.9+w*.27),(0,-.005,h*.9+w*.52)],.0055,G.ym,'#a98a5a',3,1.,False,2,120)
    s.append(ball((0,-.01,h*.9+w*.52),.011,G.iron));e=group('board',s,loc);e.rotation_euler=(0,math.radians(ry),0);return e
