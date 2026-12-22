"""Inventory icons of the kitchen pranks. Usage: items_kitchen.py out_dir"""
from items import *
import kit
from kit import *
from kitchen import robin,ribbon_bow
def canes():
    for x,z,r in((-.05,-.02,20),(.07,.0,-18)):
        s=1 if x>0 else -1;P=[(0,0,-.50),(0,0,.18),(s*.03,0,.32),(s*.13,0,.40),(s*.24,0,.36),(s*.29,0,.25),(s*.28,0,.16)];group('c',[tube(P,.058,G.cane)],(x,-.03*s,z),0).rotation_euler=(0,math.radians(r),0)
    ribbon_bow(V(0,-.12,-.16),.20,'#2c6a4c')
def icing():
    cl=pbr('bag','rough_linen',.4,'#e2d6bd',.6,.8,.01,grime=.4,sheen=.3).m;b=sculpt('b',lambda p:chain(p,[(0,0,-.30),(.02,0,.02),(.03,0,.26)],[.075,.25,.27],.08)+.012*np.sin(np.arctan2(p[...,1],p[...,0])*9)*np.clip(p[...,2]+.2,0,1),(-.4,-.4,-.45),(.45,.4,.62),.016,cl);tip=lathe([(.02,-.20),(.095,0),(.10,.03),(.08,.04)],M('tip','#b9bcc0',.25,Metallic=1.).m,(0,0,-.36),30);q=sculpt('t',lambda p:cap(p,(.03,0,.44),(.10,0,.70),.05,.16)+.02*np.sin(np.arctan2(p[...,1],p[...,0]-.06)*8),(-.2,-.25,.35),(.35,.25,.85),.014,cl);r=rope([(.03+.075*math.cos(a),.075*math.sin(a),.47) for a in np.linspace(0,6.283,14,endpoint=False)],.024,yarnmat('yi'),'#a8241d',3,1.2);ic=M('ice','#f7f0e4',.3,Coat_Weight=.5).m;o=[b,tip,q,*r,lathe([(0,-.24),(.012,-.22),(.05,-.17),(.03,-.13),(.06,-.08),(.02,0)],ic,(0,0,-.50),20)];group('bag',o,(-.05,0,.0),0,.80).rotation_euler=(0,math.radians(-24),0)
def bird(): robin((0,.05,-.60),1.22)
def wrap():
    def roll(c,rot,col,dot,r=.115):
        m=M('p'+col,col,.45);k=m.co();d=m.n('TexVoronoi',Scale=9.,Randomness=.2);m.l(k,d.inputs[0]);m.l(mix(m,m.ramp(d.outputs[0],[(.20,1.),(.24,0.)]),col,dot),m.b.inputs['Base Color']);co=M('core','#b8935e',.9).m;g=group('r',[lathe([(r*.55,-.52),(r,-.52),(r,.52),(r*.55,.52)],m.m,(0,0,0),48),lathe([(r*.35,-.50),(r*.55,-.50),(r*.55,.525),(r*.35,.525)],co,(0,0,0),36)],c);g.rotation_euler=(math.radians(14),math.radians(rot),0)
    roll((-.16,.06,.02),-24,'#9c2320','#e4d0a0');roll((.17,.10,.0),26,'#2a5c4a','#e8dcc0');roll((.0,-.12,-.02),3,'#b9852f','#7c1a1c');ribbon_bow(V(0,-.28,-.10),.19)
def whistle_():
    br=oldbrass('br','#c39a3a');dk=M('dk','#0c0806',.6).m;o=[lathe([(0,-.52),(.15,-.52),(.17,-.49),(.17,.22),(.20,.25),(.20,.31),(.13,.34),(.13,.44),(.10,.46),(0,.46)],br,(0,0,0),40),box((0,-.15,.04),(.10,.06,.05),dk,.01),*[box((0,-.165,-.12-.12*k),(.035,.02,.035),dk,.01) for k in range(3)]];g=group('w',o,(-.02,0,.0),0,1.08);g.rotation_euler=(0,math.radians(32),0);ribbon_bow(V(.22,-.20,.30),.20)
    n=M('note','#d9a23a',.4).m;ball((-.42,-.05,.16),.075,n).scale[2]*=.75;tube([(-.352,-.05,.17),(-.352,-.05,.52),(-.27,-.05,.44)],.022,n)
def crayons():
    for x,h,r,c in((-.24,.30,-13,'#b3231c'),(-.08,.40,-5,'#d99a1e'),(.08,.36,4,'#1f7a5e'),(.24,.28,14,'#7a3a8a')): m=M('w'+c,c,.45,Coat_Weight=.2).m;p=M('p'+c,'#efe2c6',.8).m;g=group('cr',[lathe([(0,-.55),(.088,-.55),(.088,h),(.062,h+.02),(.026,h+.16),(0,h+.17)],m,(0,0,0),32),lathe([(.0905,-.42),(.0905,-.12)],p,(0,0,0),32),lathe([(.0905,-.02),(.0905,h-.06)],p,(0,0,0),32)],(x,.02*abs(x),.02));g.rotation_euler=(0,math.radians(r),0)
    rope([(.36*math.cos(a),-.02+.13*math.sin(a),-.20) for a in np.linspace(0,6.283,22,endpoint=False)],.026,yarnmat('y5'),'#a98a5a',3,1.2)
if __name__=='__main__':
    clear();materials(1);w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#8a6a4a');b.inputs[1].default_value=.7
    S={n:made(f) for n,f in(('canes',canes),('icing',icing),('robin',bird),('wrap',wrap),('whistle',whistle_),('crayons',crayons))}
    area((-2,-3,3),(0,0,0),1.2,170,'#ffe2ba');area((2.6,-1.5,1.),(0,0,0),1.,60,'#ffb27c');area((1.5,2.4,2.2),(0,0,0),.9,130,'#9fc0ff')
    setup(192,192,int(sys.argv[2]) if len(sys.argv)>2 else 48,(0,-4.6,1.25),(.02,0,.08),118,'/tmp/x.png');s=bpy.context.scene;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.view_settings.exposure=.3
    for n,o in S.items(): shot(n,o,sys.argv[1]);print('done',n,flush=True)
