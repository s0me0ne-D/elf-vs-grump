"""Fire from a small 2D fluid simulation. Usage: fire.py out.png   (RGB on black, post.py adds it as light)"""
import sys,os
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
from scipy.fft import rfft2,irfft2
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
W,H=320,416
def layer(seed,steps=110,n=11,cool=.009):
    """hot gas released along the logs, rising in a draught, swirling and burning out; returns the heat"""
    q=np.random.default_rng(seed);y,x=np.mgrid[0:H,0:W].astype(np.float32);kx=2*np.pi*np.fft.rfftfreq(W)[None];ky=2*np.pi*np.fft.fftfreq(H)[:,None];k2=kx**2+ky**2;k2[0,0]=1
    u=np.zeros((H,W),np.float32);v=u.copy();T=u.copy();out=u.copy();cx=(np.arange(n)+q.uniform(.1,.9,n))/n*.76*W+.12*W;w=q.uniform(8,21,n);p=q.uniform(0,6.3,n);s=q.uniform(.05,.16,n);pw=q.uniform(.55,1.05,n)*(1.08-1.35*np.abs(cx/W-.5));base=24+6*np.sin(cx*.07)
    gust=[gaussian_filter(q.normal(0,1,(H,W)).astype(np.float32),(14,8),mode='wrap')*37 for _ in range(12)]
    for t in range(steps):
        X,Y=x-u,y-v-3;adv=lambda f:map_coordinates(f,[Y,X],order=1,mode='grid-wrap');u,v,T=adv(u),adv(v),adv(T)
        src=sum(a*(.6+.4*np.sin(p_+s_*t))*np.exp(-((x-c-4*np.sin(.09*t+p_))/w_)**2-((y-b)/7)**2) for c,w_,p_,s_,a,b in zip(cx,w,p,s,pw,base))
        T=np.clip(np.maximum(T,src)*.995-cool,0,1.2);v+=.10*T
        cu=.5*(np.roll(v,-1,1)-np.roll(v,1,1)-np.roll(u,-1,0)+np.roll(u,1,0));m=np.abs(cu);gx=np.roll(m,-1,1)-np.roll(m,1,1);gy=np.roll(m,-1,0)-np.roll(m,1,0);g=np.sqrt(gx*gx+gy*gy)+1e-4;u+=.10*gy/g*cu;v-=.10*gx/g*cu
        z=.95*np.clip(np.minimum(y/14,(H-y)/40),0,1);u=(u+.2*gust[t//5%12]*np.clip(y/90,.15,1))*z;v=v*z
        a,b=rfft2(u),rfft2(v);d=(kx*a+ky*b)/k2;u=irfft2(a-kx*d,s=(H,W)).astype(np.float32);v=irfft2(b-ky*d,s=(H,W)).astype(np.float32)
        if t>=steps-2: out+=T/2
    return out
def colour(T):
    """glowing soot: deep red edges, orange body, yellow-white heart"""
    return np.stack([2.3*T**1.25,1.35*np.clip(T-.05,0,2)**2.0,.75*np.clip(T-.22,0,2)**3.0],-1)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(3) as p: L=p.starmap(layer,[(3,110,11,.0085),(8,120,11,.0095),(27,105,12,.0115)])
    I=1-np.exp(-2.3*sum(colour(T)*g for T,g in zip(L,(1.,.75,.65))));Image.fromarray((np.clip(I[::-1],0,1)*255).astype(np.uint8)).save(sys.argv[1])
