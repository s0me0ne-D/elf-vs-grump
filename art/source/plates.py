"""Room plates for the game. Usage: plates.py room out_dir plate [plate...]   rooms: living, hall, kitchen, bedroom   plates: dark, mask, lit, happy
"happy" renders only the parts of the room that a finished prank changes."""
import sys,os,time,json,importlib
import detail
from detail import *
from kit import LINE as decor_line
W,HH=1920,1080
def boxes(M): return {k:(x0/1600,1-y1/900,x1/1600,1-y0/900) for k,(x0,y0,x1,y1) in M.PATCHES.items()}   # stage pixels -> render border
def whole(M): v=getattr(M,'VIEW',None);return v and (v[0]/1600,1-v[3]/900,v[2]/1600,1-v[1]/900)   # the hall is only a narrow slice of the usual frame
class Living:
    """the first room keeps its own older interface"""
    PATCHES=dict(sign=(936,243,1072,360),portrait=(1080,243,1216,405));MASKS=dict(tree=('tree',),chair=('chair',));LIT=1.6
    def __init__(s): import room as R;s.R=R;s.OPT=R.OPT;s.CAM=R.CAM;s.light=R.light
    def build(s,lit,done): d=bool(done);s.R.OPT.update(lit=lit,litter=0,sign=('MORE CAROLS','(PLEASE)') if d else ('NO CAROLS','(I MEAN IT)'),portrait='portrait_happy.png' if d else 'portrait.png');s.R.room(1.)
def shot(name,spp,border=None,alpha=None):
    border=border or whole(M)
    s=bpy.context.scene;r=s.render;r.use_border=r.use_crop_to_border=bool(border)
    if border: r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=border
    s.cycles.samples=spp;r.film_transparent=bool(alpha);r.image_settings.color_mode='RGBA' if alpha else 'RGB'
    if alpha:
        for o in bpy.data.objects: o.visible_camera=o.name in alpha
    r.filepath=os.path.abspath(f'{out}/{name}.png');bpy.ops.render.render(write_still=True);print('done',name,round(time.time()-t),flush=True)
def build(lit,done=()):
    clear();detail._img.clear();rng.__setstate__(state);M.build(lit,done);M.light();setup(W,HH,24,M.CAM['cam'],M.CAM['to'],M.CAM['lens'],'/tmp/x.png');s=bpy.context.scene;s.cycles.use_light_tree=True;s.view_settings.exposure=.28;print('built',round(time.time()-t),flush=True)
if __name__=='__main__':
    room,out,todo=sys.argv[1],sys.argv[2],sys.argv[3:];os.makedirs(out,exist_ok=True);M=Living() if room=='living' else importlib.import_module(room);t=time.time();state=rng.__getstate__()
    json.dump(dict(view=getattr(M,'VIEW',(0,0,1600,900)),patches=M.PATCHES,masks=list(M.MASKS),line=getattr(M,'LINE',decor_line)),open(f'{out}/room.json','w'))   # what pack.py needs to know
    if 'dark' in todo or 'mask' in todo:
        build(0)
        if 'dark' in todo: shot('dark',24)
        if 'mask' in todo: P=M.OPT['parts'];ch=lambda n:{n,*[c.name for q in[bpy.data.objects.get(n)] if q for c in q.children_recursive]};[shot('mask_'+k,8,alpha=set().union(*[ch(n) for p in ps for n in P[p]])) for k,ps in M.MASKS.items()]
    if 'lit' in todo: build(M.LIT);shot('lit',24)
    if 'happy' in todo:
        for n,l in(('dark',0),('lit',M.LIT)): build(l,tuple(M.PATCHES));[shot(f'{k}_{n}',28,b) for k,b in boxes(M).items()]
