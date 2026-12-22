"""The hall between the living room and the kitchen: a narrow stairwell with the stairs facing us, framed by two posts."""
import sys,os,math
import kit
from kit import *
OPT=dict(lit=1,done=())
CAM=dict(cam=(0,-9.6,1.95),to=(0,0,1.60),lens=46);LIT=1.6;PATCHES={};MASKS=dict(posts=('posts',));VIEW=(524,0,1076,900)
LINE=[(-1.05,3.02),(1.05,3.02)];X,Y,H=1.0,3.0,3.25
def hall(dens=1.):
    materials(OPT['lit']);parts={};seen=[set()]
    def part(n): new=set(bpy.data.objects)-seen[0];seen[0]=set(bpy.data.objects);parts[n]=[o.name for o in new]
    dk,iron,brass,ym=G.dk,G.iron,G.brass,G.ym;cream=pbr('creamp','distressed_painted_planks',1.5,'#b9a98a',.7,1.1,.012,grime=.9,var=.45,wear=.75,wearcol='#8a6238',vary=1.).m
    wall=plaster('plasterh','#8c5a46','#6c4334','#7a4a34',.72);TOP_=5.4;W2=1.62   # the stairwell widens above the wainscot, out of sight
    floor('slate_floor_02',1.5,'#6c5c4c',.022,X,Y,desat=.3,var=.45)
    for sg in(-1,1):
        mesh('side',[(sg*X,Y,0),(sg*X,-1.7,0),(sg*X,-1.7,TOP_),(sg*X,Y,TOP_)],[(0,1,2,3)],wall,False);boards('y',-1.7,Y,sg*X,sg,.92,cream)
        for z,h,d in((.94,.035,.05),(.065,.07,.035)): hewn((sg*(X-d),.6,z),(d,2.4,h),dk,.005,.04)
    WZ,WW,WH=3.30,.40,.62;vs=[];fs=[]
    for a,b,z0,z1 in((-X,-WW,0,TOP_),(WW,X,0,TOP_),(-WW,WW,0,WZ-WH),(-WW,WW,WZ+WH,TOP_)): n=len(vs);vs+=[(a,Y,z0),(b,Y,z0),(b,Y,z1),(a,Y,z1)];fs.append((n,n+1,n+2,n+3))
    mesh('back',vs,fs,wall,False);window(0,Y,WZ,WW,WH,dk)
    # the ceiling over the front half, open above the stairs
    mesh('ceil',[(-X-.1,-1.75,H+.15),(X+.1,-1.75,H+.15),(X+.1,.35,H+.15),(-X-.1,.35,H+.15)],[(0,1,2,3)],G.ceil,False);hewn((0,.36,H+.10),(X+.1,.10,.20),G.beam,.014,.05);hewn((0,-1.72,H+.22),(X+.25,.07,.09),G.beam,.014,.06);hewn((0,-1.76,-.12),(X+.2,.06,.13),G.beam,.012,.05)
    part('walls')
    # ---- stairs: nine steps up to a landing below the window
    N,Y0,RUN,RISE,SW=10,.18,.215,.188,.66;tread=pbr('tread','wood_table_worn',1.,'#6a3f22',.2,1.,.008,grime=.7,var=.5,wear=.7,wearcol='#b98350',vary=1.).m;riser=pbr('riser','distressed_painted_planks',1.4,'#c2b394',.7,1.,.01,rot=(0,90,0),grime=.9,var=.4,wear=.7,wearcol='#8a6238',vary=1.).m;rn=pbr('run','velour_velvet',.5,'#234a3c',.6,.9,.006,grime=.6,var=.4,sheen=.35).m;ed=pbr('rune','velour_velvet',.5,'#b98a35',.6,.9,.006,grime=.5,sheen=.3).m
    for k in range(N):
        y=Y0+k*RUN;z=(k+1)*RISE;hewn((0,y+.012,z-RISE/2),(SW,.012,RISE/2),riser,.002,.03,None,.3);hewn((0,y+RUN/2-.012,z-.018),(SW+.03,RUN/2+.024,.020),tread,.003,.03,None,.3)
        for m,w,o in((ed,.36,0),(rn,.325,.006)): hewn((0,y-.004-o,z-RISE/2),(w,.008,RISE/2+.004),m,.0006,.03,None,.05);hewn((0,y+RUN/2-.018-o,z+.004+o*.7),(w,RUN/2+.022,.007),m,.0006,.03,None,.05)
        tube([(-.40,y-.020,z-RISE+.012),(.40,y-.020,z-RISE+.012)],.008,brass);[ball((s*.41,y-.020,z-RISE+.012),.014,brass) for s in(-1,1)]
    YL=Y0+N*RUN;ZL=N*RISE;hewn((0,(YL+Y)/2,ZL+.0),(X,(Y-YL)/2,.03),tread,.003,.03);hewn((0,YL+.02,ZL-.10),(X,.02,.10),dk,.004,.03)
    # stringers, newel posts, turned balusters, handrail with fir
    P0,P1=V(0,Y0-.02,.98),V(0,YL,ZL+.92)
    for s in(-1,1):
        xs=s*(SW+.045);v=[(xs-.022,Y0-.05,-.02),(xs-.022,YL,ZL-.24),(xs-.022,YL,ZL+.12),(xs-.022,Y0-.05,.27),(xs+.022,Y0-.05,-.02),(xs+.022,YL,ZL-.24),(xs+.022,YL,ZL+.12),(xs+.022,Y0-.05,.27)];mesh('string',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],dk,False)
        hewn((xs,Y0-.06,.52),(.058,.058,.54),dk,.004,.02,None,.4);lathe([(0,0),(.075,0),(.078,.02),(.05,.04),(.04,.06),(.075,.11),(.082,.15),(.06,.20),(0,.215)],dk,(xs,Y0-.06,1.05),36)
        hewn((xs,YL,ZL+.45),(.05,.05,.52),dk,.004,.02,None,.4)
        for k in range(N): y=Y0+(k+.5)*RUN;b=(k+1)*RISE+.0;h=P0[2]+(P1[2]-P0[2])*((y-P0[1])/(P1[1]-P0[1]))-b;lathe([(0,0),(.020,0),(.022,.10*h),(.012,.16*h),(.022,.30*h),(.026,.42*h),(.014,.60*h),(.011,.82*h),(.018,.88*h),(.018,h),(0,h)],riser if 0 else cream,(xs,y,b),14)
        tube([P0+V(xs,0,.02),P1+V(xs,0,.02)],.034,dk);n=26;garland([tuple(P0+(P1-P0)*t+V(xs-s*.02,-.01,.035-.055*abs(math.sin(t*math.pi*4)))) for t in np.linspace(.02,1,n)],dens,per=40,twigs=4,L=.07)
        for t in(.0,.25,.5,.75): ribbon_bow(P0+(P1-P0)*t+V(xs-s*.02,-.09,.03),.075)
    part('stairs')
    # ---- things people leave in a hall
    e=model('Lantern_01',(0,0,0),0,1.);h=e['size'][2];e.scale=(.40/h,)*3;e.location=(-.83,.02,.0);candle(-.83,.02,.06,.10,.024,False,2.);
    bx=gift((.84,-.02,.0),.22,.20,.16,'#8e2a2c') if 0 else None
    vz=model('wicker_basket_01',(.84,.05,0),80,.62);[ball((.84+a,.05+b,.075+c),.045,mm) for a,b,c,mm in((-.03,-.05,0,G.berry),(.035,.03,.0,G.seal),(.0,.10,.0,G.berry),(.02,-.02,.05,G.seal))]
    lt=model('wooden_lantern_01',(0,-.45,H-.80),28,1.);h=lt['size'][2];lt.scale=(.56/h,)*3;tube([(0,-.45,H-.25),(0,-.45,H+.12)],.006,iron);candle(0,-.45,H-.77,.13,.028,False,0);point((0,-.66,H-.58),15,'#ffb35c',.06);bulbs(LINE);part('things')
    for s in(-1,1):
        hewn((s*.955,-1.80,1.7),(.116,.07,2.1),G.post,.006,.03,None,.2);z=2.62;A=[];B=[]
        for k in range(16): d=unit(V(rng.normal(0,.7),-.35,rng.normal(-.35,.7)));A.append(V(s*.945,-1.885,z));B.append(A[-1]+d*rng.uniform(.10,.17)*V(.55,1,1))
        sprays('sprig',A,B,int(90*dens)+10,.030,.0012);ribbon_bow(V(s*.945,-1.93,z+.01),.085);[ball((s*.945+a,-1.935,z-.06+b),.014,G.berry) for a,b in((-.02,-.01),(.018,-.02),(.0,-.045))]
    part('posts');OPT['parts']=parts
def ribbon_bow(c,L,col='#a8241d'):
    m=M('rb2',col,.6,Sheen_Weight=.5).m;return [tube([(c[0],c[1],c[2]),(c[0]+s*L*.6,c[1]-.012,c[2]+L*.55),(c[0]+s*L,c[1]-.01,c[2]+L*.05),(c[0]+s*L*.5,c[1]-.012,c[2]-L*.18),(c[0],c[1]-.005,c[2])],L*.09,m) for s in(-1,1)]+[tube([(c[0],c[1],c[2]),(c[0]+s*L*.3,c[1]-.02,c[2]-L*.5),(c[0]+s*L*.5,c[1]-.02,c[2]-L)],L*.08,m) for s in(-1,1)]+[ball(tuple(c),L*.15,m)]
def build(lit,done): OPT.update(lit=lit,done=done);hall(1.)
def light():
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#2b335a');b.inputs[1].default_value=.45
    area((0,3.7,4.4),(0,.6,1.2),.6,170,'#86adff');area((-.5,-4.6,3.0),(0,.2,.9),.8,150,'#ffd6a8');area((1.2,-4.2,1.6),(0,.3,1.0),.8,55,'#ffb27c');area((-.75,2.6,4.6),(.2,1.6,2.0),.5,60,'#ffb868')
if __name__=='__main__':
    import time
    h,spp,dens,out=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4];t=time.time();clear();OPT['lit']=1.6;hall(dens);light();setup(h*16//9,h,spp,CAM['cam'],CAM['to'],CAM['lens'],out);s=bpy.context.scene;s.cycles.use_light_tree=True;s.view_settings.exposure=.28;r=s.render;r.use_border=r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=VIEW[0]/1600,VIEW[2]/1600,0,1;print('built',round(time.time()-t));bpy.ops.render.render(write_still=True);print('done',round(time.time()-t))
