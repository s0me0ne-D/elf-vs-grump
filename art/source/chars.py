from detail import *
def eyeball(c,r,look,iris,obs,pupil=.93,limb='#20140f',vein=.25):
    m=M('eye','#efe6dc',.08,Coat_Weight=1.,Subsurface_Weight=.12,Subsurface_Scale=.01);co=m.co();s=m.n('SeparateXYZ');m.l(co,s.inputs[0])
    mt=m.n('Math',operation='MULTIPLY');mt.inputs[1].default_value=-1;m.l(s.outputs[1],mt.inputs[0])
    col=m.ramp(mt.outputs[0],[(0,'#c98f82'),(.5,'#e8d8cb'),(.77,'#efe8de'),(.80,limb),(.835,iris),(pupil-.035,iris),(pupil,'#040303')])
    cb=m.n('CombineXYZ');m.l(s.outputs[0],cb.inputs[0]);m.l(s.outputs[2],cb.inputs[1]);nv=m.n('VectorMath',operation='NORMALIZE');m.l(cb.outputs[0],nv.inputs[0])
    fib=m.ramp(m.noise(nv.outputs[0],10,6,.75),[(.3,.35),(.7,1.7)]);mk=m.ramp(mt.outputs[0],[(.80,0.),(.83,1.)]);x=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');m.l(mk,x.inputs[0]);m.l(col,x.inputs[6]);m.l(fib,x.inputs[7])
    ve=m.ramp(m.noise(co,4.5,9,.75,2.),[(.485,1.),(.5,1-vein),(.515,1.)]);y=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');y.inputs[0].default_value=1;m.l(x.outputs[2],y.inputs[6]);cc=m.n('CombineColor');cc.inputs[0].default_value=1;m.l(ve,cc.inputs[1]);m.l(ve,cc.inputs[2]);m.l(cc.outputs[0],y.inputs[7]);m.l(y.outputs[2],m.b.inputs['Base Color'])
    # a real corneal bulge catches the light
    prof=[(max(1e-4,math.sin(a))*(1+(.055*max(0,(math.cos(a)-.78)/.22)**1.2)),math.cos(a)*(1+.055*max(0,(math.cos(a)-.78)/.22)**1.2)) for a in np.linspace(0,math.pi,48)]
    e=lathe([(q,z) for q,z in prof],m.m,c,56,'eye');v=np.array([w.co[:] for w in e.data.vertices]);v=v[:,[0,2,1]]*V(1,-1,1);e.data.vertices.foreach_set('co',v.ravel());e.data.flip_normals() if False else None
    e.scale=(r,)*3;e.rotation_euler=Vector(look).to_track_quat('-Y','Z').to_euler();obs.append(e);return e
def lidshell(p,c,r,up,cut,tilt,th=.10):
    """sdf of an eyelid: a slice of a shell round the eyeball"""
    q=p-V(*c);d=np.linalg.norm(q,axis=-1);sh=np.abs(d-r*(1.03+th/2))-r*th/2;ang=math.radians(cut);t=math.radians(tilt)
    n=V(math.sin(t),math.sin(ang),math.cos(ang)*math.cos(t)) if up else V(-math.sin(t),math.sin(ang),-math.cos(ang)*math.cos(t))
    return -su(-sh,(q@n),r*.05)
def skinmat(name,col,red,spots,scale=1.,pore=240,freck=None,rough=.46,sss=.18):
    m=M(name,col,rough,Subsurface_Weight=sss,Subsurface_Scale=.018*scale,Coat_Weight=.06,Coat_Roughness=.45);m.b.inputs['Subsurface Radius'].default_value=(1,.28,.14);c=m.co()
    base=m.ramp(m.noise(c,9,8,.7),[(.3,tuple_hex(col,.80)),(.5,col),(.7,tuple_hex(col,1.14))]);cur=base
    def near(pts):
        acc=None
        for q,r in pts:
            v=m.n('VectorMath',operation='DISTANCE');m.l(c,v.inputs[0]);v.inputs[1].default_value=q;k=m.ramp(v.outputs['Value'],[(0,.85),(r*.5,.45),(r,0.)])
            if acc is None: acc=k
            else: a=m.n('Math',operation='MAXIMUM');m.l(acc,a.inputs[0]);m.l(k,a.inputs[1]);acc=a.outputs[0]
        return acc
    def mix(cur,fac,colr): x=m.n('Mix',data_type='RGBA');m.l(fac,x.inputs[0]);m.l(cur,x.inputs[6]);x.inputs[7].default_value=lin(colr);return x.outputs[2]
    if spots: cur=mix(cur,near(spots),red)
    if freck:
        fk=m.n('TexVoronoi',Scale=62.);m.l(c,fk.inputs[0]);sp=m.ramp(fk.outputs[0],[(.14,1.),(.27,0.)]);fk2=m.n('TexVoronoi',Scale=110.);m.l(c,fk2.inputs[0]);sp2=m.ramp(fk2.outputs[0],[(.12,.7),(.25,0.)]);mx=m.n('Math',operation='MAXIMUM');m.l(sp,mx.inputs[0]);m.l(sp2,mx.inputs[1]);a=m.n('Math',operation='MULTIPLY');m.l(mx.outputs[0],a.inputs[0]);m.l(near(freck),a.inputs[1]);cur=mix(cur,a.outputs[0],'#8f4526')
    ao=m.n('AmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.03*scale;x=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');x.inputs[0].default_value=.6;m.l(cur,x.inputs[6]);m.l(m.ramp(ao.outputs['AO'],[(.35,'#8a3a28'),(.9,'#ffffff')]),x.inputs[7]);m.l(x.outputs[2],m.b.inputs['Base Color'])
    po=m.n('TexVoronoi',Scale=pore);m.l(c,po.inputs[0]);h=m.n('Math',operation='MULTIPLY_ADD');m.l(m.ramp(po.outputs[0],[(0,0.),(.5,1.)]),h.inputs[0]);h.inputs[1].default_value=.45;m.l(m.noise(c,pore*.35,5,.7),h.inputs[2]);m.bump(h.outputs[0],.30,.0035*scale)
    m.l(m.ramp(m.noise(c,30,4),[(.3,rough-.1),(.7,rough+.14)]),m.b.inputs['Roughness']);return m.m
def tuple_hex(h,k):
    h=h.lstrip('#');return '#'+''.join('%02x'%int(min(255,int(h[i:i+2],16)*k)) for i in(0,2,4))
def bell(c,r,mat,dark):
    q=[ball(c,r,mat,'bell',36),lathe([(r*1.0,-.06*r),(r*1.08,-.02*r),(r*1.08,.02*r),(r*1.0,.06*r)],mat,c,36)]
    q+=[box((c[0],c[1],c[2]-r*.93),(r*.62,r*.08,r*.12),dark,.0008),box((c[0],c[1],c[2]-r*.93),(r*.08,r*.62,r*.12),dark,.0008)]
    q.append(tube([(c[0]-r*.25,c[1],c[2]+r*.95),(c[0],c[1],c[2]+r*1.45),(c[0]+r*.25,c[1],c[2]+r*.95)],r*.09,mat));return q
def oldbrass(name='gold',col='#d9a441'):
    m=M(name,col,.3,Metallic=1.);c=m.co();m.l(m.ramp(m.noise(c,30,8,.7),[(.35,tuple_hex(col,.45)),(.55,col),(.8,tuple_hex(col,1.12))]),m.b.inputs['Base Color']);m.l(m.ramp(m.noise(c,48,6,.7),[(.35,.55),(.6,.2)]),m.b.inputs['Roughness']);m.bump(m.noise(c,70,5),.25,.002);return m.m
def tag(o,part):
    """name the bone group of everything added since the last call; rig.py reads it"""
    for x in o:
        if 'part' not in x: x['part']=part
# eyelid cuts (upper, lower), upper tilt, brow lift, moustache lift
GMOOD={'grumpy':(9,33,-17,0.,0.),'shock':(52,48,2,.050,.10),'happy':(24,12,10,.030,.34),'sleep':(-34,18,-4,-.004,-.03),'angry':(2,26,-26,-.018,-.04)}
def grump(step=.012,dens=1.,mood='grumpy',look=(-.72,-.9,-.10)):
    UC,LC,TI,BL,TL_=GMOOD[mood];o=[];skin=skinmat('gskin','#5a4668','#7d3f5a',[((s*.15,-.36,1.40),.09) for s in(-1,1)],1.6,150,None,.55,.12)
    nose=skinmat('gnose','#8f3f55','#b8433f',[((.05,-.56,1.33),.10),((-.06,-.54,1.30),.07)],1.6,120,None,.36,.2)
    palm=skinmat('gpalm','#4f3a58','#7a4358',[],1.6,130,None,.5,.1)
    furm=attrhair('gfur',.40,.36,1.,.28);tashm=attrhair('gtash',.32,.45,1.,.25)
    plum,dark,pale=L3('#6a4891'),L3('#38224f'),L3('#a184bd');SIL,GR=L3('#d6cabb'),L3('#8b7d78')
    def body(p):
        d=ell(p,(0,0,.72),(.56,.47,.56));d=su(d,ell(p,(0,-.02,1.36),(.40,.35,.38)),.22);d=su(d,ell(p,(0,-.22,1.24),(.30,.2,.19)),.1)
        for s in(-1,1): d=su(d,cap(p,(s*.24,0,.36),(s*.26,-.02,.12),.17),.08);d=su(d,ell(p,(s*.36,0,1.48),(.09,.06,.1)),.06)
        for s in(-1,1): d=ss(d,ell(p,(s*.15,-.37,1.46),(.108,.09,.10)),.05)
        return d
    EC={s:(s*.150,-.322,1.462) for s in(-1,1)};ER=.090
    def face(p):
        # brows, lids, pouches and crow's feet modelled around the eyes
        d=body(p)
        for s in(-1,1):
            c=EC[s];d=su(d,chain(p,[(s*.045,-.425,1.500+BL),(s*.14,-.425,1.555+BL),(s*.25,-.345,1.575+BL*.6)],[.034,.042,.026],.03),.03)
            d=su(d,lidshell(p,c,ER,True,UC,s*TI,.13),.012);d=su(d,lidshell(p,c,ER,False,LC,s*6,.12),.012)
            for k,(rz,w) in enumerate(((.118,.0075),(.140,.0065),(.160,.005))):
                a=np.linspace(math.radians(205),math.radians(335),7);d=su(d,chain(p,[(c[0]+rz*math.cos(t),c[1]-.055+.02*k-.03*math.sin(t+math.pi)*0+.35*(rz*math.cos(t))**2*3,c[2]+rz*.92*math.sin(t)) for t in a],[w*.4,w,w*1.3,w*1.4,w*1.3,w,w*.4],.008),.012)
            for k in range(3): d=ss(d,cap(p,(s*(.035+.012*k),-.445+.01*k,1.47+.028*k),(s*(.060+.02*k),-.43+.01*k,1.535+.02*k),.0045),.010)
        return d+nz(p.reshape(-1,3),26).sum(1).reshape(p.shape[:-1])*.0009
    b=sculpt('gbody',body,(-.8,-.7,-.1),(.8,.65,1.9),step,skin);o.append(b)
    gf=sculpt('gface',face,(-.36,-.62,1.30),(.36,-.16,1.66),.0055,skin);o.append(gf)
    tag(o,'body');A={1:[(.40,0,1.06),(.70,-.03,.80),(.52,-.44,.86)],-1:[(-.40,0,1.06),(-.72,.02,.84),(-.60,-.30,.60)]};arms=[]
    nail=M('nail','#2a1c22',.3,Coat_Weight=.5,Coat_Roughness=.2);nail.bump(nail.noise(nail.co((1,1,1)),60,5),.3,.003);nail=nail.m
    for s in(-1,1):
        a=sculpt('garm',lambda p:chain(p,A[s],[.15,.125,.12],.06),(-1,-.7,.3),(1,.3,1.35),step,skin);o.append(a);arms.append(a);h=V(*A[s][2]);F=[]
        if s>0:
            for i in range(4): z=h[2]+.095-.066*i;F.append(([(h[0]+.01,h[1]-.06,z),(h[0]-.045,h[1]-.145,z+.004),(h[0]-.125,h[1]-.188,z-.004),(h[0]-.205,h[1]-.180,z-.012)],[.036,.0375,.034,.027]))
            F.append(([(h[0]-.02,h[1]-.03,h[2]+.10),(h[0]-.05,h[1]+.055,h[2]+.12),(h[0]-.12,h[1]+.085,h[2]+.11)],[.04,.036,.028]))
        else:
            for i in range(4): x=h[0]-.085+.055*i;F.append(([(x,h[1]-.05,h[2]+.02),(x-.004,h[1]-.115,h[2]-.035),(x,h[1]-.118,h[2]-.115),(x+.004,h[1]-.075,h[2]-.165)],[.035,.0365,.032,.025]))
            F.append(([(h[0]+.08,h[1]-.02,h[2]+.03),(h[0]+.13,h[1]-.09,h[2]-.03),(h[0]+.115,h[1]-.125,h[2]-.10)],[.04,.036,.027]))
        def hand(p):
            d=ell(p,h,(.115,.112,.112))
            for P,R in F:
                e=chain(p,P,R,.012)
                for q,k in((P[1],1.12),(P[2],1.10)): e=su(e,ell(p,q,(R[1]*k,)*3),.012)       # knuckles
                for q0,q1 in((P[1],P[2]),(P[2],P[3] if len(P)>3 else P[2])):
                    if q0==q1: continue
                    ax=unit(V(*q1)-V(*q0));t=(p-V(*q0))@ax;e=e+.0020*np.sin(t*330)*np.exp(-(t/.022)**2)
                d=su(d,e,.016)
            return d+nz(p.reshape(-1,3),34).sum(1).reshape(p.shape[:-1])*.0011
        hd=sculpt('ghand',hand,tuple(h-.36),tuple(h+.3),.0062,palm);o.append(hd)
        for P,R in F:
            e=V(*P[-1]);dr=unit(e-V(*P[-2]));q=tube([e+dr*R[-1]*.2+V(0,-R[-1]*.35,.2*R[-1]),e+dr*R[-1]*1.1+V(0,-R[-1]*.35,.1*R[-1]),e+dr*R[-1]*1.9+V(0,-R[-1]*.05,-.1*R[-1])],[R[-1]*.62,R[-1]*.5,.002],nail,'claw',20);o.append(q)
        o.append(fur2('hfur',hd,int(26000*dens),.055,.0011,furm,lambda p,n:plum*(.75+.5*rng.random((len(p),1))),lambda p,n:(np.linalg.norm(p-h,axis=1)<.150)&(n[:,1]<.55)&(rng.random(len(p))<.9),down=.5,clump=.75,per=30));tag(o,f'arm{s}')
    # ---- the vest: actual knitting over a dark lining
    lining=M('lining','#7a5316',.95).m
    def cutmask(P,g=0.):
        x,y,z=P[...,0],P[...,1],P[...,2];k=np.ones(x.shape,bool)
        for s in(-1,1): k&=((x-s*.56)/(.25+g))**2+(y/(.20+g))**2+((z-1.02)/(.20+g))**2>1
        return k&~((y<0)&((x/(.20+g))**2+((y+.5)/.36)**2+((z-1.20)/(.36+g))**2<1))
    th=np.linspace(0,2*np.pi,241);zs=np.linspace(.36,1.24,120);T,Z=np.meshgrid(th,zs);r=np.full(T.shape,.95)
    for _ in range(70): P=np.stack([np.cos(T)*r,np.sin(T)*r,Z],-1);r=r-(body(P)-.040)*.75
    r=r+.010*np.sin(Z*24+2.5*np.sin(T*3))*np.exp(-((Z-.62)/.16)**2)*(1+np.sin(T*5))+.007*np.sin(T*17+Z*9)*np.clip((Z-.95)*5,0,1)   # sagging folds
    def vsurf(z0,z1,off=0.):
        def f(u,v):
            z=z0+v*(z1-z0);R=map_coordinates(r,[np.clip((z-.36)/.88*119,0,119),(u%1)*240],order=1,mode='nearest')+off;a=2*np.pi*u;return np.stack([np.cos(a)*R,np.sin(a)*R,z],-1)
        return f
    ym=yarnmat('yarn');OC,RD,CR,TL=L3('#c98f2a'),L3('#a33a26'),L3('#e8d8b4'),L3('#2c6166');nst,nrow=72,20;f=vsurf(.46,1.185)
    def vcol(I,J):
        c=np.tile(OC,(len(I),1));t=I%8;zig=np.abs(t-4)
        c[(J==3)|(J==11)]=RD;m5=(J>=4)&(J<=10);c[m5]=TL;c[m5&(zig==np.abs(J-7))]=CR;c[m5&(zig==np.abs(J-7)+1)&(J!=7)]=CR;c[m5&(zig>=3)&(np.abs(J-7)<=0)]=RD;c[(J>=14)&((I+(J//3)*4)%8==0)&(J%3==0)]=CR
        return c*rng.uniform(.84,1.12,(len(I),1))
    o+=knitted('vest',f,nst,nrow,.0142,ym,vcol,lambda u,v:cutmask(f(u,v)),.55)
    g=vsurf(.405,.475,.004);o+=knitted('hem',g,nst,2,.0150,ym,lambda I,J:np.tile(RD,(len(I),1))*np.where(I%2==0,1.,.62)[:,None]*rng.uniform(.85,1.1,(len(I),1)),None,.6,depth=1.5)
    def vf(p): d=body(p)-.030;d=np.maximum(d,-(body(p)-.012));z=p[...,2];d=np.maximum(np.maximum(d,z-1.19),.42-z);return np.maximum(d,np.where(cutmask(p,-.012),-1,.02))
    o.append(sculpt('lining',vf,(-.8,-.7,.3),(.8,.7,1.25),step,lining,0))
    def on(x,z,off=.056):
        yy=np.linspace(-.78,0,780);q=np.stack([np.full(780,x),yy,np.full(780,z)],-1);return q[np.argmin(np.abs(body(q)-off))]
    for s in(-1,1):
        P=[]
        for a in np.linspace(0,2*np.pi,30,endpoint=False):
            y=.205*np.cos(a);z=1.02+.205*np.sin(a);t=np.linspace(.1,.8,500);q=np.stack([s*t,np.full_like(t,y),np.full_like(t,z)],-1);P.append(q[np.argmin(np.abs(body(q)-.036))])
        o+=rope(P,.021,ym,'#a33a26',4,1.2)
        P=[]
        for t in np.linspace(0,1,15):
            z=1.17-.33*t;x=.012+.185*math.cos(t*math.pi/2)**.8;P.append(on(s*x,z,.042))
        o+=rope(P,.020,ym,'#a33a26',4,1.2,False)
    leather=pbr('btn','brown_leather',.12,'#5a3018',.3,.8,.004,grime=.6,Coat_Weight=.2).m
    thr=M('thread','#e9d9b6',.9).m
    for z in(.79,.66,.53):
        q=on(.0,z,.066);k=[lathe([(0,.012),(.020,.009),(.034,.017),(.040,.012),(.041,.002),(.034,-.002),(0,-.002)],leather,(0,0,0),36)]
        for a in(45,135): t=math.radians(a);k.append(tube([(-.016*math.cos(t),-.016*math.sin(t),.012),(0,0,.021),(.016*math.cos(t),.016*math.sin(t),.012)],.0028,thr))
        e=group('btn',k,tuple(q));e.rotation_euler=(math.radians(92),rng.uniform(-.1,.1),0);o.append(e)
    # darned patch
    pm=pbr('patch','wool_boucle',.22,None,0,.8,.004,grime=.4,sheen=.4).m;n=14;gx=lambda i,j:(-.33+.175*i+.018*j+.006*math.sin(j*9),.545+.155*j-.022*i+.005*math.sin(i*8))
    vs=[on(*gx(i/(n-1),j/(n-1)),.070+.004*math.sin(i*1.3)*math.sin(j*1.7)) for j in range(n) for i in range(n)];q=mesh('patch',vs,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],pm);so=q.modifiers.new('s','SOLIDIFY');so.thickness=.007;o.append(q)
    for k in range(30):
        e,t=divmod(k,8);t=(t+.5+rng.uniform(-.15,.15))/8;i,j=[(t,0),(1,t),(1-t,1),(0,1-t)][e];di,dj=[(0,1),(-1,0),(0,-1),(1,0)][e];w=rng.uniform(.07,.12);sk=rng.uniform(-.03,.03)
        o.append(tube([on(*gx(i-di*.06+sk*dj,j-dj*.06),.066),on(*gx(i+di*.02,j+dj*.02),.083),on(*gx(i+di*w,j+dj*w-sk*di),.074)],.0030,thr))
    br=oldbrass('chain','#c9963a')
    for k in range(21): t=k/20;q=on(.02+.23*t,.66-.085*math.sin(t*math.pi)+.02*t,.082);c=tube([(.0105*math.cos(a),0,.0070*math.sin(a)) for a in np.linspace(0,6.283,10,endpoint=False)],.0028,br,closed=True);c.location=q;c.rotation_euler=(math.radians(75*(k%2)),math.radians(35-70*t),0);o.append(c)
    tag(o,'body')
    # ---- horns: ridged, chipped, grown by hand
    horn=M('horn','#b79f78',.42,Coat_Weight=.15,Subsurface_Weight=.1,Subsurface_Scale=.02);hc=horn.co();horn.l(horn.ramp(horn.noise(hc,14,9,.7,1.),[(.3,'#4a3725'),(.48,'#a58a60'),(.7,'#d8c6a0')]),horn.b.inputs['Base Color']);horn.bump(horn.noise(hc,70,8,.7),.5,.005)
    for s in(-1,1):
        C=tubesurf([(s*.20,0,1.58),(s*.33,.03,1.745),(s*.475,.02,1.745),(s*.545,-.04,1.62),(s*.485,-.10,1.53)],[.092,.082,.060,.034,.006]);nu,nv=64,190;u,v=np.meshgrid(np.linspace(0,1,nu,endpoint=False),np.linspace(0,1,nv));P=C(u,v);ctr=P.mean(1,keepdims=True);ri=1+.085*np.abs(np.sin(v*46+.9*np.sin(u*6.28)))**.6*(1-v**2)-.05+.03*np.sin(u*6.28*5+v*9)*(1-v)
        P=ctr+(P-ctr)*ri[...,None];P=P.reshape(-1,3);P+=nz(P,22)*.0016;idx=np.arange(nu*nv).reshape(nv,nu);fs=np.stack([idx[:-1],np.roll(idx,-1,1)[:-1],np.roll(idx,-1,1)[1:],idx[1:]],-1).reshape(-1,4);o.append(mesh('horn',P,fs,horn.m))
    look=unit(V(*look))
    for s in(-1,1): eyeball(EC[s],ER,look,'#c9811d',o,.935)
    o.append(sculpt('gnose',lambda p:ss(ss(su(su(su(ell(p,(0,-.49,1.345),(.108,.10,.088)),ell(p,(.078,-.44,1.318),(.054,.056,.046)),.03),ell(p,(-.078,-.44,1.318),(.054,.056,.046)),.03),cap(p,(0,-.42,1.41),(0,-.36,1.45),.035),.04),ell(p,(.045,-.525,1.272),(.024,.03,.018)),.012),ell(p,(-.045,-.525,1.272),(.024,.03,.018)),.012)+nz(p.reshape(-1,3),21).sum(1).reshape(p.shape[:-1])*.0022,(-.2,-.65,1.2),(.2,-.25,1.58),.0055,nose))
    # ---- moustache and brows in separate combed locks
    for s in(-1,1):
        G=64;u=(np.arange(G)+rng.random(G))/G;gp=np.stack([s*(.012+u*.215),-.425+u*.085+rng.normal(0,.010,G),1.280-u*.018+rng.normal(0,.030,G)],1);gd=unit(np.stack([s*(.40+.85*u),-.42+.12*u,-.66+.30*u],1)+rng.normal(0,.10,(G,3)));gl=rng.uniform(.19,.30,G);bn=np.stack([s*np.full(G,.40),np.full(G,.10),.34+.42*u+TL_*(.4+u)],1)+rng.normal(0,.09,(G,3));N=int(24000*dens);i=rng.integers(0,G,N);t=np.linspace(0,1,10)[None,:,None];ro=rng.normal(0,.011,(N,3));cl=np.where(rng.random(N)<.08,.1,.86);l=gl[i]*rng.uniform(.7,1.05,N)
        ph=rng.uniform(0,6.28,G)[i][:,None,None];P=gp[i][:,None]+ro[:,None]*(1-cl[:,None,None]*t**.8)+gd[i][:,None]*t*l[:,None,None]+bn[i][:,None]*t**2*l[:,None,None]+np.stack([0*ph+0*t,np.sin(ph+t*5)-np.sin(ph),np.cos(ph+t*5)-np.cos(ph)],-1)[:,:,0]*.010*t+np.cumsum(rng.normal(0,.006,(N,10,3)),1)*t*.12
        mixc=np.clip(rng.normal(.25,.25,G)[i]+rng.normal(0,.12,N),0,1)[:,None];o.append(curvesP('tash',P,.0016*(1-.85*np.linspace(0,1,10)[None]**1.7)*rng.uniform(.7,1.2,(N,1)),tashm,SIL*(1-mixc)+GR*mixc))
        G=26;u=(np.arange(G)+rng.random(G))/G;gp=np.stack([s*(.030+u*.235),-.462+u*u*.11,1.510+BL*1.1+u*.080*(1 if TI<0 else .2)+rng.normal(0,.010,G)],1);gd=unit(np.stack([s*np.full(G,.85),np.full(G,-.55),.30+.5*u],1)+rng.normal(0,.22,(G,3)));N=int(6500*dens);i=rng.integers(0,G,N);l=rng.uniform(.055,.12,G)[i]*rng.uniform(.7,1.1,N);ro=rng.normal(0,.0085,(N,3));bn=np.stack([s*np.full(G,.25),np.full(G,.15),np.full(G,-.55)],1)+rng.normal(0,.2,(G,3))
        P=gp[i][:,None]+ro[:,None]*(1-.8*t)+gd[i][:,None]*t*l[:,None,None]+bn[i][:,None]*t**2*l[:,None,None];o.append(curvesP('brow',P,.0017*(1-.85*np.linspace(0,1,10)[None]**1.7),tashm,SIL*.92*rng.uniform(.6,1.1,(N,1))))
    tag(o,'head')
    def mask(p,n):
        x,y,z=p.T;k=~((z<1.165)&(z>.45)&cutmask(p,.02)&(np.abs(x)<.60));
        for s in(-1,1): k&=((x-s*.15)/.135)**2+((z-1.47)/.125)**2+((y+.35)/.17)**2>1
        return k&((((x/.12)**2+((z-1.34)/.09)**2)>1)|(y>-.1))&(z>.09)
    fl=lambda p:np.where((p[:,1]<-.15)&(p[:,2]>1.15),.055,.105)+.05*np.clip(p[:,2]-1.60,0,.2)*3
    def fcol(p,n):
        w=np.clip(.5+.5*nz(p,3.1).sum(1)*.55,0,1)[:,None];top=np.clip((p[:,2]-1.45)*3,0,1)[:,None];ch=np.clip((-p[:,1]-.18)*4,0,1)[:,None]*np.clip(1-np.abs(p[:,2]-1.2)*4,0,1)[:,None];c=plum*(1-.55*w)+dark*.55*w;c=c*(1-.35*top)+dark*.35*top;c=c*(1-.6*ch)+pale*.6*ch;return c*rng.uniform(.7,1.3,(len(p),1))
    o.append(fur2('gfur',b,int(330000*dens),fl,.00125,furm,fcol,mask));tag(o,'body')
    def fmask(p,n):
        x,y,z=p.T;k=(x/.115)**2+((z-1.35)/.095)**2>1
        for s in(-1,1): k&=((x-s*.15)/.122)**2+((z-1.455)/(np.where(z>1.455,.105,.150)))**2>1
        return k&(n[:,1]<.3)
    o.append(fur2('ffur',gf,int(90000*dens),.052,.0011,furm,fcol,fmask,down=.55,lift=.7,per=34));tag(o,'head')
    for s,a in zip((-1,1),arms): h=V(*A[s][2]);o.append(fur2('afur',a,int(95000*dens),.10,.00125,furm,fcol,lambda p,n,h=h:np.linalg.norm(p-h,axis=1)>.095));tag(o,f'arm{s}')
    # ---- tartan slippers, worn through at one toe
    sl=pbr('slip','wool_boucle',.30,'#6e2a2c',.35,1.,.005,grime=.6,sheen=.3).m;sole=pbr('sole','fabric_leather_02',.3,'#3b2a20',.3,1.,.005).m;cuff=attrhair('cuff',.5,.5,1.,.1)
    for s in(-1,1):
        up=lambda p:su(ell(p,(s*.27,-.14,.085),(.155,.26,.12)),ell(p,(s*.26,.02,.12),(.17,.17,.12)),.06)+nz(p.reshape(-1,3),9).sum(1).reshape(p.shape[:-1])*.0035
        o.append(sculpt('slip',lambda p:np.maximum(up(p),.026-p[...,2]),(-.6,-.5,-.02),(.6,.3,.3),.009,sl));o.append(sculpt('sole',lambda p:np.maximum(np.maximum(up(p)-.010,p[...,2]-.030),.002-p[...,2]),(-.6,-.5,-.02),(.6,.3,.06),.0075,sole,0))
        N=int(24000*dens);G=260;ga=rng.random(G)*6.283;gc=np.stack([s*.26+.185*np.cos(ga),-.02+.185*np.sin(ga),.185+rng.normal(0,.016,G)],1);gd=unit(np.stack([np.cos(ga),np.sin(ga),rng.normal(0,.7,G)],1)+rng.normal(0,.35,(G,3)));i=rng.integers(0,G,N);t=np.linspace(0,1,6)[None,:,None];P=gc[i][:,None]+rng.normal(0,.010,(N,3))[:,None]*(1-.75*t)+gd[i][:,None]*(t*rng.uniform(.03,.065,(N,1,1)))+V(0,0,-.012)*t**2
        o.append(curvesP('cuff',P,.0011*(1-.8*np.linspace(0,1,6)[None]),cuff,L3('#d9cbb2')*rng.uniform(.6,1.1,(N,1))));tag(o,f'foot{s}')
    # ---- hand-thrown mug, chipped and crazed
    h=V(*A[1][2])+V(-.16,-.05,.045);mg=M('mug','#d9cfb8',.16,Coat_Weight=.7,Coat_Roughness=.05);mc=mg.co();sp=mg.n('TexVoronoi',Scale=70.);mg.l(mc,sp.inputs[0]);x=mg.n('Mix',data_type='RGBA');mg.l(mg.ramp(sp.outputs[0],[(.10,1.),(.2,0.)]),x.inputs[0]);s3=mg.n('SeparateXYZ');mg.l(mc,s3.inputs[0]);ad=mg.n('Math',operation='MULTIPLY_ADD');mg.l(mg.noise(mc,14,5),ad.inputs[0]);ad.inputs[1].default_value=.05;mg.l(s3.outputs[2],ad.inputs[2]);mg.l(mg.ramp(ad.outputs[0],[(.0,'#3d6c70'),(.035,'#3d6c70'),(.05,'#dccfb4')]),x.inputs[6]);x.inputs[7].default_value=lin('#5a3b22');mg.l(x.outputs[2],mg.b.inputs['Base Color']);mg.bump(mg.noise(mc,9,4),.25,.01)
    P=[];nu=72;prof=[(0,-.11),(.082,-.11),(.094,-.098),(.099,-.02),(.098,.06),(.100,.122),(.096,.129),(.089,.122),(.086,.07),(0,.07)];q=lathe(prof,mg.m,(0,0,0),nu,'mug');v=np.array([w.co[:] for w in q.data.vertices]);v[:,:2]*=(1+.010*np.sin(v[:,2]*70+np.arctan2(v[:,1],v[:,0]))[:,None]);ch=(np.linalg.norm(v-V(-.05,-.085,.125),axis=1)<.020);v[ch,2]-=.014;q.data.vertices.foreach_set('co',v.ravel());q.location=h;o.append(q)
    o.append(lathe([(0,.085),(.084,.085)],M('cocoa','#2c140a',.12).m,tuple(h),32));mm=M('marsh','#f4ebe0',.7,Subsurface_Weight=.5,Subsurface_Scale=.02);mm.bump(mm.noise(mm.co(),70),.4,.003)
    for x,y,r in((-.03,-.02,20),(.025,.01,-30),(-.005,.045,60),(.03,-.04,5)): o.append(box((h[0]+x,h[1]+y,h[2]+.098),(.017,.015,.012),mm.m,.006,(rng.uniform(-20,20),rng.uniform(-20,20),r)))
    tag(o,'mug');return o

# eyelid cuts, brow lift, smile, open mouth
EMOOD={'sneak':(30,34,0.,0.,0.),'joy':(34,14,.014,1.,.55),'shock':(58,50,.026,-.2,1.)}
def elf(step=.007,dens=1.,mood='sneak',look=(.60,-1,.10),stand=False):
    UC,LC,BL,SM,MO=EMOOD[mood];o=[];hd=[]
    chk=[((s*.118,-.165,.885),.085) for s in(-1,1)]+[((0,-.25,.910),.052)]+[((s*.42,.04,1.10),.15) for s in(-1,1)]
    skin=skinmat('eskin','#d99a74','#c4503a',chk,1.,330,[((s*.085,-.18,.905),.10) for s in(-1,1)]+[((0,-.23,.93),.06)],.44,.16)
    EC={s:(s*.079,-.127,.980) for s in(-1,1)};ER=.0585
    def head(p):
        d=ell(p,(0,.012,.985),(.196,.186,.192));d=su(d,ell(p,(0,-.050,.868),(.128,.125,.105)),.07);d=su(d,ell(p,(0,-.128,.785),(.045,.038,.030)),.045)
        for s in(-1,1):
            d=su(d,ell(p,(s*.112,-.110,.902),(.058,.055,.040)),.045);d=su(d,ell(p,(s*.088,-.120,.862),(.052,.052,.050)),.045)
            d=ss(d,ell(p,(s*.079,-.200,.978),(.058,.060,.050)),.03)
            d=su(d,chain(p,[(s*.030,-.182,1.040+BL),(s*.082,-.180,1.062+BL),(s*.140,-.140,1.044+BL)],[.010,.013,.009],.02),.035)
        # ears: helix rim, antihelix fold, bowl and lobe
        for s in(-1,1):
            e=chain(p,[(s*.175,.02,.945),(s*.255,.034,1.000),(s*.36,.046,1.075),(s*.455,.066,1.175)],[.046,.044,.026,.005],.03);e=ss(e,chain(p,[(s*.212,-.028,.955),(s*.285,-.012,1.012),(s*.385,.018,1.092)],[.027,.029,.009],.02),.010)
            e=su(e,chain(p,[(s*.185,-.018,.915),(s*.225,-.012,.925),(s*.275,.0,.975)],[.013,.015,.010],.012),.012);e=su(e,chain(p,[(s*.215,-.010,.985),(s*.275,.004,1.032),(s*.345,.022,1.075)],[.008,.009,.005],.008),.008);e=su(e,ell(p,(s*.190,-.022,.950),(.010,.012,.015)),.010);d=su(d,e,.022)
        d=su(d,chain(p,[(0,-.170,1.015),(0,-.198,.965),(0,-.226,.918)],[.016,.0175,.024],.015),.022);d=su(d,ell(p,(0,-.232,.915),(.0265,.0235,.0225)),.012)
        for s in(-1,1): d=su(d,ell(p,(s*.0235,-.207,.905),(.0155,.0200,.0135)),.009);d=ss(d,ell(p,(s*.0115,-.222,.8925),(.0068,.0110,.0060)),.004);d=ss(d,chain(p,[(s*.036,-.205,.912),(s*.058,-.186,.876),(s*.070,-.172,.842)],[.001,.0014,.001],.004),.026)
        d=ss(d,cap(p,(0,-.206,.885),(0,-.196,.858),.0045),.010)
        q=p.copy();x=p[...,0]+.006;q[...,2]=p[...,2]-x*x*(5.5+3.*SM)-.12*x*(1-abs(SM));mw=1+.30*max(SM,0)-.35*(MO>.9);q[...,0]=q[...,0]/mw
        up=su(chain(q,[(-.050,-.158,.838),(-.018,-.187,.8455),(-.006,-.188,.8425),(.006,-.187,.8455),(.040,-.158,.838)],[.004,.0095,.0085,.0095,.004],.008),ell(q,(-.006,-.184,.840),(.014,.012,.008)),.006)
        d=su(d,up,.007);d=su(d,chain(q,[(-.040,-.160,.826),(-.006,-.183,.8215),(.030,-.160,.826)],[.005,.0125,.005],.01),.008);d=ss(d,chain(q,[(-.056,-.168,.8335),(-.006,-.202,.8315),(.046,-.168,.8335)],[.0022,.0028,.0022],.003),.0035)
        for s in(-1,1): d=ss(d,ell(q,(-.006+s*.056,-.170,.834),(.0045,.0055,.005)),.010)
        if MO: d=su(d,ell(q,(-.006,-.158,.828-.012*MO),(.040,.036,.018+.012*MO)),.012);d=ss(d,ell(q,(-.006,-.196,.831-.012*MO),(.034 if SM>0 else .026,.050,.007+.017*MO)),.006)
        for s in(-1,1): d=su(d,lidshell(p,EC[s],ER,True,UC,s*4,.10),.006);d=su(d,lidshell(p,EC[s],ER,False,LC,s*3,.09),.006);d=ss(d,chain(p,[(s*.030,-.186,1.006),(s*.080,-.190,1.028),(s*.132,-.148,1.004)],[.0015,.0028,.0015],.003),.006)
        for s in(-1,1): d=ss(d,chain(p,[(s*.034,-.183,.945),(s*.072,-.186,.926),(s*.112,-.164,.930)],[.001,.0022,.001],.003),.009)
        d=su(d,cap(p,(0,.01,.82),(0,.0,.70),.050),.035);return d+nz(p.reshape(-1,3),30).sum(1).reshape(p.shape[:-1])*.0005
    h=sculpt('ehead',head,(-.49,-.27,.69),(.49,.23,1.21),step*.58,skin);hd.append(h)
    look=unit(V(*look));lashm=attrhair('lash',.4,.6,1.,.1);DB=L3('#2a140a')
    for s in(-1,1):
        eyeball(EC[s],ER,look,'#2f9296',hd,.895,vein=.12);N=120;a=np.linspace(math.radians(205),math.radians(335),N)+rng.normal(0,.01,N);c=V(*EC[s]);z0=.032+.006*np.cos((a-math.radians(270))*1.3);rr=ER*1.10;y=-np.sqrt(np.maximum(rr**2-(rr*np.cos(a)*.98)**2-z0**2,0));p=c+np.stack([rr*np.cos(a)*.98,y,z0],1);d=unit(np.stack([np.cos(a)*.9,np.full(N,-.9),np.full(N,.35)],1)+rng.normal(0,.12,(N,3)));t=np.linspace(0,1,6)[None,:,None];l=rng.uniform(.014,.024,N)[:,None,None];hd.append(curvesP('lash',p[:,None]+d[:,None]*t*l+V(0,0,.9)*t**2*l*.8,.0011*(1-.85*np.linspace(0,1,6)[None]),lashm,np.tile(DB,(N,1))))
    hm=attrhair('ehair',.26,.40,1.,.3);C1,C2,C3=L3('#a5461a'),L3('#d87a34'),L3('#5e2410')
    pz=attrhair('peach',.5,.8,1.,.1);hd.append(fur2('peach',h,int(46000*dens),.010,.00022,pz,lambda p,n:np.tile(L3('#f0c9a4'),(len(p),1)),lambda p,n:(p[:,2]<1.1)&(np.abs(p[:,0])<.2),down=.8,clump=.1,per=60,curl=.02,n=4))
    for s in(-1,1):
        N=int(1700*dens);u=rng.random(N);root=np.stack([s*(.026+u*.112),-.206+u*u*.058,1.058+BL*1.1+(.030 if s<0 else .020)*np.sin(u*2.5)+rng.normal(0,.0058,N)],1);d=unit(np.stack([s*np.full(N,.9),np.full(N,-.25),.75-1.25*u],1)+rng.normal(0,.13,(N,3)));t=np.linspace(0,1,6)[None,:,None];l=rng.uniform(.018,.036,N)[:,None,None];hd.append(curvesP('ebrow',root[:,None]+d[:,None]*t*l+V(s*.4,.1,-.3)*t**2*l*.6,.00095*(1-.85*np.linspace(0,1,6)[None]),hm,(C1*.6+C3*.4)*rng.uniform(.6,1.2,(N,1))))
    for k in range(215):
        front=k<62;nape=k>=120;a=math.radians(rng.uniform(-74,74) if front else rng.uniform(100,260) if nape else rng.choice([-1,1])*rng.uniform(60,168));b=V(math.sin(a)*.186,-math.cos(a)*.176,1.128+rng.normal(0,.006)-(.07*rng.random() if nape else 0));N=int(260*dens);out=V(math.sin(a),-math.cos(a),0);sw=rng.uniform(-.6,1.2);L=rng.uniform(.055,.105) if front else rng.uniform(.17,.30) if nape else rng.uniform(.12,.22)
        d=unit(out*.70+V(sw*.8,0,.05 if front else -.45));bn=V(rng.uniform(-.5,.7),0,-.80 if front else -.55)-out*.50;t=np.linspace(0,1,12)[None,:,None];ro=rng.normal(0,.0085,(N,3));cl=np.where(rng.random(N)<.07,.1,.88)[:,None,None];ph=rng.uniform(0,6.28);l=(rng.uniform(.75,1.08,N)*L)[:,None,None];e1=unit(np.cross(d,V(.1,.9,.2)));cv=rng.uniform(.03,.13)*L
        P=b+ro[:,None]*(1-cl*t**.8)+d*t*l+bn*t**2*l+e1*(np.sin(ph+t*7)-math.sin(ph))*cv+np.cumsum(rng.normal(0,.0035,(N,12,3)),1)*t*.25;w=np.clip(rng.normal(.35,.3)+rng.normal(0,.15,N),0,1)[:,None];hd.append(curvesP('lock',P,.00085*(1-.8*np.linspace(0,1,12)[None]**2)*rng.uniform(.7,1.2,(N,1)),hm,(C1*(1-w)+C2*w)*(1 if rng.random()>.25 else .6)))
    # ---- thick felted wool, folded, stitched and mended
    wool=pbr('wool','poly_wool_herringbone',.16,'#1e6f70',.9,1.,.0045,grime=.75,var=.45,sheen=.35,ao=.05).m;wool2=pbr('wool2','knitted_fleece',.10,'#1a6163',.9,1.2,.005,grime=.75,var=.5,sheen=.35,ao=.06).m
    fz=attrhair('fuzz',.7,.7,1.,.2);trimm=attrhair('trim',.5,.5,1.,.1);TR=L3('#e2d5bd');TC=L3('#2f8f8c');thr=M('stitch','#d8b878',.9).m;gold=oldbrass();dark=M('dk','#120a05',.6).m
    def trimfur(name,C,D,L,n):
        G=len(C)//30;i=rng.integers(0,G,len(C));q=np.linspace(0,1,6)[None,:,None];P=C[:G][i][:,None]+rng.normal(0,.0075,(len(C),3))[:,None]*(1-.7*q)+D[:G][i][:,None]*q*(rng.uniform(.6,1.2,(len(C),1,1))*L)+V(0,0,-.006)*q**2+np.cumsum(rng.normal(0,.0016,(len(C),6,3)),1);return curvesP(name,P,.00085*(1-.8*np.linspace(0,1,6)[None]),trimm,TR*rng.uniform(.62,1.08,(len(C),1)))
    fold=lambda x:1-np.abs(np.sin(x))**.65
    hp=[(0,.025,1.13),(0,.045,1.25),(-.035,.06,1.37),(-.13,.07,1.455),(-.26,.06,1.445),(-.35,.03,1.34),(-.37,.0,1.21)]
    def hatf(p):
        d=chain(p,hp,[.196,.16,.118,.086,.058,.038,.020],.05);x,y,z=p[...,0],p[...,1],p[...,2];f=np.clip((z-1.17)*8,0,1);a=np.arctan2(y-.04,x+.02)
        w=nz(p.reshape(-1,3),7).reshape(p.shape);d=d+f*(.016*fold(z*21+x*14+1.6*np.sin(a*2+z*6)+w[...,0]*.5)*(.6+.4*w[...,1])+.007*fold(z*47-x*22+a*1.5+w[...,2])+.0035*w[...,1]-.012);return d
    ht=sculpt('hat',hatf,(-.5,-.24,1.10),(.24,.28,1.6),step*.62,wool2,0);hd.append(ht);hd.append(fur2('hatfz',ht,int(70000*dens),.010,.00028,fz,lambda p,n:TC*rng.uniform(.6,1.2,(len(p),1)),None,down=.1,clump=.1,per=80,lift=.9,n=4))
    hd+=bell((-.375,-.004,1.155),.040,gold,dark)
    def onhat(a,z):
        t=np.linspace(.03,.24,240);q=np.stack([np.sin(a)*t,.04-np.cos(a)*t,np.full_like(t,z)],-1);return q[np.argmin(np.abs(hatf(q)))]
    pm=pbr('hpatch','gingham_check',.16,'#8f3a2a',.8,1.,.004,grime=.5,sheen=.3).m;n=9;gg=lambda i,j:onhat(.05+.62*i+.06*j,1.215+.085*j-.02*i)+V(0,-.0055,0)
    q=mesh('hpatch',[gg(i/(n-1),j/(n-1)) for j in range(n) for i in range(n)],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],pm);q.modifiers.new('s','SOLIDIFY').thickness=.004;hd.append(q)
    for k in range(24):
        e,t=divmod(k,6);t=(t+.5)/6;i,j=[(t,0),(1,t),(1-t,1),(0,1-t)][e];di,dj=[(0,1),(-1,0),(0,-1),(1,0)][e];hd.append(tube([gg(i-di*.07,j-dj*.07)+V(0,.002,0),gg(i+di*.02,j+dj*.02)+V(0,-.005,0),gg(i+di*.12,j+dj*.12)+V(0,-.002,0)],.0017,thr))
    N=int(60000*dens);a=rng.random(N)*6.283;f=rng.random(N)*6.283;D=unit(np.stack([np.cos(a)*np.cos(f),np.sin(a)*np.cos(f),np.sin(f)],1)+rng.normal(0,.35,(N,3)));C=np.stack([.196*np.cos(a),.02+.19*np.sin(a),1.152+.015*np.sin(a)+.008*np.sin(a*5)],1)+D*.016;hd.append(trimfur('brim',C,D,.042,N))
    e=group('head',hd,(0,0,0));e.matrix_world=Matrix.Translation((0,0,.76))@Matrix.Rotation(math.radians(13),4,'Z')@Matrix.Rotation(math.radians(9),4,'Y')@Matrix.Rotation(math.radians(-3),4,'X')@Matrix.Translation((0,0,-.76));o.append(e);tag(o,'head')
    # ---- tunic with gathered skirt, blanket-stitched hem, tooled belt
    lea=pbr('lea','brown_leather',.20,'#5f3419',.4,1.2,.005,grime=.7,var=.5,wear=.6,wearcol='#b98a58',ao=.04);lea.b.inputs['Coat Weight'].default_value=.12;lea=lea.m
    def torso(p):
        x,y,z=p[...,0]-.02*np.clip((.6-p[...,2])*3,0,1),p[...,1],p[...,2];a=np.arctan2(y,x);k=np.clip((.50-z)/.19,0,1);w=nz(p.reshape(-1,3),8).reshape(p.shape)
        R=np.interp(z,[.31,.40,.480,.505,.53,.60,.68,.74],[.238,.200,.158,.146,.156,.152,.124,.072]);R=R+.026*k*(np.abs(np.sin(a*5.5+.8*w[...,0]+z*2))**.7-.55)+.006*fold(a*13+z*30+w[...,1])*np.clip(1-np.abs(z-.50)/.07,0,1)+.009*fold(z*36+a*2.5+w[...,2]*.9)*np.clip(1-np.abs(z-.585)/.085,0,1)*(.5+.5*np.sin(a*2+1))+.003*w[...,0]
        d=(np.sqrt(x*x+(y*1.12)**2)-R)*.6;d=-su(-d,-(z-.75),.015);return -su(-d,-(.31-z),.006)
    t=sculpt('tunic',torso,(-.32,-.32,.27),(.32,.32,.8),step*.62,wool,0);o.append(t);o.append(fur2('tfz',t,int(80000*dens),.0095,.00028,fz,lambda p,n:TC*rng.uniform(.6,1.2,(len(p),1)),None,down=.1,clump=.1,per=80,lift=.9,n=4))
    def ont(a,z,off=0.):
        t=np.linspace(.03,.30,300);q=np.stack([np.sin(a)*t,-np.cos(a)*t,np.full_like(t,z)],-1);k=np.argmin(np.abs(torso(q)));return q[k]+V(math.sin(a),-math.cos(a),0)*off
    for a in np.linspace(-1.9,1.9,58): o.append(tube([ont(a,.338,.002),ont(a,.352,.0035),ont(a+.012,.366,.001)],.0016,thr))
    a=rng.random(int(26000*dens))*6.283;C=np.array([ont(x,.322,0) for x in np.linspace(0,6.283,200)]);ii=(a/6.283*199).astype(int);D=unit(np.stack([np.sin(a),-np.cos(a),rng.normal(-.2,.7,len(a))],1)+rng.normal(0,.35,(len(a),3)));o.append(trimfur('hemfur',C[ii]+rng.normal(0,.007,(len(a),3)),D,.040,len(a)))
    aa=np.linspace(0,2*np.pi,72,endpoint=False);bz=lambda a:.506+.005*np.sin(a*2+.6);B=np.array([ont(x,bz(x),.004) for x in aa]);prof=[(-.021,.0),(-.020,.006),(-.012,.0072),(.012,.0072),(.020,.006),(.021,.0)];v=[];nn=np.stack([np.sin(aa),-np.cos(aa),0*aa],1)
    for dz,of in prof: v.append(B+nn*of+V(0,0,1)*dz)
    v=np.concatenate(v);m_=72;o.append(mesh('belt',v,[(j*m_+i,j*m_+(i+1)%m_,(j+1)*m_+(i+1)%m_,(j+1)*m_+i) for j in range(len(prof)-1) for i in range(m_)],lea))
    for dz in(-.0155,.0155): o.append(stitchline(np.vstack([B+nn*.0082+V(0,0,dz)]*1),thr,.0065,.0045,.0011))
    c=ont(.08,.506,.016);fr=[tube([(c[0]+sx*.034,c[1],c[2]+sz*.029) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))],.0052,gold,closed=True),tube([(c[0]-.030,c[1]-.002,c[2]),(c[0]+.036,c[1]-.005,c[2]+.001)],.0035,gold)];o+=fr;q=ont(.36,.500,.014);o.append(box(tuple(q+V(.0,0,-.004)),(.030,.0035,.017),lea,.003,(0,14,18)))
    pc=ont(-.78,.455,.026);rt=rotm('Z',-44);o.append(sculpt('pouch',lambda p:su(rbox(p,tuple(pc),(.040,.024,.042),.018,rt),rbox(p,tuple(pc+V(-.004,-.006,.020)),(.043,.027,.022),.012,rt),.004)+nz(p.reshape(-1,3),30).sum(1).reshape(p.shape[:-1])*.0008,tuple(pc-.08),tuple(pc+.08),.0035,lea));o.append(ball(tuple(pc+V(-.020,-.026,.006)),.0085,gold,seg=18))
    for z in np.linspace(.545,.672,6): o.append(tube([ont(.10,z-.004,.001),ont(.17,z,.006),ont(.25,z+.005,.001)],.0021,thr));o.append(tube([ont(.10,z+.005,.001),ont(.17,z,.007),ont(.25,z-.004,.001)],.0021,thr))
    # ---- knitted scarf, stockings
    ym=yarnmat('eyarn');CO,CM=L3('#a8372a'),L3('#dccba6')
    st=lambda per:(lambda I,J:np.where(((J//per)%2==0)[:,None],CO,CM)*rng.uniform(.82,1.12,(len(I),1)))
    ring=[(.112*math.cos(q),.108*math.sin(q),.722+.016*math.sin(q*2)) for q in np.linspace(-1.9,2*np.pi-1.75,16)];f=tubesurf(ring,.044,(1.,.82));o+=knitted('scarf',f,17,52,.0062,ym,st(6),None,.6);o.append(tube(ring,.036,M('sl','#7d2a20',.9).m))
    tail=[(-.055,-.115,.715),(-.085,-.175,.655),(-.115,-.190,.565),(-.150,-.175,.470)];f=tubesurf(tail,[.034,.040,.045,.050],(1.,.34),(0,-1,.2));o+=knitted('tail',f,18,26,.0062,ym,st(4),None,.6);o.append(tube(tail,[.010]*4,M('sl2','#7d2a20',.9).m))
    for k in range(14):
        b=f(np.array([k/14]),np.array([1.]))[0];o+=rope([b,b+V(rng.normal(0,.004),rng.normal(0,.004),-.022),b+V(rng.normal(0,.008),rng.normal(0,.006),-.050)],.0036,ym,'#dccba6',3,1.,False,1,40)
    tag(o,'body')
    S={-1:[(-.10,0,.675),(-.265,-.13,.575),(-.105,-.235,.690)],1:[(.10,0,.675),(.255,-.07,.63),(.375,-.17,.745)]};H={-1:V(-.065,-.268,.722),1:V(.405,-.19,.785)};nl=M('enail','#e8b79c',.25,Coat_Weight=.6).m
    for s in(-1,1):
        P=S[s];h=H[s];ax=unit(V(*P[2])-V(*P[1]));a0=unit(V(*P[1])-V(*P[0]))
        def slv(p):
            w=nz(p.reshape(-1,3),9).reshape(p.shape);el=np.exp(-(np.linalg.norm(p-V(*P[1]),axis=-1)/.10)**2);u=p@ax;return chain(p,P,[.056,.058,.063],.03)+.013*(fold(u*58+w[...,0]*1.2+(p@V(3,5,2)))-.4)*(.25+el)+.006*(fold(u*110+w[...,1])-.4)*.6+.003*w[...,2]
        q=sculpt('eslv',slv,(-.45,-.38,.45),(.48,.15,.9),step*.62,wool,0);o.append(q);o.append(fur2('sfz',q,int(30000*dens),.0095,.00028,fz,lambda p,n:TC*rng.uniform(.6,1.2,(len(p),1)),None,down=.1,clump=.1,per=80,lift=.9,n=4))
        e1=unit(np.cross(ax,V(0,0,1)));e2=np.cross(ax,e1);N=int(12000*dens);a=rng.random(N)*6.283;dd=np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2;o.append(trimfur('cuff',V(*P[2])+ax*rng.normal(.004,.010,N)[:,None]+dd*.053,unit(dd+rng.normal(0,.45,(N,3))),.030,N))
        if s<0:
            F=[([(h[0]-.018,h[1]-.020,h[2]+.013-.0195*i),(h[0]+.010,h[1]-.040,h[2]+.014-.0195*i),(h[0]+.034,h[1]-.028,h[2]+.012-.0195*i),(h[0]+.030,h[1]-.008,h[2]+.011-.0195*i)],[.0115,.0118,.0108,.0095]) for i in range(3)]
            F+=[([(h[0]+.004,h[1]-.012,h[2]+.028),(h[0]+.018,h[1]-.010,h[2]+.066),(h[0]+.032,h[1]-.003,h[2]+.100),(h[0]+.046,h[1]+.005,h[2]+.131)],[.0130,.0118,.0108,.0092]),([(h[0]+.006,h[1]+.010,h[2]+.004),(h[0]+.030,h[1]-.004,h[2]+.022),(h[0]+.038,h[1]-.026,h[2]+.030)],[.0135,.0118,.0100])]
        else:
            F=[([(h[0]-.031+.0205*i,h[1]-.016,h[2]+.020),(h[0]-.032+.0205*i,h[1]-.048,h[2]+.008),(h[0]-.031+.0205*i,h[1]-.050,h[2]-.022),(h[0]-.030+.0205*i,h[1]-.026,h[2]-.034)],[.0115,.0118,.0108,.0094]) for i in range(4)]+[([(h[0]-.034,h[1]-.002,h[2]+.008),(h[0]-.050,h[1]-.030,h[2]-.006),(h[0]-.034,h[1]-.055,h[2]-.018)],[.0135,.0118,.0100])]
        def hand(p):
            d=ell(p,h,(.034,.032,.038));d=su(d,cap(p,tuple(h),tuple(h-ax*.05),.026),.02)
            for Q,R in F:
                e=chain(p,Q,R,.004)
                for j in range(1,len(Q)-1): e=su(e,ell(p,Q[j],(R[j]*1.10,)*3),.005);ax2=unit(V(*Q[j+1])-V(*Q[j-1]));t=(p-V(*Q[j]))@ax2;e=e+.0007*np.sin(t*1500)*np.exp(-(t/.0055)**2)
                d=su(d,e,.0045)
            return d
        o.append(sculpt('ehand',hand,tuple(h-.13),tuple(h+.16),.0030,skin))
        for Q,R in F: e=V(*Q[-1]);dr=unit(e-V(*Q[-2]));sd=unit(np.cross(dr,V(1,0,0)))*(1 if s>0 else -1);sd=V(0,-1,0) if abs(dr[2])>.8 else sd;o.append(ball(tuple(e+sd*R[-1]*.62+dr*R[-1]*.30),tuple(np.abs(dr)*R[-1]*.55+R[-1]*.42),nl,seg=18))
        tag(o,f'arm{s}')
    rb=yarnmat('rb');h=H[1]
    for k,(dx,L,n) in enumerate(((-.035,.36,5),(.012,.44,6),(.045,.30,4))):
        o+=rope([(h[0]+dx*.3,h[1]-.045,h[2]-.02)]+[(h[0]+dx+.012*math.sin(t*7+k*2),h[1]-.05-.012*k,h[2]-.04-L*t) for t in np.linspace(.08,1,9)],.0052,rb,'#a01f1a',3,1.,False,2,160)
        for i in range(n): t=.25+.75*i/(n-1);sd=1 if i%2 else -1;o+=bell((h[0]+dx+.012*math.sin(t*7+k*2)+sd*.018,h[1]-.055-.012*k,h[2]-.04-L*t-.020),.0265*rng.uniform(.9,1.1),gold,dark)
    o+=rope([(h[0]-.05,h[1]-.05,h[2]+.02),(h[0],h[1]-.03,h[2]+.07),(h[0]+.06,h[1]-.045,h[2]+.03),(h[0],h[1]-.05,h[2]-.01)],.0060,rb,'#a01f1a',3,1.,False,2,120)
    tag(o,'bells');F={1:[(.085,0,.37),(.175,-.09,.27),(.215,-.10,.13)],-1:[(-.075,0,.37),(-.125,.03,.24),(-.205,.10,.155)]}
    if stand: F={s:[(s*.080,0,.39),(s*.086,-.012,.26),(s*.088,0,.135)] for s in(-1,1)}
    sole_=pbr('esole','fabric_leather_02',.2,'#3a2415',.3,1.,.004).m
    for s in(-1,1):
        f=tubesurf(F[s],[.060,.054,.047],(1.,.95));o+=knitted('leg',f,22,30,.0066,ym,st(4),None,.5);o.append(tube(F[s],[.052,.047,.040],M('lin','#7d2a20',.9).m));x,y,z=F[s][2]
        if s>0 or stand: so=[(x,y+.03,.056),(x+.015,y-.05,.050),(x+.035,y-.13,.046),(x+.05,y-.20,.060),(x+.05,y-.225,.105),(x+.045,y-.195,.133)]
        else: so=[(x-.012,y+.055,.122),(x,y,.086),(x+.008,y-.06,.046),(x+.012,y-.13,.042),(x+.012,y-.165,.080),(x+.01,y-.14,.114)]
        R=[.048,.053,.046,.030,.019,.011]
        def sh(p):
            w=nz(p.reshape(-1,3),12).reshape(p.shape);d=chain(p,so,R,.02);d=su(d,cap(p,(x,y+.005,z-.05),(x,y,z+.03),.056),.03);an=np.exp(-((p[...,2]-(z-.035))/.035)**2);d=d+.008*(fold(p[...,2]*105+p[...,0]*25+w[...,0]*1.3)-.4)*an+.004*(fold(p[...,1]*85+w[...,1]*1.2+p[...,0]*30)-.4)*np.exp(-((p[...,1]-(y-.075))/.045)**2)+.0012*w[...,2];return np.maximum(d,-p[...,2]+.012)
        o.append(sculpt('shoe',sh,(x-.16,y-.33,-.01),(x+.17,y+.17,.30),step*.62,lea))
        def sl(p): q=p.copy();lo=chain(q,[(a,b,c-R[i]*.86) for i,(a,b,c) in enumerate(so[:4])],[.046,.050,.044,.026],.02);return np.maximum(np.abs(lo)*0+lo,np.maximum(-p[...,2]+.001,p[...,2]-(.022 if s>0 or stand else 1)))
        o.append(sculpt('esole',lambda p:np.maximum(chain(p*V(1,1,1),[(a,b,c-R[i]*.55) for i,(a,b,c) in enumerate(so[:4])],[.052,.057,.050,.031],.02),chain(p,[(a,b,c-R[i]-.030) for i,(a,b,c) in enumerate(so[:4])],[.045]*4,.02)),(x-.16,y-.33,-.02),(x+.17,y+.17,.18),step*.8,sole_,0))
        k=so[-1];o+=bell((k[0]-.002,k[1]+.006,k[2]+.026),.019,gold,dark);N=int(8000*dens);a=rng.random(N)*6.283;D=unit(np.stack([np.cos(a),np.sin(a),rng.normal(0,.5,N)],1)+rng.normal(0,.35,(N,3)));o.append(trimfur('bcuff',np.stack([x+.056*np.cos(a),y+.056*np.sin(a),z+.032+rng.normal(0,.008,N)],1),D,.026,N));tag(o,f'leg{s}')
    return o
