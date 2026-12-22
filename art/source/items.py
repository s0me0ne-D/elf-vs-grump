"""Inventory icons, modelled like everything else in the room. Usage: items.py out_dir"""
from chars import *
import sys
def shot(name,objs,out,loc=(0,-4,1.5)):
    for o in bpy.data.objects:
        if o.type not in('LIGHT','CAMERA'): o.hide_render=o not in objs
    bpy.context.scene.render.filepath=os.path.abspath(f'{out}/{name}.png');bpy.ops.render.render(write_still=True)
def made(fn):
    before=set(bpy.data.objects);fn();return set(bpy.data.objects)-before
def bells():
    gold=oldbrass();dark=M('dk','#120a05',.6).m;ym=yarnmat('y');rope([(.42*math.cos(a),0,.12+.40*math.sin(a)) for a in np.linspace(math.radians(110),math.radians(430),22)],.035,ym,'#a8241d',3,1.2,False,1)
    for i,a in enumerate(np.linspace(math.radians(150),math.radians(390),6)): bell((.42*math.cos(a),-.05,.12+.40*math.sin(a)),.135,gold,dark)
    for s in(-1,1): tube([(0,-.05,.53),(s*.16,-.08,.66),(s*.27,-.06,.56),(s*.15,-.05,.47),(0,-.06,.53)],.028,M('rib','#a8241d',.6,Sheen_Weight=.5).m)
def dust():
    cl=pbr('pouch','velour_velvet',.5,'#4a2c6a',.6,1.,.01,grime=.5,sheen=.5).m;sculpt('p',lambda p:np.minimum(su(ell(p,(0,0,-.12),(.42,.34,.36)),ell(p,(0,0,.22),(.17,.15,.14)),.16),1e3)+.022*np.sin(np.arctan2(p[...,1],p[...,0])*11)*np.clip(1-np.abs(p[...,2]-.18)/.25,0,1),(-.6,-.6,-.6),(.6,.6,.6),.02,cl)
    n=72;v=[];[v.append(((.16+.16*t+.035*math.sin(a*9)*t)*math.cos(a),(.16+.16*t+.035*math.sin(a*9)*t)*math.sin(a),.28+.17*t)) for t in np.linspace(0,1,6) for a in np.linspace(0,2*math.pi,n,endpoint=False)];q=mesh('ruff',v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(5) for i in range(n)],cl);q.modifiers.new('s','SOLIDIFY').thickness=.02
    ym=yarnmat('y2');rope([(.18*math.cos(a),.17*math.sin(a),.27) for a in np.linspace(0,2*math.pi,20,endpoint=False)],.025,ym,'#d9a441',3,1.2)
    g=emis('spark','#ffd873',5)
    for i in range(46): a=rng.uniform(0,6.28);r=rng.uniform(0,.30);ball((r*math.cos(a),r*math.sin(a)-.05,.46+rng.uniform(0,.34)*(1-r)),rng.uniform(.008,.026),g,seg=8)
def paint():
    tin=M('tin','#9aa0a0',.35,Metallic=1.);c=tin.co();tin.l(tin.ramp(tin.noise(c,9,8,.7),[(.35,'#5d5148'),(.55,'#a9aaa6')]),tin.b.inputs['Base Color']);red=M('red','#a8201a',.12,Coat_Weight=1.).m
    lathe([(0,-.45),(.33,-.45),(.35,-.43),(.33,-.40),(.33,.12),(.36,.14),(.36,.17),(.31,.17),(.30,.10),(0,.10)],tin.m,(0,0,0),64);lathe([(0,.115),(.302,.115)],red,(0,0,0),48);tube([(-.34,0,.10),(-.40,-.05,-.12),(0,-.42,-.30),(.40,-.05,-.12),(.34,0,.10)],.012,tin.m)
    for a,l in((-1.75,.34),(-1.2,.20),(-1.45,.46),(-2.1,.16)): tube([(.355*math.cos(a),.355*math.sin(a),.165),(.37*math.cos(a),.37*math.sin(a),.10-l*.5),(.348*math.cos(a),.348*math.sin(a),.10-l)],[.035,.028,.036],red)
    w=pbr('hd','wood_table_worn',.6,'#c98d4a',.3,.6,.004).m;tube([(.06,.05,.05),(.20,.12,.42),(.34,.2,.80)],[.032,.030,.045],w);tube([(.03,.03,.0),(.065,.055,.12)],.05,tin.m)
def hat():
    fel=pbr('felt','knitted_fleece',.35,'#a3211c',.8,1.2,.01,grime=.6,sheen=.4).m;ft=attrhair('trim',.5,.5,1.,.1)
    sculpt('h',lambda p:chain(p,[(0,0,-.25),(.02,.02,.05),(.12,.03,.32),(.32,0,.40),(.44,-.03,.20)],[.36,.27,.17,.10,.05],.08)+.012*np.sin(p[...,2]*26+p[...,0]*12),(-.6,-.6,-.6),(.7,.6,.7),.018,fel)
    for c,R,n,r in(((0,0,-.27),.36,46000,.07),((.46,-.04,.10),0,16000,.10)):
        a=rng.random(n)*6.283;d=unit(rng.normal(0,1,(n,3)));b=np.stack([c[0]+R*np.cos(a),c[1]+R*np.sin(a),np.full(n,c[2])],1)+d*r*.55;t=np.linspace(0,1,5)[None,:,None];curvesP('trim',b[:,None]+(d+rng.normal(0,.3,(n,3)))[:,None]*t*.055,.0022*(1-.8*np.linspace(0,1,5)[None]),ft,L3('#eee4d2')*rng.uniform(.65,1.05,(n,1)))
def mug():
    mg=M('mug','#d9cfb8',.16,Coat_Weight=.7);s=mg.n('SeparateXYZ');mg.l(mg.co(),s.inputs[0]);mg.l(mg.ramp(s.outputs[2],[(.0,'#3d6c70'),(.05,'#3d6c70'),(.08,'#dccfb4')]),mg.b.inputs['Base Color']);lathe([(0,-.38),(.27,-.38),(.31,-.34),(.32,.0),(.33,.34),(.31,.37),(.285,.34),(.28,.20),(0,.20)],mg.m,(0,0,0),64)
    tube([(.31,0,.20),(.50,0,.22),(.54,0,-.02),(.44,0,-.20),(.30,0,-.20)],.045,mg.m);lathe([(0,.25),(.283,.25)],M('cocoa','#2c140a',.12).m,(0,0,0),48);mm=M('marsh','#f4ebe0',.7,Subsurface_Weight=.4,Subsurface_Scale=.03).m
    for x,y,r in((-.10,-.08,20),(.09,.02,-30),(-.02,.13,60),(.08,-.15,5)): box((x,y,.28),(.06,.055,.045),mm,.02,(rng.uniform(-20,20),rng.uniform(-20,20),r))
if __name__=='__main__':
    clear();w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#8a6a4a');b.inputs[1].default_value=.7
    S={n:made(f) for n,f in(('bells',bells),('dust',dust),('paint',paint),('hat',hat),('mug',mug))}
    area((-2,-3,3),(0,0,0),1.2,170,'#ffe2ba');area((2.6,-1.5,1.),(0,0,0),1.,60,'#ffb27c');area((1.5,2.4,2.2),(0,0,0),.9,130,'#9fc0ff')
    setup(192,192,48,(0,-4.6,1.25),(.02,0,.08),118,'/tmp/x.png');s=bpy.context.scene;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.view_settings.exposure=.3
    for n,o in S.items(): shot(n,o,sys.argv[1]);print('done',n,flush=True)
