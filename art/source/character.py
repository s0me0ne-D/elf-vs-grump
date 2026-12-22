"""Render one character alone. Usage: character.py g|e width height samples density [x0,y0,x1,y1]"""
import sys,time;sys.path.insert(0,'.');t=time.time()
from chars import *
who=sys.argv[1];W,H,spp,d=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
clear();w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.28,.38,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
box((0,0,-.05),(6,6,.05),M('fl','#5a4030',.6).m,0);box((0,2,2),(6,.1,3),M('wl','#30403e',.8).m,0)
if who=='g': group('G',grump(.013,d),(0,0,0),-12);k=(0,-5.6,1.25),(0,0,.95),82
else: group('E',elf(.007,d),(0,0,0),14);k=(0,-4.4,1.0),(0.02,0,.82),84
print('built',time.time()-t)
area((-2.2,-3.0,3.0),(0,0,1.),.8,170,'#ffe0b8');area((3,-.6,2.2),(0,0,1),.8,150,'#8fb0ff');area((-1,1.4,3),(0,0,1.2),.8,90,'#ffb878')
setup(W,H,spp,*k,os.path.abspath(who+'.png'))
if len(sys.argv)>6: r=bpy.context.scene.render;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=[float(x) for x in sys.argv[6].split(',')]
bpy.ops.render.render(write_still=True);print('done',time.time()-t)
