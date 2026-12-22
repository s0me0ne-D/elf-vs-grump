"""Room plates for the game. Usage: plates.py out_dir plate [plate...]   plates: dark, lit, sign, portrait, mask_tree, mask_chair"""
import sys,os,time
import detail,room as R
from detail import *
out,todo=sys.argv[1],sys.argv[2:];W,HH=1920,1080
def shot(name,spp,border=None,alpha=None,parts=None):
    s=bpy.context.scene;r=s.render;r.use_border=r.use_crop_to_border=bool(border)
    if border: r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=border
    s.cycles.samples=spp;r.film_transparent=bool(alpha);r.image_settings.color_mode='RGBA' if alpha else 'RGB'
    if alpha:
        for o in bpy.data.objects: o.visible_camera=o.name in alpha
    r.filepath=os.path.abspath(f'{out}/{name}.png');bpy.ops.render.render(write_still=True);print('done',name,round(time.time()-t),flush=True)
def build(**k):
    R.OPT.update(lit=0,litter=0,sign=('NO CAROLS','(I MEAN IT)'),portrait='portrait.png');R.OPT.update(k);clear();detail._img.clear();rng.__setstate__(state);R.room(1.);R.light();setup(W,HH,24,R.CAM['cam'],R.CAM['to'],R.CAM['lens'],'/tmp/x.png');s=bpy.context.scene;s.cycles.use_light_tree=True;s.view_settings.exposure=.28;print('built',round(time.time()-t),flush=True)
if __name__=='__main__':
    t=time.time();state=rng.__getstate__()
    if 'dark' in todo or 'mask' in todo:
        build()
        if 'dark' in todo: shot('dark',24)
        if 'mask' in todo: P=R.OPT['parts'];ch=lambda n:{n,*[c.name for q in[bpy.data.objects.get(n)] if q for c in q.children_recursive]};[shot('mask_'+p,8,alpha=set().union(*[ch(n) for n in P[p]])) for p in('tree','chair')]
    if 'lit' in todo: build(lit=1.6);shot('lit',24)
    if 'happy' in todo:
        for n,l in(('dark',0),('lit',1.6)): build(lit=l,sign=('MORE CAROLS','(PLEASE)'),portrait='portrait_happy.png');shot('sign_'+n,28,(.585,.60,.67,.73));shot('portrait_'+n,28,(.675,.55,.76,.73))
