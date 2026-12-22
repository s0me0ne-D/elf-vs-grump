from lib import *
def eye(c,r,look,iris,obs,lidmat,lid=.35,tilt=0,low=.0,pupil=.945,lash=None):
    """eyeball with modelled iris; look = unit direction in character space"""
    m=M('eye','#f4efe6',.12,Coat_Weight=1.,Subsurface_Weight=.1)
    co=m.co(); s=m.n('SeparateXYZ');m.l(co,s.inputs[0])
    # local -Y is the gaze direction
    mt=m.n('Math',operation='MULTIPLY');mt.inputs[1].default_value=-1;m.l(s.outputs[1],mt.inputs[0])
    dk=tuple(x*.22 for x in lin(iris)[:3])
    col=m.ramp(mt.outputs[0],[(0,'#d9b9ae'),(.55,'#efe6dc'),(.79,'#f4eee6'),(.81,'#20140f'),(.835,iris),(pupil-.03,iris),(pupil,'#050404')])
    cb=m.n('CombineXYZ');m.l(s.outputs[0],cb.inputs[0]);m.l(s.outputs[2],cb.inputs[1]);nv=m.n('VectorMath',operation='NORMALIZE');m.l(cb.outputs[0],nv.inputs[0])
    fib=m.ramp(m.noise(nv.outputs[0],9,5,.7),[(.3,.45),(.7,1.5)]);mk=m.ramp(mt.outputs[0],[(.80,0.),(.83,1.)])
    x=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');m.l(mk,x.inputs[0]);m.l(col,x.inputs[6]);m.l(fib,x.inputs[7]);m.l(x.outputs[2],m.b.inputs['Base Color'])
    e=ball(c,r,m.m,'eye',48); e.rotation_euler=Vector(look).to_track_quat('-Y','Z').to_euler(); obs.append(e)
    # eyelids: slightly larger shell cut by a plane
    def shell(up,amount,name):
        prof=[(max(1e-4,math.sin(a)),math.cos(a)) for a in np.linspace(0,math.pi*amount,16)]
        o=lathe(prof,lidmat,c,40,name); o.scale=(r*1.07,r*1.07,r*1.07)
        so=o.modifiers.new('so','SOLIDIFY');so.thickness=.10
        o.rotation_euler=(math.radians((28 if up else 180-18)),math.radians(tilt),0)
        obs.append(o)
    if lid: shell(1,lid,'lidU')
    if lid and lash:
        a=math.pi*lid; q=[(math.sin(a)*math.cos(t)*r*1.09,math.sin(a)*math.sin(t)*r*1.09,math.cos(a)*r*1.09) for t in np.linspace(math.pi*1.06,math.pi*1.94,14)]
        o=tube(q,r*.045,lash,'lash');o.location=c;o.rotation_euler=(math.radians(28),math.radians(tilt),0);obs.append(o)
    if low: shell(0,low,'lidL')
def grump(step=.014,dens=1.):
    o=[]
    skin=M('gskin','#5d4a72',.55,Subsurface_Weight=.25,Subsurface_Scale=.03);skin.bump(skin.noise(skin.co(),60),.2,.004)
    nose=M('gnose','#8d3f5c',.38,Subsurface_Weight=.4,Subsurface_Scale=.05,Coat_Weight=.25,Coat_Roughness=.35);nose.bump(nose.noise(nose.co(),45),.25,.004)
    furm=hairmat('gfur','#6d4f96',.38,.22); tash=hairmat('gtash','#cfc3b4',.3,.3); brow=hairmat('gbrow','#bdb0a6',.3,.3); guard=hairmat('gguard','#9a7cc4',.3,.3); under=hairmat('gunder','#4a3273',.45,.25)
    def body(p):
        d=ell(p,(0,0,.72),(.56,.47,.56)); d=su(d,ell(p,(0,-.02,1.36),(.40,.35,.38)),.22)
        d=su(d,ell(p,(0,-.22,1.24),(.30,.2,.19)),.1)
        for s in(-1,1): d=su(d,cap(p,(s*.24,0,.36),(s*.26,-.02,.12),.17),.08); d=su(d,ell(p,(s*.36,-.0,1.48),(.09,.06,.1)),.06)
        for s in(-1,1): d=ss(d,ell(p,(s*.15,-.37,1.46),(.105,.09,.10)),.05)
        return d
    palm=M('gpalm','#6b4a78',.5,Subsurface_Weight=.2,Subsurface_Scale=.03);palm.bump(palm.noise(palm.co(),55),.35,.006)
    A={1:[(.40,0,1.06),(.70,-.03,.80),(.52,-.44,.86)],-1:[(-.40,0,1.06),(-.72,.02,.84),(-.60,-.30,.60)]}
    b=sculpt('gbody',body,(-.8,-.7,-.1),(.8,.65,1.9),step,skin.m);o.append(b)
    arms=[]
    for s in(-1,1):
        a=sculpt('garm',lambda p:chain(p,A[s],[.15,.125,.12],.06),(-1,-.7,.3),(1,.3,1.35),step,skin.m);o.append(a);arms.append(a)
        h=V(*A[s][2])
        def hand(p,h=h,s=s):
            d=ell(p,h,(.12,.12,.12))
            if s>0: # wraps around the mug
                for i in range(3): z=h[2]+.07-.088*i; d=su(d,chain(p,[(h[0]-.0,h[1]-.07,z),(h[0]-.10,h[1]-.175,z-.005),(h[0]-.19,h[1]-.175,z-.012)],[.045,.043,.038],.015),.014)
            else: # fist on the hip side
                for i in range(3): x=h[0]-.07+.07*i; d=su(d,chain(p,[(x,h[1]-.07,h[2]+.02),(x,h[1]-.12,h[2]-.06),(x+.005,h[1]-.07,h[2]-.13)],[.045,.044,.038],.015),.014)
                d=su(d,cap(p,(h[0]+.09,h[1]-.02,h[2]+.03),(h[0]+.13,h[1]-.10,h[2]-.05),.042),.02)
            return d
        hd=sculpt('ghand',hand,tuple(h-.36),tuple(h+.3),.009,palm.m);o.append(hd)
        o.append(fur('hfur',hd,int(16000*dens),.045,.0015,furm,lambda p,n:(np.linalg.norm(p-h,axis=1)<.135)&(n[:,1]<.4)&(rng.random(len(p))<.8),down=.6))
    # vest: a thick shell around the body with an open V neck
    vest=knit('vest','#d39a2d','#a8432f',46,0)
    def vf(p):
        d=body(p)-.05; d=np.maximum(d,-(body(p)-.012))
        z=p[...,2]; d=su(-(.05-np.abs(np.maximum(d,-9)))*0+d,d,.001)
        top=1.19-.0*z; d=-su(-d,-(z-top),.02); d=-su(-d,-(.42-z),.02)
        d=ss(d,ell(p,(0,-.5,1.20),(.20,.32,.36)),.03)
        for s in(-1,1): d=ss(d,ell(p,(s*.56,0,1.02),(.25,.20,.20)),.03)
        return d
    o.append(sculpt('vest',vf,(-.8,-.7,.3),(.8,.7,1.25),step*.8,vest))
    hem=knit('hem','#a8432f',None,46)
    ang=np.linspace(0,2*np.pi,40,endpoint=False)
    def ring(z,off,r):
        pts=[]
        for a in ang:
            t=np.linspace(.1,.9,400);q=np.stack([np.cos(a)*t,np.sin(a)*t,np.full_like(t,z)],-1);i=np.argmin(np.abs(body(q)-off));pts.append(q[i])
        return tube(pts,r,hem,'hem',closed=True)
    o.append(ring(.44,.035,.036))
    # ribbing round the arm holes, a sewn-on patch, a watch chain
    for sg in(-1,1):
        pts=[]
        for a in np.linspace(0,2*np.pi,26,endpoint=False):
            y=.205*np.cos(a);z=1.02+.205*np.sin(a);t=np.linspace(.1,.8,500);q=np.stack([sg*t,np.full_like(t,y),np.full_like(t,z)],-1);pts.append(q[np.argmin(np.abs(body(q)-.034))])
        o.append(tube(pts,.026,hem,'rib',closed=True))
    pts=[]
    for t in np.linspace(0,1,15):
        z=1.165-.36*t if t<1 else .8;xx=.02+.185*math.cos(t*math.pi/2)**.8;yy=np.linspace(-.7,0,700);q=np.stack([np.full(700,xx),yy,np.full(700,z)],-1);pts.append(q[np.argmin(np.abs(body(q)-.036))])
    for sg in(-1,1): o.append(tube([(sg*p[0],p[1],p[2]) for p in pts],.024,hem,'vrib'))
    def on(x,z,off=.056):
        yy=np.linspace(-.75,0,750);q=np.stack([np.full(750,x),yy,np.full(750,z)],-1);return q[np.argmin(np.abs(body(q)-off))]
    pm=M('patch','#3f6f73',.9,Sheen_Weight=.4);w=pm.n('TexChecker',Scale=26.);pm.l(pm.co(),w.inputs[0]);w.inputs[1].default_value=lin('#3f6f73');w.inputs[2].default_value=lin('#2c4f57');pm.l(w.outputs[0],pm.b.inputs['Base Color'])
    n=9;vs=[on(-.30+.17*i/(n-1)+.012*j/(n-1),.58+.15*j/(n-1)-.02*i/(n-1),.060) for j in range(n) for i in range(n)]
    q=mesh('patch',vs,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],pm.m);q.modifiers.new('s','SOLIDIFY').thickness=.008;o.append(q)
    thr=M('thread','#f0e2c8',.8).m
    for k in range(20):
        e,t=divmod(k,5);t=(t+.5)/5;i,j=[(t,0),(1,t),(1-t,1),(0,1-t)][e];di,dj=[(0,1),(-1,0),(0,-1),(1,0)][e]
        f=lambda i,j:on(-.30+.17*i+.012*j,.58+.15*j-.02*i,.068);o.append(tube([f(i-di*.07,j-dj*.07),f(i+di*.09,j+dj*.09)],.0035,thr))
    brs=M('chain','#d8a648',.22,Metallic=1.).m
    for k in range(17):
        t=k/16;q=on(.02+.24*t,.70-.075*math.sin(t*math.pi)+.0*t,.072);c=tube([(.011*math.cos(a),.0,.0075*math.sin(a)) for a in np.linspace(0,6.283,10,endpoint=False)],.0032,brs,closed=True);c.location=q;c.rotation_euler=(math.radians(70*(k%2)),math.radians(20-40*t),0);o.append(c)
    but=M('btn','#5a3320',.3,Coat_Weight=.6).m
    for z in(.86,.70,.54):
        y=-.7+np.argmin(np.abs(body(np.stack([np.zeros(700),np.linspace(-.7,0,700),np.full(700,z)],-1))-.055))*.001
        x=lathe([(0,.012),(.022,.010),(.034,.018),(.04,.010),(.038,0),(0,0)],but,(0,y,z),28);x.rotation_euler=(math.radians(90),0,0);o.append(x)
    # horns, ringed
    horn=M('horn','#cdb58c',.4,Coat_Weight=.3,Subsurface_Weight=.15,Subsurface_Scale=.02);w=horn.n('TexWave',Scale=9.,Distortion=2.);horn.l(horn.co(),w.inputs[0]);w.bands_direction='X'
    horn.l(horn.ramp(w.outputs[1],[(0,'#8d7450'),(.6,'#dcc79f')]),horn.b.inputs['Base Color']);horn.bump(w.outputs[1],.5,.015)
    for s in(-1,1):
        o.append(tube([(s*.22,0,1.60),(s*.33,.02,1.74),(s*.47,.02,1.74),(s*.53,-.03,1.62),(s*.47,-.08,1.54)],[.085,.08,.06,.036,.008],horn.m,'horn',24))
    # face
    look=unit(V(-.72,-.9,-.12))
    for s in(-1,1): eye((s*.148,-.325,1.462),.094,look,'#c77a1e',o,skin.m,.36,s*-16,.2)
    o.append(sculpt('gnose',lambda p:su(su(ell(p,(0,-.49,1.345),(.115,.10,.095)),ell(p,(.075,-.44,1.32),(.055,.055,.05)),.04),ell(p,(-.075,-.44,1.32),(.055,.055,.05)),.04),(-.2,-.65,1.2),(.2,-.3,1.5),.008,nose.m))
    # moustache: two heavy swept locks
    for s in(-1,1):
        N=int(9000*dens);u=rng.random(N);v=rng.normal(0,1,(N,2))*.034
        root=np.stack([s*(.01+u*.20),-.42+u*.09+v[:,0]*.5,1.275-u*.02+v[:,1]],1)
        d=unit(np.stack([s*(.45+.75*u),-.38+.1*u,-.62+.28*u],1)+rng.normal(0,.06,(N,3)))
        bend=np.stack([s*np.full(N,.42),np.full(N,.16),.30+.35*u],1)
        o.append(strands('tash',root,d,rng.uniform(.17,.27,N),.0021,tash,bend,8,.1))
        N=int(2600*dens);u=rng.random(N);v=rng.normal(0,1,(N,2))
        root=np.stack([s*(.035+u*.215),-.405+u*u*.09-.0*u+v[:,0]*.008,1.545+u*.065+v[:,1]*.013],1)
        d=unit(np.stack([s*np.full(N,.9),np.full(N,-.55),.15+.45*u],1)+rng.normal(0,.12,(N,3)))
        o.append(strands('brow',root,d,rng.uniform(.05,.095,N),.0024,brow,np.stack([s*np.full(N,.1),np.full(N,.2),np.full(N,-.45)],1),6,.1))
    def mask(p,n):
        x,y,z=p.T; k=np.ones(len(p),bool)
        k&=~((z<1.06)&(z>.46)&(np.abs(x)<.52)&(rng.random(len(p))<.965)&~((np.abs(np.abs(x)-.52)<.1)&(z>.9)))
        for s in(-1,1): k&=((x-s*.148)/.108)**2+((z-1.462)/.10)**2+((y+.35)/.16)**2>1
        k&=((x/.12)**2+((z-1.34)/.09)**2>1)|(y>-.1)
        return k&(z>.09)
    fl=lambda p:np.where((p[:,1]<-.15)&(p[:,2]>1.1),.045,.085)+.05*np.clip(p[:,2]-1.62,0,.2)*3
    o.append(fur('gfur',b,int(210000*dens),fl,.0016,furm,mask,swirl=.55,clump=.75,cs=.045))
    o.append(fur('gunder',b,int(70000*dens),lambda p:fl(p)*.7,.0022,under,mask,swirl=.3))
    o.append(fur('gguard',b,int(26000*dens),lambda p:fl(p)*1.45,.0015,guard,mask,down=.7,swirl=.7,clump=.9,cs=.07))
    for s,a in zip((-1,1),arms):
        h=V(*A[s][2]); o.append(fur('afur',a,int(56000*dens),.085,.0016,furm,lambda p,n:np.linalg.norm(p-h,axis=1)>.10))
    # slippers
    sl=M('slip','#6b2430',.9,Sheen_Weight=.15);sl.bump(sl.noise(sl.co(),90),.3,.004)
    cuff=hairmat('cuff','#e8dcc8',.5,.1)
    for s in(-1,1):
        q=sculpt('slip',lambda p:np.maximum(su(ell(p,(s*.27,-.14,.075),(.155,.26,.12)),ell(p,(s*.26,.02,.11),(.17,.17,.12)),.06),-p[...,2]+.005),(-.6,-.5,-.02),(.6,.3,.3),.012,sl.m);o.append(q)
        a=rng.random(9000)*2*np.pi;c=np.stack([s*.26+.185*np.cos(a),-.02+.185*np.sin(a),.175+rng.normal(0,.016,9000)],1);d=unit(np.stack([np.cos(a),np.sin(a),rng.normal(0,.7,9000)],1)+rng.normal(0,.35,(9000,3)))
        o.append(strands('cuff',c-d*.02,d,rng.uniform(.03,.06,9000),.0014,cuff,None,4))
    # mug
    h=V(*A[1][2])+V(-.15,-.045,.035)
    mg=M('mug','#e9e2d2',.18,Coat_Weight=.8); o.append(lathe([(0,-.11),(.085,-.11),(.095,-.095),(.098,.12),(.092,.127),(.086,.12),(.084,.07),(0,.07)],mg.m,tuple(h),40,'mug'))
    o.append(lathe([(0,.085),(.084,.085)],M('cocoa','#3b1d10',.15).m,tuple(h),32))
    o.append(lathe([(.099,-.05),(.1005,-.045),(.1005,.005),(.099,.01)],M('band','#2f6f78',.2).m,tuple(h),40))
    return o
def bell(c,r,mat,dark):
    q=[ball(c,r,mat,'bell',28)]
    q.append(lathe([(r*1.0,-.05*r),(r*1.07,0),(r*1.0,.05*r)],mat,c,28))
    s=box((c[0],c[1],c[2]-r*.93),(r*.6,r*.09,r*.12),dark,.001);q.append(s)
    q.append(tube([(c[0]-r*.25,c[1],c[2]+r*.95),(c[0],c[1],c[2]+r*1.45),(c[0]+r*.25,c[1],c[2]+r*.95)],r*.09,mat));return q
def felt(name,col,sc=150):
    m=M(name,col,.95,Sheen_Weight=.35,Sheen_Roughness=.5)
    n=m.noise(m.co(),7,6);h=m.n('HueSaturation');rr=m.n('MapRange');rr.inputs['To Min'].default_value=.62;rr.inputs['To Max'].default_value=1.3;m.l(n,rr.inputs[0]);m.l(rr.outputs[0],h.inputs['Value']);h.inputs['Color'].default_value=lin(col);m.l(h.outputs[0],m.b.inputs['Base Color'])
    m.bump(m.noise(m.co(),sc,3,.7),.5,.005);return m.m
def elf(step=.009,dens=1.):
    o=[];hd=[]   # hd = parts that turn with the head
    skin=M('eskin','#e2a27a',.5,Subsurface_Weight=.22,Subsurface_Scale=.022)
    skin.b.inputs['Subsurface Radius'].default_value=(1,.3,.16)
    c=skin.co();mx=skin.n('Mix',data_type='RGBA');mx.inputs[6].default_value=lin('#e6a880');mx.inputs[7].default_value=lin('#d25f48')
    acc=None
    for q,r in(((.125,-.15,.885),.08),((-.125,-.15,.885),.08),((0,-.25,.915),.05),((.44,.03,1.08),.15),((-.44,.03,1.08),.15)):
        v=skin.n('VectorMath',operation='DISTANCE');skin.l(c,v.inputs[0]);v.inputs[1].default_value=q
        k=skin.ramp(v.outputs['Value'],[(0,.7),(r,0.)])
        if acc is None: acc=k
        else: a=skin.n('Math',operation='MAXIMUM');skin.l(acc,a.inputs[0]);skin.l(k,a.inputs[1]);acc=a.outputs[0]
    skin.l(acc,mx.inputs[0])
    fk=skin.n('TexVoronoi',Scale=52.);skin.l(c,fk.inputs[0]);spot=skin.ramp(fk.outputs[0],[(.16,1.),(.26,0.)])
    zone=None
    for q in((.09,-.17,.905),(-.09,-.17,.905),(0,-.22,.93)):
        v=skin.n('VectorMath',operation='DISTANCE');skin.l(c,v.inputs[0]);v.inputs[1].default_value=q;k=skin.ramp(v.outputs['Value'],[(.03,.55),(.085,0.)])
        if zone is None: zone=k
        else: a=skin.n('Math',operation='MAXIMUM');skin.l(zone,a.inputs[0]);skin.l(k,a.inputs[1]);zone=a.outputs[0]
    a=skin.n('Math',operation='MULTIPLY');skin.l(spot,a.inputs[0]);skin.l(zone,a.inputs[1])
    m2=skin.n('Mix',data_type='RGBA');skin.l(a.outputs[0],m2.inputs[0]);skin.l(mx.outputs[2],m2.inputs[6]);m2.inputs[7].default_value=lin('#a4532c');skin.l(m2.outputs[2],skin.b.inputs['Base Color'])
    skin.bump(skin.noise(c,170,3),.12,.002)
    def head(p):
        d=ell(p,(0,0,.975),(.20,.185,.195)); d=su(d,ell(p,(0,-.055,.855),(.12,.12,.095)),.09)
        for s in(-1,1):
            d=su(d,ell(p,(s*.108,-.115,.882),(.07,.062,.055)),.045)
            d=ss(d,ell(p,(s*.080,-.205,.978),(.062,.055,.060)),.04)
            d=su(d,cap(p,(s*.035,-.185,1.045),(s*.12,-.155,1.05),.018),.035)      # brow ridge
            e=chain(p,[(s*.18,.02,.95),(s*.29,.035,1.01),(s*.40,.04,1.07),(s*.47,.05,1.15)],[.05,.05,.028,.006],.03)
            e=ss(e,chain(p,[(s*.215,-.035,.955),(s*.30,-.02,1.01),(s*.39,.005,1.07)],[.024,.029,.010],.02),.018)
            d=su(d,e,.03)
        d=su(d,ell(p,(0,-.205,.925),(.024,.035,.045)),.03); d=su(d,ell(p,(0,-.222,.908),(.032,.034,.028)),.022)
        for s in(-1,1): d=su(d,ell(p,(s*.024,-.205,.900),(.016,.02,.014)),.012);d=ss(d,ell(p,(s*.013,-.226,.886),(.008,.012,.007)),.006)
        # closed, amused lips
        q=p.copy();x=p[...,0]+.008;q[...,2]=p[...,2]-x*x*5.5-.10*x
        d=su(d,ell(q,(-.008,-.172,.836),(.046,.024,.010)),.014);d=su(d,ell(q,(-.008,-.170,.818),(.036,.026,.012)),.014);d=ss(d,cap(q,(-.066,-.196,.8275),(.050,-.196,.8275),.0055),.006)
        for s in(-1,1): d=ss(d,ell(q,(-.008+s*.066,-.175,.829),(.010,.012,.010)),.012)
        d=su(d,cap(p,(0,0,.82),(0,.0,.70),.052),.04)
        return d
    hd.append(sculpt('ehead',head,(-.52,-.32,.68),(.52,.25,1.22),step*.62,skin.m))
    look=unit(V(.62,-1,.16));lash=M('lash','#3a1c0e',.6).m
    for s in(-1,1): eye((s*.078,-.124,.980),.061,look,'#3aa0a6',hd,skin.m,.18,s*7,0,.90,lash)
    hair=hairmat('ehair','#a8481a',.28,.35);hair2=hairmat('ehair2','#d9772e',.28,.3)
    for s in(-1,1):
        N=int(1700*dens);u=rng.random(N);v=rng.normal(0,1,(N,2))
        root=np.stack([s*(.030+u*.10),-.208+u*u*.05,1.052+(.028 if s<0 else .016)*np.sin(u*2.6)+v[:,1]*.007],1)
        hd.append(strands('ebrow',root,unit(np.stack([s*np.ones(N),-.3*np.ones(N),.55-1.1*u],1)+rng.normal(0,.12,(N,3))),rng.uniform(.022,.04,N),.0015,hair,None,4))
    for k in range(64):   # tousled locks escaping from the hat
        front=k<34; a=math.radians(rng.uniform(-70,70) if front else rng.choice([-1,1])*rng.uniform(62,165)); b=V(math.sin(a)*.185,-math.cos(a)*.172,1.13)
        N=int(330*dens); rr=b+rng.normal(0,.010,(N,3)); out=V(math.sin(a),-math.cos(a),0);sw=rng.uniform(-.5,1.1)
        d=unit(np.tile(out*.75+V(sw*.8,0,-.05 if front else -.5),(N,1))+rng.normal(0,.045,(N,3)))
        L=rng.uniform(.05,.085) if front else rng.uniform(.10,.17)
        hd.append(strands('lock',rr,d,rng.uniform(.8,1.1,N)*L,.0015,hair if k%3 else hair2,np.tile(V(rng.uniform(-.4,.6),0,-.55 if front else -.6)-out*.45,(N,1))+(b-rr)*rng.uniform(5,9),8))
    # hat: heavy felt with folds, a patch of stitches and a fur brim
    teal=felt('hatfelt','#1c7f80');fz=hairmat('fuzz','#2fa09c',.6,.2);trim=hairmat('trim','#efe5d2',.5,.08);thr=M('stitch','#f1dcae',.8).m
    gold=M('gold','#f0b545',.2,Metallic=1.).m; dark=M('dk','#120a05',.6).m
    hp=[(0,.025,1.13),(0,.045,1.25),(-.035,.06,1.37),(-.13,.07,1.455),(-.26,.06,1.445),(-.35,.03,1.34),(-.37,.0,1.21)]
    def hatf(p):
        d=chain(p,hp,[.196,.16,.118,.086,.058,.038,.02],.05);z=p[...,2];x=p[...,0]
        f=np.clip((z-1.18)*7,0,1);d=d+f*(.011*np.sin(z*44+x*30+3*np.sin(p[...,1]*14))+.006*np.sin(z*91-x*40+p[...,1]*30))
        return d
    h=sculpt('hat',hatf,(-.5,-.24,1.10),(.24,.28,1.6),step*.7,teal);hd.append(h);hd.append(fur('hatfuzz',h,int(60000*dens),.011,.0006,fz,None,.2,.8,0))
    hd+=bell((-.375,-.004,1.155),.040,gold,dark)
    N=int(52000*dens);a=rng.random(N)*2*np.pi;f=rng.random(N)*2*np.pi;c0=np.stack([.196*np.cos(a),(.02+.19*np.sin(a)),1.152+.015*np.sin(a)+.006*np.sin(a*5)],1)
    d=unit(np.stack([np.cos(a)*np.cos(f),np.sin(a)*np.cos(f),np.sin(f)],1)+rng.normal(0,.3,(N,3))+nz(c0,30)*.35)
    hd.append(strands('brim',c0+d*.02,d,rng.uniform(.025,.05,N),.0012,trim,None,4))
    e=group('head',hd,(0,0,0));T=Matrix.Translation((0,.0,.76)) @ Matrix.Rotation(math.radians(13),4,'Z') @ Matrix.Rotation(math.radians(9),4,'Y') @ Matrix.Rotation(math.radians(-3),4,'X') @ Matrix.Translation((0,0,-.76))
    e.matrix_world=T;o.append(e)
    # tunic
    leather=M('leather','#5b2f18',.42,Coat_Weight=.15);leather.b.inputs['Base Color'].default_value=lin('#5b2f18');leather.bump(leather.noise(leather.co(),38,8),.45,.006)
    coral=knit('coral','#c8432f','#ecdcbc',88,9)
    def torso(p):
        x,y,z=p[...,0]-.02*np.clip((.6-p[...,2])*3,0,1),p[...,1],p[...,2]
        a=np.arctan2(y,x); k=np.clip((.52-z)/.2,0,1)
        R=np.interp(z,[.31,.40,.505,.55,.68,.74],[.235,.195,.150,.150,.122,.07])*(1+.075*np.sin(a*8+1.2*np.sin(z*20))*k)+.006*np.sin(z*85+a*3)*np.clip(1-np.abs(z-.56)/.07,0,1)
        d=(np.sqrt(x*x+(y*1.12)**2)-R)*.7; d=-su(-d,-(z-.75),.02);return -su(-d,-(.31-z),.010)
    t=sculpt('tunic',torso,(-.32,-.32,.27),(.32,.32,.8),step*.7,teal);o.append(t);o.append(fur('tfuzz',t,int(60000*dens),.010,.0006,fz,None,.2,.8,0))
    a=rng.random(int(20000*dens))*2*np.pi;N=len(a);R=.236*(1+.075*np.sin(a*8));c1=np.stack([-.018+R*np.cos(a),R*np.sin(a)/1.12,.315+rng.normal(0,.011,N)],1);d=unit(np.stack([np.cos(a),np.sin(a),rng.normal(0,.7,N)],1)+rng.normal(0,.4,(N,3)))
    o.append(strands('trim',c1-d*.012,d,rng.uniform(.022,.045,N),.0012,trim,None,4))
    tt=np.linspace(0,2*np.pi,24,endpoint=False);o.append(tube([(.158*math.cos(q),.143*math.sin(q),.505) for q in tt],.018,leather.m,closed=True))
    o.append(box((.012,-.157,.505),(.034,.007,.029),gold,.006));o.append(box((.012,-.165,.505),(.020,.004,.016),leather.m,.003));o.append(box((.02,-.170,.505),(.018,.003,.004),gold,.002))
    # belt pouch and stitched placket
    o.append(sculpt('pouch',lambda p:su(rbox(p,(-.115,-.125,.445),(.040,.026,.042),.02,rotm('Z',-38)),rbox(p,(-.118,-.132,.470),(.043,.028,.016),.012,rotm('Z',-38)),.006),(-.2,-.2,.37),(-.03,-.05,.52),.006,leather.m));o+=[ball((-.135,-.153,.462),.008,gold,seg=14)]
    for z in np.linspace(.545,.665,6): o.append(tube([(.028,-.150+(z-.55)*.17,z),(.052,-.146+(z-.55)*.17,z+.008)],.003,thr))
    o.append(tube([(.112*math.cos(q),.108*math.sin(q),.722+.014*math.sin(q*2)) for q in tt],.046,coral,'scarf',closed=True))
    o.append(tube([(.08,.10,.72),(.17,.17,.69),(.27,.20,.62),(.36,.18,.60),(.44,.19,.53)],[.036,.042,.046,.05,.052],coral,'scarftail'))
    # arms: one finger on the lips, the other hand holds the bells well away
    S={-1:[(-.10,0,.675),(-.265,-.13,.575),(-.105,-.235,.690)],1:[(.10,0,.675),(.255,-.07,.63),(.375,-.17,.745)]}
    H={-1:V(-.065,-.268,.722),1:V(.405,-.19,.785)}
    for s in(-1,1):
        P=S[s];h=H[s];ax=unit(V(*P[2])-V(*P[1]))
        q=sculpt('eslv',lambda p:chain(p,P,[.056,.057,.062],.03)+.005*np.sin(p@ax*95+p[...,0]*20)*np.clip(1-np.linalg.norm(p-V(*P[1]),axis=-1)/.13,0,1)*1.6,(-.45,-.38,.45),(.48,.15,.9),step*.7,teal);o.append(q);o.append(fur('sfuzz',q,int(26000*dens),.010,.0006,fz,None,.2,.8,0))
        e1=unit(np.cross(ax,V(0,0,1)));e2=np.cross(ax,e1);N=int(8000*dens);a=rng.random(N)*2*np.pi;dd=np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2;r=V(*P[2])+ax*rng.normal(.004,.009,N)[:,None]+dd*.052
        o.append(strands('cuff',r,unit(dd+rng.normal(0,.45,(N,3))),rng.uniform(.015,.032,N),.0011,trim,None,4))
        if s<0:
            def hand(p):
                d=ell(p,h,(.036,.034,.040))
                for i in range(3): z=h[2]+.012-.021*i; d=su(d,chain(p,[(h[0]-.018,h[1]-.022,z),(h[0]+.012,h[1]-.040,z),(h[0]+.034,h[1]-.014,z)],[.0135,.0135,.012],.005),.006)
                d=su(d,chain(p,[(h[0]+.006,h[1]-.012,h[2]+.028),(h[0]+.026,h[1]-.004,h[2]+.075),(h[0]+.046,h[1]+.006,h[2]+.125)],[.0145,.0135,.0115],.006),.010)
                return su(d,chain(p,[(h[0]+.018,h[1]+.0,h[2]+.012),(h[0]+.040,h[1]-.022,h[2]+.022)],[.014,.012],.005),.010)
        else:
            def hand(p):
                d=ell(p,h,(.036,.036,.038))
                for i in range(4): x=h[0]-.030+.021*i; d=su(d,chain(p,[(x,h[1]-.020,h[2]+.018),(x,h[1]-.052,h[2]-.002),(x,h[1]-.036,h[2]-.034)],[.0135,.0135,.012],.005),.006)
                return su(d,chain(p,[(h[0]-.034,h[1]-.004,h[2]+.004),(h[0]-.050,h[1]-.038,h[2]-.018)],[.014,.012],.005),.010)
        o.append(sculpt('ehand',hand,tuple(h-.13),tuple(h+.16),.0042,skin.m))
    rb=M('ribbon','#b3261f',.55,Sheen_Weight=.5).m;h=H[1]
    for k,(dx,L,n) in enumerate(((-.035,.36,5),(.012,.44,6),(.045,.30,4))):
        pts=[(h[0]+dx*.3,h[1]-.045,h[2]-.02)]+[(h[0]+dx+.012*math.sin(t*7+k*2),h[1]-.05-.012*k,h[2]-.04-L*t) for t in np.linspace(.08,1,9)]
        o.append(tube(pts,.0055,rb,'string'))
        for i in range(n): t=.25+.75*i/(n-1);sd=1 if i%2 else -1;o+=bell((h[0]+dx+.012*math.sin(t*7+k*2)+sd*.018,h[1]-.055-.012*k,h[2]-.04-L*t-.020),.0265,gold,dark)
    o.append(tube([(h[0]-.05,h[1]-.05,h[2]+.02),(h[0]-.0,h[1]-.03,h[2]+.07),(h[0]+.06,h[1]-.045,h[2]+.03),(h[0]+.0,h[1]-.05,h[2]-.01)],.0065,rb))
    # legs in a long, careful tiptoe step
    leg=knit('leg','#c8432f','#ecdcbc',90,13);boot=M('boot','#6e3a1c',.48,Coat_Weight=.2);boot.bump(boot.noise(boot.co(),34,8),.5,.007)
    F={1:[(.085,0,.36),(.175,-.09,.27),(.215,-.10,.13)],-1:[(-.075,0,.36),(-.125,.03,.24),(-.205,.10,.155)]}
    for s in(-1,1):
        o.append(tube(F[s],[.056,.052,.045],leg,'leg'));x,y,z=F[s][2]
        if s>0: sole=[(x,y+.03,.050),(x+.015,y-.05,.045),(x+.035,y-.13,.040),(x+.05,y-.20,.055),(x+.05,y-.225,.10),(x+.045,y-.195,.13)]
        else:   sole=[(x-.012,y+.055,.118),(x,y+.0,.082),(x+.008,y-.06,.040),(x+.012,y-.13,.036),(x+.012,y-.165,.075),(x+.01,y-.14,.110)]
        def sh(p):
            d=chain(p,sole,[.050,.054,.046,.030,.019,.011],.02);d=su(d,cap(p,(x,y+.005,z-.05),(x,y,z+.03),.056),.03);return np.maximum(d,-p[...,2]+.004)
        o.append(sculpt('shoe',sh,(x-.16,y-.33,-.01),(x+.17,y+.17,.30),.0065,boot.m));k=sole[-1];o+=bell((k[0]-.002,k[1]+.006,k[2]+.026),.019,gold,dark)
        N=int(5000*dens);a=rng.random(N)*2*np.pi;c2=np.stack([x+.054*np.cos(a),y+.054*np.sin(a),z+.032+rng.normal(0,.007,N)],1)
        o.append(strands('bcuff',c2,unit(np.stack([np.cos(a),np.sin(a),rng.normal(0,.5,N)],1)+rng.normal(0,.35,(N,3))),rng.uniform(.012,.026,N),.0011,trim,None,4))
    return o

if __name__=='__main__':
    import sys,time
    clear();t=time.time()
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.28,.38,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
    group('G',grump(.018,.5),(.75,0,0),-10); group('E',elf(.011,.7),(-.75,-.2,0),15)
    box((0,0,-.05),(6,6,.05),M('fl','#8a6a50',.6).m); box((0,2,2),(6,.1,3),M('wl','#50606e',.8).m)
    area((-2.5,-3.5,3.2),(0,0,.9),1.5,170,'#ffe0b8');area((3,-1,2.6),(.5,0,1),1,160,'#9fc0ff');area((0,1.6,3),(0,0,1),1,100,'#ffd09a')
    setup(960,640,12,(0,-6.2,1.35),(0,0,.92),68,'/root/sample/chars.png' if 0 else __import__('os').path.expanduser('~/sample/chars.png'))
    print('built',time.time()-t);bpy.ops.render.render(write_still=True);print('done',time.time()-t)
