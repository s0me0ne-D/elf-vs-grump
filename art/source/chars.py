from lib import *
def eye(c,r,look,iris,obs,lidmat,lid=.35,tilt=0,low=.0):
    """eyeball with modelled iris; look = unit direction in character space"""
    m=M('eye','#f4efe6',.12,Coat_Weight=1.,Subsurface_Weight=.1)
    co=m.co(); s=m.n('SeparateXYZ');m.l(co,s.inputs[0])
    # local -Y is the gaze direction
    r1=m.ramp(m.n('Math',operation='MULTIPLY').outputs[0],[(0,'#000000')]) if 0 else None
    mt=m.n('Math',operation='MULTIPLY');mt.inputs[1].default_value=-1;m.l(s.outputs[1],mt.inputs[0])
    col=m.ramp(mt.outputs[0],[(0,'#e8ddd2'),(.80,'#f6f1ea'),(.815,'#1a120e'),(.85,iris),(.93,iris),(.945,'#050404')])
    col.node.color_ramp.interpolation='LINEAR'
    m.l(col,m.b.inputs['Base Color'])
    e=ball(c,r,m.m,'eye',48); e.rotation_euler=Vector(look).to_track_quat('-Y','Z').to_euler(); obs.append(e)
    # eyelids: slightly larger shell cut by a plane
    def shell(up,amount,name):
        prof=[(max(1e-4,math.sin(a)),math.cos(a)) for a in np.linspace(0,math.pi*amount,16)]
        o=lathe(prof,lidmat,c,40,name); o.scale=(r*1.07,r*1.07,r*1.07)
        so=o.modifiers.new('so','SOLIDIFY');so.thickness=.10
        o.rotation_euler=(math.radians((28 if up else 180-18)),math.radians(tilt),0)
        obs.append(o)
    if lid: shell(1,lid,'lidU')
    if low: shell(0,low,'lidL')
def grump(step=.014,dens=1.):
    o=[]
    skin=M('gskin','#5d4a72',.55,Subsurface_Weight=.25,Subsurface_Scale=.03);skin.bump(skin.noise(skin.co(),60),.2,.004)
    nose=M('gnose','#8d3f5c',.38,Subsurface_Weight=.4,Subsurface_Scale=.05,Coat_Weight=.25,Coat_Roughness=.35);nose.bump(nose.noise(nose.co(),45),.25,.004)
    furm=hairmat('gfur','#6d4f96',.38,.22); tash=hairmat('gtash','#c98a34',.3,.22); brow=hairmat('gbrow','#3a2750',.35,.2)
    def body(p):
        d=ell(p,(0,0,.72),(.56,.47,.56)); d=su(d,ell(p,(0,-.02,1.36),(.40,.35,.38)),.22)
        d=su(d,ell(p,(0,-.22,1.24),(.30,.2,.19)),.1)
        for s in(-1,1): d=su(d,cap(p,(s*.24,0,.36),(s*.26,-.02,.12),.17),.08); d=su(d,ell(p,(s*.36,-.0,1.48),(.09,.06,.1)),.06)
        for s in(-1,1): d=ss(d,ell(p,(s*.15,-.37,1.46),(.105,.09,.10)),.05)
        return d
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
        o.append(sculpt('ghand',hand,tuple(h-.36),tuple(h+.3),.009,nose.m))
    # vest: a thick shell around the body with an open V neck
    vest=knit('vest','#d39a2d','#a8432f',46,0)
    def vf(p):
        d=body(p)-.05; d=np.maximum(d,-(body(p)-.012))
        z=p[...,2]; d=su(-(.05-np.abs(np.maximum(d,-9)))*0+d,d,.001)
        top=1.10-.0*z; d=-su(-d,-(z-top),.02); d=-su(-d,-(.42-z),.02)
        d=ss(d,ell(p,(0,-.5,1.14),(.17,.3,.26)),.03)
        for s in(-1,1): d=ss(d,ell(p,(s*.55,0,1.03),(.24,.21,.21)),.03)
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
        k&=~((z<1.06)&(z>.46)&(np.abs(x)<.52)&(rng.random(len(p))<.93)&~((np.abs(np.abs(x)-.52)<.1)&(z>.9)))
        for s in(-1,1): k&=((x-s*.148)/.108)**2+((z-1.462)/.10)**2+((y+.35)/.16)**2>1
        k&=((x/.12)**2+((z-1.34)/.09)**2>1)|(y>-.1)
        return k&(z>.09)
    fl=lambda p:np.where((p[:,1]<-.15)&(p[:,2]>1.1),.045,.085)+.05*np.clip(p[:,2]-1.62,0,.2)*3
    o.append(fur('gfur',b,int(230000*dens),fl,.0017,furm,mask))
    for s,a in zip((-1,1),arms):
        h=V(*A[s][2]); o.append(fur('afur',a,int(52000*dens),.075,.0017,furm,lambda p,n:np.linalg.norm(p-h,axis=1)>.10))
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
def elf(step=.009,dens=1.):
    o=[]
    skin=M('eskin','#e9ad86',.42,Subsurface_Weight=.35,Subsurface_Scale=.035)
    skin.b.inputs['Subsurface Radius'].default_value=(1,.35,.2)
    # blush on cheeks, nose and ear tips
    g=skin.n('NewGeometry') ;c=skin.co(kind='Object');mx=skin.n('Mix',data_type='RGBA');mx.inputs[6].default_value=lin('#eab08a');mx.inputs[7].default_value=lin('#dd6a55')
    acc=None
    for q,r in(((.135,-.15,.885),.085),((-.135,-.15,.885),.085),((0,-.25,.915),.055),((.44,.03,1.06),.13),((-.44,.03,1.06),.13)):
        v=skin.n('VectorMath',operation='DISTANCE');skin.l(c,v.inputs[0]);v.inputs[1].default_value=q
        k=skin.ramp(v.outputs['Value'],[(0,.75),(r,0.)])
        if acc is None: acc=k
        else:
            a=skin.n('Math',operation='MAXIMUM');skin.l(acc,a.inputs[0]);skin.l(k,a.inputs[1]);acc=a.outputs[0]
    skin.l(acc,mx.inputs[0]);skin.l(mx.outputs[2],skin.b.inputs['Base Color'])
    def head(p):
        d=ell(p,(0,0,.97),(.205,.19,.20)); d=su(d,ell(p,(0,-.05,.85),(.135,.13,.10)),.09)
        for s in(-1,1):
            d=su(d,ell(p,(s*.115,-.105,.885),(.075,.07,.062)),.05)
            d=ss(d,ell(p,(s*.085,-.20,.985),(.076,.055,.078)),.035)
            e=chain(p,[(s*.18,.02,.95),(s*.30,.035,1.0),(s*.45,.03,1.085)],[.055,.05,.010],.03)
            e=ss(e,chain(p,[(s*.215,-.035,.955),(s*.30,-.022,.997),(s*.39,-.012,1.045)],[.026,.028,.008],.02),.02)
            d=su(d,e,.03)
        d=su(d,ell(p,(0,-.212,.912),(.033,.046,.031)),.03)
        # open smiling mouth
        x=p[...,0]; q=p.copy(); q[...,2]=p[...,2]-x*x*4.2
        d=ss(d,ell(q,(0,-.185,.815),(.082,.06,.027)),.012)
        d=su(d,cap(p,(0,0,.82),(0,.0,.70),.055),.04)
        return d
    o.append(sculpt('ehead',head,(-.52,-.32,.68),(.52,.25,1.2),step*.7,skin.m))
    tt=M('teeth','#fff8ec',.2).m
    o.append(sculpt('teeth',lambda p:ell(p-np.stack([0*p[...,0],p[...,0]**2*1.2,p[...,0]**2*4.2],-1),(0,-.158,.832),(.07,.016,.016)),(-.1,-.2,.79),(.1,-.1,.9),.004,tt))
    look=unit(V(.55,-1,.12))
    for s in(-1,1): eye((s*.084,-.142,.985),.072,look,'#3f8fa3',o,skin.m,.17,s*6,0)
    hair=hairmat('ehair','#b4521f',.28,.25)
    for s in(-1,1):
        N=int(1300*dens);u=rng.random(N);v=rng.normal(0,1,(N,2))
        root=np.stack([s*(.04+u*.095),-.193+u*u*.045,1.082+.018*np.sin(u*3)+v[:,1]*.006],1)
        o.append(strands('ebrow',root,unit(np.stack([s*np.ones(N),-.3*np.ones(N),.35-.9*u],1)+rng.normal(0,.1,(N,3))),rng.uniform(.02,.036,N),.0015,hair,None,4))
    # hair locks from under the hat
    for k in range(34):
        a=math.radians(rng.uniform(-62,62) if k<22 else rng.choice([-1,1])*rng.uniform(62,150)); b=V(math.sin(a)*.19,-math.cos(a)*.178,1.135)
        N=int(420*dens); r=b+rng.normal(0,.014,(N,3)); out=V(math.sin(a),-math.cos(a),0)
        sw=rng.uniform(.3,.7)
        d=unit(np.tile(out*.7+V(sw+.35,0,-.05),(N,1))+rng.normal(0,.05,(N,3)))
        o.append(strands('lock',r,d,rng.uniform(.045,.07,N)*(1 if k<22 else 2.4),.0016,hair,np.tile(V(.15,0,-.75)-out*.35,(N,1))+(b-r)*5,7))
    # clothes
    tun=M('tunic','#1f8f92',.9,Sheen_Weight=.7,Sheen_Roughness=.35);tun.bump(tun.noise(tun.co((1,1,1)),160,2),.35,.004)
    trim=hairmat('trim','#f3ead9',.5,.06); coral=knit('coral','#d8503f','#f0e2c8',95,9); leather=M('leather','#6b3a1f',.45,Coat_Weight=.2);leather.bump(leather.noise(leather.co(),70),.3,.004)
    gold=M('gold','#f0b545',.22,Metallic=1.).m; dark=M('dk','#120a05',.6).m
    def torso(p):
        x,y,z=p[...,0],p[...,1],p[...,2]
        a=np.arctan2(y,x); R=np.interp(z,[.33,.42,.55,.68,.74],[.215,.18,.145,.115,.07])*(1+.045*np.sin(a*9)*np.clip((.52-z)/.2,0,1))
        d=(np.sqrt(x*x+(y*1.12)**2)-R)*.8; d=-su(-d,-(z-.75),.02);return -su(-d,-(.33-z),.012)
    o.append(sculpt('tunic',torso,(-.3,-.3,.28),(.3,.3,.8),step*.8,tun.m))
    a=rng.random(int(15000*dens))*2*np.pi;N=len(a);R=.215*(1+.045*np.sin(a*9));c=np.stack([R*np.cos(a),R*np.sin(a)/1.12,.335+rng.normal(0,.012,N)],1);d=unit(np.stack([np.cos(a),np.sin(a),rng.normal(0,.7,N)],1)+rng.normal(0,.4,(N,3)))
    o.append(strands('trim',c-d*.012,d,rng.uniform(.022,.042,N),.0012,trim,None,4))
    t=np.linspace(0,2*np.pi,24,endpoint=False);o.append(tube([(.158*math.cos(a),.143*math.sin(a),.505) for a in t],.017,leather.m,closed=True)); o.append(box((0,-.155,.505),(.032,.008,.027),gold,.006))
    # scarf
    o.append(tube([(.105*math.cos(a),.10*math.sin(a),.728+.012*math.sin(a*2)) for a in t],.043,coral,'scarf',closed=True))
    o.append(tube([(-.07,-.10,.72),(-.11,-.17,.66),(-.15,-.17,.56),(-.19,-.15,.47)],[.036,.042,.046,.05],coral,'scarftail'))
    # arms, reaching out to hold the string of bells
    H={1:(.30,-.24,.74),-1:(-.30,-.22,.70)}
    for s in(-1,1):
        h=V(*H[s])
        o.append(sculpt('eslv',lambda p:chain(p,[(s*.10,0,.68),(s*.25,-.03,.60),(h[0]*.98,h[1]*.84,h[2]-.025)],[.058,.056,.058],.03),(-.45,-.35,.45),(.45,.15,.85),step*.8,tun.m))
        def hand(p):
            d=ell(p,h,(.036,.042,.04))
            for i in range(4): z=h[2]+.03-.021*i; d=su(d,chain(p,[(h[0]+s*.015,h[1]-.02,z),(h[0]+s*.0,h[1]-.066,z),(h[0]-s*.032,h[1]-.058,z)],[.0135,.0135,.012],.006),.008)
            return su(d,cap(p,(h[0]-s*.01,h[1]-.01,h[2]+.03),(h[0]-s*.03,h[1]-.045,h[2]+.052),.014),.012)
        o.append(sculpt('ehand',hand,tuple(h-.11),tuple(h+.11),.005,skin.m))
        N=5000;a=rng.random(N)*2*np.pi;ax=unit(V(h[0]-s*.25,h[1]+.03,h[2]-.60));e1=unit(np.cross(ax,V(0,0,1)));e2=np.cross(ax,e1)
        dd=np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2; r=h-ax*.045+dd*.05+ax*rng.normal(0,.008,N)[:,None]
        o.append(strands('cuff',r,unit(dd+rng.normal(0,.45,(N,3))),rng.uniform(.015,.03,N),.0011,trim,None,4))
    # string of bells
    n=9;pts=[]
    for i in range(33):
        u=i/32; pts.append(((-.30+.60*u),-.285-.03*math.sin(u*math.pi),(.70+.04*u)-.27*math.sin(u*math.pi)))
    o.append(tube(pts,.007,M('ribbon','#c8322f',.6,Sheen_Weight=.5).m,'string'))
    for i in range(n):
        q=pts[2+int(i*28/(n-1))]; o+=bell((q[0],q[1]-.004,q[2]-.042),.031,gold,dark)
    for s,q in((-1,pts[0]),(1,pts[-1])): o.append(tube([q,(q[0]+s*.03,q[1]-.02,q[2]-.07),(q[0]+s*.025,q[1]-.01,q[2]-.17)],.007,o[-1].data.materials[0] if 0 else M('rb','#c8322f',.6).m))
    # tiptoe legs
    leg=knit('leg','#d8503f','#f0e2c8',95,13)
    F={1:[(.075,0,.36),(.13,-.12,.24),(.12,-.02,.13),(.12,-.05,.08)],-1:[(-.075,0,.36),(-.11,.0,.20),(-.15,.05,.09),(-.15,.04,.06)]}
    boot=M('boot','#7b4320',.5,Coat_Weight=.25);boot.bump(boot.noise(boot.co(),60),.3,.004)
    for s in(-1,1):
        o.append(tube(F[s][:3],[.055,.05,.045],leg,'leg'))
        x,y,z=F[s][3]; lift=.03 if s<0 else .0
        def sh(p):
            d=ell(p,(x,y+.01,.06+lift),(.06,.075,.058)); d=su(d,chain(p,[(x,y-.03,.048+lift*.5),(x+s*.02,y-.14,.04),(x+s*.035,y-.215,.055),(x+s*.035,y-.235,.10),(x+s*.03,y-.20,.125)],[.05,.043,.03,.02,.012],.02),.03)
            return su(d,cap(p,(x,y+.02,.07+lift),(x,y+.025,.13+lift),.056),.03)
        o.append(sculpt('shoe',sh,(x-.16,y-.32,-.01),(x+.16,y+.16,.24),.007,boot.m))
        o+=bell((x+s*.028,y-.195,.15),.02,gold,dark)
    # hat
    hat=M('hat','#1f8f92',.92,Sheen_Weight=.8,Sheen_Roughness=.35);hat.bump(hat.noise(hat.co(),150,2),.4,.004)
    hp=[(0,.025,1.13),(0,.04,1.25),(-.03,.05,1.37),(-.12,.06,1.46),(-.25,.05,1.47),(-.36,.02,1.38),(-.40,0,1.26)]
    o.append(sculpt('hat',lambda p:chain(p,hp,[.198,.158,.115,.082,.056,.036,.02],.05)+.004*np.sin(p[...,2]*60+p[...,0]*20)*np.clip((p[...,2]-1.18)*8,0,1),(-.5,-.24,1.10),(.24,.28,1.6),step*.8,hat.m))
    o+=bell((-.405,0,1.205),.042,gold,dark)
    N=int(42000*dens);a=rng.random(N)*2*np.pi;f=rng.random(N)*2*np.pi;c=np.stack([.196*np.cos(a),(.02+.19*np.sin(a)),1.155+.015*np.sin(a)],1)
    d=unit(np.stack([np.cos(a)*np.cos(f),np.sin(a)*np.cos(f),np.sin(f)],1)+rng.normal(0,.3,(N,3)));d+=0
    o.append(strands('brim',c+d*.018,d,rng.uniform(.025,.045,N),.0013,trim,None,4))
    return o
if __name__=='__main__':
    import sys,time
    clear();t=time.time()
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.28,.38,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
    group('G',grump(.018,.6),(.75,0,0),-10); group('E',elf(.011,.7),(-.75,-.2,0),15)
    box((0,0,-.05),(6,6,.05),M('fl','#8a6a50',.6).m); box((0,2,2),(6,.1,3),M('wl','#50606e',.8).m)
    area((-2.5,-3.5,3.2),(0,0,.9),1.5,220,'#ffe0b8');area((3,-1,2.6),(.5,0,1),1,160,'#9fc0ff');area((0,1.6,3),(0,0,1),1,100,'#ffd09a')
    setup(1100,720,40,(0,-6.2,1.35),(0,0,.92),68,'/root/sample/chars.png' if 0 else __import__('os').path.expanduser('~/sample/chars.png'))
    print('built',time.time()-t);bpy.ops.render.render(write_still=True);print('done',time.time()-t)
