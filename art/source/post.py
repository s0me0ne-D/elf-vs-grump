import sys,numpy as np
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;a=np.asarray(im,np.float32)/255
# fire: map brightness onto a flame gradient, only inside the firebox and only on glowing pixels
y,x=np.mgrid[0:H,0:W];x=x/W;y=y/H
box=(x>.455)&(x<.545)&(y>.66)&(y<.80)
l=a@np.array([.3,.59,.11],np.float32)
m=np.clip((l-.36)/.12,0,1)*np.clip((a[...,0]-.70)/.12,0,1)*box
m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)),np.float32)/255
st=[.36,.52,.66,.80,.95];cs=np.array([[.80,.16,.02],[1,.38,.05],[1,.62,.13],[1,.82,.32],[1,.95,.68]])
g=np.stack([np.interp(l,st,cs[:,i]) for i in range(3)],-1)
a=a*(1-m[...,None])+g*m[...,None]
# lens glow from bright areas, computed at quarter size
s=Image.fromarray((np.clip((a-.72)/.28,0,1)*a*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR)
gl=sum(np.asarray(s.filter(ImageFilter.GaussianBlur(r)).resize((W,H),Image.BICUBIC),np.float32)/255*k for r,k in((3,.35),(12,.35),(30,.25)))
a=1-(1-a)*(1-np.clip(gl,0,1))
v=1-.32*np.clip(((x-.5)**2*2.6+(y-.52)**2*2.2)-.18,0,1);a=a*v[...,None]
# light grade: a little more saturation, gentle S-curve
g0=a@np.array([.3,.59,.11],np.float32);a=np.clip(g0[...,None]+(a-g0[...,None])*1.14,0,1);a=a+.10*(a*a*(3-2*a)-a)+.012
Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(sys.argv[2],**({'quality':94} if sys.argv[2].endswith('jpg') else {}))
