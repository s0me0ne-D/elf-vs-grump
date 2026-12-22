"""Finishing: adds the simulated fire (fire.py), soft glow and a light grade. Usage: post.py in.png fire.png out.png"""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;a=np.asarray(im,np.float32)/255;y,x=np.mgrid[0:H,0:W].astype(np.float32);x/=W;y/=H;w=np.array([.3,.59,.11],np.float32)
# the fire burns between the logs, behind the grate; the matte is measured from the fixed camera in room.py
fw,fh=round(W*.121),round(H*.235);fx,fy=round(W*.4985-fw/2),round(H*.808-fh);f=np.asarray(Image.open(sys.argv[2]).convert('RGB').resize((fw,fh),Image.LANCZOS),np.float32)/255
mt=Image.new('L',(W,H),255);d=ImageDraw.Draw(mt);d.rounded_rectangle((W*.4676,H*.7535,W*.5278,H*.7765),W*.002,fill=42)
for b in range(9): c=.4551+b*.01121;d.rectangle((W*(c-.0009),H*.778,W*(c+.0009),H*.809),fill=0)
for c in(.7895,.8040): d.rectangle((W*.4505,H*(c-.0012),W*.5495,H*(c+.0012)),fill=0)
mt=np.asarray(mt.crop((fx,fy,fx+fw,fy+fh)).filter(ImageFilter.GaussianBlur(W/3200)),np.float32)[...,None]/255
r=a[fy:fy+fh,fx:fx+fw];r[:]=1-(1-r)*(1-f*mt)
s=Image.fromarray((np.clip((a-.74)/.26,0,1)*a*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR);k=W/1920
gl=sum(np.asarray(s.filter(ImageFilter.GaussianBlur(r*k)).resize((W,H),Image.BICUBIC),np.float32)/255*q for r,q in((2.5,.28),(10,.28),(28,.22)));a=1-(1-a)*(1-np.clip(gl,0,1))
v=1-.26*np.clip(((x-.5)**2*2.6+(y-.52)**2*2.2)-.2,0,1);a=a*v[...,None];q=(a@w)[...,None];a=np.clip(q+(a-q)*1.05,0,1);a=a+.08*(a*a*(3-2*a)-a)+.008
o=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2*k,45,2));o.save(sys.argv[3],**({'quality':94} if sys.argv[3].endswith('jpg') else {}))
