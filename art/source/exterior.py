"""What surrounds the rooms: a snowy roof edge with icicles, and a snow bank in front of the cellar wall. Both strips repeat sideways.
Usage: exterior.py out_dir [samples] [scale]"""
import sys,os,math
from kit import *
U=238.7;L=1600/U   # stage pixels per unit, length of a strip
def snowmat():
    s=M('snowx','#e9f0ff',.6,Subsurface_Weight=.35,Subsurface_Scale=.05);s.bump(s.noise(s.co(),26,9,.72),.5,.03);return s.m
def per(x,k,seed): return sum(math.sin(2*math.pi*(x/L)*n+seed*n*1.7+n*n)/n**.7 for n in k)   # waves that fit the length, so the ends match
def sheet(name,f,z0,z1,nz_,mat):
    nx=520;v=[f(-L/2-.4+(L+.8)*i/nx,j/nz_) for j in range(nz_+1) for i in range(nx+1)];return mesh(name,v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz_) for i in range(nx)],mat)
def wrap(fn,xs):
    for x in xs:
        for k in(-1,0,1):
            if abs(x+k*L)<L/2+.35: fn(x+k*L,x)
def eave():
    """300 px high: eave board, shingles, thick snow above, icicles"""
    sn=snowmat();sh=pbr('shing','rough_wood',.9,'#4c3324',.6,1.4,.02,rot=(0,0,0),grime=.8,var=.6,wear=.4,wearcol='#8a6a4a',vary=1.).m
    hewn((0,-.02,.09),(L/2+.4,.08,.10),G.beam,.006,.05,None,.2)
    r=np.random.default_rng(4);n=int(L/.17)
    for row in range(3):
        for i in range(n):
            x=-L/2+(i+.5*(row%2)+.5)*L/n;st=np.random.default_rng(row*100+i);t=st.uniform(-3,3)
            for k in(-1,0,1):
                if abs(x+k*L)<L/2+.3: hewn((x+k*L,-.12+.10*row,.23+.13*row),(L/n/2-.004,.016,.13),sh,.004,.02,(-38,0,t),.3)
    lip=lambda x:.31+.040*per(x,(3,5,8,13),1.);st=np.random.default_rng(3);bumps=[(st.uniform(-L/2,L/2),st.uniform(.15,.9),st.uniform(.05,.16),st.uniform(-.03,.045)) for _ in range(70)]
    def f(x,t):
        z=lip(x)+t*.86+.030*per(x,(4,7,11),2.)*t;y=-.30-.09*math.sin(min(1,t*7)*math.pi)+t*1.25;d=0
        if t>.86: q=(t-.86)/.14;z-=.10*(1-math.sqrt(max(0,1-q*q)));y+=.25*q
        for bx,bt,br,bh in bumps:
            dx=(x-bx+L/2)%L-L/2;d+=bh*math.exp(-(dx*dx+((t-bt)*.9)**2)/(br*br))
        return (x,y-d-.05*min(1,t*12),z-.10*max(0,1-t*9)**2+d*.5)
    sheet('roofsnow',f,0,1,110,sn).modifiers.new('s','SOLIDIFY').thickness=.05
    ice=M('icicle','#cfe2ff',.08,Transmission_Weight=.5,IOR=1.31,Coat_Weight=.6).m;st=np.random.default_rng(9)
    for x in np.arange(-L/2,L/2,.075):
        x+=st.uniform(-.03,.03);h=st.uniform(.05,.12)+(st.random()<.3)*st.uniform(.05,.16);rr=.010+h*.06
        for k in(-1,0,1):
            if abs(x+k*L)<L/2+.2: lathe([(0,.03),(rr,.03),(rr,0),(rr*.8,-h*.3),(rr*.45,-h*.7),(.001,-h)],ice,(x+k*L,-.385,lip(x)-.095),12)
def bank():
    """240 px high: cellar stones, drifts, a few buried firs"""
    sn=snowmat();relief('cellar','rock_wall_12',1.6*L/6.7,'#6a5c4e','x',-L/2-.4,L/2+.4,-1.1,.02,.0,-1,None,.05,.06)
    hewn((0,-.06,-.03),(L/2+.4,.10,.07),G.beam,.006,.05,None,.2)
    f=lambda x,t:(x,-.18-1.9*t-.05*per(x,(3,7),2.)*t,-.36+.10*per(x,(2,3,5),1.3)*(1-.6*t)-.85*t**1.4+.022*per(x,(9,14),.4)+.012*per(x,(17,23,31),t*3))
    sheet('drift',f,0,1,60,sn)
    nm=attrhair('pine',.5,.6,1.,.3)
    def fir(x,k0):
        s=.18+.05*math.sin(k0*7);st=np.random.default_rng(int((k0+9)*1000));n=5200;t=st.random(n)**.7;a=st.random(n)*6.283;R=(1-t)*.42*(.6+.4*np.abs(np.sin(t*24)))*s*1.6;p=np.stack([x+R*np.cos(a)*st.uniform(.4,1,n),-.62+R*np.sin(a),-.66+t*2.*s],1);d=unit(np.stack([np.cos(a),np.sin(a),-.35+0*a],1));tt=np.linspace(0,1,3)[None,:,None];curvesP('pine',p[:,None]+d[:,None]*tt*.15*s,.012*s*(1-.8*np.linspace(0,1,3)[None]),nm,np.where((st.random(n)<.38)[:,None],L3('#dfe9fb'),L3('#244a3c')))
    wrap(fir,(-2.75,-2.45,-.4,.55,1.95,2.3))
def shoot(name,z0,z1,out,spp,k):
    c=bpy.data.cameras.new('c');c.type='ORTHO';h=(z1-z0);c.ortho_scale=L;o=link(bpy.data.objects.new('c',c));o.location=(0,-8,(z0+z1)/2);o.rotation_euler=(math.radians(90),0,0)
    setup(int(1600*k),round(h*U*k),spp,(0,-9.6,1.95),(0,0,1.6),46,out);s=bpy.context.scene;s.camera=o;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.view_settings.exposure=.2;s.render.filepath=out;bpy.ops.render.render(write_still=True);print('done',name,flush=True)
if __name__=='__main__':
    out=os.path.abspath(sys.argv[1]);spp=int(sys.argv[2]) if len(sys.argv)>2 else 32;k=float(sys.argv[3]) if len(sys.argv)>3 else 1.
    for name,fn,z0,z1 in(('eave',eave,-.0,300/U),('snowbank',bank,-240/U,.0)):
        clear();detail_img=__import__('detail')._img.clear();materials(1);fn();w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#3a4a86');b.inputs[1].default_value=.42
        d=bpy.data.lights.new('moon','SUN');d.energy=2.2;d.color=lin('#a9c2ff')[:3];d.angle=.05;q=link(bpy.data.objects.new('moon',d));q.rotation_euler=(math.radians(66),0,math.radians(-58));d=bpy.data.lights.new('warm','SUN');d.energy=.35;d.color=lin('#ffb26a')[:3];d.angle=.3;q=link(bpy.data.objects.new('warm',d));q.rotation_euler=(math.radians(80 if name=='eave' else 60),0,math.radians(20))
        shoot(name,z0,z1,f'{out}/{name}.png',spp,k)
