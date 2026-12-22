"""The landing over the hall: an archway with the stairs coming up through it. Framed by the same two posts."""
import sys,os,math
from kit import *
from kitchen import ribbon_bow
OPT=dict(lit=1,done=());LINE=[(-1.05,3.02),(1.05,3.02)];X,Y,H=1.0,1.6,3.25
CAM=dict(cam=(0,-9.6,1.95),to=(0,0,1.60),lens=46);LIT=1.6;PATCHES={};MASKS=dict(posts=('posts',));VIEW=(524,0,1076,900)
def landing(dens=1.):
    materials(OPT['lit']);parts={};seen=[set()]
    def part(n): new=set(bpy.data.objects)-seen[0];seen[0]=set(bpy.data.objects);parts[n]=[o.name for o in new]
    dk,iron,brass,ym=G.dk,G.iron,G.brass,G.ym;pan=pbr('bpan','distressed_painted_planks',1.5,'#4e6076',.6,1.1,.012,grime=.8,var=.45,wear=.7,wearcol='#a8875c',vary=1.).m
    wall=plaster('plasterh','#8c5a46','#6c4334','#7a4a34',.72);floor('old_wooden_floor_02',2.0,'#6e4a30',.014,X,Y,desat=.3,var=.5);AW,AZ=.74,1.60   # half-width of the arch, height where it starts to curve
    top=lambda x:AZ+math.sqrt(max(0,AW*AW-x*x))*.92;n=24;vs=[(-X,Y,0),(-AW,Y,0),(-AW,Y,AZ),(-X,Y,AZ),(X,Y,0),(AW,Y,0),(AW,Y,AZ),(X,Y,AZ),(-X,Y,H+.4),(X,Y,H+.4)];fs=[(0,1,2,3),(5,4,7,6)];k0=len(vs)
    for i in range(n+1): x=-AW+2*AW*i/n;vs+=[(x,Y,top(x)),(x,Y,H+.4)]
    fs+=[(k0+2*i,k0+2*i+2,k0+2*i+3,k0+2*i+1) for i in range(n)]+[(3,2,k0+1,8),(6,7,9,k0+2*n+1)];mesh('wall',vs,fs,wall,False)
    for sg in(-1,1):
        mesh('side',[(sg*X,Y,0),(sg*X,-1.7,0),(sg*X,-1.7,H+.4),(sg*X,Y,H+.4)],[(0,1,2,3)],wall,False);boards('y',-1.7,Y,sg*X,sg,.92,pan)
        for z,h,d in((.94,.035,.05),(.065,.07,.035)): hewn((sg*(X-d),-.05,z),(d,1.65,h),dk,.005,.04)
        a,b=(-X,-AW-.10) if sg<0 else (AW+.10,X);boards('x',a,b,Y,1,.92,pan)
        for z,h,d in((.94,.035,.055),(.065,.07,.035)): hewn(((a+b)/2,Y-d,z),((b-a)/2,d,h),dk,.005,.04)
        hewn((sg*(AW+.055),Y-.05,AZ/2),(.065,.075,AZ/2+.02),G.post,.008,.04,None,.2)
    m=9
    for i in range(m): a=math.pi*(i+.5)/m;hewn(((AW+.055)*math.cos(a),Y-.05,AZ+(AW+.055)*.92*math.sin(a)),(.065,.075,.115),G.post,.006,.03,(0,90-math.degrees(a)+90,0),.3)
    hewn((0,Y-.02,-.012),(AW,.09,.022),dk,.003,.03)
    # the stairwell behind the arch: warm light from below, the rail going down
    for sg in(-1,1): mesh('wellside',[(sg*.80,Y+.02,-2.),(sg*.80,Y+2.2,-2.),(sg*.80,Y+2.2,H),(sg*.80,Y+.02,H)],[(0,1,2,3)],wall,False)
    mesh('wellback',[(-.8,Y+2.2,-2),(.8,Y+2.2,-2),(.8,Y+2.2,H),(-.8,Y+2.2,H)],[(0,1,2,3)],wall,False);area((0,Y+1.4,-1.2),(0,Y+1.9,1.4),.6,18,'#ffb060');point((0,Y+1.3,2.4),10,'#ffb35c',.06)
    board(['NO SLIDING','(on MY rail)'],.40,.16,(.128,.074),(0,Y+2.12,1.42),2)
    for sg in(-1,1):
        xs=sg*(AW-.09);hewn((xs,Y+.10,.50),(.048,.048,.52),dk,.004,.02,None,.4);lathe([(0,0),(.060,0),(.062,.02),(.04,.04),(.034,.06),(.06,.10),(.066,.13),(.048,.17),(0,.18)],dk,(xs,Y+.10,1.01),32);tube([(xs,Y+.10,.92),(xs,Y+1.9,-.55)],.032,dk)
    hewn((0,-1.76,-.12),(X+.2,.06,.13),G.beam,.012,.05);hewn((0,-1.72,H+.22),(X+.25,.07,.09),G.beam,.014,.06);mesh('ceil',[(-X-.1,-1.75,H+.15),(X+.1,-1.75,H+.15),(X+.1,Y,H+.15),(-X-.1,Y,H+.15)],[(0,1,2,3)],G.ceil,False);hewn((0,0,H+.02),(X,.12,.12),G.beam,.018,.05);hewn((0,Y-.07,H-.07),(X,.07,.08),G.beam,.014,.05)
    # fir over the arch, mistletoe, small pictures, a rug
    P=[((AW+.05)*math.cos(a)*1.04,Y-.15,AZ+(AW+.05)*.95*math.sin(a)) for a in np.linspace(math.pi*1.02,-.02*math.pi,34)];garland(P,dens,twigs=5,L=.09);ribbon_bow(V(0,Y-.24,AZ+AW*.95+.08),.13)
    I=np.asarray(Image.new('RGB',(600,300),'#6a2338'),float)/255;im=Image.new('RGB',(600,300),'#6a2338');d_=ImageDraw.Draw(im);[d_.rectangle((a,a,599-a,299-a),fill=c) for a,c in((0,'#cdb98c'),(18,'#6a2338'),(44,'#2f5b66'),(56,'#6a2338'))];[d_.polygon([(x-26,150),(x,112),(x+26,150),(x,188)],fill='#cdb98c') for x in range(130,500,85)];tufted(np.asarray(im,float)/255,0,-.55,.66,.36,int(120000*dens))
    lt=model('wooden_lantern_01',(0,-.35,H-.72),24,1.);h=lt['size'][2];lt.scale=(.44/h,)*3;tube([(0,-.35,H-.30),(0,-.35,H+.02)],.006,iron);candle(0,-.35,H-.70,.11,.026,False,0);point((0,-.52,H-.55),12,'#ffb35c',.06);bulbs(LINE);part('things')
    for s in(-1,1):
        hewn((s*.955,-1.80,1.7),(.116,.07,2.1),G.post,.006,.03,None,.2);z=2.62;A=[];B=[]
        for k in range(16): d=unit(V(rng.normal(0,.7),-.35,rng.normal(-.35,.7)));A.append(V(s*.945,-1.885,z));B.append(A[-1]+d*rng.uniform(.10,.17)*V(.55,1,1))
        sprays('sprig',A,B,int(90*dens)+10,.030,.0012);ribbon_bow(V(s*.945,-1.93,z+.01),.085)
    part('posts');OPT['parts']=parts
def build(lit,done): OPT.update(lit=lit,done=done);landing(1.)
def light():
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#2b335a');b.inputs[1].default_value=.45
    area((-.5,-4.6,3.0),(0,.2,.9),.8,150,'#ffd6a8');area((1.2,-4.2,1.6),(0,.3,1.0),.8,55,'#ffb27c');area((0,.3,2.95),(0,.9,1.0),.6,24,'#ffc188')
if __name__=='__main__':
    import time
    h,spp,dens,out=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4];t=time.time();clear();OPT['lit']=1.6;landing(dens);light();setup(h*16//9,h,spp,CAM['cam'],CAM['to'],CAM['lens'],out);s=bpy.context.scene;s.cycles.use_light_tree=True;s.view_settings.exposure=.28;r=s.render;r.use_border=r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=VIEW[0]/1600,VIEW[2]/1600,0,1;print('built',round(time.time()-t));bpy.ops.render.render(write_still=True);print('done',round(time.time()-t))
