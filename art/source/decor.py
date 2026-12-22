from detail import *
from chars import oldbrass,tuple_hex,bell
def rug_img(W=2200,H=970):
    im=Image.new('RGB',(W,H),'#7a2229');d=ImageDraw.Draw(im);cx,cy=W/2,H/2
    def el(k,c): d.ellipse((cx-W/2*k,cy-H/2*k,cx+W/2*k,cy+H/2*k),fill=c)
    def ring(k,n,f):
        for i in range(n): a=2*math.pi*(i+.5)/n;f(cx+W/2*k*math.cos(a),cy+H/2*k*math.sin(a),i,math.atan2(H*math.sin(a),W*math.cos(a)))
    def dia(x,y,r,c,ry=None): ry=ry or r;d.polygon([(x-r,y),(x,y-ry),(x+r,y),(x,y+ry)],fill=c)
    def star(x,y,r,c):
        for q in range(8): a=q*math.pi/4;b=.39;d.polygon([(x,y),(x+r*.5*math.cos(a-b),y+r*.42*math.sin(a-b)),(x+r*math.cos(a),y+r*.85*math.sin(a)),(x+r*.5*math.cos(a+b),y+r*.42*math.sin(a+b))],fill=c)
    el(1,'#b9852f');el(.965,'#5e1b22');ring(.93,96,lambda x,y,i,a:dia(x,y,12,'#d9c08a',14));el(.895,'#d8c49a');el(.88,'#1f4a50');ring(.80,30,lambda x,y,i,a:(dia(x,y,52,'#d8c49a',46),dia(x,y,36,'#8e2a2c',32),dia(x,y,16,'#d8a84a',14)));ring(.80,60,lambda x,y,i,a:dia(x,y,9,'#c9893a') if i%2 else None)
    el(.715,'#d8c49a');el(.70,'#7a2229');ring(.655,72,lambda x,y,i,a:d.ellipse((x-7,y-7,x+7,y+7),fill='#d8a84a'));el(.61,'#c39a4c');el(.60,'#8e2a2c');ring(.47,14,lambda x,y,i,a:(star(x,y,66,'#dcc79c'),star(x,y,34,'#1f4a50')));ring(.47,28,lambda x,y,i,a:dia(x,y,15,'#c9893a',22) if i%2 else None)
    el(.325,'#d8c49a');el(.31,'#1f4a50');ring(.265,26,lambda x,y,i,a:dia(x,y,10,'#d8c49a'));star(cx,cy,185,'#c9893a');star(cx,cy,140,'#dcc79c');star(cx,cy,80,'#8e2a2c')
    return np.asarray(im,float)/255
def creased(v,seed):
    """press a sphere into the sharp ridges and hollow dents of a crumpled page"""
    q=np.random.default_rng(seed);u=unit(v);r=np.linalg.norm(v,axis=1).mean();k=.60
    for n,a in((26,.62),(110,.42),(420,.30)): k=k+a*cKDTree(unit(q.normal(0,1,(n,3)))).query(u+nz(u,3,n)*.05)[0]
    return u*(r*k)[:,None]
def drape(ob_list,loc,rot,sx,sy,mat,frames=46):
    """drop a real cloth on the given meshes and keep the settled shape"""
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();cols=[]
    for o in ob_list:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);c=link(bpy.data.objects.new('col',me));m=c.modifiers.new('c','COLLISION');c.collision.thickness_outer=.008;c.collision.cloth_friction=25;cols.append(c)
    n,k=64,int(64*sy/sx);xs=np.linspace(-sx/2,sx/2,n);ys=np.linspace(-sy/2,sy/2,k);R=np.array(Matrix.Rotation(math.radians(rot),3,'Z'));v=[R@V(x,y,.004*math.sin(x*30+y*20))+V(*loc) for y in ys for x in xs]
    q=mesh('throw',v,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(k-1) for i in range(n-1)],mat);uv=np.array([[x,y] for y in ys for x in xs]);m=q.modifiers.new('cl','CLOTH');s=m.settings;s.quality=6;s.mass=.35;s.tension_stiffness=12;s.compression_stiffness=12;s.shear_stiffness=4;s.bending_stiffness=.25;s.air_damping=2;m.collision_settings.distance_min=.008;m.collision_settings.use_self_collision=True;m.collision_settings.self_distance_min=.006;m.point_cache.frame_end=frames
    for f in range(1,frames+1): sc.frame_set(f)
    me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));q.modifiers.clear();q.data=me;at=me.attributes.new('uvw','FLOAT2','POINT');at.data.foreach_set('vector',uv.astype(np.float32).ravel())
    for c in cols: bpy.data.objects.remove(c)
    q.modifiers.new('ss','SUBSURF').render_levels=1;q.modifiers.new('so','SOLIDIFY').thickness=.008;return q,uv,n,k
def decor(X,Y,H,dens,g_):
    from room import OPT;LIT=OPT['lit'];parts={}
    def part(name,seen=[set()]): new=set(bpy.data.objects)-seen[0];seen[0]=set(bpy.data.objects);parts[name]=[o.name for o in new]
    dk,panel,beam,iron,brass,ym,wax,seal,mats,brick=[g_[k] for k in('dk','panel','beam','iron','brass','ym','wax','seal','mats','brick')];sprays,pinecone,log=g_['sprays'],g_['pinecone'],g_['log']
    from room import gift,crumple
    # ---- rug: every tuft takes its colour from the woven pattern
    I=rug_img();N=int(430000*dens);a=np.stack([rng.uniform(-1,1,N),rng.uniform(-1,1,N)],1);a=a[(a**2).sum(1)<1];N=len(a);px=np.clip(((a[:,0]*.5+.5)*(I.shape[1]-1)).astype(int),0,None);py=np.clip(((.5-a[:,1]*.5)*(I.shape[0]-1)).astype(int),0,None);c=I[py,px];c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    p=np.stack([a[:,0]*1.95,a[:,1]*.86-.52,np.zeros(N)],1);wv=.012*np.clip(nz(p,2.4)[:,0],0,1)*np.clip((a**2).sum(1)-.55,0,1)*3;p[:,2]=.006+wv;wear=np.clip(.6+.5*nz(p,1.5).sum(1)*.5,0,1)[:,None];c=c*(1-.28*wear)+c.mean(1,keepdims=True)*.28*wear*1.2;c=np.clip(c.mean(1,keepdims=True)+(c-c.mean(1,keepdims=True))*1.15,0,1)*.62*rng.uniform(.68,1.18,(N,1))*(1-.25*np.clip(nz(p,5)[:,1:2],0,1))
    d=unit(np.stack([nz(p,3)[:,0]*.45+rng.normal(0,.28,N),nz(p,3.7,2)[:,1]*.45+rng.normal(-.08,.28,N),np.ones(N)],1));t=np.linspace(0,1,4)[None,:,None];l=rng.uniform(.026,.044,N)[:,None,None];pile=attrhair('pile',.65,.42,1.,.15);curvesP('rug',p[:,None]+d[:,None]*t*l+rng.normal(0,.10,(N,3))[:,None]*t**2*l,.0021*np.array([[1.,1.,.95,.6]]),pile,c)
    q=lathe([(0,.004),(1,.004)],M('rb','#3a201b',.95).m,(0,-.52,0),64);q.scale=(1.945,.857,1)
    n=300;an=np.linspace(0,6.283,n,endpoint=False)+rng.normal(0,.004,n);fr=np.stack([1.95*np.cos(an),.86*np.sin(an)-.52,np.full(n,.016)],1);d=unit(np.stack([np.cos(an),np.sin(an)*2,0*an],1)+rng.normal(0,.28,(n,3))*V(1,1,0));P=[]
    for k in range(7): P.append(fr[:,None]+rng.normal(0,.003,(n,1,3))+(d+rng.normal(0,.10,(n,3))*V(1,1,0))[:,None]*np.linspace(0,1,6)[None,:,None]*rng.uniform(.045,.075,(n,1,1))+V(0,0,-.012)*np.linspace(0,1,6)[None,:,None])
    curvesP('fringe',np.concatenate(P),np.full((1,6),.0019),pile,np.tile(L3('#cdb98c'),(7*n,1))*rng.uniform(.6,1.1,(7*n,1)))
    part('room')
    # ---- armchair with a throw that was really dropped on it
    ch=model('ArmChair_01',(2.62,.58,0),-30,1.36,tint=(.50,.060,.085));worn_cloth(ch);bpy.context.view_layer.update()
    pl=pbr('plaid','fabric_pattern_07',.42,None,0,.6,.003,grime=.5,sheen=.4,gain=.8).m
    try: drape(list(ch.children),(2.98,.42,1.62),-30,.62,1.15,pl)
    except Exception as e: print('drape',e)
    model('throw_pillows_01',(2.50,.52,.60),0,.72,pick='pillow01',rot=(-14,0,-38))
    part('chair')
    # ---- side table, oil lamp, tea and cookies
    TX_,TY_,TH=3.02,-.62,.70;model('round_wooden_table_01',(TX_,TY_,0),20,.50,rot=(0,0,20)).scale=(.40,.40,TH/1.01)
    lp=model('vintage_oil_lamp',(TX_+.06,TY_+.07,TH),0,.78);gl=M('chimney','#fff4e0',.04,Alpha=.16,IOR=1.45);bpy.context.view_layer.update()
    for o in lp.children:
        if 'glass' in o.name: o.data.materials.clear();o.data.materials.append(gl.m)
        if 'flame' in o.name: o.hide_render=True
    sh=M('shade','#f2dcae',.7,Transmission_Weight=.0);sh.b.inputs['Emission Color'].default_value=lin('#ffb04e');sh.b.inputs['Emission Strength'].default_value=1.7;point((TX_+.06,TY_+.05,TH+.42),18,'#ffb25a',.03);fl=emis('lf','#ffc870',18);lathe([(.001,0),(.012,.012),(.011,.03),(.004,.052),(.0005,.075)],fl,(TX_+.06,TY_+.07,TH+.345),14)
    model('tea_set_01',(TX_-.13,TY_-.10,TH),0,.62,pick='plate_large_circular');ck=M('cookie','#b87a3c',.85);cc=ck.co();ck.l(ck.ramp(ck.noise(cc,28,7,.7),[(.3,'#7d4a1e'),(.5,'#bb7f41'),(.7,'#dba866')]),ck.b.inputs['Base Color']);ck.bump(ck.noise(cc,42,9,.75),1.,.008);choc=M('choc','#23100a',.35).m
    for i,(x,y,z,tl) in enumerate(((-.03,.01,0,0),(.045,-.01,.003,6),(0,-.045,.014,-8),(.01,.02,.026,10))):
        pr=[(0,.017),(.018,.018),(.032,.015),(.041,.008),(.040,.001),(0,0)];q=lathe(pr,ck.m,(0,0,0),40);v=np.array([w.co[:] for w in q.data.vertices]);v+=nz(v,60,i)*.0014;q.data.vertices.foreach_set('co',v.ravel());b=[q]
        for k in range(8): r=rng.uniform(.006,.033);a=rng.uniform(0,6.28);b.append(box((r*math.cos(a),r*math.sin(a),.0165),(.0045,.004,.004),choc,.0015,tuple(rng.uniform(-40,40,3))))
        group('ck',b,(TX_-.13+x,TY_-.10+y,TH+.014+z)).rotation_euler=(math.radians(tl),math.radians(-tl),i)
    # ---- wall: portrait, sign, shelf, pans
    f=model('fancy_picture_frame_02',(0,0,0),0,1.);f.location=(1.86,Y-.055,1.90);f.rotation_euler=(0,math.radians(3.2),0);f.scale=(.92,)*3
    for o in f.children:
        if 'canvas' in o.name:
            bb=np.array([c[:] for c in o.bound_box]);lo,hi=bb.min(0),bb.max(0);mid=(lo+hi)/2;sz=hi-lo;o.hide_render=True
            k=int(np.argmin(sz));u=[a for a in range(3) if a!=k];wide=sz[0];tall=max(sz[1],sz[2])
            pm=imgmat('portrait',np.asarray(Image.open(os.path.join(HERE,OPT['portrait'])).convert('RGB'),np.float32)/255,.42,(wide,tall),'XZ',(.5,.5),Coat_Weight=.35,Coat_Roughness=.2);pm.tex.extension='EXTEND';age(pm,.3);ck=pm.n('TexVoronoi',Scale=60.,feature='DISTANCE_TO_EDGE');pm.l(pm.co(),ck.inputs[0]);pm.bump(ck.outputs[0],.2,.002)
            q=mesh('portrait',[(-wide/2,0,-tall/2),(wide/2,0,-tall/2),(wide/2,0,tall/2),(-wide/2,0,tall/2)],[(0,1,2,3)],pm.m,False);c=o.matrix_world@Vector(mid);bpy.context.view_layer.update();q.parent=f;q.location=f.matrix_world.inverted()@(o.matrix_world@Vector(mid));q.location.y-=.006
    old=pbr('sign','raw_plank_wall',1.4,'#8a6238',.3,1.4,.02,grime=.8,var=.6,wear=.6,wearcol='#cda46c',vary=1.).m;pt=M('paint','#e6d8b4',.85);nn=pt.ramp(pt.noise(pt.co(),75,8,.75),[(.36,0.),(.44,1.)]);pt.l(nn,pt.b.inputs['Alpha']);pt=pt.m
    s=[hewn((0,0,0),(.27,.016,.088),old,.004,.02,None,.35),hewn((.01,.004,-.165),(.21,.014,.055),old,.004,.02,None,.35),text(OPT['sign'][0],pt,.088*min(1,9.4/len(OPT['sign'][0])),(0,-.0185,0),1.2,.0012),text(OPT['sign'][1],pt,.055,(.01,-.0125,-.165),-1,.0012)]
    for sx in(-1,1): s+=rope([(sx*.17,-.004,.08),(sx*.09,.0,.15),(0,-.005,.215)],.0055,ym,'#a98a5a',3,1.,False,2,120);s+=rope([(sx*.14,0,-.08),(sx*.14,0,-.115)],.004,ym,'#a98a5a',3,1.,False,2,40);s+=[lathe([(0,.004),(.006,.003),(.007,0)],iron,(0,0,0),12)];s[-1].location=(sx*.235,-.017,.055);s[-1].rotation_euler=(math.radians(90),0,0)
    s.append(ball((0,-.01,.215),.011,iron));e=group('sign',s,(1.13,Y-.045,2.32));e.rotation_euler=(0,math.radians(-3),0)
    hewn((2.86,Y-.15,1.98),(.49,.15,.022),panel,.004,.03,None,.25);[hewn((2.86+q*.38,Y-.10,1.90),(.02,.09,.06),dk,.003,.02,None,.3) for q in(-1,1)]
    model('book_encyclopedia_set_01',(2.70,Y-.15,2.002),0,1.06);model('antique_ceramic_vase_01',(3.17,Y-.15,2.002),0,.60);A=[];B=[]
    for k in range(16): r=unit(V(rng.normal(0,.45),rng.normal(-.1,.3),1));A.append(V(3.17,Y-.15,2.24));B.append(V(3.17,Y-.15,2.24)+r*rng.uniform(.16,.30))
    sprays('sprig',np.array(A),np.array(B),int(120*dens)+10,.035,.0012);[ball((3.17+rng.normal(0,.07),Y-.19+rng.normal(0,.03),2.40+rng.normal(0,.05)),.010,g_['berry'],seg=14) for _ in range(12)]
    for x,y,z,nme,sc,ro in((2.42,-.05,2.36,'brass_pan_01',1.05,(90,0,0)),(2.72,.25,2.50,'brass_pot_02',.80,(100,0,10))):
        e=model(nme,(0,0,0),0,sc);bpy.context.view_layer.update();e.rotation_euler=[math.radians(q) for q in ro];e.location=(x,y,z);tube([(x,y,z+.18),(x,y,H-.10)],.005,iron)
    # ---- hearth things
    b=model('wicker_basket_01',(1.55,Y-.36,0),8,1.35)
    for x,y,z,r in((-.12,-.05,.13,.050),(.0,-.06,.13,.055),(.12,-.04,.13,.047),(-.06,.05,.14,.05),(.07,.06,.14,.052),(-.05,-.03,.22,.048),(.06,.0,.225,.05)): log((1.55+x-.02,Y-.36+y-.20,z),(1.55+x+.02,Y-.36+y+.20,z+.02),r)
    model('wooden_axe',(-1.30,Y-.24,.0),0,1.15,rot=(-14,0,-70))
    model('brass_pot_02',(.78,Y-.66,.08),20,.72)
    model('wooden_stool_02',(-.78,Y-.62,.0),12,1.35)
    # ---- books by the chair, thrown letters
    z=.0
    for i in range(5):
        nme='book%02d'%(i*3+2);e=model('book_encyclopedia_set_01',(0,0,0),0,1.25,pick=nme);w,d_,h=e['size'];e.rotation_euler=(0,math.radians(90),math.radians(90+rng.uniform(-24,24)));e.location=(2.07+rng.uniform(-.02,.02),-.62+rng.uniform(-.02,.02),z+w*1.25/2+.002);e.location.x-=.14;z+=w*1.25+.001
    pm=M('letter','#e3d6b6',.85);crumple(pm,24,.6,.01);cc=pm.co();w=pm.n('TexWave',Scale=34.,Distortion=1.5,bands_direction='Z');pm.l(cc,w.inputs[0]);pm.l(pm.ramp(w.outputs[1],[(.02,'#8c7c66'),(.10,'#e5d9bb')]),pm.b.inputs['Base Color']);pm=pm.m
    for x,y,r in((2.46,-1.16,.055),(2.64,-1.02,.040)) if OPT['litter'] else ():
        c_=rng.normal(0,1,(46,3));c_=unit(c_);kd=cKDTree(c_);q=ball((x,y,.004+r*.9),r,pm,seg=256);v=np.array([w.co[:] for w in q.data.vertices]);D,_=kd.query(unit(v)*1.0,k=2);q.data.vertices.foreach_set('co',creased(v,int(x*100)).ravel())
    part('furniture')
    # ---- tree: whorls of flat fir sprays
    TX,TY=-2.66,.74;A=[];B=[];tips=[];nb=175
    for i in range(nb):
        t=(i/nb)**.88;z=.40+t*1.92;a=i*2.39996+rng.uniform(-.25,.25);R=(.86*(1-t)**.82+.07)*rng.uniform(.82,1.12);p0=V(TX,TY,z+.05);dr=V(math.cos(a),math.sin(a),0);sd=V(-math.sin(a),math.cos(a),0);f=lambda u:p0+dr*R*u+V(0,0,1)*R*(-.30*u+.20*u*u+.30*(1-u)*u*(t-.2));n=max(3,int(R/.055))
        for k in range(n):
            u0,u1=k/n,(k+1)/n;A.append(f(u0));B.append(f(u1))
            if k<1: continue
            for s_ in(-1,1):
                L=R*(.42*(1-u0)+.13)*rng.uniform(.75,1.15);q=unit(dr*.75+sd*s_*rng.uniform(.75,1.05)+V(0,0,rng.uniform(-.22,.05)));e=f(u0)+q*L;A.append(f(u0));B.append(e)
                if L>.12: w=unit(q+dr*.55);A.append(f(u0)+q*L*.5);B.append(f(u0)+q*L*.5+w*L*.45)
        tips.append((f(1.),a,t,R))
    sprays('tree',np.array(A),np.array(B),int(118*dens)+8,.034,.00115,snowy=.05);tube([(TX,TY,.1),(TX+.01,TY,1.2),(TX,TY,2.36)],[.055,.035,.010],g_['barkm']);model('wooden_bucket_01',(TX,TY,0),30,1.05)
    glow=g_['glow'];bcol=[]
    for c_,k in(('#a81d1b',.5),('#c9922f',.9),('#1d6a6c',.5),('#d8cbb0',.4),('#6b3a80',.5)):
        m=M('bauble',c_,.16,Coat_Weight=.8,Coat_Roughness=.05,Metallic=k);co=m.co();m.l(m.ramp(m.noise(co,9,8,.75),[(.36,.42),(.5,.10)]),m.b.inputs['Roughness']);m.l(m.ramp(m.noise(co,16,9,.75),[(.33,tuple_hex(c_,.35)),(.43,c_)]),m.b.inputs['Base Color']);bcol.append(m.m)
    cap_=oldbrass('cap','#c9a04a')
    def bauble(p,r,m): 
        ball(tuple(p),r,m,seg=40);lathe([(.32*r,-.02*r),(.32*r,.22*r),(.24*r,.27*r),(0,.27*r)],cap_,tuple(p+V(0,0,r*.95)),18);tube([p+V(0,0,r*1.22),p+V(.2*r,0,r*1.5),p+V(0,0,r*1.75),p+V(-.05*r,0,r*2.2)],.0015,iron)
    cane=M('cane','#f0e6d8',.18,Coat_Weight=.7);sx=cane.n('SeparateXYZ');cane.l(cane.co(),sx.inputs[0]);ws=cane.n('TexWave',Scale=22.,Distortion=0.,bands_direction='DIAGONAL');cane.l(cane.co(),ws.inputs[0]);cane.l(cane.ramp(ws.outputs[1],[(.45,'#ece2d2'),(.5,'#a81d1b')]),cane.b.inputs['Base Color'])
    straw=M('straw','#c9a55c',.6).m
    for i,(p,a,t,R) in enumerate(tips):
        if math.sin(a)>.35: continue
        o=V(math.cos(a),math.sin(a),0)
        if i%5==0: r=rng.uniform(.036,.054)*(1-.3*t);bauble(p-o*.05+V(0,0,-r*1.9),r,bcol[(i//5)%5])
        elif i%11==3: q=p-o*.04+V(0,0,-.06);tube([q+V(0,0,-.07),q+V(0,0,.03),q+V(.01,0,.055),q+V(.03,0,.06),q+V(.045,0,.04)],.0075,cane.m)
        elif i%11==7:
            q=p-o*.03+V(0,-.01,-.05);[tube([q-V(math.cos(w),0,math.sin(w))*.045,q+V(math.cos(w),0,math.sin(w))*.045],.0028,straw) for w in np.linspace(0,math.pi,8,endpoint=False)];tube([q,q+V(0,0,.05)],.0012,iron)
        elif i%2==0: q=p-o*.035+V(0,0,.022);ball(tuple(q),.0105,glow[0 if i%4 else (1 if i%3 else 3)],seg=12);lathe([(.006,-.012),(.006,0),(0,0)],g_['M_cap'] if 'M_cap' in g_ else iron,tuple(q+V(0,0,-.008)),8)
    # cranberry string winding down the tree
    th=np.linspace(0,2*math.pi*5.3,300);T=1-np.linspace(.06,.93,300);rad_=(.80*(1-T)**.82+.05);bx=np.stack([TX+rad_*np.cos(th),TY+rad_*np.sin(th),.43+T*1.86-.028*np.abs(np.sin(th*3.2))],1);dd=np.r_[0,np.cumsum(np.linalg.norm(np.diff(bx,axis=0),axis=1))]
    for s_ in np.arange(0,dd[-1],.030):
        p=[np.interp(s_,dd,bx[:,k]) for k in range(3)]
        if p[1]<TY+.15: ball(tuple(p),.0115 if int(s_/.03)%4 else .015,g_['berry'] if int(s_/.03)%4 else wax,seg=12)
    v=[];n=5
    for sd_ in(-1,1): v.append((0,sd_*.035,0))
    for k in range(10): r=.15 if k%2==0 else .062;v.append((r*math.sin(k*math.pi/5),0,r*math.cos(k*math.pi/5)))
    sm=oldbrass('star','#e0a83e');sm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=lin('#ffb347');sm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.55*LIT;q=mesh('star',v,[(0,2+k,2+(k+1)%10) for k in range(10)]+[(1,2+(k+1)%10,2+k) for k in range(10)],sm,False);q.location=(TX,TY-.02,2.50);q.modifiers.new('b','BEVEL').width=.003;point((TX,TY-.25,2.48),6*LIT,'#ffc870',.05);point((TX+.1,TY-.95,1.2),16*LIT,'#ffc070',.25)
    # ---- presents in creased paper
    gift((-2.97,-.36,0),(.20,.17,.15),'#8e211f','#c9a24a',mats,12);gift((-2.46,-.22,0),(.15,.15,.21),'#8a6a44','#8e211f',mats,-14,True);gift((-2.70,-.74,0),(.13,.11,.08),'#cdb98f','#8e211f',mats,24,False,'#8e211f');gift((-2.93,-.33,.30),(.12,.10,.07),'#2d5a5e','#d8c49a',mats,-8)
    part('tree')
    # ---- crate of ornaments
    e=group('crate',[],(-1.98,-1.0,0),16);cr=[]
    wd=pbr('crate','raw_plank_wall',1.2,'#7d5733',.2,1.4,.015,grime=.8,var=.6,wear=.5,wearcol='#c39a63',vary=1.).m
    for sx in(-1,1): cr+=[hewn((sx*.215,0,.055+.095*k),(.010,.15,.042),wd,.003,.02,None,.3) for k in range(2)]
    for sy in(-1,1): cr+=[hewn((0,sy*.155,.055+.095*k),(.226,.010,.042),wd,.003,.02,None,.3) for k in range(2)]
    cr+=[hewn((sx*.195,sy*.135,.10),(.016,.016,.10),wd,.002,.02,None,.3) for sx in(-1,1) for sy in(-1,1)]+[hewn((0,0,.02),(.21,.145,.008),wd,.002)]
    for o in cr: o.parent=e
    ca,sa=math.cos(math.radians(16)),math.sin(math.radians(16))
    for i in range(22): x,y=rng.uniform(-.155,.155),rng.uniform(-.10,.10);r=rng.uniform(.034,.050);bauble(V(-1.98+x*ca-y*sa,-1.0+x*sa+y*ca,.10+.065*(i%2)+rng.uniform(0,.02)),r,bcol[i%5])
    n=400;P=np.stack([rng.uniform(-.20,.20,n),rng.uniform(-.14,.14,n),rng.uniform(.13,.20,n)],1);P=np.stack([-1.98+P[:,0]*ca-P[:,1]*sa,-1.0+P[:,0]*sa+P[:,1]*ca,P[:,2]],1);d=unit(rng.normal(0,1,(n,3))*V(1,1,.45));t=np.linspace(-1,1,8)[None,:,None];curvesP('strawb',P[:,None]+d[:,None]*t*.06+rng.normal(0,.02,(n,1,3))*t**2,np.full((1,8),.0014),ym,np.tile(L3('#b8964f'),(n,1))*rng.uniform(.6,1.2,(n,1)))
    if OPT['litter']: bauble(V(-1.56,-1.20,.056),.045,bcol[0]);bauble(V(-1.71,-1.32,.050),.040,bcol[1])
    # ---- fir needles, ash and crumbs nobody swept up
    n=int(2600*dens);p=np.stack([TX+rng.normal(.25,.55,n),rng.uniform(-1.2,1.1,n)*.8,np.full(n,.006)],1);a=rng.random(n)*6.283;curvesP('fallen',p[:,None]+np.stack([np.cos(a),np.sin(a),0*a],1)[:,None]*np.linspace(-1,1,3)[None,:,None]*.014,np.full((1,3),.0011),pile,np.where((rng.random(n)<.6)[:,None],L3('#3a5a35'),L3('#7a5a30')))
    for k in range(60): ball((rng.normal(0,.45),Y-.92+rng.normal(0,.10),.006),rng.uniform(.002,.007),g_['ash'],seg=7)
    # ---- lights smuggled across the beams
    wire=M('wire','#1b2a1e',.7).m;cs=('#ffa62e','#ff3d1f','#1fb8a4','#ffc65c','#d92f5e');cols=[]
    for c_ in cs: m=M('bulb',c_,.12,Coat_Weight=1.);z_=m.n('SeparateXYZ');m.l(m.co(kind='Object'),z_.inputs[0]);m.b.inputs['Emission Color'].default_value=lin(c_);m.l(m.ramp(z_.outputs[2],[(0,1.),(1,1.)]),m.b.inputs['Emission Strength']);m.b.inputs['Emission Strength'].links and m.t.links.remove(m.b.inputs['Emission Strength'].links[0]);m.b.inputs['Emission Strength'].default_value=1.7*LIT;cols.append(m.m)
    S=[(-3.3,3.02),(-2.55,3.08),(-.85,3.08),(.85,3.08),(2.55,3.08),(3.3,3.02)];k=0
    for (x0,z0),(x1,z1) in zip(S,S[1:]):
        L=x1-x0;f=lambda t:(x0+L*t,-.98+.03*math.sin(x0*3+t*5),z0+(z1-z0)*t-.20*min(L,1.7)*4*t*(1-t)*.62)
        P=np.array([f(t) for t in np.linspace(0,1,17)]);rope(P,.0065,ym,'#22352a',2,1.4,False,0,200);n=max(2,int(L/.21))
        for j in range(n):
            x,y,z=f((j+.5)/n);tl=rng.normal(0,.22);b=[lathe([(0,.004),(.010,.004),(.0135,-.002),(.0135,-.028),(0,-.028)],wire,n=18),lathe([(.0005,-.090),(.007,-.083),(.014,-.070),(.0205,-.050),(.018,-.036),(.011,-.026)],cols[k%5],n=24)];group('bulb',b,(x,y,z-.004)).rotation_euler=(tl*.5,tl,0);k+=1
        hewn((x1,-1.0,z1+.03),(.006,.006,.03),iron,0) if abs(x1)<3 else None
    # cobweb the owner is proud of
    c_=V(X-.02,Y-.02,H-.16);L=[]
    for a in np.linspace(.05,1.5,8): L.append(c_+V(-math.cos(a)*.42,-.10*math.sin(a*2),-math.sin(a)*.42))
    wb=attrhair('web',.5,1.,1.,.1);Q=[[c_+(q-c_)*t for t in np.linspace(0,1,6)] for q in L]
    for r in(.25,.42,.6,.78,.95):
        for q0,q1 in zip(L,L[1:]): a_,b_=c_+(q0-c_)*r,c_+(q1-c_)*r;Q.append([a_*(1-t)+b_*t+(c_-(a_+b_)/2)*.35*t*(1-t)*r for t in np.linspace(0,1,6)])
    curvesP('web',np.array(Q),np.full((1,6),.0007),wb,np.tile(L3('#cfd3d8'),(len(Q),1)))
    part('trim');OPT['parts']=parts
