from chars import *
import sys,time,os
def rnd_wood(name,cols,scale=(1,9,9),rough=.4,coat=.25,bump=.3):
    m=M(name,rough=rough,Coat_Weight=coat,Coat_Roughness=.3)
    c=m.co(scale);oi=m.n('ObjectInfo');ad=m.n('VectorMath',operation='ADD');sc=m.n('VectorMath',operation='SCALE');sc.inputs['Scale'].default_value=40
    cb=m.n('CombineXYZ');[m.l(oi.outputs['Random'],cb.inputs[i]) for i in range(3)];m.l(cb.outputs[0],sc.inputs[0]);m.l(c,ad.inputs[0]);m.l(sc.outputs[0],ad.inputs[1])
    f=m.noise(ad.outputs[0],2.,8,.6,1.4);col=m.ramp(f,[(.3,cols[0]),(.48,cols[1]),(.6,cols[0]),(.75,cols[2])])
    h=m.n('HueSaturation');rr=m.n('MapRange');rr.inputs['To Min'].default_value=.65;rr.inputs['To Max'].default_value=1.25;m.l(oi.outputs['Random'],rr.inputs[0]);m.l(rr.outputs[0],h.inputs['Value']);m.l(col,h.inputs['Color']);m.l(h.outputs[0],m.b.inputs['Base Color'])
    m.bump(m.noise(ad.outputs[0],12,5),bump,.006);return m.m
def needles(name,spines,mat,per,L,rad):
    """spines: list of (a,b) segments, needles all around them"""
    A=np.array([s[0] for s in spines]);B=np.array([s[1] for s in spines]);i=np.repeat(np.arange(len(A)),per);N=len(i);u=rng.random(N)
    ax=unit(B-A)[i];p=A[i]+(B-A)[i]*u[:,None];q=rng.normal(0,1,(N,3));q-=ax*(q*ax).sum(1)[:,None]
    return strands(name,p,unit(unit(q)*.9+ax*.75),rng.uniform(.6,1.1,N)*L,rad,mat,ax*.25,3,.3)
def gift(c,h,a,b,rz=0,bow=True):
    x=M('gift',a,.45,Coat_Weight=.35,Coat_Roughness=.2);r=M('rib',b,.3,Sheen_Weight=.5,Coat_Weight=.4).m
    if rng.random()<.6:
        d=x.n('TexVoronoi',Scale=9.,Randomness=.0);x.l(x.co(),d.inputs[0]);x.l(x.ramp(d.outputs[0],[(.20,b),(.24,a)]),x.b.inputs['Base Color'])
    o=[box((0,0,h[2]),h,x.m,.012),box((0,0,h[2]),(h[0]*.12,h[1]+.004,h[2]+.004),r,.003),box((0,0,h[2]),(h[0]+.004,h[1]*.12,h[2]+.004),r,.003)]
    z=2*h[2]
    if bow:
        for k in range(6):
            t=k*math.pi/3+.2;w=.55*min(h[0],h[1])
            o.append(tube([(0,0,z),(math.cos(t)*w*.7,math.sin(t)*w*.7,z+w*.75),(math.cos(t)*w*1.15,math.sin(t)*w*1.15,z+w*.35),(math.cos(t)*w*.5,math.sin(t)*w*.5,z+.012),(0,0,z)],w*.12,r))
        o.append(ball((0,0,z+.02),h[0]*.13,r))
    return group('gift',o,c,rz)
def room(dens=1.,flr=True):
    X=3.4;Y=1.6;H=3.25
    oak=rnd_wood('oak',('#7d4a26','#a0673a','#5d3318'));dk=rnd_wood('dk',('#4a2a17','#6a4023','#331b0d'),rough=.5);mold=rnd_wood('mold',('#8a5530','#a96d3f','#6c3f21'),(9,9,1))
    beam=rnd_wood('beam',('#50301b','#704728','#38200f'),(1,7,7),.6,.05,.8)
    # floor planks
    y=-1.75
    while y<Y:
        x=-X-rng.uniform(0,1.4)
        while x<X:
            L=rng.uniform(1.1,2.2);a,b=max(x,-X),min(x+L,X)
            if b-a>.05: box(((a+b)/2,y+.115,-.03+rng.uniform(-.0015,.0015)),((b-a)/2-.002,.1125,.03),oak,.006)
            x+=L
        y+=.23
    box((0,-.05,-.17),(X+.22,1.75,.11),beam,.02)
    # wallpaper with a printed star/diamond motif, window opening left free
    wp=M('paper','#1f4a4c',.75);c=wp.co((1,1,1))
    s=wp.n('SeparateXYZ');wp.l(c,s.inputs[0])
    def mt(op,a,b=None,cc=None):
        q=wp.n('Math',operation=op)
        for i,z in enumerate((a,b,cc)):
            if z is None: continue
            if isinstance(z,(int,float)): q.inputs[i].default_value=z
            else: wp.l(z,q.inputs[i])
        return q.outputs[0]
    u=mt('MULTIPLY',s.outputs[0],3.3);v=mt('MULTIPLY',s.outputs[2],2.5)
    a1=mt('PINGPONG',mt('ADD',u,v),.5);a2=mt('PINGPONG',mt('SUBTRACT',u,v),.5)
    line=mt('LESS_THAN',mt('MINIMUM',a1,a2),.018); dia=mt('LESS_THAN',mt('SUBTRACT',1,mt('ADD',a1,a2)),.12); dot=mt('LESS_THAN',mt('ADD',a1,a2),.075)
    k=mt('MAXIMUM',mt('MAXIMUM',line,dia),dot);k=mt('MULTIPLY',k,wp.ramp(wp.noise(c,18,4),[(.3,.45),(.6,1.)]))
    mx=wp.n('Mix',data_type='RGBA');wp.l(k,mx.inputs[0]);mx.inputs[6].default_value=lin('#265b5e');mx.inputs[7].default_value=lin('#b08a4e');wp.l(mx.outputs[2],wp.b.inputs['Base Color']);wp.bump(wp.noise(c,120,3),.12,.003)
    WX,WZ,WW,WH=-1.72,1.78,.52,.66
    def wall(a,b,z0,z1): box(((a+b)/2,Y+.1,(z0+z1)/2),((b-a)/2,.1,(z1-z0)/2),wp.m,0).data
    # keep pattern continuous: one mesh, object coords = world
    vs=[];fs=[]
    for a,b,z0,z1 in((-X,WX-WW,0,H+.2),(WX+WW,X,0,H+.2),(WX-WW,WX+WW,0,WZ-WH),(WX-WW,WX+WW,WZ+WH,H+.2)):
        n=len(vs);vs+=[(a,Y,z0),(b,Y,z0),(b,Y,z1),(a,Y,z1)];fs.append((n,n+1,n+2,n+3))
    mesh('wall',vs,fs,wp.m,False)
    for sg in(-1,1): mesh('side',[(sg*X,Y,0),(sg*X,-1.7,0),(sg*X,-1.7,H),(sg*X,Y,H)],[(0,1,2,3)],M('sidew','#2f6468',.8).m,False);box((sg*(X+.135),-.05,H/2),(.12,1.7,H/2+.15),beam,.03)
    # wainscot
    x=-X
    while x<X-.01:
        if not(-1.0<x+.1<.95): box((x+.1,Y-.015,.44),(.0975,.018,.44),mold,.008)
        x+=.2
    for z,h,d in((.90,.035,.05),(.06,.07,.035),(.835,.012,.03)): 
        for a,b in((-X,-.97),(.97,X)): box(((a+b)/2,Y-d,z),((b-a)/2,d,h),dk,.012)
    box((0,Y-.06,H-.07),(X,.06,.07),dk,.02)
    for x in(-2.55,-.85,.85,2.55): box((x,0,H+.02),(.11,1.65,.12),beam,.025)
    box((0,0,H+.2),(X+.24,1.75,.07),beam,.02)
    # snow lying on the cut roof
    snow=M('snow','#eef4ff',.6,Subsurface_Weight=.4,Subsurface_Scale=.05);snow.bump(snow.noise(snow.co(),40),.2,.01)
    box((0,0,H+.42),(X+.34,1.85,.16),snow.m,.14)
    # ---- window
    W=lambda *a,**k:box(*a,dk,**k)
    for sg in(-1,1): W((WX+sg*(WW+.03),Y-.03,WZ),(.055,.07,WH+.08),bev=.015);W((WX,Y-.03,WZ+sg*(WH+.03)),(WW+.09,.07,.055),bev=.015)
    W((WX,Y+.03,WZ),(.022,.025,WH),bev=.008);W((WX,Y+.03,WZ+.12),(WW,.025,.022),bev=.008);W((WX,Y-.10,WZ-WH-.05),(WW+.14,.13,.03),bev=.012)
    sky=M('sky','#000000');gr=sky.n('SeparateXYZ');sky.l(sky.co(),gr.inputs[0]);mr=sky.n('MapRange');mr.inputs[1].default_value=.8;mr.inputs[2].default_value=3.2;sky.l(gr.outputs[2],mr.inputs[0]);sky.l(sky.ramp(mr.outputs[0],[(0,'#7d9fe0'),(.4,'#3f62b5'),(1,'#1a2c6b')]),sky.b.inputs['Emission Color']);sky.b.inputs['Emission Strength'].default_value=1.1
    mesh('sky',[(-7,7,-2),(4,7,-2),(4,7,6),(-7,7,6)],[(0,1,2,3)],sky.m,False);ball((-2.35,6.6,2.95),.2,emis('moon','#fff3d0',5))
    ball((-3.6,5.6,-1.2),(2.4,1,2.3),snow.m);ball((-1.0,5.2,-1.4),(2.2,1,2.35),snow.m)
    pine=M('pine','#24445a',.9).m
    for x,yy,z,s in((-2.75,4.6,.85,.55),(-1.75,4.8,.8,.42),(-3.1,4.9,1.0,.4)):
        for j in range(4): lathe([(.52-.1*j,j*.42),(.02,j*.42+.75)],pine,(x,yy,z),14,scale=s);lathe([(.40-.1*j,j*.42+.2),(.02,j*.42+.78)],snow.m,(x,yy-.02,z),14,scale=s)
    box((WX,Y+.02,WZ-WH+.02),(WW,.06,.045),snow.m,.035);ball((WX-WW+.08,Y+.02,WZ-WH+.02),(.2,.05,.13),snow.m);ball((WX+WW-.05,Y+.02,WZ-WH+.02),(.16,.05,.1),snow.m)
    fl=emis('flake','#dbe8ff',1.6)
    for i in range(70): ball((WX+rng.uniform(-1.3,.6),rng.uniform(Y+.3,4.3),rng.uniform(.6,3)),rng.uniform(.008,.018),fl,seg=8)
    # curtains
    cur=M('curtain','#8f2f38',.85,Sheen_Weight=.6);cur.bump(cur.noise(cur.co(),150,2),.2,.003)
    for sg in(-1,1):
        vs=[];nx,nz_=60,24
        for j in range(nz_+1):
            t=j/nz_;z=2.62-t*1.72;w=.30-.13*math.sin(min(t,.62)/.62*math.pi/2)**2+(.05*(t-.62)/.38 if t>.62 else 0)
            for i in range(nx+1):
                q=i/nx;vs.append((WX+sg*(WW+.18-(q*w)),Y-.16-.035*math.sin(q*26)*(.6+.4*t)-.01*math.sin(q*9+t*5),z))
        fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz_) for i in range(nx)]
        q=mesh('cur',vs,fs,cur.m);q.modifiers.new('s','SOLIDIFY').thickness=.008
        box((WX+sg*(WW+.075),Y-.17,1.57),(.105,.06,.022),M('tie','#d3a043',.4).m,.015)
    tube([(WX-.85,Y-.16,2.64),(WX+.85,Y-.16,2.64)],.02,M('brass','#c08a3a',.3,Metallic=1.).m);[ball((WX+s*.87,Y-.16,2.64),.04,M('brass2','#c08a3a',.3,Metallic=1.).m) for s in(-1,1)]
    # ---- fireplace
    st=M('stone',rough=.85);oi=st.n('ObjectInfo');c=st.co()
    base=st.ramp(oi.outputs['Random'],[(0,'#8d857c'),(.35,'#b0a496'),(.7,'#989190'),(1,'#c2b09a')]);n1=st.ramp(st.noise(c,9,8),[(.3,.55),(.7,1.1)]);m2=st.n('Mix',data_type='RGBA',blend_type='MULTIPLY');m2.inputs[0].default_value=1;st.l(base,m2.inputs[6]);st.l(n1,m2.inputs[7]);st.l(m2.outputs[2],st.b.inputs['Base Color']);st.bump(st.noise(c,11,10,.65),.8,.03)
    def stone(c,h,ry=0):
        q=box(c,h,st.m,.035,(rng.uniform(-1.5,1.5),ry+rng.uniform(-1.5,1.5),rng.uniform(-1.5,1.5)));q.modifiers['b'].segments=4
        return q
    mort=M('mortar','#3f3a37',.95).m;FY=Y-.36
    for sg in(-1,1): box((sg*.76,Y-.17,.62),(.19,.18,.62),mort,.0)
    box((0,Y-.17,1.12),(.95,.18,.13),mort,0);box((0,Y-.13,2.25),(.74,.13,1.02),mort,0)
    for sg in(-1,1):
        z=0;r=0
        while z<.98:
            h=min(rng.uniform(.15,.22),1.0-z)
            if r%2: stone((sg*.76,FY+.05,z+h/2),(.195,.10,h/2-.008))
            else: w=rng.uniform(.13,.24);stone((sg*(.565+w/2),FY+.05,z+h/2),(w/2-.006,.10,h/2-.008));stone((sg*(.565+w+(.39-w)/2),FY+.05,z+h/2),((.39-w)/2-.006,.10,h/2-.008))
            z+=h;r+=1
    for i in range(9): # flat arch
        t=(i-4)/4;stone((t*.83,FY+.04,1.13-.03*t*t),(.098,.12,.145),t*14)
    z=1.5;r=0
    while z<H-.1:
        h=rng.uniform(.17,.24);x=-.74
        while x<.74-.01:
            w=min(rng.uniform(.22,.42),.74-x); w=.74-x if .74-x-w<.12 else w
            stone((x+w/2,Y-.24,min(z+h/2,H)),(w/2-.007,.07,h/2-.007));x+=w
        z+=h
    box((0,Y-.02,.5),(.6,.015,.55),M('soot','#17120f',.95).m,0);box((0,Y-.32,.02),(1.12,.36,.035),st.m,.02)
    box((0,Y-.27,1.37),(1.12,.27,.065),beam,.02)
    logm=M('bark','#4a3222',.95);logm.bump(logm.noise(logm.co((1,6,6)),10,8),1,.03);end=M('end','#c08f5a',.8).m
    def log(a,b,r):
        tube([a,b],r,logm.m,seg=24);d=unit(V(*b)-V(*a))
        for q,s in((a,-1),(b,1)): e=lathe([(0,0),(r*.93,0)],end,tuple(V(*q)+d*s*.002),24);e.rotation_euler=Vector(d*s).to_track_quat('Z','Y').to_euler()
    fy=Y-.2
    log((-.33,fy-.04,.12),(.33,fy-.07,.13),.07);log((-.28,fy+.09,.13),(.3,fy+.09,.12),.07);log((-.25,fy+.06,.25),(.22,fy-.08,.27),.06)
    fm=M('flame','#000000');fm.b.inputs['Alpha'].default_value=1;s3=fm.n('SeparateXYZ');fm.l(fm.co(),s3.inputs[0]);cr=fm.ramp(s3.outputs[2],[(.14,'#ffc24a'),(.30,'#ff8a14'),(.50,'#ff4a06'),(.75,'#c01c02')]);fm.l(cr,fm.b.inputs['Emission Color']);fm.b.inputs['Emission Strength'].default_value=1.7
    lw=fm.n('LayerWeight',Blend=.35);inv=fm.ramp(lw.outputs['Facing'],[(0,.95),(.75,.0)]);fm.l(inv,fm.b.inputs['Alpha'])
    for i in range(15):
        x=rng.uniform(-.27,.27);h=rng.uniform(.28,.62)*(1-abs(x)*1.2);r=rng.uniform(.045,.08);yy=fy+rng.uniform(-.08,.08);ph=rng.uniform(0,6)
        tube([(x+.05*math.sin(ph+t*4.5)*t,yy,.17+h*t) for t in np.linspace(0,1,8)],[r*k for k in(.5,1,1.05,.9,.68,.42,.2,.02)],fm.m,'flame',20)
    em=emis('ember','#ff3a06',2.5)
    for i in range(34): ball((rng.uniform(-.36,.36),fy+rng.uniform(-.14,.1),.065),rng.uniform(.01,.025),em,seg=8)
    point((0,fy-.12,.45),105,'#ff7e30',.13)
    # mantel dressing: candles, clock, garland
    wax=M('wax','#f3e6c8',.5,Subsurface_Weight=.6,Subsurface_Scale=.05).m;cf=emis('cf','#ffc56a',26);brass=M('br','#c89540',.28,Metallic=1.).m
    for x,h in((-.86,.24),(-.70,.16)):
        lathe([(0,0),(.06,0),(.062,.012),(.02,.02),(.02,.035),(.045,.045),(.045,.055),(0,.055)],brass,(x,Y-.27,1.435),28);lathe([(0,h),(.024,h),(.030,h-.006),(.031,.05),(0,.05)],wax,(x,Y-.27,1.435),24)
        lathe([(.001,0),(.011,.015),(.008,.035),(.001,.062)],cf,(x,Y-.27,1.445+h),14);point((x,Y-.3,1.50+h),1.6,'#ffb35c',.02)
    clk=rnd_wood('clk',('#6b2f1a','#8a4425','#4b1d0f'),(5,5,5),.25,.7)
    box((.35,Y-.25,1.47),(.18,.09,.035),clk,.015);q=lathe([(0,-.07),(.17,-.07),(.18,-.05),(.18,.05),(.165,.065),(0,.065)],clk,(.35,Y-.25,1.66),44);q.rotation_euler=(math.radians(90),0,0)
    q=lathe([(0,0),(.135,0)],M('face','#f4ecd8',.35,Coat_Weight=1.).m,(.35,Y-.318,1.66),40);q.rotation_euler=(math.radians(90),0,0)
    tr=tube([(.35+.14*math.cos(a),Y-.32,1.66+.14*math.sin(a)) for a in np.linspace(0,2*math.pi,20,endpoint=False)],.011,brass,closed=True)
    ink=M('ink','#1b1512',.4).m
    for i in range(12): a=i*math.pi/6;box((.35+.115*math.sin(a),Y-.322,1.66+.115*math.cos(a)),(.003,.002,.010),ink,0,(0,math.degrees(a),0))
    for a,l,w in((-28,.045,.006),(-62 if 0 else 330,.085,.004)): t=math.radians(a);box((.35+math.sin(t)*l*.9,Y-.327,1.66+math.cos(t)*l*.9),(w,.002,l),ink,.001,(0,a,0))
    ng=hairmat('needle','#3f7a45',.4,.35);pts=[]
    for i in range(61):
        t=i/60*2;pts.append((-1.12+t*1.12,Y-.56,1.36-.17*math.sin((t%1.0000001)*math.pi)+.02*math.sin(i*1.3)))
    sp=[(pts[i],pts[i+1]) for i in range(60)]
    for sg in(-1,1): sp+=[((sg*1.13,Y-.54,1.36-.05*k),(sg*(1.13+.01*(k%2)),Y-.54,1.36-.05*(k+1))) for k in range(9)]
    needles('garland',sp,ng,int(620*dens),.085,.0016)
    glow=[emis('b%d'%i,c,s) for i,(c,s) in enumerate((('#ffcf7a',9),('#ff7a4d',8),('#ffcf7a',9),('#7fe0d8',5)))]
    for i in range(2,60,4): q=pts[i];ball((q[0],q[1]-.06,q[2]+rng.uniform(-.05,.03)),.017,glow[i//4%4],seg=14)
    def stocking(x,a,b,ry):
        z=1.24
        f=lambda p:su(cap(p,(0,0,-.02),(0,0,-.30),.075,.07),cap(p,(0,0,-.31),(-.13,0,-.36),.075,.065),.03)
        q=sculpt('stk',lambda p:f(p*V(1,1.7,1))*.7,(-.25,-.1,-.46),(.12,.1,.06),.009,knit('stk',a,b,85,9));c2=strands('cf',*(lambda A:(np.stack([.078*np.cos(A),.046*np.sin(A),rng.normal(.02,.018,len(A))],1),unit(np.stack([np.cos(A),np.sin(A),rng.normal(0,.6,len(A))],1))))(rng.random(9000)*6.283),rng.uniform(.018,.032,9000),.0012,hairmat('sc','#f3ead9',.5,.05),None,3)
        g=group('stocking',[q,c2],(x,Y-.62,z),0);g.rotation_euler=(0,math.radians(ry),0)
    stocking(-.78,'#c94434','#f0e2c8',4);stocking(-.52,'#1f8f92','#f0e2c8',-5)
    # ---- framed picture + shelf on the right
    gold=M('frame','#a8772f',.38,Metallic=.9);gold.bump(gold.noise(gold.co(),30),.3,.01)
    px,pz=1.72,2.2
    pic=M('pic',rough=.6);sx=pic.n('SeparateXYZ');pic.l(pic.co(),sx.inputs[0]);nn=pic.noise(pic.co((1,1,3)),5,8);ad=pic.n('Math',operation='MULTIPLY_ADD');pic.l(nn,ad.inputs[0]);ad.inputs[1].default_value=.35;pic.l(sx.outputs[2],ad.inputs[2]);pic.l(pic.ramp(ad.outputs[0],[(.0,'#27343a'),(.12,'#4b5a52'),(.17,'#a9b7bd'),(.3,'#d9a06a'),(.45,'#7c6a8a')]),pic.b.inputs['Base Color'])
    g=[box((0,0,0),(.33,.012,.24),pic.m,0)]+[box((s*.36,-.02,0),(.045,.035,.315),gold.m,.018) for s in(-1,1)]+[box((0,-.02,s*.27),(.40,.035,.045),gold.m,.018) for s in(-1,1)]
    e=group('pic',g,(px,Y-.03,pz));e.rotation_euler=(0,math.radians(3.5),0)
    box((2.75,Y-.14,1.98),(.52,.14,.022),mold,.008);[box((2.75+s*.38,Y-.09,1.90),(.02,.08,.07),dk,.01) for s in(-1,1)]
    x=2.29;cs=('#8c2f2f','#2d5e63','#b98532','#4f3a66','#73482a','#3c5a3a','#a85a3a')
    for i in range(12):
        w=rng.uniform(.018,.034);h=rng.uniform(.10,.155);b=M('bk',cs[i%7],.6).m;box((x+w,Y-.13,2.002+h),(w-.001,.085,h),b,.006,(0,9 if i==11 else 0,0));box((x+w,Y-.216,2.002+h*1.55),(w*.98,.002,.006),brass,0);x+=2*w+(.02 if i==10 else 0)
    lathe([(0,0),(.05,0),(.075,.05),(.08,.10),(.05,.15),(.035,.17),(.045,.19)],M('vase','#c9703f',.3,Coat_Weight=.6).m,(3.12,Y-.14,2.002),32)
    needles('sprig',[((3.12,Y-.14,2.15),(3.12+a,Y-.16+b,2.15+c)) for a,b,c in((.06,0,.28),(-.10,.03,.24),(.13,-.05,.2),(-.04,-.08,.27))],ng,500,.05,.0013)
    # ---- armchair
    vel=M('velvet','#7e2a36',.75,Sheen_Weight=.55,Sheen_Roughness=.3);vel.bump(vel.noise(vel.co(),130,2),.15,.003)
    btn=[(x,z) for r,z in enumerate((.80,.97,1.14)) for x in((-.2,0,.2) if r%2==0 else (-.1,.1))]
    def chair(p):
        x,y,z=p[...,0],p[...,1],p[...,2]
        d=rbox(p,(0,.0,.30),(.44,.40,.13),.06);d=np.minimum(d,rbox(p,(0,-.05,.475),(.31,.36,.085),.075))
        bk=rbox(p,(0,.33+0,.86),(.40,.13,.50),.12)
        for bx,bz in btn: bk=bk+.045*np.exp(-((x-bx)**2+(z-bz)**2)/.0016)*(y<.33)
        d=su(d,bk,.02)
        for s in(-1,1): d=su(d,rbox(p,(s*.42,-.03,.42),(.095,.40,.24),.07),.015);d=su(d,cap(p,(s*.44,-.40,.67),(s*.44,.28,.70),.115),.03);d=su(d,ell(p,(s*.40,.24,1.1),(.10,.14,.24)),.06)
        return d
    g=[sculpt('chair',chair,(-.65,-.6,.12),(.65,.55,1.45),.014,vel.m,2)]+[ball((x,.215,z),.02,vel.m,seg=14) for x,z in btn]
    g+=[lathe([(0,0),(.025,0),(.045,.10),(.05,.18),(0,.18)],dk,(sx*.36,sy*.32,0),20) for sx in(-1,1) for sy in(-1,1)]
    pil=knit('pillow','#e0d3b8','#2d7f82',60,7);g.append(sculpt('pil',lambda p:(np.linalg.norm(np.stack([p[...,0]/.2,p[...,1]/.085,p[...,2]/.2],-1)**1 if 0 else np.stack([np.abs(p[...,0]/.21)**1.7,np.abs(p[...,1]/.085),np.abs(p[...,2]/.21)**1.7],-1),axis=-1)-1)*.07,(-.26,-.14,-.26),(.26,.14,.26),.012,pil));g[-1].location=(.08,.10,.76);g[-1].rotation_euler=(math.radians(-18),math.radians(16),0)
    group('chair',g,(2.62,.62,0),-32,1.08)
    # ---- side table: lamp, cookies
    tx,ty=1.98 if 0 else 3.02,-.62
    lathe([(0,.60),(.25,.60),(.262,.612),(.262,.632),(.25,.645),(0,.645)],mold,(tx,ty,0),48);lathe([(0,0),(.16,0),(.17,.02),(.06,.05),(.03,.12),(.045,.25),(.025,.4),(.05,.58),(.09,.60)],dk,(tx,ty,0),32)
    lathe([(0,0),(.07,0),(.075,.012),(.03,.03),(.05,.09),(.055,.13),(.02,.19),(.012,.27)],brass,(tx+.08,ty+.05,.645),32)
    sh=M('shade','#f0c98c',.8,Transmission_Weight=0.);sh.b.inputs['Emission Color'].default_value=lin('#ffbe6e');sh.b.inputs['Emission Strength'].default_value=2.1
    lathe([(.155,0),(.09,.19)],sh.m,(tx+.08,ty+.05,.86),40);point((tx+.08,ty+.05,.93),7,'#ffb866',.05)
    lathe([(0,0),(.07,0),(.105,.014),(.107,.018),(.07,.007),(0,.006)],M('plate','#dfe7ea',.15,Coat_Weight=.7).m,(tx-.12,ty-.10,.645),36)
    ck=M('cookie','#c98946',.8);ck.bump(ck.noise(ck.co((1,1,1)),1.5,6),.6,.1);ch=M('choc','#2d150b',.4).m
    for i,(a,b,z) in enumerate(((-.03,.01,0),(.035,.0,.004),(0,-.04,.014),(.0,.02,.028))):
        lathe([(0,.016),(.03,.015),(.038,.008),(.036,0),(0,0)],ck.m,(tx-.12+a,ty-.10+b,.652+z),24)
        for k in range(5): t=k*1.3+i;ball((tx-.12+a+.022*math.cos(t),ty-.10+b+.022*math.sin(t),.668+z),.006,ch,seg=8)
    # ---- tree
    TX,TY=-2.68,.72;tg=hairmat('tree','#2f6b3d',.4,.35);sp=[];tips=[]
    for i in range(330):
        t=(i/330)**.85;z=.34+t*1.98;a=i*2.39996+rng.uniform(-.2,.2);R=(.80*(1-t)**.85+.05)*rng.uniform(.85,1.08);p0=V(TX,TY,z+.07);d=V(math.cos(a),math.sin(a),0);p1=p0+d*R*.55+V(0,0,-.09*R);p2=p0+d*R+V(0,0,-.13*R)
        sp+=[(p0,p1),(p1,p2)];tips.append((p2,a,t))
        for s in(-1,1): e=V(math.cos(a+s*.6),math.sin(a+s*.6),0);sp.append((p1,p1+e*R*.38+V(0,0,-.05*R)))
    needles('tree',sp,tg,int(170*dens),.075,.0017);lathe([(.05,0),(.045,2.2)],logm.m,(TX,TY,.1),16);lathe([(0,0),(.17,0),(.21,.26),(.20,.27),(0,.24)],M('pot','#a8543a',.7).m,(TX,TY,0),32)
    bcol=[M('b',c,.12,Coat_Weight=1.,Metallic=k).m for c,k in(('#c8322f',.35),('#e8b04a',.8),('#1f8f92',.35),('#e9ddc8',.3))]
    for i,(p,a,t) in enumerate(tips):
        if math.sin(a)>.45: continue
        if i%5==0: r=rng.uniform(.036,.052)*(1-.3*t);ball(p+V(0,0,-.05),r,bcol[i//5%4],seg=28);lathe([(.011,0),(.011,.016),(0,.016)],brass,tuple(p+V(0,0,-.053+r)),12)
        elif i%2==0: ball(p+V(math.cos(a),math.sin(a),0)*-.03+V(0,0,.03),.0125,glow[0 if i%4 else 1],seg=10)
    v=[(0,-.03,0),(0,.03,0)];[v.append((( .13 if k%2==0 else .055)*math.sin(k*math.pi/5),0,(.13 if k%2==0 else .055)*math.cos(k*math.pi/5))) for k in range(10)]
    q=mesh('star',v,[(0,2+k,2+(k+1)%10) for k in range(10)]+[(1,2+(k+1)%10,2+k) for k in range(10)],emis('star','#ffc04a',3.2),False);q.location=(TX,TY-.02,2.47);point((TX,TY-.15,2.45),3,'#ffc870',.05);point((TX+.1,TY-.75,1.2),5,'#ffc070',.3)
    gift((-2.95,-.35,0),(.20,.17,.15),'#b8332f','#f0d9a0',12);gift((-2.45,-.22,0),(.15,.15,.21),'#2b6f78','#e8b04a',-14);gift((-2.70,-.72,0),(.13,.11,.08),'#e6d6b4','#b8332f',24);gift((-2.92,-.33,.30),(.12,.10,.07),'#5a4175','#f0d9a0',-8)
    # ---- rug: real pile, woven bands
    N=int(330000*dens);p=np.stack([rng.uniform(-1.95,1.95,N),rng.uniform(-1.,1.,N)*.86-.52,np.zeros(N)],1);e=np.sqrt((p[:,0]/1.95)**2+((p[:,1]+.52)/.86)**2);an=np.arctan2((p[:,1]+.52)/.86,p[:,0]/1.95)
    zone=np.select([e<.30,e<.36,(e<.72)&(np.abs(((an*7/np.pi)%1)-.5)+np.abs((e-.54)/.18)*.5<.42),e<.72,e<.78,e<.93],[0,1,1,2,1,0],3);ok=e<1
    d=unit(np.stack([rng.normal(0,.28,N),rng.normal(-.1,.28,N),np.ones(N)],1)+nz(p,9)*.15)
    for k,cc in enumerate(('#8e2f38','#e2cfa4','#24646b','#c98f3a')): m=ok&(zone==k);strands('rug%d'%k,p[m],d[m],rng.uniform(.028,.045,m.sum()),.0024,hairmat('rg%d'%k,cc,.6,.18),None,3,.5)
    lathe([(0,.004),(1,.004)],M('rb','#5a3a30',.9).m,(0,-.52,0),64).scale=(1.93,.85,1)
    # basket of firewood
    wk=M('wick','#a9743f',.7);wv=wk.n('TexWave',Scale=14.,Distortion=.5,bands_direction='Z');wk.l(wk.co(),wv.inputs[0]);wk.bump(wv.outputs[1],1,.02);bx=1.30
    lathe([(0,0),(.19,0),(.235,.27),(.245,.28),(.225,.285),(.18,.03),(0,.03)],wk.m,(bx,Y-.32,0),40)
    for a,b in((-.08,.0),(.05,.05),(.08,-.06),(-.02,-.09),(-.03,.09)): log((bx+a,Y-.32+b,.06),(bx+a*1.7,Y-.32+b*1.3,.42+rng.uniform(-.04,.06)),.042)
def light():
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#1c2b5c');b.inputs[1].default_value=.7
    area((-1.72,2.3,2.4),(-1.2,-.6,.6),1.0,190,'#8fb4ff')         # moonlight through the window
    area((-1.6,-4.6,3.0),(-.3,0,.9),2.0,230,'#ffdcb4')             # soft warm key from the front
    area((3.6,-3.6,2.4),(1.,0,1.),1.8,120,'#ffc79c')
    area((.0,.9,3.0),(0,-.6,1.),1.6,48,'#ffc890')                 # rim from above/behind
CAM=dict(cam=(0,-9.6,1.95),to=(0,0,1.60),lens=46)
if __name__=='__main__':
    w,h,spp,dens,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5];bd=[float(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
    clear();t=time.time();room(dens);light();print('room',time.time()-t)
    group('G',grump(.014,dens),(1.28,-.35,.03),-14);group('E',elf(.009,dens),(-1.05,-.74,.03),20,1.12)
    setup(w,h,spp,CAM['cam'],CAM['to'],CAM['lens'],os.path.abspath(out))
    if bd: r=bpy.context.scene.render;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=bd
    print('built',time.time()-t);bpy.ops.render.render(write_still=True);print('done',time.time()-t)
