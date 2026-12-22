"""The kitchen: an iron range in a brick alcove, pantry, dresser, cuckoo clock, a table with gingerbread men."""
import sys,os,math
from kit import *
OPT=dict(lit=1,done=())
HERE_=os.path.dirname(os.path.abspath(__file__));FONT=lambda n,s:ImageFont.truetype(os.path.join(HERE_,n+'.ttf'),s)
from PIL import ImageFont
X,Y,H=3.4,1.6,3.25;RX=.30;TOP=.90;TZ=.80   # range centre, range top, table top
def delft(nx=9,ny=5,S=150):
    """hand-painted blue and white tiles: snowflakes, firs, birds, stars"""
    r=np.random.default_rng(5);im=Image.new('RGB',(nx*S,ny*S),'#8f8674')
    for j in range(ny):
        for i in range(nx):
            b=r.integers(-9,10,3);t=Image.new('RGB',(S,S),tuple(int(v) for v in np.array([226,221,204])+b));d=ImageDraw.Draw(t);c=tuple(int(v) for v in np.array([44,74,128])+r.integers(-14,15,3));m=S/2;k=(i*3+j*5)%5
            for sx in(0,S):
                for sy in(0,S): d.ellipse((sx-24,sy-24,sx+24,sy+24),outline=c,width=5);d.ellipse((sx-9,sy-9,sx+9,sy+9),fill=c)
            if k==0:
                for q in range(6): a=q*math.pi/3+.05;e=(m+44*math.cos(a),m+44*math.sin(a));d.line((m,m,*e),fill=c,width=5);[d.line((m+28*math.cos(a),m+28*math.sin(a),m+40*math.cos(a+w),m+40*math.sin(a+w)),fill=c,width=4) for w in(-.42,.42)]
            elif k==1: [d.polygon([(m-w,m+y+20),(m,m+y-14),(m+w,m+y+20)],fill=c) for w,y in((17,-26),(26,-6),(36,16))];d.rectangle((m-5,m+34,m+5,m+48),fill=c)
            elif k==2: d.ellipse((m-28,m-14,m+22,m+20),fill=c);d.ellipse((m+10,m-32,m+36,m-6),fill=c);d.polygon([(m+34,m-22),(m+48,m-17),(m+34,m-13)],fill=c);d.polygon([(m-24,m),(m-50,m-16),(m-42,m+12)],fill=c);d.line((m-6,m+18,m-8,m+36),fill=c,width=4);d.line((m+6,m+18,m+6,m+36),fill=c,width=4)
            elif k==3: d.polygon([(m+(40 if q%2==0 else 16)*math.sin(q*math.pi/5),m-(40 if q%2==0 else 16)*math.cos(q*math.pi/5)) for q in range(10)],fill=c)
            else: d.arc((m-30,m-34,m+30,m+26),200,340,fill=c,width=6);[d.ellipse((m+x-9,m+y-9,m+x+9,m+y+9),fill=c) for x,y in((-16,8),(14,10),(0,28))];d.line((m-16,m+4,m,m-30),fill=c,width=4);d.line((m+14,m+4,m,m-30),fill=c,width=4)
            im.paste(t.resize((S-8,S-8)).rotate(float(r.uniform(-.8,.8)),fillcolor='#8f8674'),(i*S+4,j*S+4))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),np.float32)/255
def calendar(party):
    W,Hh=560,760;im=Image.new('RGB',(W,Hh),'#e6d9b9');d=ImageDraw.Draw(im);d.rectangle((0,0,W,120),fill='#7c2320');d.text((W/2,60),'DECEMBER',font=FONT('underdog',92),fill='#efe2c2',anchor='mm')
    for k in range(31):
        c,q=(k+2)%7,(k+2)//7;x,y=24+c*74,140+q*66
        d.rectangle((x,y,x+68,y+60),outline='#8b7a5c',width=3);d.text((x+34,y+30),str(k+1),font=FONT('balsamiq',36),fill='#a8241d' if k==24 else '#4b3b2a',anchor='mm')
        if k<24: d.line((x+10,y+10,x+58,y+50),fill='#3a2a20',width=6);d.line((x+58,y+10,x+12,y+48),fill='#3a2a20',width=6)
    c,q=26%7,26//7;x,y=24+c*74,140+q*66;d.ellipse((x-10,y-10,x+78,y+70),outline='#b3231c' if party else '#2e231b',width=9)
    d.text((W/2,540),'25th:',font=FONT('underdog',84),fill='#2e231b',anchor='mm');d.text((W/2,648),'PARTY!' if party else 'NOTHING',font=FONT('underdog',158 if party else 122),fill='#b3231c' if party else '#2e231b',anchor='mm')
    if party:
        for i,(x,y,R) in enumerate(((60,560,40),(140,520,22),(500,560,40),(420,520,22),(50,726,24),(510,726,24),(W/2,735,18))): d.polygon([(x+(R if q%2==0 else R*.42)*math.sin(q*math.pi/5),y-(R if q%2==0 else R*.42)*math.cos(q*math.pi/5)) for q in range(10)],fill=('#d99a1e','#1f6a5e')[i%2])
    return np.asarray(im,np.float32)/255
def gingham(size=.30):
    """red and cream checks woven from the scan of a green one"""
    m=M('ging','#a03028',.9,Sheen_Weight=.3);c=m.n('Mapping');c.inputs['Scale'].default_value=(1/size,)*3;m.l(m.n('TexCoord').outputs['Object'],c.inputs[0])
    def tx(k): t=m.n('TexImage');t.image=teximg('gingham_check',k);t.projection='BOX';t.projection_blend=.25;m.l(c.outputs[0],t.inputs[0]);return t.outputs[0]
    x=m.ramp(tx('diff'),[(.03,'#7c1a1c'),(.20,'#b4574a'),(.52,'#e8dbbf')]);co=m.co();x=mix(m,.5,x,m.ramp(m.noise(co,2.4,6,.65),[(.35,'#a89272'),(.6,'#ffffff')]),'MULTIPLY');ao=m.n('AmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.12;x=mix(m,.7,x,m.ramp(ao.outputs['AO'],[(.35,'#5a4032'),(.85,'#ffffff')]),'MULTIPLY');m.l(x,m.b.inputs['Base Color']);m.bump(tx('disp'),.6,.003);return m.m
def runner(W=1500,Hh=420):
    im=Image.new('RGB',(W,Hh),'#c9b184');d=ImageDraw.Draw(im)
    for x0,x1,c in((0,60,'#23443f'),(75,90,'#8e2a2c'),(110,300,'#8e2a2c'),(320,335,'#23443f')): [d.rectangle((a,0,b,Hh),fill=c) for a,b in((x0,x1),(W-x1,W-x0))]
    for x in(205,W-205): [d.polygon([(x-58,y),(x,y-38),(x+58,y),(x,y+38)],fill='#d8c49a') or d.polygon([(x-30,y),(x,y-20),(x+30,y),(x,y+20)],fill='#23443f') for y in range(48,Hh,82)]
    d.rectangle((352,0,W-352,Hh),fill='#d2bd90')
    for i,x in enumerate(range(400,W-380,58)): d.rectangle((x,0,x+20,Hh),fill=('#8e2a2c','#23443f','#b9852f')[i%3])
    for x in range(430,W-400,174):
        for q in range(8): a=q*math.pi/4;d.polygon([(x,Hh/2),(x+44*math.cos(a-.35),Hh/2+44*math.sin(a-.35)),(x+92*math.cos(a),Hh/2+92*math.sin(a)),(x+44*math.cos(a+.35),Hh/2+44*math.sin(a+.35))],fill='#7a2229')
        d.ellipse((x-20,Hh/2-20,x+20,Hh/2+20),fill='#d8a84a')
    return np.asarray(im,float)/255
def bow(c,L,mat,n=7,lift=.7):
    """gift bow facing the viewer"""
    o=[]
    def loop(a,L,li,w):
        m_=26;v=[]
        for i in range(m_):
            t=i/(m_-1);rr=L*math.sin(t*math.pi)**.8*(1 if t<.5 else .86);zz=.010+li*math.sin(t*math.pi)*(1.25-t);ww=w*(.35+.65*math.sin(t*math.pi))
            for j in range(5): q=(j/4-.5)*2;y=q*ww;v.append((math.cos(a)*rr-math.sin(a)*y,-(zz+.006*math.cos(q*3+i*.7)),math.sin(a)*rr+math.cos(a)*y))
        q=mesh('bow',v,[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(m_-1) for j in range(4)],mat);q.modifiers.new('s','SOLIDIFY').thickness=.003;return q
    for k in range(n): o.append(loop(k*2*math.pi/n+rng.uniform(-.12,.12)+.2,L*rng.uniform(.88,1.05),L*lift*rng.uniform(.8,1.),L*.20))
    for k in range(5): o.append(loop(k*2*math.pi/5+.5,L*.58,L*lift*1.25,L*.17))
    for s in(-1,1): t=np.linspace(0,1,14);v=[(s*(.05+.55*u)*L*1.5+w_*.10*L*2,-.012-.02*math.sin(u*8),-(.1+1.55*u)*L+w_*s*.05*L) for u in t for w_ in(-1,1)];q=mesh('tail',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(13)],mat);q.modifiers.new('s','SOLIDIFY').thickness=.003;o.append(q)
    o.append(ball((0,-L*lift*.9,0),L*.2,mat));return group('bow',o,c)
def cookie_man(happy,mats,k):
    """a gingerbread man, 1 unit = his height"""
    ck,ice,cols=mats;f=lambda p:np.maximum(su(su(su(ell(p,(0,0,.78),(.205,.3,.205)),cap(p,(0,0,.62),(0,0,.36),.13,.155),.07),chain(p,[(-.36,0,.60),(0,0,.52),(.36,0,.60)],[.085,.10,.085],.04),.05),np.minimum(cap(p,(-.05,0,.36),(-.19,0,.08),.11,.095),cap(p,(.05,0,.36),(.19,0,.08),.11,.095)),.05),np.abs(p[...,1])-.045)
    o=[sculpt('man',f,(-.5,-.09,-.06),(.5,.09,1.03),.022,ck)];y=-.052
    if happy:
        L=lambda P,r=.016:o.append(tube([(x,y,z) for x,z in P],r,ice))
        L([(-.10,.72),(-.05,.675),(0,.66),(.05,.675),(.10,.72)]);[o.append(ball((s*.075,y,.82),(.030,.014,.034),ice)) for s in(-1,1)];[o.append(ball((s*.125,y,.745),(.026,.010,.022),cols[0])) for s in(-1,1)]
        for s in(-1,1): L([(s*.40+dx*.0,.60+dz) for dx,dz in((0,.07),(0,.0),(0,-.06))]) ;L([(s*(.235+w*.1),.125+s*0-w*.0+.02*math.sin(w*40)) for w in np.linspace(-.9,.9,7)])
        L([(-.13,.605),(-.08,.575),(0,.565),(.08,.575),(.13,.605)],.020)
        for i,z in enumerate((.50,.41,.32)): o.append(ball((0,y,z),(.030,.022,.030),cols[(i+k)%3]))
        a=np.linspace(.35,2.8,9);L([(.185*math.cos(t),.79+.175*math.sin(t)+.012*(-1)**i) for i,t in enumerate(a)],.020)
    else:
        dk=M('dkc','#3a1d0c',.9).m;[o.append(ball((s*.075,y+.006,.80),(.022,.010,.022),dk)) for s in(-1,1)];o.append(tube([(x,y+.004,z) for x,z in((-.085,.655),(-.04,.695),(0,.705),(.04,.695),(.085,.655))],.011,dk));[o.append(tube([(s*.125,y+.004,.875),(s*.045,y+.004,.850)],.010,dk)) for s in(-1,1)]
    return o
def robin(c,s=1.,hat=True):
    """a small round robin with a Santa hat"""
    o=[];fm=attrhair('feather',.6,.6,1.,.18);b=sculpt('rb',lambda p:su(ell(p,(0,0,.30),(.23,.25,.26)),ell(p,(0,-.05,.58),(.165,.17,.16)),.08),(-.34,-.34,-.02),(.34,.4,.80),.02,M('rbm','#5a4030',.9).m);o.append(b)
    red,brn,wht=L3('#c8451a'),L3('#6b4c35'),L3('#ded2bb')
    def col(p,n): f=-p[:,1]/(np.linalg.norm(p[:,:2],axis=1)+.05);r=(f>.42)&(p[:,2]>.24)&(p[:,2]<.66);w=(f>.2)&(p[:,2]<=.24);return np.where(r[:,None],red,np.where(w[:,None],wht,brn))*rng.uniform(.75,1.15,(len(p),1))
    o.append(fur2('rf',b,9000,.050,.0032,fm,col,None,1.4,.2,.55,14,.02,.05,.35,5,.01));eye=M('eye','#0a0706',.05,Coat_Weight=1.).m;bk=M('beak','#c98a2c',.4).m
    for q in(-1,1): o.append(ball((q*.085,-.185,.625),.027,eye));w=sculpt('w',lambda p,q=q:ell(p,(q*.225,.05,.32),(.045,.19,.13),rotm('X',18)),(-.35,-.25,.1),(.35,.35,.55),.02,M('wing','#4a3426',.9).m);o.append(w)
    o.append(lathe([(.001,.0),(.032,.0),(.001,.085)],bk,(0,-.205,.575),16));o[-1].rotation_euler=(math.radians(98),0,0);o.append(box((0,.34,.27),(.055,.14,.012),M('tail','#4a3426',.9).m,.01,(-18,0,0)))
    if hat:
        fel=pbr('hfel','knitted_fleece',.2,'#a3211c',.8,1.,.004,sheen=.4).m;o.append(sculpt('hh',lambda p:chain(p,[(0,-.02,.72),(.02,0,.86),(.10,.02,.95),(.20,.0,.88)],[.125,.085,.05,.026],.03),(-.2,-.25,.6),(.3,.25,1.05),.014,fel));o.append(ball((.215,0,.855),.042,M('pp','#efe6d6',.95).m));o.append(lathe([(.135,-.028),(.155,0),(.135,.028),(.11,0),(.135,-.028)],M('br','#efe6d6',.95).m,(0,-.02,.715),32))
    return group('robin',o,c,0,s)
def whistle(c,s,rz=0):
    br=G.brass;o=[lathe([(0,-.5),(.16,-.5),(.18,-.46),(.18,.30),(.20,.34),(.20,.40),(.14,.42),(0,.42)],br,(0,0,0),32),ball((0,0,-.62),.17,br),box((0,-.15,.05),(.10,.05,.05),M('sl','#0c0806',.6).m,.01)];o[0].rotation_euler=(0,0,0)
    return group('whistle',o,c,rz,s)
def ribbon_bow(c,L,col='#a8241d'):
    m=M('rb2',col,.6,Sheen_Weight=.5).m;return [tube([(c[0],c[1],c[2]),(c[0]+s*L*.6,c[1]-.012,c[2]+L*.55),(c[0]+s*L,c[1]-.01,c[2]+L*.05),(c[0]+s*L*.5,c[1]-.012,c[2]-L*.18),(c[0],c[1]-.005,c[2])],L*.09,m) for s in(-1,1)]+[tube([(c[0],c[1],c[2]),(c[0]+s*L*.3,c[1]-.02,c[2]-L*.5),(c[0]+s*L*.5,c[1]-.02,c[2]-L)],L*.08,m) for s in(-1,1)]+[ball(tuple(c),L*.15,m)]
def kitchen(dens=1.):
    materials(OPT['lit']);done=OPT['done'];parts={};seen=[set()]
    def part(n): new=set(bpy.data.objects)-seen[0];seen[0]=set(bpy.data.objects);parts[n]=[o.name for o in new]
    dk,iron,brass,ym=G.dk,G.iron,G.brass,G.ym;red=pbr('redp','distressed_painted_planks',1.5,'#6f2a20',.7,1.1,.012,grime=.8,var=.45,wear=.75,wearcol='#b98a5c',vary=1.).m;redh=pbr('redh','distressed_painted_planks',1.5,'#5c221a',.7,1.1,.008,rot=(0,90,0),grime=.7,var=.45,wear=.7,wearcol='#b98a5c',vary=1.).m
    # ---- walls, floor
    floor('checkered_pavement_tiles',2.3,'#8a6f50',.020,X,Y,desat=.1,var=.45);beams(X,Y,H);wall=plaster('plaster','#d3b684','#b3915c','#7a4a34',.70);WX,WZ,WW,WH=-1.42,1.80,.50,.58;vs=[];fs=[]
    for a,b,z0,z1 in((-X,WX-WW,0,H+.2),(WX+WW,X,0,H+.2),(WX-WW,WX+WW,0,WZ-WH),(WX-WW,WX+WW,WZ+WH,H+.2)): n=len(vs);vs+=[(a,Y,z0),(b,Y,z0),(b,Y,z1),(a,Y,z1)];fs.append((n,n+1,n+2,n+3))
    mesh('wall',vs,fs,wall,False)
    for sg in(-1,1):
        mesh('side',[(sg*X,Y,0),(sg*X,-1.7,0),(sg*X,-1.7,H+.2),(sg*X,Y,H+.2)],[(0,1,2,3)],wall,False);boards('y',-1.7,Y,sg*X,sg,.92,red)
        for z,h,d in((.94,.035,.05),(.065,.07,.035),(H-.07,.07,.06)): hewn((sg*(X-d),-.05,z),(d,1.65,h),dk,.005,.04)
    PX,PW,PH=-2.66,.45,2.02;RL,RR=RX-1.0,RX+1.0;boards('x',-X,X,Y,1,.92,red,skip=lambda c:abs(c-PX)<PW+.08 or RL<c<RR)
    for a,b in((-X,PX-PW-.12),(PX+PW+.12,RL),(RR,X)):
        for z,h,d in((.94,.035,.055),(.065,.07,.035)): hewn(((a+b)/2,Y-d,z),((b-a)/2,d,h),dk,.005,.04)
    window(WX,Y,WZ,WW,WH,dk);ging=gingham();lin_=pbr('linen','rough_linen',.5,'#d9cba8',.6,.8,.004,grime=.5,sheen=.3).m
    cloth(WX-WW-.10,WX+WW+.10,WZ+WH-.30,WZ+WH+.10,Y-.15,ging,13,.026,.012,1);tube([(WX-.72,Y-.15,WZ+WH+.09),(WX+.72,Y-.15,WZ+WH+.09)],.014,brass);[ball((WX+s*.74,Y-.15,WZ+WH+.09),.028,brass) for s in(-1,1)]
    for sg in(-1,1): a,b=WX+sg*(WW+.10),WX+sg*(WW-.13);cloth(min(a,b),max(a,b),WZ-WH+.02,WZ+WH+.06,Y-.13,ging,4,.030,0.,3+sg)
    part('walls')
    # ---- pantry door
    door=pbr('door','raw_plank_wall',1.3,'#7a5836',.3,1.4,.02,grime=.8,var=.6,wear=.6,wearcol='#c39a63',vary=1.).m
    for sg in(-1,1): hewn((PX+sg*(PW+.06),Y-.06,PH/2+.02),(.065,.07,PH/2+.05),G.post,.008,.04,None,.2)
    hewn((PX,Y-.06,PH+.10),(PW+.17,.075,.075),G.beam,.010,.04,None,.2);n=5;[hewn((PX-PW+(2*i+1)*PW/n,Y-.045,PH/2+.01),(PW/n-.003,.022,PH/2-.01),door,.004,.03,None,.2) for i in range(n)]
    for z in(.42,1.62): hewn((PX,Y-.075,z),(PW-.02,.014,.065),door,.004,.03,None,.25);tube([(PX-PW+.02,Y-.095,z),(PX-.02,Y-.095,z),(PX+.07,Y-.096,z+.035),(PX+.10,Y-.096,z)],.013,iron)
    tube([(PX+PW-.09,Y-.075,1.10),(PX+PW-.09,Y-.13,1.08),(PX+PW-.09,Y-.13,.96),(PX+PW-.09,Y-.075,.94)],.013,iron)
    if 'pantry' in done:
        x=M('wrap','#9c2320',.5);k=x.co();cur=x.ramp(x.noise(k,5,7,.7),[(.3,tuple_hex('#9c2320',.72)),(.6,'#9c2320'),(.8,tuple_hex('#9c2320',1.15))]);d=x.n('TexVoronoi',Scale=8.,Randomness=.15);x.l(k,d.inputs[0]);cur=mix(x,x.ramp(d.outputs[0],[(.17,1.),(.20,0.)]),cur,'#e4d0a0');x.l(cur,x.b.inputs['Base Color']);crumple(x,7,.6,.02)
        hewn((PX,Y-.105,PH/2+.01),(PW+.005,.035,PH/2-.005),x.m,.005,.03,None,.1);rm=pbr('rib','velour_velvet',.2,'#8d6414',.8,.7,.003,grime=.5,sheen=.12).m;hewn((PX,Y-.122,PH/2+.01),(.055,.040,PH/2),rm,.0015,.03,None,.05);hewn((PX,Y-.122,1.22),(PW+.012,.040,.055),rm,.0015,.03,None,.05);bow((PX,Y-.165,1.22),.21,rm)
    else: board(['PANTRY','(MY pantry)'],.29,.125,(.105,.062),(PX,Y-.105,1.30),-2)
    part('pantry')
    # ---- sink below the window
    cab=model('painted_wooden_cabinet',(0,0,0),0,1.);w,d,h=cab['size'];cab.scale=(1.06/w,.50/d,.80/h);cab.location=(WX,Y-.29,0);st=pbr('sinkst','rock_wall_12',2.4,'#a99a86',.5,.8,.01,grime=.7,var=.5).m
    for c,k in(((0,0,-.03),(.55,.29,.025)),((0,-.265,.045),(.55,.03,.075)),((0,.265,.045),(.55,.03,.075)),((-.525,0,.045),(.03,.24,.075)),((.525,0,.045),(.03,.24,.075))): hewn((WX+c[0],Y-.30+c[1],.85+c[2]),k,st,.004,.03,None,.35)
    tube([(WX-.05,Y-.06,.90),(WX-.05,Y-.06,1.13),(WX-.05,Y-.10,1.19),(WX-.05,Y-.20,1.19),(WX-.05,Y-.25,1.15),(WX-.05,Y-.25,1.11)],.016,brass);[tube([(WX-.05+s*.09,Y-.06,.95),(WX-.05+s*.09,Y-.06,1.01)],.011,brass) and ball((WX-.05+s*.09,Y-.06,1.02),(.030,.030,.012),brass) for s in(-1,1)]
    pl=lambda c,r,rim='#3d6c70',rot=None:plate(c,r,rim,rot);[pl((WX+.27+.030*i,Y-.32,.985+.0*i),.115,('#3d6c70','#9c2f24','#c08a34')[i%3],(82,0,100+4*i)) for i in range(5)]
    model('wooden_bowl_02',(WX-.33,Y-.34,.90),20,.95);model('ceramic_vase_01',(WX+.40,Y-.12,WZ-WH-.02),0,.60);A=[];B=[]
    for k in range(12): r=unit(V(rng.normal(0,.5),rng.normal(-.1,.3),1));A.append(V(WX+.40,Y-.12,WZ-WH+.17));B.append(A[-1]+r*rng.uniform(.12,.22))
    sprays('sprig',A,B,int(120*dens)+10,.03,.0012);candle(WX-.36,Y-.14,WZ-WH-.02,.10,.03)
    part('sink')
    # ---- brick chimney with an alcove
    BW=.98;ho=lambda A,Z:np.maximum(np.abs(A-RX)-.82,Z-1.74);bk='castle_brick_07';BS=1.75;FY=Y-.42;relief('breast',bk,BS,'#a8664a','x',RX-BW,RX+BW,0,H+.12,FY,-1,ho,.0065,.05,(.2,.1),(1.5,2.5));[relief('bs%d'%sg,bk,BS,'#a8664a','y',FY,Y,0,H+.12,RX+sg*BW,sg,None,.008,.04) for sg in(-1,1)]
    hewn((RX,FY-.07,1.80),(BW+.10,.13,.085),G.beam,.016,.035,None,.2);ti=imgmat('delft',delft(),.16,(1.64,.92),'XZ',(.5,.5),Coat_Weight=.6,Coat_Roughness=.1);ti.tex.extension='REPEAT';ck=ti.n('TexVoronoi',Scale=42.,feature='DISTANCE_TO_EDGE');ti.l(ti.co(),ck.inputs[0]);ti.bump(ti.ramp(ck.outputs[0],[(0,0.),(.02,1.)]),.15,.001);q=mesh('tiles',[(-.84,0,-.46),(.84,0,-.46),(.84,0,.46),(-.84,0,.46)],[(0,1,2,3)],ti.m,False);q.location=(RX,Y-.03,1.32);box((RX,Y-.02,.45),(.84,.01,.46),M('soot','#1c1512',.95).m,0)
    [box((RX+sg*.835,Y-.21,.88),(.012,.20,.88),pbr('inb',bk,1.2,'#5a3526',.4,1.2,.02,grime=.6).m,0) for sg in(-1,1)]
    # ---- the range: black iron, cream enamel doors, brass
    en=M('enamel','#cdbf9c',.18,Coat_Weight=.8,Coat_Roughness=.08);c=en.co();en.l(mix(en,en.ramp(en.noise(c,7,9,.75),[(.66,0.),(.69,1.)]),en.ramp(en.noise(c,2.5,5),[(.3,'#b9a67e'),(.7,'#d8cba9')]),'#3a2a20'),en.b.inputs['Base Color']);en=en.m
    black=M('black','#16130f',.42,Metallic=.5,Coat_Weight=.3);c=black.co();black.l(black.ramp(black.noise(c,9,8,.7),[(.35,.30),(.65,.62)]),black.b.inputs['Roughness']);black.bump(black.noise(c,60,7,.7),.35,.003);black=black.m
    y0,y1=FY-.30,Y-.10;yc,yd=(y0+y1)/2,(y1-y0)/2;hewn((RX,yc,.46),(.76,yd,.38),black,.002,.05,None,.08);hewn((RX,yc-.02,TOP-.035),(.80,yd+.04,.032),black,.002,.05,None,.3);[lathe([(0,0),(.05,0),(.045,.03),(.028,.05),(.034,.09),(0,.09)],black,(RX+sx*.70,yc+sy*(yd-.06),0),20) for sx in(-1,1) for sy in(-1,1)]
    for cx,w,z0,z1 in((-.50,.205,.20,.72),(.50,.205,.20,.72)):
        zc,zh=(z0+z1)/2,(z1-z0)/2;hewn((RX+cx,y0-.012,zc),(w,.016,zh),black,.001,.04,None,.3);hewn((RX+cx,y0-.030,zc),(w-.035,.012,zh-.04),en,.001,.04,None,.6);lathe([(0,.0),(.055,.0),(.060,.006),(.045,.012),(0,.014)],brass,(0,0,0),30).matrix_world=Matrix.Translation((RX+cx,y0-.043,zc+.08))@Matrix.Rotation(math.radians(90),4,'X')
        s=1 if cx<0 else -1;tube([(RX+cx+s*.13,y0-.045,zc-.02),(RX+cx+s*.13,y0-.085,zc-.03),(RX+cx+s*.13,y0-.085,zc-.13),(RX+cx+s*.13,y0-.045,zc-.14)],.009,brass);[tube([(RX+cx-s*(w-.0),y0-.03,z),(RX+cx-s*(w-.0),y0-.03,z+.07)],.012,brass) for z in(z0+.05,z1-.12)]
    # firebox with bars, ash door
    hewn((RX,y0-.012,.55),(.225,.016,.17),black,.001,.04,None,.3);G.box=(RX,y0,.55);hole=M('hole','#070403',.9).m;box((RX,y0-.026,.545),(.185,.004,.125),hole,0);em=M('ember','#1a0c08',.9);em.b.inputs['Emission Color'].default_value=lin('#ff3a06');em.l(em.ramp(em.noise(em.co(),38,4),[(.45,0.),(.62,1.6)]),em.b.inputs['Emission Strength'])
    for i in range(46): q=ball((RX+rng.uniform(-.17,.17),y0-.032,.432+rng.uniform(0,.022)),rng.uniform(.010,.022),em.m,seg=9);q.scale=(q.scale[0]*1.3,.006,q.scale[2]*.8)
    for x_ in np.linspace(-.15,.15,6): tube([(RX+x_,y0-.045,.42),(RX+x_,y0-.050,.55),(RX+x_,y0-.045,.67)],.0065,iron)
    tube([(RX-.19,y0-.046,.47),(RX+.19,y0-.046,.47)],.007,iron);hewn((RX,y0-.030,.245),(.19,.014,.085),en,.001,.04,None,.5);tube([(RX-.06,y0-.045,.25),(RX-.05,y0-.075,.25),(RX+.05,y0-.075,.25),(RX+.06,y0-.045,.25)],.008,brass);point((RX,y0-.22,.55),7,'#ff7a2c',.10)
    tube([(RX-.74,y0-.11,.795),(RX+.74,y0-.11,.795)],.014,brass);[tube([(RX+s*.70,y0-.02,.80),(RX+s*.70,y0-.11,.795)],.010,brass) for s in(-1,1)];[ball((RX+s*.755,y0-.11,.795),.022,brass) for s in(-1,1)]
    tw=cloth(RX+.30,RX+.62,.44,.80,y0-.135,ging,3,.012,.004,7)
    for x_,r in((-.48,.17),(.05,.17),(.52,.17)): lathe([(0,.004),(r*.3,.004),(r*.32,0),(r*.62,0),(r*.64,.004),(r*.95,.004),(r,0)],iron,(RX+x_,yc-.02,TOP),40)
    lathe([(.105,0),(.105,1.0),(.115,1.0),(.115,1.04),(.105,1.04)],black,(RX-.55,Y-.17,TOP),30)
    part('range')
    # ---- on the range: cocoa pot, kettle
    px_,py_=RX+.46,yc-.04;cop=pbr('hammer','rusty_metal_02',1.,'#b06a3c',.4,.0,.0,grime=.4,var=.2,Metallic=.9).m;cop=G.copper
    R=.205;hh=.27;lathe([(0,0),(R*.94,0),(R,.02),(R,hh),(R+.014,hh+.006),(R+.014,hh+.016),(R-.008,hh+.012),(R-.012,hh-.05),(0,hh-.05)],cop,(px_,py_,TOP+.004),64);[tube([(px_+s*R,py_,TOP+.20),(px_+s*(R+.065),py_-.01,TOP+.215),(px_+s*(R+.065),py_-.01,TOP+.165),(px_+s*R,py_,TOP+.155)],.012,brass) for s in(-1,1)];coc=M('cocoa','#2c140a',.12);coc.bump(coc.noise(coc.co(),14,4),.3,.01);lathe([(0,0),(R-.012,0)],coc.m,(px_,py_,TOP+hh-.03),48)
    e=model('wooden_spoon',(0,0,0),0,1.25);bpy.context.view_layer.update();e.rotation_euler=(math.radians(28),math.radians(24),0);e.location=(px_+.02,py_+.02,TOP+.12)
    if 'pot' in done:
        for a in(-155,-122,-90,-58,-25): ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a));q=V(px_+ca*(R+.018),py_+sa*(R+.018),TOP+hh);o=V(-ca,-sa,0);tube([q+V(0,0,-.20),q+V(0,0,.05),q+o*.012+V(0,0,.085),q+o*.045+V(0,0,.10),q+o*.078+V(0,0,.085),q+o*.085+V(0,0,.05)],.0135,G.cane)
        mm=M('marsh','#f4ebe0',.7,Subsurface_Weight=.4,Subsurface_Scale=.03).m
        for i in range(16): a=rng.uniform(0,6.28);r=rng.uniform(0,.15);box((px_+r*math.cos(a),py_+r*math.sin(a),TOP+hh-.02+rng.uniform(0,.05)),(.026,.024,.020),mm,.008,tuple(rng.uniform(-40,40,3)))
    kx,ky=RX-.02,yc-.05;K=.155;lathe([(0,0),(K*.98,0),(K*1.06,.02),(K*1.05,.07),(K*.86,.15),(K*.55,.195),(K*.50,.205),(0,.21)],cop,(kx,ky,TOP+.004),56);lathe([(0,0),(K*.50,0),(K*.46,.018),(.02,.030),(.014,.045),(.024,.058),(.014,.072),(0,.075)],brass,(kx,ky,TOP+.205),30);tube([(kx-K*.85,ky-.02,TOP+.09),(kx-K*1.35,ky-.03,TOP+.13),(kx-K*1.62,ky-.035,TOP+.205),(kx-K*1.85,ky-.04,TOP+.22)],[.036,.028,.021,.017],cop);tube([(kx-K*.75,ky,TOP+.14),(kx-K*.80,ky,TOP+.30),(kx,ky,TOP+.375),(kx+K*.80,ky,TOP+.30),(kx+K*.75,ky,TOP+.14)],.011,brass);tube([(kx-K*.38,ky,TOP+.366),(kx,ky,TOP+.377),(kx+K*.38,ky,TOP+.366)],.019,pbr('hnd','wood_table_worn',.4,'#7a4a26',.2,.6,.004).m)
    if 'kettle' in done:
        w=whistle((kx-K*1.98,ky-.045,TOP+.265),.15);w.rotation_euler=(0,math.radians(-38),0);ribbon_bow(V(kx-K*1.80,ky-.075,TOP+.215),.075);ribbon_bow(V(kx,ky-.03,TOP+.385),.085)
    model('ceramic_pot',(RX-.50,yc-.03,TOP+.004),30,.72)
    # shelf over the range: garland, plates, candles, jars
    zt=1.885;ys=FY-.07;P=[(RX-BW-.06+(2*BW+.12)*t,FY-.225,1.80-.10*math.sin((t*3%1.0000001)*math.pi)+.012*math.sin(i*1.3)) for i,t in enumerate(np.linspace(0,1,64))];garland(P,dens);candle(RX-.88,ys,zt,.17);candle(RX-.72,ys-.03,zt,.10,.034);candle(RX+.90,ys,zt,.20,.026);e=model('wall_clock',(0,0,0)) if 0 else None
    for i,x_ in enumerate((-.44,-.20,.04)): jar((RX+x_,ys+.01,zt),.075,.165,('#6b3a1e','#cdb98f','#7a2a1c')[i],('COCOA','FLOUR','CLOVES')[i])
    model('jug_01',(RX+.32,ys,zt),150,.55);model('tea_set_01',(RX+.60,ys,zt),0,.9,pick='tea_pot') if 0 else None;model('brass_goblets',(RX+.62,ys,zt),0,.85)
    tube([(RX-.62,FY-.05,2.66),(RX+.62,FY-.05,2.66)],.012,iron);[tube([(RX+s*.60,FY,2.66),(RX+s*.60,FY-.05,2.66)],.010,iron) for s in(-1,1)]
    for x_,nme,sc,ro,dz in((-.44,'brass_pan_01',1.12,(90,0,0),0),(-.10,'brass_pan_01',.95,(90,0,0),0),(.20,'brass_pan_01',.80,(90,0,0),0)): e=model(nme,(0,0,0),0,sc);bpy.context.view_layer.update();q=np.array([o.matrix_world@Vector(c) for o in e.children for c in o.bound_box]);e.rotation_euler=[math.radians(a) for a in ro];bpy.context.view_layer.update();q=np.array([o.matrix_world@Vector(c) for o in e.children for c in o.bound_box]);e.location=V(RX+x_,FY-.075,2.65)-V((q[:,0].min()+q[:,0].max())/2,q[:,1].mean(),q[:,2].max())
    mould((RX+.52,FY-.07,2.53),.115);tube([(RX+.52,FY-.05,2.66),(RX+.52,FY-.07,2.64)],.006,iron)
    part('stove things')
    # ---- cuckoo clock
    cuckoo((1.62,Y-.10,2.12),'clock' in done);part('clock')
    # ---- dresser with crockery
    dr=model('painted_wooden_cabinet_02',(0,0,0),0,1.);w,d,h=dr['size'];S=1.98/h;dr.scale=(S*1.12,S,S);DX=2.20;dr.location=(DX,Y-.05-d*S/2,0);G.dr=(w*S*1.12,d*S,1.98);yb=Y-.13
    for i,z in enumerate((1.217,1.456,1.687)):
        if i==1: [pl((DX-.26+.17*k,yb+.02,z+.092),.092,('#3d6c70','#9c2f24')[k%2],(80,0,0)) for k in range(4)]
        elif i==0: [jar((DX-.25+.165*k,yb-.02,z),.058,.135,('#5a2f1a','#6d7a3c','#8a5a22','#7a2a1c')[k],('TEA','SAGE','NUTS','JAM')[k]) for k in range(4)]
        else: [pl((DX-.27+.27*k,yb+.02,z+.075),.075,'#c08a34',(80,0,0)) for k in range(3)];many('ceramic_vase_01',[((DX-.135+.27*k,yb-.02,z),(0,0,40*k),.42) for k in range(2)])
    model('strawberry_chocolate_cake',(DX-.14,yb-.12,.905),20,.85);model('jug_01',(DX+.22,yb-.08,.905),-30,.8);e=model('wicker_basket_01',(DX-.12,Y-.24,1.985),8,.9);model('brass_pot_01',(DX+.24,Y-.24,1.985),0,.42)
    part('dresser')
    # ---- calendar
    cx,cz=3.02,1.62;hewn((cx,Y-.02,cz+.02),(.300,.014,.405),G.plank,.003,.03,None,.3);cm=imgmat('cal',calendar('calendar' in done),.8,(.55,.745),'XZ',(.5,.5));cm.tex.extension='EXTEND';cm.bump(cm.noise(cm.co(),9,4),.25,.01);v=[(-.275+.55*i/12,-.012-.018*(1-j/14)**2*math.sin(i/12*3.1+.4),-.3725+.745*j/14) for j in range(15) for i in range(13)];q=mesh('cal',v,[(j*13+i,j*13+i+1,(j+1)*13+i+1,(j+1)*13+i) for j in range(14) for i in range(12)],cm.m);q.location=(cx,Y-.040,cz);[ball((cx+s*.17,Y-.062,cz+.35),.016,brass) for s in(-1,1)]
    part('calendar')
    # ---- table under a long cloth
    TX,TY,tw_,td=2.42,.02,.92,.40;tablecloth(TX,TY,tw_,td,TZ,ging)
    ck=M('cookie','#a8682f',.85);cc=ck.co();ck.l(ck.ramp(ck.noise(cc,7,8,.7),[(.3,'#7a441a'),(.5,'#a9682e'),(.7,'#c98c4c')]),ck.b.inputs['Base Color']);ck.bump(ck.noise(cc,16,9,.75),.7,.02);ice=M('ice','#f6efe2',.35,Coat_Weight=.4,Subsurface_Weight=.3,Subsurface_Scale=.02).m;cols=[M('sw%d'%i,c,.15,Coat_Weight=.8).m for i,c in enumerate(('#b3231c','#1f7a5e','#d99a1e'))]
    rk=[hewn((0,0,0),(.60,.012,.018),G.plank,.002,.03,None,.3)];tilt=math.radians(-20);rack=group('rack',[hewn((0,.030,.17),(.61,.012,.185),G.plank,.003,.03,None,.2),hewn((0,-.030,-.006),(.62,.045,.014),G.plank,.003,.03,None,.3)],(TX-.10,TY+.05,TZ+.035));rack.rotation_euler=(tilt,0,math.radians(-2))
    for k in range(5): e=group('man',cookie_man('cookies' in done,(ck.m,ice,cols),k),(-.48+.24*k,-.012,.012),0,.325);e.parent=rack;e.rotation_euler=(0,math.radians(rng.uniform(-5,5)),0)
    part('cookies')
    bw=model('wooden_bowl_01',(TX+.62,TY-.10,TZ+.01),-20,.62);many('food_apple_01',[((TX+.62+x_,TY-.10+y_,TZ+z_),(rng.uniform(-25,25),rng.uniform(-25,25),rng.uniform(0,360)),1.15) for x_,y_,z_ in((-.07,-.02,.045),(.06,-.03,.045),(0,.06,.05),(0,-.01,.115))])
    rp=lathe([(0,-.26),(.012,-.255),(.018,-.23),(.012,-.19),(.032,-.18),(.034,-.17),(.034,.17),(.032,.18),(.012,.19),(.018,.23),(.012,.255),(0,.26)],pbr('pin','wood_table_worn',.5,'#c08d55',.2,.6,.004).m,(TX-.12,TY-.28,TZ+.042),32);rp.rotation_euler=(0,math.radians(90),math.radians(8));fl=M('flour','#efe6d3',1.).m
    n=3000;a=rng.random(n)*6.283;r=np.abs(rng.normal(0,.16,n));[None];pts=np.stack([TX-.18+r*1.9*np.cos(a),TY-.24+r*.55*np.sin(a),np.full(n,TZ+.012)],1);pts=pts[(np.abs(pts[:,0]-TX)<tw_-.02)&(np.abs(pts[:,1]-TY)<td-.02)];curvesP('flourd',pts[:,None]+rng.normal(0,.004,(len(pts),2,3))*V(1,1,.1),np.full((1,2),.0030),yarnmat('fly'),np.tile(L3('#f2e9d6'),(len(pts),1)));candle(TX-.80,TY-.06,TZ+.01,.15,.03)
    model('wooden_cutting_board',(TX+.22,TY-.22,TZ+.01),12,.42);many('croissant',[((TX+.20,TY-.23,TZ+.035),(0,0,20),1.05),((TX+.30,TY-.17,TZ+.035),(0,0,-50),1.0)])
    part('table')
    # ---- barrel, sacks, apples and milk by the left wall
    b=model('wine_barrel_01',(0,0,0),30,1.);w,d,h=b['size'];b.scale=(.86/w,.86/d,1.06/h);b.location=(-2.86,.10,0);part('barrel')
    he=pbr('hess','hessian_230',.35,'#a98c5e',.5,1.,.006,grime=.7,var=.4,ao=.08).m;sack((-2.28,.36,0),.86,he,-14,1);sack((-2.02,.62,0),.74,he,20,4);t=text('FLOUR',M('stamp','#4a2a1c',.95).m,.095,(0,0,0),0,.0008);t.location=(-2.32,.185,.27);t.rotation_euler=(math.radians(84),0,math.radians(-14));part('sacks')
    crate((-1.52,-.18),12,.27,.18,.20);many('food_apple_01',[((-1.52+x_,-.18+y_,.17+z_),tuple(rng.uniform(-60,60,3)),1.25) for x_,y_,z_ in [(rng.uniform(-.20,.20),rng.uniform(-.12,.12),.045*(i%2)+rng.uniform(0,.02)) for i in range(16)]]);part('crate')
    bk_=model('wicker_basket_02',(1.47,.70,0),20,1.);w,d,h=bk_['size'];s=.46/max(w,d);bk_.scale=(s,s,.34/h);bark=pbr('bark','pine_bark',.5,'#6a4b34',.2,1.2,.02).m;endm=M('lend','#b98a55',.9).m
    for i in range(9): a=i*.7;q=V(1.47+.10*math.cos(a)*(i>0),.70+.10*math.sin(a)*(i>0),.10);d_=unit(V(.35*math.cos(a),.2*math.sin(a),1.));L_=rng.uniform(.40,.56);r_=rng.uniform(.028,.042);tube([q,q+d_*L_],r_,bark);ball(tuple(q+d_*L_),r_*.93,endm).scale[2]*=.25
    part('basket')
    model('metal_jug',(-.98,.98,0),20,1.) ;e=model('wooden_broom',(0,0,0),0,1.);bpy.context.view_layer.update();G.broom=e['size'];bpy.data.objects.remove(e) if 0 else None;e.rotation_euler=(math.radians(-7),math.radians(4),math.radians(8));e.location=(-2.02,1.22,.02);e.scale=(.92,)*3
    many('yellow_onion',[((2.98+rng.normal(0,.035),-.0+.86+rng.normal(0,.02),2.62-.085*i),tuple(rng.uniform(-30,30,3)),1.05) for i in range(8)]) if 0 else None
    tufted(runner(),-.05,-.46,1.42,.40,int(300000*dens));part('floor things')
    # ---- hanging from the beams
    for x_,yy,L_ in((-2.98,.30,.40),(2.86,.45,.34)):
        lt=model('wooden_lantern_01',(x_,yy,H-L_-.42),25,1.);w,d,h=lt['size'];s=.42/h;lt.scale=(s,)*3;tube([(x_,yy,H-L_-.02),(x_,yy,H-.08)],.005,iron);candle(x_,yy,H-L_-.40,.11,.026,False,0);point((x_,yy-.12,H-L_-.25),11,'#ffb35c',.05)
    herb=attrhair('herb',.7,.6,1.,.25)
    for x_,yy,c in((-1.98,.55,'#6f7a4a'),(-1.78,.55,'#8a6a86'),(-1.58,.55,'#7a7f52'),(1.80,.45,'#6f7a4a'),(2.0,.45,'#8a5a3a')):
        n=int(2600*dens)+200;a=rng.random(n)*6.283;u=rng.random(n)**.6;t=np.linspace(0,1,5)[None,:,None];d=np.stack([np.cos(a)*u*.32,np.sin(a)*u*.32,-np.ones(n)],1);P=V(x_,yy,H-.30)+d[:,None]*t*rng.uniform(.20,.42,(n,1,1))+rng.normal(0,.006,(n,5,3));curvesP('herb',P,.0024*np.array([[.7,.6,.9,1.3,.5]]),herb,L3(c)*rng.uniform(.5,1.4,(n,1)));rope([(x_+.018*math.cos(a),yy+.018*math.sin(a),H-.31) for a in np.linspace(0,6.283,10,endpoint=False)],.007,ym,'#a98a5a',2,1.);tube([(x_,yy,H-.31),(x_,yy,H-.09)],.004,iron)
    bulbs();web((X-.02,Y-.02,H-.16),-1,-1);part('trim');OPT['parts']=parts;return parts
def mould(c,r):
    """a fluted copper cake mould hung by its rim, seen from the front"""
    a=np.linspace(0,6.283,72,endpoint=False);pr=[(.0,.10),(.22,.10),(.30,.55),(.45,.72),(.70,.60),(.92,.15),(1.,0.),(1.06,.0)];v=[];n=len(a)
    for q,h in pr: k=1+.055*np.cos(a*12)*min(1,q*1.6);v.append(np.stack([c[0]+r*q*k*np.cos(a),np.full(n,c[1])-h*r*.55*(1+.05*np.cos(a*12)),c[2]+r*q*k*np.sin(a)],1))
    i=np.arange(n*len(pr)).reshape(len(pr),n);o=mesh('mould',np.concatenate(v),np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),G.copper);o.modifiers.new('s','SOLIDIFY').thickness=.003;return o
def plate(c,r,rim,rot=None):
    m=M('plate','#dccfb4',.14,Coat_Weight=.7);co=m.co();s=m.n('VectorMath',operation='LENGTH');z=m.n('VectorMath',operation='MULTIPLY');z.inputs[1].default_value=(1,1,0);m.l(co,z.inputs[0]);m.l(z.outputs[0],s.inputs[0]);k=m.n('Math',operation='MULTIPLY');k.inputs[1].default_value=1/r;m.l(s.outputs['Value'],k.inputs[0]);m.l(m.ramp(k.outputs[0],[(.60,'#dccfb4'),(.62,rim),(.66,rim),(.68,'#dccfb4'),(.88,'#dccfb4'),(.90,rim)]),m.b.inputs['Base Color'])
    q=lathe([(0,.004),(r*.55,.004),(r*.62,.010),(r*.97,.030),(r,.030),(r*.98,.022),(r*.62,.0),(0,-.002)],m.m,c,44);q.rotation_euler=[math.radians(a) for a in (rot or (0,0,0))];return q
def jar(c,r,h,col,label):
    m=M('jar','#cfc2a4',.2,Coat_Weight=.6);m.l(m.ramp(m.noise(m.co(),6,7,.7),[(.35,'#b7a783'),(.6,'#d6c9ab')]),m.b.inputs['Base Color']);lathe([(0,0),(r*.9,0),(r,.012),(r,h*.80),(r*.86,h*.90),(r*.86,h*.93),(0,h*.93)],m.m,c,44);lathe([(0,0),(r*.92,0),(r*.92,.016),(r*.3,.030),(r*.22,.04),(r*.28,.056),(0,.062)],pbr('lid','wood_table_worn',.4,'#8a5a30',.2,.6,.004).m,(c[0],c[1],c[2]+h*.93),32);t=text(label,M('jl',col,.8).m,r*.42,(c[0],c[1]-r-.002,c[2]+h*.42),0,.0008);return t
def crate(xy,rz,w,d,h):
    wd=pbr('crate','raw_plank_wall',1.2,'#7d5733',.2,1.4,.015,grime=.8,var=.6,wear=.5,wearcol='#c39a63',vary=1.).m;n=2;t=h/n/2;o=[hewn((s*w,0,t+2*t*k+.004*k),(.010,d,t-.004),wd,.003,.02,None,.3) for s in(-1,1) for k in range(n)]+[hewn((0,s*(d+.005),t+2*t*k+.004*k),(w+.01,.010,t-.004),wd,.003,.02,None,.3) for s in(-1,1) for k in range(n)]+[hewn((sx*(w-.02),sy*(d-.015),h/2),(.016,.016,h/2),wd,.002,.02,None,.3) for sx in(-1,1) for sy in(-1,1)]+[hewn((0,0,.02),(w,d,.008),wd,.002)];return group('crate',o,(*xy,0),rz)
def tablecloth(cx,cy,w,d,z,mat):
    """cloth over a table, hanging to the floor in soft folds"""
    r=.05;N=520;t=np.linspace(0,1,N,endpoint=False);per=[];
    pts=[(-w+r,-d),(w-r,-d),(w,-d+r),(w,d-r),(w-r,d),(-w+r,d),(-w,d-r),(-w,-d+r)];p=np.array(pts+[pts[0]],float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];S=t*L[-1];C=np.stack([np.interp(S,L,p[:,k]) for k in(0,1)],1)
    for _ in range(12): C=(np.roll(C,1,0)+C*2+np.roll(C,-1,0))/4
    T=np.roll(C,-1,0)-np.roll(C,1,0);nr=np.stack([T[:,1],-T[:,0]],1);nr/=np.linalg.norm(nr,axis=1,keepdims=True);f=np.sin(S*13+1.4*np.sin(S*2.1))*.6+.4*np.sin(S*7.3+1);f=np.sign(f)*np.abs(f)**.8;J=44;V_=[]
    V_.append(np.tile([[0,0,z+.008]],(N,1)));[V_.append(np.c_[C*k,np.full(N,z+.008)+.0015*np.sin(C[:,0]*k*17)*np.sin(C[:,1]*k*23)]) for k in np.linspace(.1,1,12)]
    for j in range(1,J+1): u=j/J;off=.012*min(1,u*8)+.020*u+.045*u**.7*f*(.4+.6*u);V_.append(np.c_[C+nr*off[:,None],np.full(N,z+.006-(z-.012)*u)+.010*f*(u>.98)])
    P=np.concatenate(V_)+V(cx,cy,0);M_=len(V_);i=np.arange(N*M_).reshape(M_,N);q=mesh('tablecloth',P,np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),mat);q.modifiers.new('s','SOLIDIFY').thickness=.004;return q
def cuckoo(c,open_):
    w1=pbr('ckw','wood_table_worn',.7,'#6b4024',.2,.9,.006,grime=.8,var=.5,wear=.6,wearcol='#b58350',vary=1.).m;w2=pbr('ckd','wood_table_worn',.7,'#3f2415',.2,.9,.006,grime=.7,var=.5,wear=.5,wearcol='#a8774a',vary=1.).m;o=[];gr=M('leaf','#3f5a34',.7).m
    f=[(-.20,-.24),(.20,-.24),(.20,.12),(0,.33),(-.20,.12)];v=[(x,y,z) for y in(-.08,.09) for x,z in f];b=mesh('ckh',v,[(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],w1,False);b.modifiers.new('b','BEVEL').width=.008;o.append(b)
    for s in(-1,1): q=hewn((s*.125,-.02,.265),(.20,.15,.018),w2,.004,.02,(0,s*46,0),.3);o.append(q);[o.append(hewn((s*(.035+.058*k),-.115,.345-.058*k),(.030,.016,.022),w1,.002,.015,(0,s*46,0),.4)) for k in range(4)]
    o.append(hewn((0,-.03,-.255),(.235,.13,.020),w2,.004,.02,None,.3));fc=M('dial','#e2d3ac',.5).m;d=lathe([(0,.0),(.112,.0),(.118,.006),(.118,.012),(0,.012)],w2,(0,0,0),48);d.rotation_euler=(math.radians(90),0,0);d.location=(0,-.075,-.075);o.append(d);d=lathe([(0,.0),(.104,.0),(.104,.004),(0,.004)],fc,(0,0,0),48);d.rotation_euler=(math.radians(90),0,0);d.location=(0,-.088,-.075);o.append(d);dkm=M('num','#2a1a10',.7).m
    for i,t in enumerate(('XII','III','VI','IX')): a=i*math.pi/2;o.append(text(t,dkm,.036,(.078*math.sin(a),-.0935,-.075+.078*math.cos(a)),0,.0008))
    for a,L in((52,.052),(-62,.078)): s,c_=math.sin(math.radians(a)),math.cos(math.radians(a));o.append(tube([(0,-.098,-.075),(s*L,-.098,-.075+c_*L)],.004,dkm))
    o.append(box((0,-.078,.135),(.062,.006,.066),M('ckhole','#0a0604',.9).m,0))
    for s in(-1,1):
        q=hewn((0,0,0),(.030,.006,.062),w2,.001,.015,None,.3);g=group('cd',[q],(s*.064,-.088,.135));q.location=(-s*.030,0,0);g.rotation_euler=(0,0,math.radians(s*(118 if open_ else 0)));o.append(g)
    # carved fir twigs around the eaves, chains, cone weights, pendulum
    for s in(-1,1):
        for k in range(5): q=sculpt('lf',lambda p:ell(p,(0,0,0),(.050,.010,.020)),(-.06,-.02,-.03),(.06,.02,.03),.006,gr);q.location=(s*(.185+.012*(k%2)),-.125,.10-.065*k);q.rotation_euler=(0,math.radians(s*(35 if k%2 else -35)),0);o.append(q)
    for x,L in((-.07,.42),(.07,.56)):
        o+=rope([(x,-.03,-.26),(x,-.03,-.26-L)],.0045,G.mats['yarn'],'#a98a3a',2,2.,False,0,60);q=pinecone((x,-.03,-.27-L),.115,180,rng.uniform(0,90));o.append(q)
    o+=[tube([(0,.0,-.26),(.045,.0,-.52)],.005,G.brass),lathe([(0,0),(.042,0),(.046,.005),(.042,.010),(0,.010)],G.brass,(0,0,0),32)];o[-1].rotation_euler=(math.radians(90),0,0);o[-1].location=(.050,.0,-.55)
    e=group('cuckoo',o,c,0,1.12)
    if open_: r=robin((0,-.155,.070),.150);r.parent=e;q=box((0,-.13,.066),(.020,.075,.006),w2,.002);q.parent=e
    return e
CAM=dict(cam=(0,-9.6,1.95),to=(0,0,1.60),lens=46);LIT=1.6
# what each prank changes, in stage pixels, and the furniture the elf can hide behind
PATCHES=dict(kettle=(745,462,889,612),pot=(889,462,1022,606),clock=(1045,240,1165,420),calendar=(1288,350,1422,520),cookies=(1140,526,1432,628),pantry=(205,325,412,760));MASKS=dict(barrel=('barrel','sacks'),table=('cookies','table'))
def build(lit,done): OPT.update(lit=lit,done=done);kitchen(1.)
def light():
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#2b335a');b.inputs[1].default_value=.45
    area((-1.42,2.4,2.7),(-.9,-.7,.5),.7,330,'#86adff');area((-3.0,-4.4,3.1),(-.6,-.4,.9),.9,235,'#ffd6a8');area((3.9,-3.4,2.0),(1.2,-.3,1.0),1.0,110,'#ffb27c');area((.0,.45,2.95),(0,-.9,1.1),1.,46,'#ffc188');area((1.75,-2.6,2.95),(1.6,1.6,2.0),.6,46,'#ffd9ac');area((-.2,-3.8,2.9),(.3,1.4,1.7),.7,34,'#ffe2c0')
if __name__=='__main__':
    import time
    w,h,spp,dens,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5];OPT['done']=sys.argv[6].split(',') if len(sys.argv)>6 else ();bd=[[float(x) for x in q.split(',')] for q in sys.argv[7].split('/')] if len(sys.argv)>7 else [None];t=time.time();clear();kitchen(dens);light()
    setup(w,h,spp,(0,-9.6,1.95),(0,0,1.60),46,out);s=bpy.context.scene;s.cycles.use_light_tree=True;s.view_settings.exposure=.28;print('built',round(time.time()-t),{k:[round(x,2) for x in v] if not isinstance(v,(int,float)) else v for k,v in dict(dresser=G.dr,broom=G.broom).items()},flush=True);r=s.render
    for i,b in enumerate(bd):
        if b: r.use_border=r.use_crop_to_border=True;r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=b;r.filepath=out.replace('.png',f'_{i}.png')
        bpy.ops.render.render(write_still=True);print('done',i,round(time.time()-t),flush=True)
