"""Every movement of the two characters as a pose dictionary over time t in 0..1. -Y is forward, angles in degrees."""
from math import sin,cos,pi
def ease(t): t=max(0.,min(1.,t));return t*t*(3-2*t)
def step(ph,stride,lift):
    """foot path: planted and sliding back for half the cycle, then lifted forward"""
    ph%=1
    if ph<.5: return (0,-stride+4*stride*ph,0),0.
    u=(ph-.5)*2;return (0,stride-2*stride*ease(u),lift*sin(pi*u)**.8),-26*sin(pi*u)*(1-u)*2+14*sin(pi*u)*u
# ------------------------------------------------ elf
def elf_walk(t):
    a,pa=step(t,.115,.105);b,pb=step(t+.5,.115,.105);w=2*pi*t
    return dict(face=34,root=(0,-.01,-.028+.016*cos(2*w)),hips=(10,3*sin(w),4*sin(w)),body=(6,-3*sin(w),-5*sin(w)),head=(-10+2*cos(2*w),0,-16+3*sin(w)),foot1=a,pitch1=pa,**{'foot-1':b,'pitch-1':pb,'arm-1':((2*sin(2*w),0,0),(0,0,0))},arm1=((8*sin(w),0,0),(5*cos(w),0,0)),bells=(9*sin(w+.9),6*sin(2*w),0))
def elf_idle(t):
    w=2*pi*t;look=14*sin(w)
    return dict(face=16,root=(.01*sin(w),0,-.010+.007*cos(2*w)),hips=(2,1.5*sin(w),0),body=(2,-1.5*sin(w),look*.25),head=(-2+1.5*cos(2*w),2*sin(w),look-6),arm1=((3*cos(2*w),0,2*sin(w)),(0,0,0)),foot1=(.03,-.03,0),**{'foot-1':(-.03,.03,0)},bells=(4*sin(2*w),4*cos(w),0))
def elf_search(t):
    w=2*pi*t;k=sin(w);r=lambda s:((s*.35,-.80,.02+.16*s*k),(-s*.10,-.9,.12-.26*s*k))
    return dict(face=138,root=(.02*k,.03,-.055+.012*cos(2*w)),hips=(20,5*k,6*k),body=(16,-4*k,5*k),head=(-8+4*cos(2*w),4*k,-8*k),foot1=(.05,-.04,0),aim1=((.40,-.80,.42+.16*k),(-.05,-.9,.40-.2*k)),**{'foot-1':(-.05,.05,0),'aim-1':r(-1)},bells=(12*sin(2*w),8*k,0))
def elf_joy(t):
    w=2*pi*t;h=abs(sin(w));d=1-h;k=1 if t<.5 else -1
    return dict(face=12*k*h,root=(0,0,.13*h-.04*d*d),hips=(-3,6*k*h,0),body=(-5*h+5*d,-4*k*h,8*k*h),head=(-8*h,8*k*h,0),foot1=(.05*h,-.06*h*(k>0)+.02*h,.13*h+(.05*h if k>0 else 0)),pitch1=22*h,aim1=((.95,-.25,.10+.45*h),(.75,-.25,.75)),**{'foot-1':(-.05*h,-.06*h*(k<0)+.02*h,.13*h+(.05*h if k<0 else 0)),'pitch-1':22*h,'aim-1':((-.7,-.25,.25+.65*h),(-.35,-.2,.9))},bells=(14*cos(w),16*sin(2*w),0))
def elf_shock(t):
    j=sin(pi*min(1,t*1.6));q=3*sin(2*pi*t*4)
    return dict(face=14,root=(0,.02,.09*j),hips=(-6,0,0),body=(-9,q*.5,0),head=(-7,q,0),foot1=(.04,0,.10*j),aim1=((.95,-.3,.20),(.65,-.35,.75)),**{'foot-1':(-.04,0,.07*j),'aim-1':((-.85,-.25,.25),(-.30,-.40,.85))},bells=(6*q,22*j,0))
# ------------------------------------------------ grump
def grump_walk(t):
    a,pa=step(t,.13,.085);b,pb=step(t+.5,.13,.085);w=2*pi*t
    return dict(face=46,root=(0,0,.022*abs(sin(w))),body=(4,5.5*sin(w),6*sin(w)),head=(-2+2*cos(2*w),-4*sin(w),-8-5*sin(w)),foot1=a,pitch1=pa*.7,**{'foot-1':b,'pitch-1':pb*.7,'arm-1':((-24*sin(w),0,0),(-10-8*sin(w),0,0))},arm1=((4*sin(2*w),0,0),(0,0,0)),mug=(3*sin(w),4*sin(w),0))
def grump_warm(t):
    """back to the room, looking at the wall or warming his hands"""
    w=2*pi*t;r=lambda s:((s*.75,-.55,-.35),(-s*.10,-.9,.12+.12*sin(w+s)))
    return dict(face=168,root=(.012*sin(w),0,0),body=(1,2.5*sin(w),2*sin(w)),head=(-4+2*cos(w),-2*sin(w),9*sin(w)),aim1=r(1),**{'aim-1':r(-1)})
def grump_doze(t):
    """asleep in the armchair; placed by the real position of the seat"""
    w=2*pi*t;b=.5-.5*cos(w)
    return dict(at=(2.50,1.42,.40),face=-26,body=(-9,3,0),squash=(1+.018*b,1+.022*b,1+.014*b),head=(17-5*b,11,8),foot1=(.03,-.30,.20),pitch1=-24,**{'foot-1':(-.03,-.30,.20),'pitch-1':-24,'arm-1':((6,10,0),(0,0,0))},arm1=((8,0,0),(-4*b,0,0)))
def grump_shock(t):
    j=sin(pi*min(1,t*1.5));q=2.5*sin(2*pi*t*4);r=lambda s:((s*.9,-.25,.10+.30*j),(s*.45,-.35,.75))
    return dict(face=6,root=(0,.02,.12*j),squash=(1-.05*j,1-.05*j,1+.07*j),body=(-6,q,0),head=(-6,q,0),foot1=(.03,0,.10*j),aim1=r(1),**{'foot-1':(-.03,0,.10*j),'aim-1':r(-1)},mug=(0,18*j,0))
def grump_angry(t):
    w=2*pi*t;k=sin(2*w);l=max(0,sin(w));m=max(0,-sin(w));r=lambda s:((s*.85,-.35,-.05+.12*s*k),(s*.25,-.55,.60+.45*s*k))
    return dict(face=-14,root=(0,0,.02*abs(sin(w))),body=(7+2*k,5*sin(w),4*sin(w)),head=(4+3*k,-3*sin(w),7*sin(w*2)),foot1=(0,-.04*l,.11*l),pitch1=-12*l,aim1=r(1),**{'foot-1':(0,-.04*m,.11*m),'pitch-1':-12*m,'aim-1':r(-1)},mug=(0,9*k,0))
def grump_happy(t):
    w=2*pi*t;k=sin(w);u=abs(k)
    return dict(face=10*k,root=(.05*k,0,.025*u),squash=(1+.015*(1-u),1+.015*(1-u),1-.03*(1-u)),body=(-3,8*k,0),head=(-5,7*k,6*k),foot1=(.02,0,.05*max(0,-k)),aim1=((.8,-.35,-.02+.12*k),(.10,-.6,.75)),**{'foot-1':(-.02,0,.05*max(0,k)),'aim-1':((-.9,-.25,.05-.30*k),(-.55,-.35,.65-.35*k))},mug=(0,-6*k,0))
