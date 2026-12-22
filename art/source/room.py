from chars import *
import sys,time
def crumple(m,sc,st=.8,d=.02):
    """paper creases: sharp ridges from two voronoi cells"""
    c=m.co();v=m.n('TexVoronoi',Scale=sc,feature='DISTANCE_TO_EDGE');m.l(c,v.inputs[0]);w=m.n('TexVoronoi',Scale=sc*2.7,feature='DISTANCE_TO_EDGE');m.l(c,w.inputs[0]);a=m.n('Math',operation='MULTIPLY_ADD');m.l(w.outputs[0],a.inputs[0]);a.inputs[1].default_value=.4;m.l(v.outputs[0],a.inputs[2]);m.bump(a.outputs[0],st,d)
def gift(c,h,col,rib,mats,rz=0,twine=False,dots=None):
    x=M('paper',col,.55);k=x.co();cur=x.ramp(x.noise(k,5,7,.7),[(.3,tuple_hex(col,.72)),(.6,col),(.8,tuple_hex(col,1.15))])
    if dots:
        d=x.n('TexVoronoi',Scale=15.,Randomness=.25);x.l(k,d.inputs[0]);y=x.n('Mix',data_type='RGBA');x.l(x.ramp(d.outputs[0],[(.20,1.),(.23,0.)]),y.inputs[0]);x.l(cur,y.inputs[6]);y.inputs[7].default_value=lin(dots);cur=y.outputs[2]
    a=x.n('AmbientOcclusion',samples=4);a.inputs['Distance'].default_value=.05;y=x.n('Mix',data_type='RGBA',blend_type='MULTIPLY');y.inputs[0].default_value=.6;x.l(cur,y.inputs[6]);x.l(x.ramp(a.outputs['AO'],[(.3,'#4a3424'),(.8,'#ffffff')]),y.inputs[7]);x.l(y.outputs[2],x.b.inputs['Base Color']);crumple(x,13,.55,.012)
    b=hewn((0,0,h[2]),h,x.m,.0045,.02,None,.07);o=[b]
    # folded end flaps
    for s in(-1,1): o.append(mesh('flap',[(s*(h[0]+.003),-h[1]*.95,h[2]*1.9),(s*(h[0]+.003),h[1]*.95,h[2]*1.9),(s*(h[0]+.006),0,h[2]*.75)],[(0,1,2)],x.m,False));o[-1].modifiers.new('s','SOLIDIFY').thickness=.003
    z=2*h[2]
    if twine:
        ym=mats['yarn'];q=[(-1,0),(1,0)]
        for ax in(0,1):
            H=h[ax]+.004;f=(lambda t,z,ax=ax:(t,.004,z) if ax==0 else (.004,t,z));o+=rope([f(-H,.0),f(-H,z*.5),f(-H,z),f(0,z+.007),f(H,z),f(H,z*.5),f(H,0)],.0055,ym,rib,3,1.,False,3,160)
        for s in(-1,1): o+=rope([(0,0,z+.008),(s*.045,.012,z+.035),(s*.085,.0,z+.022),(s*.05,-.02,z+.010),(0,0,z+.010)],.005,ym,rib,3,1.,False,3,120);o+=rope([(0,0,z+.010),(s*.03,-.05,z+.012),(s*.05,-.09,z+.006)],.005,ym,rib,3,1.,False,3,80)
        o.append(ball((0,-.004,z+.012),(.024,.024,.009),mats['wax']))
    else:
        rm=pbr('rib','velour_velvet',.12,rib,.8,.7,.003,grime=.5,sheen=.4).m;w=h[0]*.15
        o+=[hewn((0,0,h[2]+.002),(w,h[1]+.006,h[2]+.005),rm,.0015,.03,None,.05),hewn((0,0,h[2]+.002),(h[0]+.006,w,h[2]+.005),rm,.0015,.03,None,.05)]
        def loop(a,L,lift):
            n=26;v=[]
            for i in range(n):
                t=i/(n-1);rr=L*math.sin(t*math.pi)**.8*(1 if t<.5 else .86);zz=z+.010+lift*math.sin(t*math.pi*1.0)*(1.25-t);ww=w*.9*(.35+.65*math.sin(t*math.pi))
                for j in range(5): q=(j/4-.5)*2;y=q*ww;v.append((math.cos(a)*rr-math.sin(a)*y,math.sin(a)*rr+math.cos(a)*y,zz+.006*math.cos(q*3+i*.7)))
            q=mesh('bow',v,[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(n-1) for j in range(4)],rm);q.modifiers.new('s','SOLIDIFY').thickness=.003;return q
        L=min(h[0],h[1])
        for k in range(7): o.append(loop(k*2*math.pi/7+rng.uniform(-.15,.15),L*rng.uniform(.6,.75),L*rng.uniform(.55,.75)))
        for k in range(4): o.append(loop(k*math.pi/2+.5,L*.42,L*.95))
        o.append(ball((0,0,z+L*.35),L*.16,rm))
    return group('gift',o,c,rz)
def room(dens=1.):
    X=3.4;Y=1.6;H=3.25
    floor=pbr('floor','wood_floor_worn',1.9,'#7a4a28',.25,.9,.012,grime=.75,var=.55,ao=.35,gain=1.);panel=pbr('panel','wood_cabinet_worn_long',1.5,'#7a4425',.2,1.1,.012,rot=(0,0,0),grime=.8,var=.5,wear=.55,wearcol='#c59260',vary=1.).m
    dk=pbr('dk','wood_table_worn',1.1,'#4b2a18',.2,1.,.008,grime=.7,var=.5,wear=.6,wearcol='#a8774a',vary=1.).m;beam=pbr('beam','rough_wood',1.3,'#5d3d26',.6,1.4,.03,rot=(0,90,0),grime=.8,var=.5,wear=.5,wearcol='#a57d55',vary=1.).m
    beamy=pbr('beamy','rough_wood',1.3,'#5d3d26',.6,1.4,.03,rot=(90,0,0),grime=.8,var=.5,wear=.5,wearcol='#a57d55',vary=1.).m;ceil=pbr('ceil','brown_planks_09',2.1,'#4d3320',.4,1.1,.02,grime=.8,var=.5,ao=.3).m
    iron=M('iron','#232124',.55,Metallic=.8);iron.bump(iron.noise(iron.co(),45,8,.7),.6,.006);iron=iron.m;brass=oldbrass('brass','#b98a3a');ym=yarnmat('ryarn')
    wax=M('wax','#e9d9b4',.45,Subsurface_Weight=.6,Subsurface_Scale=.04);wax.bump(wax.noise(wax.co(),25,5),.3,.006);wax=wax.m;seal=M('seal','#8e1f1c',.35,Coat_Weight=.4).m;mats=dict(yarn=ym,wax=seal)
    # floor really displaced from the scan, so boards cup and seams open up
    nx,ny=900,440;xs=np.linspace(-X,X,nx);ys=np.linspace(-1.72,Y,ny);GX,GY=np.meshgrid(xs,ys);D=np.asarray(Image.open(teximg('wood_floor_worn','disp').filepath).convert('L'),float)/255;uu=(GX/1.9%1)*2047;vv=((1-(GY/1.9%1))*2047);dz=map_coordinates(D,[vv,uu],order=1,mode='wrap')
    P=np.stack([GX,GY,(dz-dz.mean())*.016+nz(np.stack([GX.ravel(),GY.ravel(),GX.ravel()*0],1),1.1).sum(1).reshape(GX.shape)*.0016],-1).reshape(-1,3);idx=np.arange(nx*ny).reshape(ny,nx);mesh('floor',P,np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4),floor.m)
    hewn((0,-1.76,-.12),(X+.2,.06,.13),beam,.012,.05)
    # ---- wallpaper: printed, stained, scuffed, torn along one seam
    def paper(name,axis,off=(0,0)):
        im=paper_img(1024)*1.32;m=imgmat(name,np.clip(im,0,1),.86,(.92,.92),axis,off);age(m,.55);c=m.co();src=m.b.inputs['Base Color'].links[0].from_socket
        s=m.n('SeparateXYZ');m.l(c,s.inputs[0]);n=m.noise(c,2.6,9,.72,.4);hgt=m.n('MapRange');hgt.inputs[1].default_value=1.9;hgt.inputs[2].default_value=3.3;hgt.inputs[3].default_value=-.10;hgt.inputs[4].default_value=.085;m.l(s.outputs[2],hgt.inputs[0]);a=m.n('Math',operation='ADD');m.l(n,a.inputs[0]);m.l(hgt.outputs[0],a.inputs[1])
        tear=m.ramp(a.outputs[0],[(.665,0.),(.672,1.)]);edge=m.ramp(a.outputs[0],[(.650,0.),(.664,1.),(.674,1.),(.685,0.)]);pl=m.ramp(m.noise(c,22,9,.7),[(.3,'#7d6a52'),(.7,'#b7a384')])
        x=m.n('Mix',data_type='RGBA');m.l(tear,x.inputs[0]);m.l(src,x.inputs[6]);m.l(pl,x.inputs[7]);y=m.n('Mix',data_type='RGBA');q=m.n('Math',operation='MULTIPLY');q.inputs[1].default_value=.55;m.l(edge,q.inputs[0]);m.l(q.outputs[0],y.inputs[0]);m.l(x.outputs[2],y.inputs[6]);y.inputs[7].default_value=lin('#c9bb98')
        st=m.ramp(m.noise(c,1.7,5,.6,1.5),[(.50,'#ffffff'),(.56,'#a98d62'),(.575,'#f0e6d2'),(.8,'#e2d2b2')]);z=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');z.inputs[0].default_value=.5;m.l(y.outputs[2],z.inputs[6]);m.l(st,z.inputs[7]);ao=m.n('AmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.3;w=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');w.inputs[0].default_value=.7;m.l(z.outputs[2],w.inputs[6]);m.l(m.ramp(ao.outputs['AO'],[(.35,'#4a3a2a'),(.85,'#ffffff')]),w.inputs[7]);m.l(w.outputs[2],m.b.inputs['Base Color'])
        h=m.n('Math',operation='MULTIPLY_ADD');m.l(tear,h.inputs[0]);h.inputs[1].default_value=-.6;m.l(m.noise(c,55,8,.7),h.inputs[2]);b=m.bump(h.outputs[0],.55,.007);m.bump(m.noise(c,3.2,4),.5,.05,b);return m.m
    wp=paper('paper','XZ');wps=paper('papers','YZ',(.2,0));WX,WZ,WW,WH=-1.72,1.78,.52,.66;vs=[];fs=[]
    for a,b,z0,z1 in((-X,WX-WW,0,H+.2),(WX+WW,X,0,H+.2),(WX-WW,WX+WW,0,WZ-WH),(WX-WW,WX+WW,WZ+WH,H+.2)): n=len(vs);vs+=[(a,Y,z0),(b,Y,z0),(b,Y,z1),(a,Y,z1)];fs.append((n,n+1,n+2,n+3))
    mesh('wall',vs,fs,wp,False)
    for sg in(-1,1):
        mesh('side',[(sg*X,Y,0),(sg*X,-1.7,0),(sg*X,-1.7,H+.2),(sg*X,Y,H+.2)],[(0,1,2,3)],wps,False);hewn((sg*(X+.15),-.1,H/2),(.13,1.72,H/2+.15),beamy,.012,.09);y=-1.7
        while y<Y-.02: w=rng.uniform(.085,.12);hewn((sg*(X-.018+rng.uniform(-.004,.004)),y+w,.44),(.018,w-.002,.44),panel,.004,.03);y+=2*w
        for z,h,d in((.90,.035,.05),(.065,.07,.035),(H-.07,.07,.06)): hewn((sg*(X-d),-.05,z),(d,1.65,h),dk,.005,.04)
    x=-X
    while x<X-.02:
        w=rng.uniform(.085,.125)
        if not(-1.02<x+w<1.0): hewn((x+w,Y-.018+rng.uniform(-.004,.004),.44),(w-.002,.018,.44),panel,.004,.03)
        x+=2*w
    for z,h,d in((.90,.035,.055),(.065,.07,.035)):
        for a,b in((-X,-.97),(.97,X)): hewn(((a+b)/2,Y-d,z),((b-a)/2,d,h),dk,.005,.04)
    hewn((0,Y-.07,H-.07),(X,.07,.08),beam,.014,.05)
    for x in(-2.55,-.85,.85,2.55): hewn((x,0,H+.02),(.12,1.65,.13),beamy,.018,.05)
    q=mesh('ceil',[(-X-.2,-1.75,H+.15),(X+.2,-1.75,H+.15),(X+.2,Y,H+.15),(-X-.2,Y,H+.15)],[(0,1,2,3)],ceil,False);hewn((0,-1.72,H+.22),(X+.25,.07,.09),beam,.014,.06)
    # ---- window with frost and a snowy night
    def W(c,h): return hewn(c,h,dk,.004,.03,None,.18)
    for sg in(-1,1): W((WX+sg*(WW+.03),Y-.03,WZ),(.055,.07,WH+.08));W((WX,Y-.03,WZ+sg*(WH+.03)),(WW+.09,.07,.055))
    W((WX,Y+.03,WZ),(.022,.025,WH));W((WX,Y+.03,WZ+.12),(WW,.025,.022));W((WX,Y-.10,WZ-WH-.05),(WW+.14,.13,.03))
    fr=M('frost','#dfeaff',.35,Coat_Weight=.5);c=fr.co();s=fr.n('SeparateXYZ');fr.l(c,s.inputs[0])
    def mt(op,a,b=None):
        q=fr.n('Math',operation=op)
        for i,z in enumerate((a,b)):
            if z is None: continue
            if isinstance(z,(int,float)): q.inputs[i].default_value=z
            else: fr.l(z,q.inputs[i])
        return q.outputs[0]
    ex=mt('DIVIDE',mt('ABSOLUTE',mt('SUBTRACT',mt('PINGPONG',mt('ADD',s.outputs[0],-WX+WW),WW/2),0.)),WW/2);ez=mt('DIVIDE',mt('ABSOLUTE',mt('SUBTRACT',s.outputs[2],WZ)),WH);rad=mt('MAXIMUM',mt('SUBTRACT',1.,ex),ez);f=mt('ADD',rad,mt('MULTIPLY',mt('SUBTRACT',fr.noise(c,11,10,.75,1.8),.5),.95));fr.l(fr.ramp(f,[(.62,.03),(.95,.55),(1.15,.85)]),fr.b.inputs['Alpha']);fr.bump(fr.noise(c,60,8,.8),.6,.004)
    mesh('glass',[(WX-WW,Y+.045,WZ-WH),(WX+WW,Y+.045,WZ-WH),(WX+WW,Y+.045,WZ+WH),(WX-WW,Y+.045,WZ+WH)],[(0,1,2,3)],fr.m,False)
    snow=M('snow','#eaf1ff',.65,Subsurface_Weight=.4,Subsurface_Scale=.05);snow.bump(snow.noise(snow.co(),30,8,.7),.5,.02);sky=M('sky','#000000');gr=sky.n('SeparateXYZ');sky.l(sky.co(),gr.inputs[0]);mr=sky.n('MapRange');mr.inputs[1].default_value=.8;mr.inputs[2].default_value=3.2;sky.l(gr.outputs[2],mr.inputs[0]);sc=sky.ramp(mr.outputs[0],[(0,'#8aa6dc'),(.35,'#4767ad'),(1,'#16234f')]);y=sky.n('Mix',data_type='RGBA');y.inputs[7].default_value=lin('#8b9cc6');sky.l(sky.ramp(sky.noise(sky.co((.5,1,1.4)),1.1,8,.6),[(.45,0.),(.7,.55)]),y.inputs[0]);sky.l(sc,y.inputs[6]);sky.l(y.outputs[2],sky.b.inputs['Emission Color']);sky.b.inputs['Emission Strength'].default_value=.95
    mesh('sky',[(-7,7,-2),(4,7,-2),(4,7,6),(-7,7,6)],[(0,1,2,3)],sky.m,False)
    def hill(cx,cy,w,h,sd):
        a=np.linspace(-1,1,60);A,B=np.meshgrid(a,a);Z=h*np.clip(1-A**2-B**2,0,1)**.6+nz(np.stack([A.ravel()*w,B.ravel(),A.ravel()*0+sd],1),2.2).sum(1).reshape(A.shape)*.05;i=np.arange(3600).reshape(60,60);mesh('hill',np.stack([cx+A*w,cy+B,Z-1.2+1.9],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),snow.m)
    hill(-3.4,5.6,2.4,.42,1);hill(-1.2,5.2,2.1,.30,5);nm=attrhair('pine',.5,.6,1.,.3)
    for x,yy,z,s in((-2.72,4.6,.85,.62),(-1.72,4.9,.80,.46),(-3.1,4.9,.95,.42),(-2.25,5.3,.9,.36)):
        n=2600;t=rng.random(n)**.7;a=rng.random(n)*6.283;R=(1-t)*.42*(.6+.4*np.abs(np.sin(t*24)))*s*1.6;p=np.stack([x+R*np.cos(a)*rng.uniform(.4,1,n),yy+R*np.sin(a),z+t*2.*s],1);d=unit(np.stack([np.cos(a),np.sin(a),-.35+0*a],1));tt=np.linspace(0,1,3)[None,:,None];curvesP('pine',p[:,None]+d[:,None]*tt*.13*s,.016*s*(1-.8*np.linspace(0,1,3)[None]),nm,np.where((rng.random(n)<.42)[:,None],L3('#dfe9fb'),L3('#1f3c44')))
    for x,w,h in((WX-WW+.1,.26,.12),(WX,.30,.05),(WX+WW-.08,.20,.10)): ball((x,Y+.03,WZ-WH+.02),(w,.05,h),snow.m)
    fl=emis('flake','#dbe8ff',1.3)
    for i in range(130): ball((WX+rng.uniform(-1.3,.6),rng.uniform(Y+.3,4.3),rng.uniform(.6,3)),rng.uniform(.004,.014),fl,seg=8)
    # velvet curtains in deep, uneven folds
    vel=pbr('vel','velour_velvet',.45,'#6d1c22',.6,.8,.004,grime=.8,var=.5,sheen=.5,ao=.08).m
    for sg in(-1,1):
        vs=[];nx,nz_=150,90;ph=rng.uniform(0,6)
        for j in range(nz_+1):
            t=j/nz_;z=2.62-t*1.78;tie=math.exp(-((t-.60)/.13)**2);w=.33-.19*tie-.03*t
            for i in range(nx+1):
                q=i/nx;f=math.sin(q*30+ph+1.1*math.sin(t*3+q*4));g=math.copysign(abs(f)**.7,f);vs.append((WX+sg*(WW+.20-q*w)+.008*math.sin(t*22+q*9)*tie,Y-.17-.042*g*(.55+.45*t)*(1-.35*tie)-.014*math.sin(q*11+t*8)-.03*tie*math.sin(q*3.14),z-.012*g*(1-t)*(t<.03)+.010*math.sin(q*30+ph)*(t>.97)))
        q=mesh('cur',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz_) for i in range(nx)],vel);q.modifiers.new('s','SOLIDIFY').thickness=.006
        o=rope([(WX+sg*(WW+.20),Y-.10,1.58),(WX+sg*(WW+.17),Y-.25,1.55),(WX+sg*(WW+.06),Y-.27,1.54),(WX+sg*(WW-.0),Y-.17,1.56)],.016,ym,'#b98a35',4,1.,False,4,240)
        for k in range(26): a=rng.uniform(-.02,.02);rope([(WX+sg*(WW+.08)+a,Y-.28,1.52),(WX+sg*(WW+.08)+a*1.4,Y-.285,1.46),(WX+sg*(WW+.08)+a*1.7,Y-.285,1.38+rng.uniform(-.008,.008))],.0045,ym,'#b98a35',2,1.,False,1,40)
        ball((WX+sg*(WW+.08),Y-.28,1.525),.022,seal)
    tube([(WX-.86,Y-.17,2.645),(WX+.86,Y-.17,2.645)],.021,brass);[ball((WX+s*.89,Y-.17,2.645),.042,brass) for s in(-1,1)]
    for k in range(18): x=WX+(-1 if k<9 else 1)*(.40+.05*(k%9));tube([(x+.0*a,Y-.17+.030*math.cos(a),2.645+.030*math.sin(a)) for a in np.linspace(0,6.283,12,endpoint=False)],.0045,brass,closed=True)
    # ---- fireplace built from the scanned stone wall
    FY=Y-.36;SD=np.asarray(Image.open(teximg('stone_wall','disp').filepath).convert('L'),float)/255;TS=1.35
    def stonegrid(name,axis,a0,a1,z0,z1,fixed,sign,hole=None,res=.0065,depth=.10,off=(0,0)):
        a=np.arange(a0,a1+res/2,res);z=np.arange(z0,z1+res/2,res);A,Z=np.meshgrid(a,z);h=map_coordinates(SD,[(1-((Z+off[1])/TS%1))*2047,((A+off[0])/TS%1)*2047],order=1,mode='wrap');h=h*depth;e=np.minimum(np.minimum(A-a0,a1-A)/.05,1)
        if hole is not None: e=np.minimum(e,np.clip(hole(np.stack([A.ravel(),Z.ravel()],1)).reshape(A.shape)/.05,0,1))
        h=h*np.sqrt(np.clip(1-(1-np.clip(e,0,1))**2,0,1));P=np.stack([A,fixed+sign*h,Z] if axis=='x' else [fixed+sign*h,A,Z],-1).reshape(-1,3);i=np.arange(A.size).reshape(A.shape);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        if hole is not None: ok=hole(np.stack([A.ravel(),Z.ravel()],1))>0;f=f[ok[f].all(1)]
        m=M(name,rough=.9);im=teximg('stone_wall','diff');s=m.n('SeparateXYZ');m.l(m.co(),s.inputs[0]);cb=m.n('CombineXYZ')
        for k,(so,of) in enumerate(((s.outputs[0 if axis=='x' else 1],off[0]),(s.outputs[2],off[1]))): q=m.n('Math',operation='MULTIPLY_ADD');m.l(so,q.inputs[0]);q.inputs[1].default_value=1/TS;q.inputs[2].default_value=of/TS;m.l(q.outputs[0],cb.inputs[k])
        t=m.n('TexImage');t.image=im;m.l(cb.outputs[0],t.inputs[0]);g=m.n('VectorMath',operation='MULTIPLY');g.inputs[1].default_value=tuple(L3('#a08c74')/meanlin('stone_wall'));m.l(t.outputs[0],g.inputs[0]);ao=m.n('AmbientOcclusion',samples=8);ao.inputs['Distance'].default_value=.09;x=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');x.inputs[0].default_value=.85;m.l(g.outputs[0],x.inputs[6]);m.l(m.ramp(ao.outputs['AO'],[(.25,'#241a12'),(.8,'#ffffff')]),x.inputs[7])
        sm=m.n('MapRange');sm.inputs[1].default_value=.95;sm.inputs[2].default_value=1.75;sm.inputs[3].default_value=.42;sm.inputs[4].default_value=1.;m.l(s.outputs[2],sm.inputs[0]);nn=m.n('Math',operation='MULTIPLY_ADD');m.l(m.noise(m.co(),2.2,7,.65),nn.inputs[0]);nn.inputs[1].default_value=.7;nn.inputs[2].default_value=-.35;aa=m.n('Math',operation='ADD',use_clamp=True);m.l(sm.outputs[0],aa.inputs[0]);m.l(nn.outputs[0],aa.inputs[1]);y=m.n('Mix',data_type='RGBA',blend_type='MULTIPLY');y.inputs[0].default_value=.75;m.l(x.outputs[2],y.inputs[6]);m.l(m.ramp(aa.outputs[0],[(0,'#33271f'),(.9,'#ffffff')]),y.inputs[7]);m.l(y.outputs[2],m.b.inputs['Base Color']);m.bump(m.noise(m.co(),75,9,.75),.7,.008);return mesh(name,P,f,m.m)
    def hole(p): x,z=np.abs(p[:,0]),p[:,1];r=np.sqrt((x/.62)**2+(np.clip(z-.60,0,9)/.42)**2);return np.where(z<.60,x-.57,np.where(r>1,(r-1)*.45,-1))
    stonegrid('front','x',-.98,.98,0,1.34,FY+.06,-1,hole);stonegrid('breast','x',-.78,.78,1.40,H+.12,Y-.17,-1,None,off=(.4,.3))
    for sg in(-1,1): stonegrid('cheek%d'%sg,'y',FY,Y,0,1.34,sg*.90,sg,None,depth=.08);stonegrid('bcheek%d'%sg,'y',Y-.22,Y,1.40,H+.12,sg*.71,sg,None,depth=.08)
    rock=pbr('vous','stone_wall',3.4,'#97836a',.2,1.6,.03,grime=.8,var=.6,vary=1.,ao=.08).m
    def block(c,h,ry,sd):
        q=hewn((0,0,0),h,rock,.011,.016,None,.34,sd);q.location=c;q.rotation_euler=(rng.uniform(-.05,.05),math.radians(ry),rng.uniform(-.05,.05));return q
    for i in range(11):
        t=(i-5)/5;a=t*math.radians(80);w=.070;x=.655*math.sin(a);z=.60+.455*math.cos(a);block((x,FY-.02,z),(w,.10,.080 if i!=5 else .105),math.degrees(a)*.86,i*3.1)
    for sg in(-1,1):
        z=.05
        for k in range(4): h=rng.uniform(.062,.075);block((sg*.635,FY-.01,z+h),(.085+.02*(k%2),.10,h-.004),0,k*5+sg);z+=2*h
    x=-1.16
    while x<1.10: w=rng.uniform(.17,.26);w=min(w,(1.16-x)/2);hewn((x+w,Y-.46,.035),(w-.005,.36,.045),rock,.007,.03,None,.3);x+=2*w
    brick=pbr('brick','castle_brick_07',1.1,'#3a231a',.4,1.2,.02,grime=.6,var=.5).m;box((0,Y-.02,.6),(.66,.015,.66),brick,0)
    for sg in(-1,1): box((sg*.66,Y-.2,.6),(.03,.2,.66),brick,0)
    hewn((0,Y-.30,1.375),(1.16,.30,.085),beam,.018,.035,None,.2)
    for sg in(-1,1): hewn((sg*.86,Y-.44,1.235),(.055,.13,.07),dk,.008,.03,None,.25)
    # grate, logs with real bark, embers, flames
    for x in np.linspace(-.38,.38,9): tube([(x,Y-.40,.08),(x,Y-.40,.18),(x,Y-.415,.225)],.010,iron)
    for z in(.105,.175): tube([(-.42,Y-.40,z),(.42,Y-.40,z)],.009,iron)
    barkm=pbr('bark','pine_bark',.42,'#5a4030',.2,1.5,.03,grime=.7,var=.5,vary=1.).m;char=pbr('char','pine_bark',.35,'#1c1310',.7,1.6,.03,grime=.5,var=.6,vary=1.).m;end=M('end',rough=.85);ec=end.co();wv=end.n('TexWave',Scale=26.,Distortion=2.5,wave_type='RINGS',rings_direction='Z');end.l(ec,wv.inputs[0]);end.l(end.ramp(wv.outputs[1],[(0,'#7d5530'),(1,'#c79a62')]),end.b.inputs['Base Color']);end.bump(wv.outputs[1],.4,.004)
    def log(a,b,r,m=barkm):
        C=tubesurf([a,tuple((V(*a)+V(*b))/2+rng.normal(0,.008,3)),b],r);nu,nv=60,46;u,v=np.meshgrid(np.linspace(0,1,nu,endpoint=False),np.linspace(0,1,nv));P=C(u,v);ct=P.mean(1,keepdims=True);q=P.reshape(-1,3);k=1+.09*nz(q,16)[:,0]+.06*nz(q,41)[:,1]+.05*np.sin(u.ravel()*6.283*3+1);P=ct+(P-ct)*k.reshape(nv,nu,1);i=np.arange(nu*nv).reshape(nv,nu);mesh('log',P.reshape(-1,3),np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),m)
        for e in(0,-1): d=unit(V(*b)-V(*a))*(1 if e else -1);q=P[e]+d*.001;cc=q.mean(0);g=mesh('end',np.vstack([q-cc,[[0,0,0]]]),[(j,(j+1)%nu,nu) for j in range(nu)],end.m if m is barkm else m,False);g.location=cc
    fy=Y-.22;log((-.34,fy-.05,.14),(.34,fy-.08,.15),.066,char);log((-.29,fy+.09,.14),(.31,fy+.08,.13),.064,char);log((-.26,fy+.06,.26),(.23,fy-.09,.28),.055,char)
    fm=M('flame','#000000');s3=fm.n('SeparateXYZ');fm.l(fm.co(),s3.inputs[0]);fm.l(fm.ramp(s3.outputs[2],[(.16,'#ffc24a'),(.32,'#ff8a14'),(.52,'#ff4a06'),(.78,'#c01c02')]),fm.b.inputs['Emission Color']);fm.b.inputs['Emission Strength'].default_value=1.9;lw=fm.n('LayerWeight',Blend=.4);k=fm.n('Math',operation='MULTIPLY');fm.l(fm.ramp(lw.outputs['Facing'],[(0,.85),(.7,.0)]),k.inputs[0]);fm.l(fm.ramp(fm.noise(fm.co((3,3,1)),5,4),[(.35,.35),(.6,1.)]),k.inputs[1]);fm.l(k.outputs[0],fm.b.inputs['Alpha'])
    for i in range(34):
        x=rng.uniform(-.30,.30);h=rng.uniform(.18,.62)*(1-abs(x)*1.4);r=rng.uniform(.018,.055);yy=fy+rng.uniform(-.10,.08);ph=rng.uniform(0,6);aa=rng.uniform(.02,.07);tube([(x+aa*math.sin(ph+t*6)*t+.03*t*math.sin(ph*2),yy,.19+h*t) for t in np.linspace(0,1,9)],[r*k for k in(.4,1,1.05,.9,.72,.5,.3,.13,.01)],fm.m,'flame',16).visible_camera=False  # they only light the hearth, fire.py paints the visible fire
    em=M('ember','#1a0c08',.9);em.b.inputs['Emission Color'].default_value=lin('#ff3a06');em.l(em.ramp(em.noise(em.co(),38,4),[(.45,0.),(.62,1.)]),em.b.inputs['Emission Strength'])
    for i in range(90): q=ball((rng.uniform(-.40,.40),fy+rng.uniform(-.16,.12),.075+rng.uniform(0,.02)),rng.uniform(.012,.030),em.m,seg=9);q.scale=(q.scale[0]*rng.uniform(.8,1.5),q.scale[1],q.scale[2]*.7);q.rotation_euler=rng.uniform(0,3,3)
    ash=M('ash','#6f675f',1.).m;ball((0,fy-.02,.068),(.46,.19,.022),ash)
    # ---- mantel
    cf=emis('cf','#ffc56a',22);zt=1.462
    def candle(x,y,h,r=.028,holder=True):
        if holder: lathe([(0,0),(.062,0),(.066,.010),(.05,.018),(.022,.024),(.018,.034),(.03,.042),(.046,.046),(.046,.056),(.032,.058),(0,.058)],brass,(x,y,zt),40)
        z0=zt+(.05 if holder else 0);nu,nv=48,40;a=np.linspace(0,6.283,nu,endpoint=False);v=[]
        for j in range(nv): t=j/(nv-1);dr=np.zeros(nu)
        ang=rng.uniform(0,6.283,7);ln=rng.uniform(.25,.95,7);vs=[]
        for j in range(nv):
            t=j/(nv-1);rr=np.full(nu,r*(1+.05*math.sin(t*9)))
            for A,Ln in zip(ang,ln):
                if t>1-Ln: rr=rr+.0065*np.exp(-((np.angle(np.exp(1j*(a-A))))/.20)**2)*(1.5 if abs(t-(1-Ln))<.06 else 1)
            vs.append(np.stack([x+rr*np.cos(a),y+rr*np.sin(a),np.full(nu,z0+h*t)+.006*np.sin(a*2+x*9)*(t>.99)],1))
        vs.append(np.stack([x+r*.72*np.cos(a),y+r*.72*np.sin(a),np.full(nu,z0+h-.007)],1));vs.append(np.tile([[x,y,z0+h-.010]],(nu,1)));i=np.arange(nu*(nv+2)).reshape(nv+2,nu);mesh('wax',np.concatenate(vs),np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),wax);tube([(x,y,z0+h-.01),(x+.002,y,z0+h+.008),(x+.005,y,z0+h+.016)],.0022,iron)
        lathe([(.001,0),(.009,.012),(.0085,.028),(.004,.048),(.0005,.070)],cf,(x+.003,y,z0+h+.010),16);point((x,y-.02,z0+h+.05),1.5,'#ffb35c',.02)
    candle(-.90,Y-.30,.21);candle(-.74,Y-.36,.12,.036);candle(-.60,Y-.22,.27,.024);model('mantel_clock_01',(.34,Y-.28,zt),0,1.45);model('jug_01',(.86,Y-.26,zt),150,.95) if 0 else None;model('Lantern_01',(-.13,Y-.24,zt),20,.86)
    # ---- pine garland, brass bells, lights
    tg=attrhair('needle',.38,.5,1.,.3);G1,G2,G3=L3('#2e5a35'),L3('#6d8f4a'),L3('#183522');twig=M('twig','#4a3220',.9).m
    def sprays(name,A,B,per,L,rad,flat=None,snowy=0.):
        """needles in two combed ranks along every twig, like a real fir"""
        i=np.repeat(np.arange(len(A)),per);N=len(i);u=rng.random(N);ax=unit(B-A)[i];up=V(0,0,1);sd=unit(np.cross(ax,up+rng.normal(0,.02,3)));tp=np.cross(sd,ax);a=np.where(rng.random(N)<.5,1,-1)*rng.normal(1.25,.42,N);d=unit((sd*np.sin(a)[:,None]+tp*np.cos(a)[:,None])*.85+ax*rng.uniform(.45,.85,N)[:,None]);l=(L*rng.uniform(.65,1.1,N)*(1-.35*u))[:,None,None];t=np.linspace(0,1,4)[None,:,None];p=A[i]+(B-A)[i]*u[:,None]
        P=p[:,None]+d[:,None]*t*l+ax[:,None]*t**2*l*.25;tn=rng.random(len(A))[i];c=np.where((u>.72)[:,None],G2,G1)*(1-.5*tn[:,None])+G3*.5*tn[:,None];c=c*rng.uniform(.6,1.25,(N,1));k=rng.random(N)<snowy*(d[:,2]>-.2);c[k]=L3('#dfe8f5');curvesP(name,P,rad*np.array([[.9,1.,.85,.35]]),tg,c)
        n=len(A);T=np.linspace(0,1,4)[None,:,None];curvesP(name+'t',A[:,None]+(B-A)[:,None]*T,np.full((1,4),.0028),M_twig,np.tile(L3('#4a3220'),(n,1)))
    M_twig=attrhair('twigh',.6,.8,1.,.2)
    pts=[]
    for i in range(61): t=i/60*2;pts.append((-1.12+t*1.12,Y-.63,1.36-.17*math.sin((t%1.0000001)*math.pi)+.015*math.sin(i*1.3)))
    pts+= [];A=[];B=[]
    for i in range(60):
        p,q=V(*pts[i]),V(*pts[i+1]);A.append(p);B.append(q+(q-p)*.4)
        for k in range(6): d=unit((q-p)*rng.uniform(4,10)*(1 if k%2 else .6)+rng.normal(0,.5,3)*V(1,1,1));A.append(p);B.append(p+d*rng.uniform(.07,.13))
    for sg in(-1,1):
        for k in range(10):
            p=V(sg*1.13,Y-.62,1.36-.045*k)
            for m_ in range(5): A.append(p);B.append(p+unit(V(rng.normal(0,.5),rng.normal(-.2,.4),-1))*rng.uniform(.07,.12))
    sprays('garland',np.array(A),np.array(B),int(62*dens)+8,.038,.00125);glow=[emis('b%d'%i,c,s) for i,(c,s) in enumerate((('#ffc15c',7*OPT['lit']),('#ff5a2c',5*OPT['lit']),('#ffc15c',7*OPT['lit']),('#4fc9b8',3.5*OPT['lit'])))]
    berry=M('berry','#a3161a',.18,Coat_Weight=.8).m;cone=pbr('cone','pine_bark',.10,'#6b452a',.2,1.,.006,vary=1.).m
    def pinecone(c,s,rx,rz):
        vs=[];fs=[]
        for i in range(70):
            t=i/70;a=i*2.39996;R=.36*math.sin(math.pi*(t*.86+.10))**.75+.02;z=t*1.1;d=V(math.cos(a),math.sin(a),0);e=V(-math.sin(a),math.cos(a),0);w=.16*(1-t*.55);n=len(vs);vs+=[d*R*.35+e*w*.4+V(0,0,z),d*R*.35-e*w*.4+V(0,0,z),d*R-e*w*.75+V(0,0,z+.05),d*(R+.05)+V(0,0,z+.10),d*R+e*w*.75+V(0,0,z+.05)];fs.append((n,n+1,n+2,n+3,n+4))
        q=mesh('cone',np.array(vs)*s,fs,cone,False);so=q.modifiers.new('s','SOLIDIFY');so.thickness=.035*s;q.location=c;q.rotation_euler=(math.radians(rx),0,math.radians(rz));return q
    for i in range(3,59,5):
        q=pts[i];ball((q[0],q[1]-.05,q[2]+rng.uniform(-.045,.02)),.0145,glow[i//5%4],seg=16)
        if i%2==0: pinecone((q[0]+.07,q[1]-.05,q[2]-.01),.062,rng.uniform(60,130),rng.uniform(0,360))
        else: [ball((q[0]+.06+rng.normal(0,.012),q[1]-.06+rng.normal(0,.008),q[2]+rng.normal(0,.012)),.0095,berry,seg=16) for _ in range(5)]
    st=attrhair('sc',.5,.5,1.,.1)
    def stocking(x,cols,ry):
        path=[(0,0,.0),(0,0,-.16),(.0,0,-.28),(-.03,0,-.345),(-.11,0,-.365),(-.17,0,-.355)];R=[.070,.068,.066,.072,.062,.040];f=tubesurf(path,R,(1.,.55),(0,1,0));C=[L3(c) for c in cols];g=knitted('stk',f,26,46,.0066,ym,lambda I,J:np.array([C[2] if (j in(12,16) and i%2) or (j==14 and i%4<2) else C[(j//5)%2] if j<38 else C[0] for i,j in zip(I,J)])*rng.uniform(.82,1.12,(len(I),1)),None,.6);g.append(tube(path,[r*.80 for r in R],M('sin',cols[0],.95).m,'in',16));g[-1].scale=(1,.55,1)
        N=int(15000*dens);a=rng.random(N)*6.283;D=unit(np.stack([np.cos(a),np.sin(a)*.6,rng.normal(0,.6,N)],1)+rng.normal(0,.3,(N,3)));P=np.stack([.074*np.cos(a),.044*np.sin(a),rng.normal(.005,.022,N)],1);t=np.linspace(0,1,5)[None,:,None];g.append(curvesP('cuf',P[:,None]+D[:,None]*t*rng.uniform(.018,.036,(N,1,1)),.00085*(1-.8*np.linspace(0,1,5)[None]),st,L3('#ddd0b6')*rng.uniform(.6,1.08,(N,1))));g+=rope([(.0,0,.02),(.012,0,.06),(.0,0,.09),(-.012,0,.06),(0,0,.02)],.004,ym,'#a8372a',3,1.,False,2,80);e=group('stocking',g,(x,Y-.72,1.27));e.rotation_euler=(0,math.radians(ry),0)
    stocking(-.44,('#9c2f24','#dccba6','#2c6166'),4);stocking(-.15,('#2c6166','#dccba6','#9c2f24'),-5)
    decor(X,Y,H,dens,locals());return locals()
# lit: fairy lights on; litter: loose things in the walking lane; sign and portrait change after a prank
OPT=dict(lit=1,litter=1,sign=('NO CAROLS','(I MEAN IT)'),portrait='portrait.png') if 'OPT' not in globals() else OPT
from decor import decor
def light():
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#26345f');b.inputs[1].default_value=.45
    area((-1.72,2.4,2.7),(-1.1,-.7,.5),.7,430,'#86adff');area((-3.0,-4.4,3.1),(-.6,-.4,.9),.9,235,'#ffd6a8');area((3.9,-3.4,2.0),(1.2,-.3,1.0),1.0,95,'#ffb27c');area((-.2,.75,2.95),(0,-.9,1.1),1.,48,'#ffc188');area((1.75,-2.6,2.95),(1.3,1.6,2.1),.6,52,'#ffd9ac');point((.05,.72,.46),34,'#ff7a2c',.12);area((-.2,-3.8,2.9),(.3,1.4,1.7),.7,34,'#ffe2c0')
CAM=dict(cam=(0,-9.6,1.95),to=(0,0,1.60),lens=46)
if __name__=='__main__':
    w,h,spp,dens,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5];bd=[[float(x) for x in q.split(',')] for q in sys.argv[6].split('/')] if len(sys.argv)>6 and sys.argv[6]!='-' else None;who=sys.argv[7] if len(sys.argv)>7 else 'ge'
    clear();t=time.time();room(dens);light();print('room',time.time()-t)
    if 'g' in who: group('G',grump(.012,dens),(1.22,-.38,.03),-16)
    if 'e' in who: group('E',elf(.007,dens),(-1.16,-.82,.03),16,1.16)
    setup(w,h,spp,CAM['cam'],CAM['to'],CAM['lens'],os.path.abspath(out));bpy.context.scene.cycles.use_light_tree=True;bpy.context.scene.view_settings.exposure=.28
    print('built',time.time()-t,flush=True);r=bpy.context.scene.render
    for i,b in enumerate(bd or [None]):
        if b: r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=b;r.filepath=os.path.abspath(out if len(bd)==1 else out.replace('.png','_%d.png'%i))
        bpy.ops.render.render(write_still=True);print('done',i,time.time()-t,flush=True)
