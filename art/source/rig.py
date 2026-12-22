"""Bones for the sculpted characters: every mesh point and hair strand follows a blend of joint matrices."""
from chars import *
T=lambda x,y,z:np.array([[1,0,0,x],[0,1,0,y],[0,0,1,z],[0,0,0,1.]])
def Rx(d): a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[1,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1.]])
def Ry(d): a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1.]])
def Rz(d): a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
def S(x,y,z): return np.diag([x,y,z,1.])
def about(p,M): return T(*p)@M@T(*(-V(*p)))
def rot(r): return Rz(r[2])@Ry(r[1])@Rx(r[0])
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rest_coords(mat,done):
    """textures stick to the rest shape instead of swimming when a limb moves"""
    if mat is None or mat.name in done or not mat.use_nodes: return
    done.add(mat.name);t=mat.node_tree
    for n in [n for n in t.nodes if n.type=='TEX_COORD']:
        L=[l.to_socket for l in n.outputs['Object'].links]
        if L:
            a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='rest'
            for s in L: t.links.new(a.outputs['Vector'],s)
def turn(a,b):
    """smallest rotation that carries direction a onto direction b"""
    a,b=unit(V(*a)),unit(V(*b));v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);R=np.eye(4);R[:3,:3]=np.eye(3)+K+K@K/(1+c+1e-9);return R
def arm(p,s,P):
    """shoulder and elbow rotation, from angles (arm) or from the directions the two bones should point in (aim)"""
    if f'aim{s}' in p:
        P=[V(*q) for q in P];du,df=p[f'aim{s}'];A=turn(P[1]-P[0],du);return A,turn(P[2]-P[1],A[:3,:3].T@V(*df))
    a,b=p.get(f'arm{s}',((0,0,0),(0,0,0)));return rot(a),rot(b)
class Rig:
    def __init__(self,objs,weights):
        bpy.context.view_layer.update();flat=[];done=set()
        def walk(o,part):
            if o.type!='EMPTY': flat.append((o,part))
            for c in o.children: walk(c,c.get('part',part))
        for o in objs:
            if o.parent is None: walk(o,o['part'])
        dg=bpy.context.evaluated_depsgraph_get()
        for o,_ in flat:
            if o.type=='MESH': a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT');c=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',c);a.data.foreach_set('vector',c)
        dg.update();self.items=[];kill=set()
        for o,part in flat:
            M=np.array(o.matrix_world)
            if o.type in('MESH','CURVE'):
                me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));mats=[s.material for s in o.material_slots]
                n=len(me.vertices);c=np.empty(n*3,np.float32);me.vertices.foreach_get('co',c);c=c.reshape(-1,3)
                if 'rest' not in me.attributes: me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',c.ravel())
                for m in mats: rest_coords(m,done)
                P=c@M[:3,:3].T+M[:3,3];q=bpy.data.objects.new(o.name,me);root=P;kill.add(o)
            else:
                h=o.data;a=h.attributes['position'].data;c=np.empty(len(a)*3,np.float32);a.foreach_get('vector',c);P=c.reshape(-1,3)@M[:3,:3].T+M[:3,3];N=len(h.curves);k=len(P)//N;root=P.reshape(N,k,3)[:,0];q=o;o.parent=None;o.matrix_world=Matrix()
            W=weights(part,root,o.name)
            if o.type=='CURVES': W={b:np.repeat(w,k) if np.ndim(w) else w for b,w in W.items()}
            if q is not o: link(q)
            self.items.append((q,P,W))
        for o in kill: bpy.data.objects.remove(o)
        for o in list(bpy.data.objects):
            if o.type=='EMPTY': bpy.data.objects.remove(o)
    def pose(self,B):
        for o,P,W in self.items:
            Q=0
            for b,w in W.items(): X=P@B[b][:3,:3].T+B[b][:3,3];Q=Q+(X*w[:,None] if np.ndim(w) else X*w)
            Q=Q.astype(np.float32).ravel()
            if o.type=='MESH': o.data.vertices.foreach_set('co',Q);o.data.update()
            else: o.data.attributes['position'].data.foreach_set('vector',Q);o.data.update_tag()
def limb(P,root,a,b,c,near=.05,el=.035):
    """weights along a two-bone limb: a = parent, b = upper, c = lower"""
    P=[V(*p) for p in P];u=unit(P[1]-P[0]);v=unit(P[2]-P[1]);k=sm(-el,el,(root-P[1])@unit(u+v));m=sm(-near*.4,near,(root-P[0])@u);return {a:(1-m)*(1-k),b:m*(1-k),c:k}
# ---------------------------------------------------------------- the elf
ES={-1:[(-.10,0,.675),(-.265,-.13,.575),(-.105,-.235,.690)],1:[(.10,0,.675),(.255,-.07,.63),(.375,-.17,.745)]}
EF={s:[(s*.080,0,.39),(s*.086,-.012,.26),(s*.088,0,.135)] for s in(-1,1)}
def elf_weights(part,p,name):
    if part=='head': return {'head':1.}
    if part=='bells': return {'bells':1.}
    s=1 if part.endswith('1') and not part.endswith('-1') else -1
    if part.startswith('arm'): return limb(ES[s],p,'body',f'up{s}',f'fore{s}')
    if part.startswith('leg'):
        w=limb(EF[s],p,'hips',f'thigh{s}',f'shin{s}',.03,.03);f=sm(.185,.150,p[:,2]) if name[:4] not in('shoe','esol','bell','bcuf') and (name[:4]!='tube' or np.ptp(p[:,2])>.12) else np.ones(len(p));return {**{k:x*(1-f) for k,x in w.items()},f'foot{s}':f}
    k=.45*sm(.47,.31,p[:,2]) if name[:5] not in('scarf','tail','tailf','rope') else np.zeros(len(p));r=sm(-.10,.10,p[:,0]);h=sm(.52,.40,p[:,2])
    return {'thigh1':k*r,'thigh-1':k*(1-r),'hips':(1-k)*h,'body':(1-k)*(1-h)}
def leg_ik(P,hip,foot):
    """bend a knee towards -Y so that the ankle reaches `foot`; returns thigh and shin matrices"""
    P=[V(*p) for p in P];l1=np.linalg.norm(P[1]-P[0]);l2=np.linalg.norm(P[2]-P[1]);d=foot-hip;L=np.clip(np.linalg.norm(d),abs(l1-l2)+.01,(l1+l2)*.999)
    ang=lambda v:math.degrees(math.atan2(-v[1],-v[2]));base=ang(d);k=math.degrees(math.acos(np.clip((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1)));t1=base+k;kn=hip+l1*V(0,-math.sin(math.radians(t1)),-math.cos(math.radians(t1)));kn[0]=hip[0]+(foot[0]-hip[0])*.5;t2=ang(foot-kn)
    r1=ang(P[1]-P[0]);r2=ang(P[2]-P[1]);return T(*hip)@Rx(-(t1-r1))@T(*-P[0]),T(*kn)@Rx(-(t2-r2))@T(*-P[1])
def elf_bones(p):
    """pose dictionary -> bone matrices"""
    g=lambda k,d:p.get(k,d);W=T(*g('at',(0,0,0)))@Rz(g('face',0))@S(*g('size',(1,1,1)));hips=W@T(*g('root',(0,0,0)))@about((0,0,.42),rot(g('hips',(0,0,0))));body=hips@about((0,0,.50),rot(g('body',(0,0,0))));B={'hips':hips,'body':body,'head':body@about((0,0,.76),rot(g('head',(0,0,0))))}
    for s in(-1,1):
        P=ES[s];sh,el=arm(p,s,P);u=body@about(P[0],sh);f=u@about(P[1],el);B[f'up{s}']=u;B[f'fore{s}']=f
        ft=V(*g(f'foot{s}',(0,0,0)));pit=g(f'pitch{s}',0);hip=(np.linalg.inv(W)@hips@V(*EF[s][0],1.))[:3];an=V(*EF[s][2])+ft;a,b=leg_ik(EF[s],hip,an);B[f'thigh{s}']=W@a;B[f'shin{s}']=W@b;B[f'foot{s}']=W@T(*ft)@about(EF[s][2],Rx(pit))
    hand=V(.405,-.235,.765);h=(B['fore1']@V(*hand,1.))[:3];B['bells']=T(*h)@Rz(g('face',0))@S(*g('size',(1,1,1)))@rot(g('bells',(0,0,0)))@T(*-hand);return B
# ---------------------------------------------------------------- the grump
GA={1:[(.40,0,1.06),(.70,-.03,.80),(.52,-.44,.86)],-1:[(-.40,0,1.06),(-.72,.02,.84),(-.60,-.30,.60)]}
def grump_weights(part,p,name):
    s=-1 if part.endswith('-1') else 1
    if part=='head': return {'head':1.}
    if part=='mug': return {'mug':1.}
    if part.startswith('arm'): return limb(GA[s],p,'body',f'up{s}',f'fore{s}',.12,.08)
    if part.startswith('foot'): return {f'foot{s}':1.}
    h=sm(1.10,1.30,p[:,2]);k=sm(.40,.17,p[:,2]);r=sm(-.10,.10,p[:,0]);return {'head':h,'foot1':k*r,'foot-1':k*(1-r),'body':(1-h)*(1-k)}
def grump_bones(p):
    g=lambda k,d:p.get(k,d);W=T(*g('at',(0,0,0)))@Rz(g('face',0))@S(*g('size',(1,1,1)));body=W@T(*g('root',(0,0,0)))@about((0,0,.35),rot(g('body',(0,0,0)))@S(*g('squash',(1,1,1))));B={'body':body,'head':body@about((0,.02,1.16),rot(g('head',(0,0,0))))}
    for s in(-1,1):
        P=GA[s];sh,el=arm(p,s,P);u=body@about(P[0],sh);B[f'up{s}']=u;B[f'fore{s}']=u@about(P[1],el);B[f'foot{s}']=W@T(*g(f'foot{s}',(0,0,0)))@about((s*.26,0,.13),Rx(g(f'pitch{s}',0)))
    m=V(.40,-.47,.90);h=(B['fore1']@V(*m,1.))[:3]+V(*g('mugat',(0,0,0)));B['mug']=T(*h)@Rz(g('face',0))@S(*g('size',(1,1,1)))@rot(g('mug',(0,0,0)))@T(*-m);return B
