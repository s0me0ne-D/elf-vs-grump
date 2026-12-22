"""Turn the renders into game assets. Usage: pack.py renders_dir plates_dir fire_dir assets_dir"""
import sys,os,glob,json,math
import numpy as np
from PIL import Image,ImageFilter
out_,pl,fi,dst=sys.argv[1:5];S=(1600,900);ANCH=(800,841)
def project(X,Y,Z):
    """room coordinates -> stage pixels, for the fixed camera of room.py"""
    f=np.array([0,9.6,-.35]);f/=np.linalg.norm(f);u=np.array([0,-f[2],f[1]]);r=np.array([X,Y+9.6,Z-1.95]);d=r@f;k=1600*46/36;return 800+k*X/d,450-k*(r@u)/d
def grade(im,plate):
    """the finishing pass of the approved sample: a soft glow and vignette on plates, the same contrast on everything"""
    a=np.asarray(im.convert('RGB'),np.float32)/255;H,W=a.shape[:2];w=np.array([.3,.59,.11],np.float32)
    if plate:
        y,x=np.mgrid[0:H,0:W].astype(np.float32);x/=W;y/=H;s=Image.fromarray((np.clip((a-.74)/.26,0,1)*a*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR);k=W/1920
        gl=sum(np.asarray(s.filter(ImageFilter.GaussianBlur(r*k)).resize((W,H),Image.BICUBIC),np.float32)/255*q for r,q in((2.5,.28),(10,.28),(28,.22)));a=1-(1-a)*(1-np.clip(gl,0,1));a=a*(1-.26*np.clip(((x-.5)**2*2.6+(y-.52)**2*2.2)-.2,0,1))[...,None]
    q=(a@w)[...,None];a=np.clip(q+(a-q)*1.05,0,1);a=a+.08*(a*a*(3-2*a)-a)+.008;return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.,45,2))
meta={'plate':[1920,1080],'sprites':{},'patches':[]};total=0
def save(im,name,q,**k):
    global total
    p=f'{dst}/{name}.webp';im.save(p,quality=q,method=6,**k);total+=os.path.getsize(p);print(f'{name:14s}{str(im.size):16s}{os.path.getsize(p)//1024} KB')
FPS=dict(elf_walk=24,elf_idle=7,elf_search=9,elf_joy=11,elf_shock=11,grump_walk=12,grump_warm=5,grump_angry=11,grump_shock=9,grump_happy=8,grump_doze=4.5)
for name,fps in FPS.items():
    F=sorted(glob.glob(f'{out_}/{name}_??.png'))
    ox,oy=(1056,225) if name=='grump_doze' else (480,180);ax,ay=(0,0) if name=='grump_doze' else ANCH;C=[]
    for f in F:
        im=Image.open(f).convert('RGBA');al=im.getchannel('A');rgb=np.asarray(im,np.float32);im2=grade(Image.fromarray(rgb[...,:3].astype(np.uint8)),False);im2.putalpha(al);b=al.point(lambda v:255 if v>6 else 0).getbbox();b=(max(0,b[0]-1),max(0,b[1]-1),min(im.width,b[2]+1),min(im.height,b[3]+1));C.append((im2.crop(b),b))
    cols=min(len(C),max(1,3600//max(c.width for c,_ in C)));cw,ch=max(c.width for c,_ in C)+2,max(c.height for c,_ in C)+2;rows=-(-len(C)//cols);sheet=Image.new('RGBA',(cols*cw,rows*ch));fr=[]
    for i,(c,b) in enumerate(C): x,y=i%cols*cw,i//cols*ch;sheet.paste(c,(x,y));fr.append([x,y,c.width,c.height,b[0]+ox-ax,b[1]+oy-ay])
    save(sheet,name,82,alpha_quality=88);meta['sprites'][name]=dict(fps=fps,loop=name not in('elf_shock','grump_shock'),frames=fr)
P={n:Image.open(f'{pl}/{n}.png').convert('RGB') for n in('dark','lit')}
for lit,n in enumerate(('dark','lit')):
    save(grade(P[n],True),n,84);full=P[n].copy();boxes={}
    for k,(x0,y0,x1,y1) in (('sign',(.585,.60,.67,.73)),('portrait',(.675,.55,.76,.73))):
        f=f'{pl}/{k}_{n}.png'
        q=Image.open(f).convert('RGB');X=round(x0*1920);Y=1080-round(y1*1080);full.paste(q,(X,Y));boxes[k]=(X+4,Y+4,X+q.width-4,Y+q.height-4)
    full=grade(full,True)
    for k,b in boxes.items(): save(full.crop(b),f'{k}_{n}',88);meta['patches'].append(dict(id=k,file=f'{k}_{n}',lit=lit,x=b[0]/1.2,y=b[1]/1.2,w=(b[2]-b[0])/1.2,h=(b[3]-b[1])/1.2))
for k in('tree','chair'):
    f=f'{pl}/mask_{k}.png'
    a=Image.open(f).getchannel('A');m=Image.new('RGBA',a.size,(0,0,0,0));m.putalpha(a);save(m.resize((960,540),Image.LANCZOS),'mask_'+k,60,alpha_quality=90)
for k in('bells','dust','paint','hat','mug'): i=Image.open(f'{pl}/{k}.png').convert('RGBA');im=grade(i,False);im.putalpha(i.getchannel('A'));save(im.resize((116,116),Image.LANCZOS),'item_'+k,86)
for k in('fire','magic'): p=f'{fi}/{k}.webp';open(f'{dst}/{k}.webp','wb').write(open(p,'rb').read());total+=os.path.getsize(p)
meta['fire']=dict(n=22,cols=11,w=194,h=212,x=701,y=515)
B=[];Sx=[(-3.3,3.02),(-2.55,3.08),(-.85,3.08),(.85,3.08),(2.55,3.08),(3.3,3.02)]
for (x0,z0),(x1,z1) in zip(Sx,Sx[1:]):
    L=x1-x0;n=max(2,int(L/.21))
    for j in range(n): t=(j+.5)/n;x,y,z=x0+L*t,-.98+.03*math.sin(x0*3+t*5),z0+(z1-z0)*t-.20*min(L,1.7)*4*t*(1-t)*.62;B.append([round(v,1) for v in project(x,y,z-.055)])
meta['bulbs']=B;meta['panes']=[[408,290,75,87],[492,290,63,87],[402,388,80,108],[492,388,64,108]]
json.dump(meta,open(f'{dst}/art.json','w'),separators=(',',':'));print('total',total//1024,'KB')
