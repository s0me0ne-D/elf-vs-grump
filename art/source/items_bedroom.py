"""Inventory icons of the bedroom pranks. Usage: items_bedroom.py out_dir [samples]"""
from items import *
import kit
from kit import *
from kitchen import ribbon_bow
from bedroom import teddy,shoe,jumper
def teddy_(): teddy((0,.05,-.50),.98)
def shoes_(): shoe((.06,.16,-.12),-66,True).scale=(2.35,)*3;shoe((.16,-.14,-.40),-58,True).scale=(2.35,)*3
def jumper_():
    jm=imgmat('jump',jumper(),.95,(1.10,.98),'XZ',(.5,.52),Sheen_Weight=.4);jm.tex.extension='EXTEND';jm.bump(jm.noise(jm.co(),60,5),.4,.004);f=lambda p:np.maximum(su(ell(p,(0,0,-.05),(.31,.075,.42)),np.minimum(cap(p,(-.20,0,.22),(-.42,-.02,-.22),.10,.075),cap(p,(.20,0,.22),(.42,-.02,-.22),.10,.075)),.06),-p[...,2]-.36);q=sculpt('jump',lambda p:np.maximum(f(p),-ell(p,(0,-.03,.36),(.105,.12,.085))),(-.56,-.14,-.44),(.56,.12,.44),.016,jm.m);group('jp',[q],(0,0,.02),0,1.15)
def bell_():
    d=M('dk','#120a05',.6).m;bell((0,0,.0),.34,G.brass,d);ribbon_bow(V(0,-.12,.46),.30)
def flakes():
    pw=M('paper','#f4efe4',.9).m
    for (x,z,R,rot,y) in((-.12,.08,.46,.2,0),(.28,-.26,.30,.5,-.12)):
        c=V(x,y,z)
        for q in range(6):
            a=q*math.pi/3+rot;u=V(math.cos(a),0,math.sin(a));tube([c,c+u*R],.028,pw)
            for f,l in((.45,.36),(.74,.24)):
                for w in(-.95,.95): tube([c+u*R*f,c+u*R*f+V(math.cos(a+w),0,math.sin(a+w))*R*l],.022,pw)
def key():
    b=oldbrass('kb','#c39a3a');o=[tube([(.20*math.cos(a),0,.38+.20*math.sin(a)) for a in np.linspace(0,6.283,26)],.045,b),tube([(0,0,.18),(0,0,-.52)],.045,b),box((.11,0,-.42),(.09,.03,.05),b,.01),box((.09,0,-.27),(.07,.03,.04),b,.01),lathe([(0,-.03),(.075,-.03),(.085,0),(.075,.03),(0,.03)],b,(0,0,.13),24)];group('key',o,(-.05,0,0),0,1.).rotation_euler=(0,math.radians(28),0);ribbon_bow(V(.18,-.08,.38),.16)
def brush():
    w=pbr('hd','wood_table_worn',.6,'#b9763c',.3,.6,.004).m;t=M('fer','#b9bcc0',.25,Metallic=1.).m;p=M('wht','#f3e8d0',.25,Coat_Weight=.8).m;o=[lathe([(0,-.62),(.03,-.60),(.055,-.45),(.04,-.15),(.05,.06),(0,.06)],w,(0,0,0),28),lathe([(.052,.05),(.058,.22),(0,.22)],t,(0,0,0),28)];h=fm=attrhair('brs',.5,.6,1.,.1);n=5200;a=rng.random(n)*6.283;r=np.sqrt(rng.random(n))*.052;b=np.stack([r*np.cos(a),r*np.sin(a),np.full(n,.20)],1);tt=np.linspace(0,1,5)[None,:,None];P=b[:,None]*(1+.6*np.sin(tt*2.6)*V(1,1,0)*.6)+V(0,0,.34)*tt;P[:,:,:2]*=(1-.75*tt**4);cv=curvesP('brs',P,np.full((1,5),.0035),h,L3('#4a3322'));o.append(cv);o.append(sculpt('tip',lambda p:ell(p,(0,0,.46),(.062,.062,.12))+.008*np.sin(p[...,2]*40),(-.1,-.1,.32),(.1,.1,.62),.01,p));group('br',o,(.10,-.02,-.02),0,1.05).rotation_euler=(0,math.radians(32),0)
    lathe([(0,-.12),(.22,-.12),(.24,-.10),(.24,.10),(.22,.12),(.20,.10),(0,.10)],M('pot','#2f5b66',.2,Coat_Weight=.7).m,(-.24,.0,-.36),44);lathe([(0,.085),(.205,.105)],p,(-.24,0,-.36),40)
def strings():
    b=oldbrass('sb','#c9a24a');s=M('sil','#d5d8dc',.2,Metallic=1.).m
    for k in range(5): tube([((.34+.012*k)*math.cos(a)+.006*k,-.03+.016*k,(.34+.010*k)*math.sin(a)-.02) for a in np.linspace(0,6.283,44)],.013,(b,s)[k%2])
    tube([(.36,-.02,.0),(.46,-.03,.28),(.42,-.04,.52)],.012,s);tube([(-.34,-.02,.1),(-.50,-.03,.30),(-.44,-.04,.50)],.012,b);ribbon_bow(V(0,-.10,-.36),.20,'#2c6a4c');n=M('note','#d9a23a',.4).m;ball((-.07,-.05,-.08),.085,n).scale[2]*=.75;tube([(.005,-.05,-.07),(.005,-.05,.24),(.11,-.05,.14)],.024,n)
if __name__=='__main__':
    clear();materials(1);w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#8a6a4a');b.inputs[1].default_value=.7
    S={n:made(f) for n,f in(('teddy',teddy_),('shoes',shoes_),('jumper',jumper_),('bell',bell_),('flakes',flakes),('key',key),('brush',brush),('strings',strings))}
    area((-2,-3,3),(0,0,0),1.2,170,'#ffe2ba');area((2.6,-1.5,1.),(0,0,0),1.,60,'#ffb27c');area((1.5,2.4,2.2),(0,0,0),.9,130,'#9fc0ff')
    setup(192,192,int(sys.argv[2]) if len(sys.argv)>2 else 48,(0,-4.6,1.25),(.02,0,.08),118,'/tmp/x.png');s=bpy.context.scene;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.view_settings.exposure=.3
    for n,o in S.items(): shot(n,o,sys.argv[1]);print('done',n,flush=True)
