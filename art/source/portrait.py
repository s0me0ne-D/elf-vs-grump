from chars import *
from PIL import Image,ImageFilter
import os
clear();w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.04,.03,1)
group('G',grump(.018,.35),(0,0,0),18);b=M('bk','#4a3a26',.9);b.l(b.ramp(b.noise(b.co(),1.6,6),[(.3,'#2c2417'),(.7,'#6b5433')]),b.b.inputs['Base Color']);mesh('bk',[(-3,1.2,-1),(3,1.2,-1),(3,1.2,4),(-3,1.2,4)],[(0,1,2,3)],b.m)
area((-2,-3,2.8),(0,0,1.4),.8,170,'#ffdcb0');f=os.path.abspath('portrait.png');setup(600,440,14,(0,-5,1.45),(0,0,1.36),98,f);bpy.ops.render.render(write_still=True)
im=Image.open(f).convert('RGB').filter(ImageFilter.ModeFilter(7)).filter(ImageFilter.SMOOTH);im.save(f)
