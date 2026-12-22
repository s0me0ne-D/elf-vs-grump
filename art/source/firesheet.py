"""Bake a looping fire for the game. Usage: firesheet.py out_dir"""
import sys,os,fire
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from multiprocessing import Pool
N,F=22,8
def seq(a):
    """the simulation, keeping every third step; the tail is blended into the head so the loop has no seam"""
    seed,n,cool=a;src=open(fire.__file__).read().split("if __name__")[0].replace("if t>=steps-2: out+=T/2","if t>=100 and (t-100)%3==0: keep.append(T.copy())").replace("def layer(","keep=[]\ndef layer(")
    g={'__file__':fire.__file__};exec(src,g);g['layer'](seed,100+3*(N+F),n,cool);K=g['keep']
    return [K[i] if i>=F else K[i]*(i/F)+K[i+N]*(1-i/F) for i in range(N)]
if __name__=='__main__':
    with Pool(3) as p: L=p.map(seq,[(3,11,.0085),(8,11,.0095),(27,12,.0115)])
    S=1600;w,h=round(S*.121),round(900*.235);W,H=S,900;fx,fy=round(W*.4985-w/2),round(H*.808-h)
    mt=Image.new('L',(W*2,H*2),255);d=ImageDraw.Draw(mt);W2,H2=W*2,H*2;d.rounded_rectangle((W2*.4676,H2*.7535,W2*.5278,H2*.7765),W2*.002,fill=42)
    for b in range(9): c=.4551+b*.01121;d.rectangle((W2*(c-.0009),H2*.778,W2*(c+.0009),H2*.809),fill=0)
    for c in(.7895,.8040): d.rectangle((W2*.4505,H2*(c-.0012),W2*.5495,H2*(c+.0012)),fill=0)
    mt=np.asarray(mt.resize((W,H),Image.LANCZOS).crop((fx,fy,fx+w,fy+h)),np.float32)[...,None]/255
    for name in('fire','magic'):
        out=Image.new('RGB',(w*N//2,h*2))
        for i in range(N):
            T=[l[i] for l in L];I=1-np.exp(-2.3*sum(fire.colour(t)*g for t,g in zip(T,(1.,.75,.65))))
            if name=='magic':
                hue=np.linspace(0,1,fire.H)[:,None]*1.1+np.linspace(-.35,.35,fire.W)[None]+i/N;k=np.stack([.55+.45*np.cos(6.283*(hue+o)) for o in(.05,.40,.72)],-1);v=sum(t**1.3*g for t,g in zip(T,(1.,.75,.65)))[...,None];I=1-np.exp(-2.6*(v*k+.55*np.clip(v-.5,0,2)**2))
            im=Image.fromarray((np.clip(I[::-1],0,1)*255).astype(np.uint8)).resize((w,h),Image.LANCZOS);im=Image.fromarray((np.asarray(im)*mt).astype(np.uint8));out.paste(im,(i%(N//2)*w,i//(N//2)*h))
        out.save(f'{sys.argv[1]}/{name}.webp',quality=72,method=6);print(name,out.size,'at',fx,fy,w,h,os.path.getsize(f'{sys.argv[1]}/{name}.webp'))
