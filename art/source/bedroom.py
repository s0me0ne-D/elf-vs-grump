"""The bedroom under the roof: a big bed with a patchwork quilt, a wardrobe with an owl on top, a toy chest, the moon in the window."""
import sys,os,math
from kit import *
from kitchen import ribbon_bow,robin
from PIL import ImageFont
OPT=dict(lit=1,done=());CAM=dict(cam=(0,-9.6,1.95),to=(0,0,1.60),lens=46);LIT=1.6
FONT=lambda n,s:ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),n+'.ttf'),s)
LINE=[(-2.45,3.04),(-.85,3.08),(.85,3.08),(2.45,3.04)]
X,Y,H=3.4,1.6,3.25;BX,BY,BZ=1.30,.72,.66   # middle and top of the bed
def patchwork(nx=15,ny=11,S=128):
    """a quilt of scanned fabrics in the colours of the house"""
    r=np.random.default_rng(12);src=[np.asarray(Image.open(bpy.path.abspath(teximg(t,'diff').filepath)).convert('L').resize((1024,1024)),np.float32)/255 for t in('gingham_check','floral_jacquard','quatrefoil_jacquard_fabric','jersey_melange','rough_linen')];src=[(s-s.mean())/(s.std()+.02) for s in src];cols=('#8e2a2c','#23443f','#b9852f','#cdbd98','#5a3a63','#2f5b66','#a5552f');A=np.zeros((ny*S,nx*S,3),np.float32);last=[]
    for j in range(ny):
        row=[]
        for i in range(nx):
            k=r.integers(len(cols))
            while (row and row[-1]==k) or (last and last[i]==k): k=r.integers(len(cols))
            row.append(k);s=src[r.integers(len(src))];x,y=r.integers(0,1024-S,2);t=s[y:y+S,x:x+S];c=np.array([int(cols[k][q:q+2],16) for q in(1,3,5)])/255;A[j*S:(j+1)*S,i*S:(i+1)*S]=np.clip(c*(1+.22*t[...,None]),0,1)
        last=row
    im=Image.fromarray((A*255).astype(np.uint8));d=ImageDraw.Draw(im)
    for j in range(ny+1): [d.line((x,j*S+o,x+9,j*S+o),fill='#e2d2ac',width=2) for o in(-9,9) for x in range(0,nx*S,17)]
    for i in range(nx+1): [d.line((i*S+o,y,i*S+o,y+9),fill='#e2d2ac',width=2) for o in(-9,9) for y in range(0,ny*S,17)]
    return np.asarray(im,np.float32)/255
def starrug(W=1400,Hh=460):
    im=Image.new('RGB',(W,Hh),'#2b3a56');d=ImageDraw.Draw(im);r=np.random.default_rng(2)
    for a,c in((0,'#8e2a2c'),(34,'#cdb98c'),(48,'#2b3a56')): d.rectangle((a,a,W-a-1,Hh-a-1),fill=c)
    star=lambda x,y,R,c,n=5,q=.45: d.polygon([(x+(R if k%2==0 else R*q)*math.sin(k*math.pi/n),y-(R if k%2==0 else R*q)*math.cos(k*math.pi/n)) for k in range(2*n)],fill=c)
    star(W/2,Hh/2,150,'#c9983a',8,.5);star(W/2,Hh/2,92,'#8e2a2c',8,.5);star(W/2,Hh/2,40,'#d8c49a',8,.5)
    for x in(290,W-290): star(x,Hh/2,104,'#cdb98c',8,.5);star(x,Hh/2,58,'#2f5b66',8,.5)
    for i in range(26): x=r.uniform(80,W-80);y=r.uniform(80,Hh-80);abs(x-W/2)>170 and min(abs(x-290),abs(x-W+290))>125 and star(x,y,r.uniform(13,24),('#c9983a','#cdb98c')[i%2])
    return np.asarray(im,float)/255
def smile(W=420,Hh=640):
    """what the elf paints on the mirror"""
    im=Image.new('L',(W,Hh),0);d=ImageDraw.Draw(im)
    [d.ellipse((W/2+s*76-24,214,W/2+s*76+24,270),fill=255) for s in(-1,1)];d.arc((W/2-128,190,W/2+128,404),22,158,fill=255,width=20);[d.arc((W/2+s*76-46,150,W/2+s*76+46,216),200,340,fill=255,width=13) for s in(-1,1)]
    d.polygon([(W/2-118,140),(W/2+118,140),(W/2+70,26),(W/2+150,60)],outline=255,width=12);d.ellipse((W/2+134,42,W/2+180,88),fill=255);d.text((W/2,470),'HO HO',font=FONT('underdog',118),fill=255,anchor='mm');d.text((W/2,560),'hello, you!',font=FONT('underdog',62),fill=255,anchor='mm')
    a=np.asarray(im,np.float32)/255;r=np.random.default_rng(1).random((Hh//4,W//4));n=np.asarray(Image.fromarray((r*255).astype(np.uint8)).resize((W,Hh),Image.BICUBIC),np.float32)/255;return np.repeat((a*np.clip(.55+n,0,1))[...,None],3,2)
def jumper(W=700,Hh=620):
    """front of a very festive jumper"""
    im=Image.new('RGB',(W,Hh),'#9c2320');d=ImageDraw.Draw(im);c='#ecdfc4';g='#1f5a48'
    for y,k in((150,g),(166,c),(430,c),(446,g)): d.rectangle((0,y,W,y+12),fill=k)
    for x in range(12,W,44): [d.rectangle((x+a*7,190+b*7,x+a*7+6,190+b*7+6),fill=c) for a,b in((2,0),(1,1),(3,1),(0,2),(4,2),(1,3),(3,3),(2,4))];[d.rectangle((x+a*7,396+b*7,x+a*7+6,396+b*7+6),fill=c) for a,b in((2,0),(1,1),(3,1),(2,2))]
    x,y=W/2,310;d.ellipse((x-34,y-34,x+34,y+44),fill='#7a4a28');d.ellipse((x-15,y+14,x+15,y+44),fill='#e03a2a')
    for s in(-1,1): d.ellipse((x+s*16-6,y-14,x+s*16+6,y-2),fill='#1a100a');d.line((x+s*20,y-26,x+s*52,y-74,x+s*38,y-88),fill='#d9a24a',width=8);d.line((x+s*44,y-62,x+s*70,y-78),fill='#d9a24a',width=8)
    a=np.asarray(im,np.float32)/255;yy,xx=np.mgrid[0:Hh,0:W];v=.80+.20*np.abs(np.sin(xx*math.pi/9))*np.abs(np.sin((yy+4*np.abs((xx%18)-9)/9)*math.pi/8));return a*v[...,None].astype(np.float32)
def teddy(c,s,rz=0):
    o=[];fm=attrhair('ted',.7,.6,1.,.2);b=sculpt('tb',lambda p:np.minimum(np.minimum(su(ell(p,(0,0,.30),(.21,.18,.24)),ell(p,(0,-.02,.66),(.19,.17,.17)),.05),np.minimum(ell(p,(-.15,0,.82),(.07,.045,.07)),ell(p,(.15,0,.82),(.07,.045,.07)))),np.minimum(np.minimum(cap(p,(-.17,-.03,.45),(-.34,-.14,.34),.07,.075),cap(p,(.17,-.03,.45),(.34,-.14,.34),.07,.075)),np.minimum(cap(p,(-.10,-.08,.12),(-.17,-.34,.08),.095,.10),cap(p,(.10,-.08,.12),(.17,-.34,.08),.095,.10)))),(-.46,-.48,-.06),(.46,.24,.94),.018,M('tm','#7a4d26',.95).m)
    o.append(b);col=lambda p,n:np.where((np.linalg.norm(p-V(0,-.17,.61),axis=1)<.105)[:,None],L3('#c9a06a'),L3('#8a5a2e'))*rng.uniform(.7,1.2,(len(p),1));o.append(fur2('tf',b,26000,.040,.0026,fm,col,None,.7,.5,.6,16,.05,.12,.5,6,.02));eye=M('te','#0a0706',.05,Coat_Weight=1.).m
    o+=[ball((q*.075,-.165,.70),.020,eye) for q in(-1,1)]+[ball((0,-.215,.645),.028,eye)];o+=ribbon_bow(V(0,-.19,.48),.13)
    fel=pbr('hfel','knitted_fleece',.2,'#a3211c',.8,1.,.004,sheen=.4).m;w=M('br','#efe6d6',.95).m;o.append(sculpt('hh',lambda p:chain(p,[(0,0,.80),(.02,.02,.93),(.10,.04,1.02),(.21,.01,.96)],[.115,.08,.048,.026],.03),(-.2,-.25,.7),(.32,.25,1.12),.014,fel));o+=[ball((.225,.01,.93),.042,w),lathe([(.120,-.026),(.140,0),(.120,.026),(.095,0),(.120,-.026)],w,(0,0,.795),32)];return group('teddy',o,c,rz,s)
def owl(c,s,awake):
    """asleep it is a ball of feathers; awake it is mostly eyes"""
    o=[];fm=attrhair('ow',.6,.6,1.,.22);b=sculpt('ob',lambda p:su(ell(p,(0,0,.34),(.25,.23,.33)),ell(p,(0,-.02,.62),(.225,.20,.19)),.06),(-.34,-.34,-.04),(.34,.34,.9),.02,M('om','#6a5038',.95).m);o.append(b);dk,lt,cr=L3('#5a4330'),L3('#8d7252'),L3('#d8c6a2')
    def col(p,n): k=(-p[:,1]>.10)&(p[:,2]<.50);sp=(np.sin(p[:,0]*46)*np.sin(p[:,2]*52)>.35)[:,None];face=(np.minimum(np.hypot(p[:,0]-.09,p[:,2]-.64),np.hypot(p[:,0]+.09,p[:,2]-.64))<.105)&(p[:,1]<0);return np.where(face[:,None],cr,np.where(k[:,None],np.where(sp,dk,cr),np.where(sp,lt,dk)))*rng.uniform(.75,1.15,(len(p),1))
    o.append(fur2('of',b,16000,.050,.0036,fm,col,None,1.3,.2,.55,14,.02,.05,.35,5,.01));w=M('ow2','#4f3b29',.95).m;o+=[sculpt('w',lambda p,q=q:ell(p,(q*.235,.03,.36),(.05,.16,.24),rotm('X',10)),(-.35,-.25,.05),(.35,.35,.68),.02,w) for q in(-1,1)];o+=[sculpt('tuft',lambda p,q=q:cap(p,(q*.13,0,.74),(q*.21,-.02,.90),.045,.012),(-.3,-.1,.68),(.3,.1,.94),.012,w) for q in(-1,1)]
    bk=M('obk','#c98a2c',.4).m;q=lathe([(.001,0),(.030,0),(.001,.075)],bk,(0,-.215,.60),16);q.rotation_euler=(math.radians(150),0,0);o.append(q)
    if awake:
        y=M('oe','#f0a81e',.08,Coat_Weight=1.);y.b.inputs['Emission Color'].default_value=lin('#ffb020');y.b.inputs['Emission Strength'].default_value=.7;d=M('op','#0a0706',.05,Coat_Weight=1.).m;o+=[ball((q*.09,-.195,.645),(.066,.030,.066),y.m) for q in(-1,1)]+[ball((q*.09,-.222,.645),(.034,.014,.034),d) for q in(-1,1)]
    else: d=M('ol','#2a1c12',.7).m;o+=[tube([(q*.09+.05*math.cos(a),-.222+.012*abs(math.cos(a)),.655-.028*math.sin(a)) for a in np.linspace(0,math.pi,9)],.0075,d) for q in(-1,1)]
    return group('owl',o,c,0,s)
def tartan(a,b):
    m=M('tartan',a,.95,Sheen_Weight=.5);k=m.co();w=[m.n('TexWave',Scale=6.,bands_direction=d) for d in('X','Y')];[m.l(k,q.inputs[0]) for q in w];x=mix(m,.55,a,b,fac=m.ramp(w[0].outputs[1],[(.80,0.),(.84,.8)]));m.l(mix(m,.5,x,b,fac=m.ramp(w[1].outputs[1],[(.80,0.),(.84,.7)])),m.b.inputs['Base Color']);m.bump(m.noise(k,120,5),.5,.003);return m.m
def shoe(c,rz,elfish):
    if elfish:
        m=pbr('es','velour_velvet',.3,'#1f6a4c',.7,.9,.005,sheen=.4).m;f=lambda p:np.maximum(chain(p,[(0,.10,.075),(0,-.03,.052),(0,-.16,.045),(0,-.26,.060),(0,-.325,.115),(0,-.31,.185),(0,-.26,.19)],[.070,.058,.046,.030,.020,.015,.013],.03),-ell(p,(0,.10,.16),(.050,.070,.09)));o=[sculpt('es',f,(-.12,-.40,-.03),(.12,.22,.26),.011,m),*bell((0,-.245,.17),.030,G.brass,M('dk','#120a05',.6).m)];cf=M('cf','#ecdfc4',.95).m;o.append(lathe([(.062,-.02),(.080,0),(.062,.02),(.05,0),(.062,-.02)],cf,(0,.10,.125),28))
    else: m=tartan('#6a3350','#c9b48c');f=lambda p:np.maximum(su(ell(p,(0,-.09,.045),(.082,.145,.075)),ell(p,(0,.08,.02),(.076,.13,.035)),.03),-ell(p,(0,.09,.115),(.060,.14,.090)));cf=M('slf','#d9cbb0',.95,Sheen_Weight=.5).m;o=[sculpt('sl',f,(-.12,-.28,-.03),(.12,.24,.16),.010,m),tube([(-.066,.03,.055),(-.052,-.045,.098),(0,-.070,.115),(.052,-.045,.098),(.066,.03,.055)],.017,cf),sculpt('ins',lambda p:ell(p,(0,.09,.045),(.058,.115,.012)),(-.1,-.1,0),(.1,.24,.1),.010,cf)]
    return group('shoe',o,c,rz,1.15)
def bedroom(dens=1.):
    materials(OPT['lit']);done=OPT['done'];parts={};seen=[set()]
    def part(n): new=set(bpy.data.objects)-seen[0];seen[0]=set(bpy.data.objects);parts[n]=[o.name for o in new]
    dk,iron,brass,ym=G.dk,G.iron,G.brass,G.ym;pan=pbr('bpan','distressed_painted_planks',1.5,'#4e6076',.6,1.1,.012,grime=.8,var=.45,wear=.7,wearcol='#a8875c',vary=1.).m
    floor('old_wooden_floor_02',2.0,'#6e4a30',.014,X,Y,desat=.3,var=.5);wp=pbr('wpb','quatrefoil_jacquard_fabric',.62,'#5a6888',.6,.5,.003,grime=.6,var=.3,ao=.25).m;plb=plaster('slope','#c9b795','#a58c64','#7a4a34',.71)
    hewn((0,-1.76,-.12),(X+.2,.06,.13),G.beam,.012,.05);hewn((0,-1.72,H+.22),(X+.25,.07,.09),G.beam,.014,.06)
    # ---- walls; the roof comes down on both sides
    for sg in(-1,1): mesh('cavity',[(sg*(X+.5),-1.66,1.28),(sg*2.28,-1.66,3.28),(sg*2.28,-1.66,4.2),(sg*(X+.5),-1.66,4.2)],[(0,1,2,3)],G.ceil,False)
    WX,WZ,WW,WH=-.10,1.98,.46,.60;vs=[];fs=[];SX,SZ=2.30,1.95
    for a,b,z0,z1 in((-X,WX-WW,0,H+.2),(WX+WW,X,0,H+.2),(WX-WW,WX+WW,0,WZ-WH),(WX-WW,WX+WW,WZ+WH,H+.2)): n=len(vs);vs+=[(a,Y,z0),(b,Y,z0),(b,Y,z1),(a,Y,z1)];fs.append((n,n+1,n+2,n+3))
    mesh('wall',vs,fs,wp,False)
    for sg in(-1,1):
        mesh('side',[(sg*X,Y,0),(sg*X,-1.7,0),(sg*X,-1.7,SZ+.02),(sg*X,Y,SZ+.02)],[(0,1,2,3)],wp,False);boards('y',-1.7,Y,sg*X,sg,.92,pan);mesh('slope',[(sg*X,Y,SZ),(sg*X,-1.75,SZ),(sg*SX,-1.75,H+.05),(sg*SX,Y,H+.05)],[(0,1,2,3)],plb,False)
        for z,h,d in((.94,.035,.05),(.065,.07,.035)): hewn((sg*(X-d),-.05,z),(d,1.65,h),dk,.005,.04)
        L=math.hypot(X-SX,H-SZ)/2;a=math.degrees(math.atan2(H-SZ,X-SX))
        for y in(1.50,.45,-.60,-1.62): hewn((sg*(X+SX)/2-sg*.04,y,(H+SZ)/2-.04),(L+.10,.075,.075),G.beam,.012,.05,(0,sg*a,0))
        hewn((sg*(X-.06),-.05,SZ),(.07,1.65,.07),G.beamy,.012,.05);hewn((sg*SX,-.05,H-.02),(.085,1.65,.085),G.beamy,.012,.05)
    for x in(-.78,.78): hewn((x,0,H+.02),(.11,1.65,.12),G.beamy,.018,.05)
    mesh('ceil',[(-SX-.1,-1.75,H+.12),(SX+.1,-1.75,H+.12),(SX+.1,Y,H+.12),(-SX-.1,Y,H+.12)],[(0,1,2,3)],G.ceil,False);hewn((0,Y-.07,H-.07),(SX,.07,.08),G.beam,.014,.05);boards('x',-X,X,Y,1,.92,pan)
    for z,h,d in((.94,.035,.055),(.065,.07,.035)): hewn((0,Y-d,z),(X,d,h),dk,.005,.04)
    window(WX,Y,WZ,WW,WH,dk);vel=pbr('cur','velour_velvet',.6,'#6a2338',.6,.6,.004,grime=.5,sheen=.4).m;tube([(WX-.80,Y-.16,WZ+WH+.10),(WX+.80,Y-.16,WZ+WH+.10)],.016,brass);[ball((WX+s*.82,Y-.16,WZ+WH+.10),.032,brass) for s in(-1,1)]
    for sg in(-1,1): a,b=WX+sg*(WW+.24),WX+sg*(WW-.04);cloth(min(a,b),max(a,b),.98,WZ+WH+.09,Y-.15,vel,4,.036,0.,3+sg)
    part('walls')
    if 'window' in done:
        pw=M('paper','#f4efe4',.9).m;P=[(WX-WW-.02+(2*WW+.04)*t,Y-.115,WZ+WH-.02-.10*math.sin(t*math.pi)) for t in np.linspace(0,1,12)];tube(P,.004,ym)
        for i,(t,dz,R) in enumerate(((.10,.14,.105),(.30,.36,.125),(.50,.17,.115),(.70,.44,.120),(.90,.18,.105),(.50,.62,.120),(.12,.70,.095),(.88,.72,.095))):
            c=V(WX-WW+2*WW*t,Y-.125,WZ+WH-.03-dz);tube([c+V(0,0,dz-.05),c],.002,ym)
            for q in range(6):
                a=q*math.pi/3+i*.3;u=V(math.cos(a),0,math.sin(a));tube([c,c+u*R],.0075,pw)
                for f,l in((.45,.34),(.72,.24)):
                    for w in(-.95,.95): tube([c+u*R*f,c+u*R*f+V(math.cos(a+w),0,math.sin(a+w))*R*l],.006,pw)
    part('window')
    # ---- wardrobe with the owl
    cb=model('vintage_cabinet_01',(0,0,0),0,1.);w,d,h=cb['size'];S=2.02/h;CX=-1.72;cb.scale=(S*1.0,S,S);cb.location=(CX,Y-.05-d*S/2,0);CF=Y-.05-d*S;part('wardrobe')
    if 'jumper' in done:
        jm=imgmat('jump',jumper(),.95,(1.10,.98),'XZ',(.5,.52),Sheen_Weight=.4);jm.tex.extension='EXTEND';jm.bump(jm.noise(jm.co(),60,5),.4,.004);f=lambda p:np.maximum(su(ell(p,(0,0,-.05),(.31,.075,.42)),np.minimum(cap(p,(-.20,0,.22),(-.42,-.02,-.22),.10,.075),cap(p,(.20,0,.22),(.42,-.02,-.22),.10,.075)),.06),-p[...,2]-.36);f2=lambda p:np.maximum(f(p),-ell(p,(0,-.03,.36),(.105,.12,.085)));q=sculpt('jump',f2,(-.56,-.14,-.44),(.56,.12,.44),.016,jm.m);cu=M('cuff','#1f5a48',.95).m;hg=[tube([(-.26,0,.24),(0,0,.36),(.26,0,.24)],.012,dk),tube([(0,0,.36),(0,-.01,.44),(.03,-.01,.47),(.0,-.01,.50),(-.03,-.01,.47)],.006,iron)];g=group('jumper',[q,*hg],(CX+.02,CF-.10,1.24),0,.94)
    part('jumper')
    owl((CX-.52,CF+.16,2.02),.56,'owl' in done);part('owl')
    hb=lambda c,r,h,col,rib:(lathe([(0,0),(r,0),(r,h),(0,h)],pbr('hb'+col,'fabric_pattern_07',.4,col,.6,.4,.003,grime=.5).m,c,44),lathe([(0,h),(r*1.06,h),(r*1.06,h+.055),(0,h+.055)],pbr('hc'+col,'fabric_pattern_07',.4,col,.6,.4,.003,grime=.5).m,c,44),lathe([(r*1.01,h*.42),(r*1.01,h*.58)],M('r'+rib,rib,.5).m,c,44))
    hb((CX+.45,CF+.26,2.02),.24,.20,'#7a5a6a','#cdb98c');hb((CX+.47,CF+.24,2.28),.18,.15,'#4f6a5c','#8e2a2c');part('hatbox')
    # ---- toy chest
    tc=model('treasure_chest',(0,0,0),0,1.);sc=1.0;tc.scale=(sc,)*3;tc.location=(-1.42,.42,0);bpy.context.view_layer.update();lid=[o for o in tc.children if 'lid' in o.name][0]
    if 'chest' in done:
        q=np.array([lid.matrix_world@Vector(c) for c in lid.bound_box]);hinge=V(q[:,0].mean(),q[:,1].max(),q[:,2].min());piv=Matrix.Translation(hinge)@Matrix.Rotation(math.radians(-88),4,'X')@Matrix.Translation(-hinge);mw=piv@lid.matrix_world;lid.parent=None;lid.matrix_world=mw;zt=hinge[2];gl=emis('chg','#ffb648',2.2);box((-1.42,.42,zt-.10),(.40,.18,.01),gl,0);point((-1.42,.34,zt+.12),16,'#ffb648',.08)
        model('rubber_duck_toy',(-1.66,.40,zt-.06),25,.95);model('horse_statue_01',(-1.20,.42,zt-.04),-160,1.55);[ball((x,y,zt+z),r,m) for x,y,z,r,m in((-1.42,.36,.06,.10,M('tb1','#b3231c',.15,Coat_Weight=.8).m),(-1.30,.32,.0,.06,M('tb2','#1f6a7a',.15,Coat_Weight=.8).m))];tr=M('tr1','#23564a',.4,Coat_Weight=.3).m;tr2=M('tr2','#a8241d',.4,Coat_Weight=.3).m;o=[box((0,0,.06),(.13,.055,.035),tr2,.01),lathe([(0,-.09),(.045,-.09),(.045,.06),(0,.06)],tr,(0,0,0),24),box((.09,0,.13),(.045,.05,.055),tr,.008),lathe([(0,0),(.018,0),(.026,.06),(0,.06)],G.brass,(-.05,0,.135),18)]+[lathe([(0,-.01),(.034,-.01),(.034,.01),(0,.01)],G.brass,(0,0,0),20) for _ in range(4)]
        o[1].rotation_euler=(0,math.radians(90),0);o[1].location=(-.04,0,.12)
        for k,(x,s) in enumerate(((-.08,-1),(.08,-1),(-.08,1),(.08,1))): o[4+k].rotation_euler=(math.radians(90),0,0);o[4+k].location=(x,s*.062,.032)
        group('train',o,(-1.52,.14,.01),14,1.1);ribbon_bow(V(-1.42,.13,.36),.10)
    else: board(['OLD TOYS','(KEEP OUT)'],.24,.10,(.075,.05),(-1.42,.13,.27),3)
    part('chest')
    # ---- the bed, sideways, with the quilt hanging down in front
    b=model('GothicBed_01',(0,0,0),0,1.);w,d,h=b['size'];b.scale=(1.55/w,2.50/d,1.45/h);b.rotation_euler=(0,0,math.radians(-90));b.location=(BX,BY,0);part('bedframe')
    qm=imgmat('quilt',patchwork(),.95,(2.05,1.52),'XY',(.5,.5),Sheen_Weight=.4);S0=(BX-1.05,BX+.62);nxq,nyq=150,150;v=[];Yb,Yf=BY+.70,BY-.76
    # the pattern follows the cloth, so the picture coordinates are stored on the mesh
    Lt=Yb-Yf;Lh=.46;uv=[]
    for j in range(nyq+1):
        s=j/nyq*(Lt+Lh)
        for i in range(nxq+1):
            u=i/nxq;x=S0[0]+(S0[1]-S0[0])*u;p=np.array([[x*2.1,s*2.1,3.]]);n=nz(p,1.4)[0];n2=nz(p*2.3,1.7)[0];f=math.sin(x*19+1.2*math.sin(x*4))
            if s<Lt: r=(Lt-s)/.10;y=Yb-s;z=BZ+.05*n[0]+.018*n2[0]+.05*math.sin(min(1,s/.5)*math.pi/2)-(.05*(1-min(1,r))**2);y+=.0
            else: t=(s-Lt)/Lh;y=Yf-.035-.045*t*(.6+.4*f)-.02*n2[1];z=BZ+.0+.05*n[0]*(1-t)-.02-Lh*t+.012*f*(t>.95)
            v.append((x+.02*n[1]*(s>Lt),y,z));uv.append(((x-BX)/2.05+.5,1-s/1.92))
    q=mesh('quilt',v,[(j*(nxq+1)+i,j*(nxq+1)+i+1,(j+1)*(nxq+1)+i+1,(j+1)*(nxq+1)+i) for j in range(nyq) for i in range(nxq)],qm.m);l=q.data.uv_layers.new(name='UVMap');[setattr(l.data[k],'uv',uv[q.data.loops[k].vertex_index]) for k in range(len(q.data.loops))]
    tcn=qm.n('TexCoord');qm.l(tcn.outputs['UV'],qm.tex.inputs[0]);qm.tex.extension='EXTEND';ao=qm.n('AmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.10;qm.l(mix(qm,.7,qm.tex.outputs[0],qm.ramp(ao.outputs['AO'],[(.35,'#4a3a32'),(.85,'#ffffff')]),'MULTIPLY'),qm.b.inputs['Base Color']);qm.bump(qm.noise(qm.co(),55,7,.7),.35,.004);q.modifiers.new('s','SOLIDIFY').thickness=.035;part('quilt')
    ln=pbr('sheet','rough_linen',.5,'#d9cdb4',.7,.7,.004,grime=.4,sheen=.3).m;hewn((BX,BY,BZ-.08),(1.10,.68,.09),ln,.01,.05)
    for y,rz,z in((BY+.32,4,0),(BY-.30,-5,.01)): q=sculpt('pil',lambda p:(np.maximum(np.maximum(np.abs(p[...,0])/.25,np.abs(p[...,1])/.33)**2.4*.55+(np.abs(p[...,2])/.115)**2,0)-1)*.07+.006*np.sin(p[...,0]*24+p[...,1]*13),(-.32,-.40,-.16),(.32,.40,.16),.02,ln);q.location=(BX+.86,y,BZ+.12+z);q.rotation_euler=(0,math.radians(-14),math.radians(rz))
    part('pillows')
    if 'bed' in done: teddy((BX+.62,BY-.10,BZ+.04),.66,-24)
    part('teddy')
    # ---- on the wall over the bed
    mx,mz=1.02,2.08;m=model('ornate_mirror_01',(0,0,0),0,1.);w,d,h=m['size'];k=1.02/h;m.scale=(k,)*3;m.location=(mx,Y-.05,mz-.51)
    if 'mirror' in done:
        a=smile();s=imgmat('smile',np.ones((8,8,3),np.float32),.6);im=bpy.data.images.new('sm',a.shape[1],a.shape[0]);px=np.ones((*a.shape[:2],4),np.float32);px[...,:3]=a[::-1];im.pixels.foreach_set(px.ravel());im.pack();c=s.n('TexCoord');t=s.n('TexImage');t.image=im;t.extension='CLIP';mp=s.n('Mapping');mp.inputs['Scale'].default_value=(1/.40,1/.62,1);mp.inputs['Location'].default_value=(.5,.5,0);sx=s.n('SeparateXYZ');cb_=s.n('CombineXYZ');s.l(c.outputs['Object'],sx.inputs[0]);s.l(sx.outputs[0],cb_.inputs[0]);s.l(sx.outputs[2],cb_.inputs[1]);s.l(cb_.outputs[0],mp.inputs[0]);s.l(mp.outputs[0],t.inputs[0]);s.l(t.outputs[0],s.b.inputs['Alpha']);s.b.inputs['Base Color'].default_value=lin('#f3e8d0')
        for l_ in list(s.b.inputs['Base Color'].links): s.m.node_tree.links.remove(l_)
        q=mesh('smile',[(-.20,0,-.31),(.20,0,-.31),(.20,0,.31),(-.20,0,.31)],[(0,1,2,3)],s.m,False);q.location=(mx,Y-.05-d*k-.006,mz)
    part('mirror')
    ux,uz=1.80,2.02;tube([(ux,Y-.02,uz+.42),(ux,Y-.08,uz+.42)],.010,brass);u=model('Ukulele_01',(0,0,0),0,1.);w,d,h=u['size'];k=.84/h;u.scale=(k,)*3;u.location=(ux,Y-.07,uz-.42);u.rotation_euler=(0,math.radians(7),0)
    if 'uke' in done:
        ribbon_bow(V(ux+.04,Y-.15,uz+.20),.13);A=[];B=[]
        for _ in range(12): dd=unit(V(rng.normal(0,.6),-.3,rng.normal(-.1,.6)));A.append(V(ux+.04,Y-.13,uz+.20));B.append(A[-1]+dd*rng.uniform(.10,.17))
        sprays('sp',A,B,60,.03,.0012);[ball((ux-.05+.05*i,Y-.175,uz-.21-.03*(i%2)),.016,m_) for i,m_ in enumerate((G.berry,G.brass,G.berry))]
    part('uke')
    # ---- nightstand, lamp, alarm clock
    NX,NY=2.97,.42;n=model('painted_wooden_nightstand',(0,0,0),0,1.);w,d,h=n['size'];n.scale=(.62/w,.52/d,.74/h);n.location=(NX,NY,0);zt=.745;part('nightstand')
    ac=model('alarm_clock_01',(0,0,0),0,1.);k=.36/ac['size'][2];ac.scale=(k,)*3;ac.location=(NX-.10,NY-.10,zt);ac.rotation_euler=(0,0,math.radians(188))
    if 'alarm' in done:
        ribbon_bow(V(NX-.10,NY-.20,zt+.36),.12);dkk=M('dk','#120a05',.6).m;[bell((NX-.10+s*.075,NY-.21,zt+.285-.02*abs(s)),.042,G.brass,dkk) for s in(-1,0,1)];o=lathe([(.001,.24),(.03,.15),(.095,.0),(.11,-.01),(.0,-.01)],pbr('hfel2','knitted_fleece',.2,'#a3211c',.8,1.,.004,sheen=.4).m,(NX-.10,NY-.10,zt+.36),30);ball((NX-.10,NY-.10,zt+.61),.035,M('pp','#efe6d6',.95).m)
    part('alarm')
    vl=model('vintage_oil_lamp',(NX+.16,NY+.10,zt),0,.72);point((NX+.16,NY-.02,zt+.40),16,'#ffb35c',.05);part('lamp')
    # ---- things on the floor
    for s in(-1,1): shoe((.74+s*.15,-.47-.05*s,.035),(-62 if 'shoes' in done else -20)+9*s,'shoes' in done)
    part('shoes')
    sc=model('chinese_screen_panels',(0,0,0),0,1.);w,d,h=sc['size'];sc.scale=(1.18/w,.40/d,1.66/h);sc.location=(-2.72,.10,0);sc.rotation_euler=(0,0,math.radians(6));part('screen')
    bk_=model('wicker_basket_02',(0,0,0),0,1.);w,d,h=bk_['size'];k=.52/max(w,d);bk_.scale=(k,k,.46/h);bk_.location=(-.60,.62,0);ln2=pbr('lau','rough_linen',.4,'#b9a58a',.6,.8,.004,sheen=.3).m
    for c,r,m in(((-.66,.58,.46),(.17,.14,.10),ln2),((-.52,.62,.49),(.15,.14,.09),vel),((-.60,.52,.52),(.12,.10,.07),wp)): sculpt('lau',lambda p,c=c,r=r:ell(p,c,r)+.022*np.sin(p[...,0]*31+p[...,2]*17)*np.sin(p[...,1]*27),tuple(np.array(c)-.24),tuple(np.array(c)+.24),.016,m)
    part('laundry')
    su_=model('vintage_suitcase',(0,0,0),0,1.);bpy.context.view_layer.update();k=.62;su_.scale=(k,)*3
    for o in su_.children:
        if '_02_' in o.name: o.hide_render=True
    part('su0');bpy.context.view_layer.update();s1=[o for o in su_.children if '_01_' in o.name];q=np.array([o.matrix_world@Vector(c) for o in s1 for c in o.bound_box]);c0=V((q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2,q[:,2].min());su_.rotation_euler=(0,0,math.radians(-6));su_.location=V(2.90,-.26,0)-V(c0[0],c0[1],0);sz=q.max(0)-q.min(0)
    model('book_encyclopedia_set_01',(2.98,.06,sz[2]+.0),-6,.95) if 0 else None;part('suitcase')
    tufted(starrug(),.20,-.72,1.34,.40,int(260000*dens));part('rug')
    lt=model('wooden_lantern_01',(-2.55,.55,H-1.02),20,1.);h=lt['size'][2];lt.scale=(.42/h,)*3;tube([(-2.55,.55,H-.62),(-2.55,.55,H-.25)],.005,iron);candle(-2.55,.55,H-1.0,.11,.026,False,0);point((-2.55,.42,H-.85),11,'#ffb35c',.05)
    P=[(CX-1.0+2.0*t,CF-.05,2.03-.07*math.sin((t*3%1.0000001)*math.pi)) for t in np.linspace(0,1,50)];garland(P,dens,twigs=5,L=.08);bulbs(LINE);web((-SX+.1,Y-.02,H-.16),1,-1);part('trim');OPT['parts']=parts;return parts
PATCHES=dict(jumper=(366,440,572,574),window=(694,256,868,480),chest=(404,574,616,792),bed=(1110,476,1240,632),mirror=(922,256,1052,448),uke=(1100,280,1172,446),alarm=(1352,484,1424,630),shoes=(836,735,1052,828),owl=(334,254,412,364));MASKS=dict(screen=('screen',),bed=('bedframe','quilt','pillows','teddy'))
def build(lit,done): OPT.update(lit=lit,done=done);bedroom(1.)
def light():
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#2b335a');b.inputs[1].default_value=.50
    area((-.10,2.5,2.9),(.3,-.7,.4),.7,420,'#86adff');area((-3.0,-4.4,3.1),(-.6,-.2,.9),.9,190,'#ffd6a8');area((3.6,-3.6,2.2),(1.2,.4,1.0),1.0,120,'#ffb27c');area((.0,.45,2.95),(0,-.9,1.1),1.,40,'#ffc188');area((1.5,-2.8,2.95),(1.5,1.4,1.7),.6,44,'#ffd9ac')
if __name__=='__main__':
    import time
    w,h,spp,dens,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5];OPT['done']=sys.argv[6].split(',') if len(sys.argv)>6 else ();t=time.time();clear();bedroom(dens);light();setup(w,h,spp,CAM['cam'],CAM['to'],CAM['lens'],out);s=bpy.context.scene;s.cycles.use_light_tree=True;s.view_settings.exposure=.28;print('built',round(time.time()-t),flush=True);bpy.ops.render.render(write_still=True);print('done',round(time.time()-t),flush=True)
