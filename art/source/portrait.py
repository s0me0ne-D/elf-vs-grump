"""The two oil paintings of the grump for the living room: portrait.png, and portrait_happy.png after the prank. Usage: portrait.py [portrait|happy]"""
import sys
from rig import *
from items import made,hat
from PIL import Image,ImageFilter
import moves,detail
def paint(name,mood,pose,look,hatted):
    clear();detail._img.clear();w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#6a4a34');b.inputs[1].default_value=.35
    o=grump(.016,.45,mood,look=look)
    if hatted:
        for x in [x for x in o if x.name.startswith('tuft')]: o.remove(x);bpy.data.objects.remove(x)
        h=group('hat',made(hat),(0,.03,1.93),-20,.74);h.rotation_euler[1]=math.radians(5);h['part']='head';o.append(h)
    Rig(o,grump_weights).pose(grump_bones(pose))
    k=M('back','#4a3a30',.9);k.l(k.ramp(k.noise(k.co(),1.3,7),[(.3,'#2a211d'),(.7,'#6b5340')]),k.b.inputs['Base Color']);mesh('back',[(-4,1.6,-1),(4,1.6,-1),(4,1.6,4),(-4,1.6,4)],[(0,1,2,3)],k.m);box((0,0,-.03),(4,3,.03),M('floor','#6b4024',.7).m,0)
    area((-1.6,-4.4,2.6),(0,0,1.3),.9,480,'#ffe2be');area((3.2,-2.4,1.6),(0,0,1.),1.,70,'#ffb27c');area((2.2,1.2,2.8),(0,0,1.2),.7,150,'#9fc0ff')
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),name+'.png');setup(570,685,32,(0,-6.6,1.35),(0,0,1.12 if not hatted else 1.42),118 if not hatted else 112,f);bpy.ops.render.render(write_still=True)
    Image.open(f).convert('RGB').filter(ImageFilter.ModeFilter(5)).filter(ImageFilter.SMOOTH).save(f)
if __name__=='__main__':
    todo=sys.argv[1:] or ['portrait','happy']
    if 'portrait' in todo: paint('portrait','grumpy',dict(face=14,head=(2,0,-6)),(-.35,-1,-.05),False)
    if 'happy' in todo: paint('portrait_happy','happy',moves.grump_happy(.12),(0,-1,0),True)
