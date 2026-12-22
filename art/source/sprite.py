"""Render the frames of one character in one mood. Usage: sprite.py job out_dir   (jobs are listed in JOBS)"""
import sys
from rig import *
import moves
LANE=-1.10
def stage(W,H,spp):
    """the light of the room without the room: warm lamps in front, blue window behind, fire glow and brown floor bounce"""
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#5a3c26');b.inputs[1].default_value=.42
    area((-2.6,-5.0,3.1),(0,LANE,.9),.9,310,'#ffd6a8');area((3.4,-4.2,2.3),(0,LANE,.9),1.1,150,'#ffb27c');area((-2.6,1.9,2.6),(0,LANE,.8),.8,230,'#86adff');area((.3,-6.5,1.5),(0,LANE,.9),2.2,95,'#ffe6cc');area((2.6,1.6,2.4),(0,LANE,.9),.9,125,'#ffb878');area((0,.6,2.9),(0,LANE,1.),1.,65,'#ffc188')
    f=box((0,-1.,-.052),(4,3,.05),M('fl','#5a3620',.7).m,0);f.visible_camera=False
    setup(W,H,spp,(0,-9.6,1.95),(0,0,1.60),46,'/tmp/x.png');s=bpy.context.scene;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.view_settings.exposure=.28;s.cycles.use_light_tree=True;s.render.use_persistent_data=False
def character(who,mood,dens,look=None):
    k={'look':look} if look else {}
    if who=='elf': return Rig(elf(.0085,dens,mood,stand=True,**k),elf_weights),elf_bones
    return Rig(grump(.015,dens,mood,**k),grump_weights),grump_bones
# job: who, mood, where he looks, samples, [(movement, frames)], part of the 1600 x 900 stage to render
MID=(.30,0,.70,.80)
JOBS={'elf':('elf','sneak',None,14,[('walk',10),('idle',8),('search',6)],MID),'elf_joy':('elf','joy',(0,-1,.05),11,[('joy',8)],MID),'elf_shock':('elf','shock',(.5,-1,.1),11,[('shock',5)],MID),
'grump':('grump','grumpy',(-.25,-1,-.1),11,[('walk',10),('warm',6)],MID),'grump_angry':('grump','angry',None,11,[('angry',8)],MID),'grump_shock':('grump','shock',(0,-1,-.1),11,[('shock',5)],MID),
'grump_happy':('grump','happy',(0,-1,0),11,[('happy',8)],MID),'grump_doze':('grump','sleep',None,11,[('doze',8)],(.66,0,1,.75)),
'grump_kitchen':('grump','grumpy',None,11,[('stir',8),('sip',14)],MID),
'elf_stairs':('elf','sneak',None,11,[('up',8),('down',8)],MID),'grump_stairs':('grump','grumpy',None,11,[('up',8),('down',8)],MID),'grump_nap':('grump','sleep',None,11,[('nap',8)],(.45,.1,.85,.95))}
if __name__=='__main__':
    who,mood,look,spp,todo,border=JOBS[sys.argv[1]];out=os.path.abspath(sys.argv[2]);os.makedirs(out,exist_ok=True)
    clear();r,bones=character(who,mood,.6,look);stage(1600,900,spp);R=bpy.context.scene.render;R.use_border=R.use_crop_to_border=True;R.border_min_x,R.border_min_y,R.border_max_x,R.border_max_y=border
    for name,n in todo:
        for i in range(n):
            p=getattr(moves,f'{who}_{name}')(i/n);at=p.get('at',(0,0,0));p['at']=(at[0],at[1]+LANE,at[2]);p['size']=(1.0 if who=='elf' else .92,)*3
            r.pose(bones(p));R.filepath=f'{out}/{who}_{name}_{i:02d}.png';bpy.ops.render.render(write_still=True);print(R.filepath,flush=True)
