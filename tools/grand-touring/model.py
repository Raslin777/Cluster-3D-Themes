"""Path-traced source of the Grand Touring dials. Needs Python 3.13 and `pip install bpy shapely`.

    python tools/grand-touring/model.py OUT.png A|B mph|km SAMPLES [x0,y0,x1,y1]

Pass A is the housing in daylight with the scales unlit. Pass B is the light
of the printed scales alone. pack.py combines both into touring_*.wad. With
POINTERS=speed,rpm (angles in degrees) pass A also draws lit pointers. That
image is the reference for the pointer shading in touring.js.

One unit is 100 px. The camera and the dial centers must match touring.js.
"""
import math
import os
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

W, H = 2048, 768
OUT, PASS, UNIT, SAMPLES = sys.argv[1:5]
CROP = [int(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
KM = UNIT == 'km'
POINTERS = [float(v) for v in os.environ.get('POINTERS', '').split(',') if v]
FONTS = os.environ.get('JOST_DIR', '.')   # folder with jost-500.ttf and jost-600.ttf
_f = {}


def P(x,y): return ((x-960)/100.0,(323-y)/100.0)


def font(n):
    if n not in _f: _f[n]=bpy.data.fonts.load(str(Path(FONTS)/(n+'.ttf')))
    return _f[n]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _f.clear()


def link(o): bpy.context.scene.collection.objects.link(o); return o


def mat(name,color=(0.8,0.8,0.8),metal=0,rough=0.4,emit=None,es=0,coat=0,coat_r=0.05,aniso=0,arot=0,radial=False,spec=0.5,bump=None,rough_noise=None):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough
    b.inputs['Specular IOR Level'].default_value=spec
    b.inputs['Coat Weight'].default_value=coat
    b.inputs['Coat Roughness'].default_value=coat_r
    b.inputs['Anisotropic'].default_value=aniso
    b.inputs['Anisotropic Rotation'].default_value=arot
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if radial or aniso:
        t=nt.nodes.new('ShaderNodeTangent'); t.direction_type='RADIAL'; t.axis='Z'
        nt.links.new(t.outputs[0],b.inputs['Tangent'])
    if bump:
        scale,strength,dist=bump
        tc=nt.nodes.new('ShaderNodeNewGeometry'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=4
        nt.links.new(tc.outputs['Position'],n.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist
        nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    return m


def brushed(name,color,rough=0.28,mode='circ',freq=900,amp=0.12,aniso=0.75,metal=1.0,bumpd=0.0006):
    """turned (circ) or sunray (ray) brushed metal with real micro streaks"""
    m=mat(name,color,metal,rough,aniso=aniso,arot=0.0 if mode=='circ' else 0.25)
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes; L=nt.links
    tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sx.inputs[0])
    if mode=='circ':
        v=N.new('ShaderNodeVectorMath'); v.operation='LENGTH'
        c=N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[0],c.inputs[0]); L.new(sx.outputs[1],c.inputs[1])
        L.new(c.outputs[0],v.inputs[0]); src=v.outputs['Value']
        n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='1D'; n.inputs['Scale'].default_value=freq/10; n.inputs['Detail'].default_value=6
        L.new(src,n.inputs['W'])
    else:
        # angle seamless: use normalized direction * big freq
        c=N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[0],c.inputs[0]); L.new(sx.outputs[1],c.inputs[1])
        v=N.new('ShaderNodeVectorMath'); v.operation='NORMALIZE'; L.new(c.outputs[0],v.inputs[0])
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=freq/10; n.inputs['Detail'].default_value=6
        L.new(v.outputs[0],n.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0.3; mr.inputs['From Max'].default_value=0.7
    mr.inputs['To Min'].default_value=max(0.03,rough-amp); mr.inputs['To Max'].default_value=rough+amp
    L.new(n.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.35; bp.inputs['Distance'].default_value=bumpd
    L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m


def lensmat(name='lens',ior=1.35,rough=0.01):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear()
    o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); g=N.new('ShaderNodeBsdfGlossy'); f=N.new('ShaderNodeFresnel')
    g.inputs['Roughness'].default_value=rough; f.inputs[0].default_value=ior
    nt.links.new(f.outputs[0],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(g.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
    return m


def fillet(pts,r,n=6):
    out=[pts[0]]
    for i in range(1,len(pts)-1):
        a,b,c=Vector(pts[i-1][:2]),Vector(pts[i][:2]),Vector(pts[i+1][:2])
        rr=pts[i][2] if len(pts[i])>2 else r
        d1=(a-b);d2=(c-b); l=min(rr,d1.length*0.45,d2.length*0.45)
        if l<1e-5: out.append(tuple(b)); continue
        p1=b+d1.normalized()*l; p2=b+d2.normalized()*l
        for k in range(n+1):
            t=k/n; q=(1-t)**2*p1+2*t*(1-t)*b+t*t*p2; out.append((q.x,q.y))
    out.append(pts[-1]); return [tuple(p[:2]) for p in out]


def mesh_obj(name,verts,faces,m,loc=(0,0,0),smooth=True,angle=35):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.validate(); me.update()
    o=link(bpy.data.objects.new(name,me)); o.location=loc
    if m: me.materials.append(m)
    if smooth:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(angle))
    return o


def lathe(name,prof,m,loc,seg=360,r=0.02,a0=0,a1=360,angle=35):
    prof=fillet(prof,r) if r else [tuple(p[:2]) for p in prof]
    full=abs(a1-a0)>=360; ns=seg if full else max(8,int(seg*abs(a1-a0)/360))
    V=[];F=[];k=len(prof)
    for i in range(ns+(0 if full else 1)):
        a=math.radians(a0+(a1-a0)*i/ns); c,s=math.cos(a),math.sin(a)
        V+= [(p[0]*c,p[0]*s,p[1]) for p in prof]
    for i in range(ns):
        j=(i+1)%ns if full else i+1
        for q in range(k-1): F.append((i*k+q,j*k+q,j*k+q+1,i*k+q+1))
    # orientation: make normals outward/up
    o=mesh_obj(name,V,F,m,loc,angle=angle)
    return o


def disc(name,r,m,loc,seg=256):
    V=[(0,0,0)]+[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),0) for i in range(seg)]
    return mesh_obj(name,V,[(0,i+1,(i+1)%seg+1) for i in range(seg)],m,loc,smooth=False)


def knurl(name,r,h,depth,n,m,loc):
    """coin-edge ring lying on its face: radial flutes from r to r-depth, height h"""
    V=[];F=[];sub=4;N=n*sub
    for i in range(N):
        a=2*math.pi*i/N; ph=(i%sub)/sub; z=h*(0.5+0.5*math.cos(2*math.pi*ph))
        c,s=math.cos(a),math.sin(a)
        for rr,zz in((r,0),(r-depth*.15,z*.85),(r-depth*.5,z),(r-depth*.85,z*.85),(r-depth,0)): V.append((rr*c,rr*s,zz))
    for i in range(N):
        j=(i+1)%N
        for q in range(4): F.append((i*5+q,j*5+q,j*5+q+1,i*5+q+1))
    return mesh_obj(name,V,F,m,loc,angle=60)


def prism(name,poly,z0,z1,m,loc=(0,0,0),rot=0,bevel=0.0):
    n=len(poly); V=[(x,y,z0) for x,y in poly]+[(x,y,z1) for x,y in poly]
    F=[tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=mesh_obj(name,V,F,m,loc,smooth=False); o.rotation_euler[2]=rot
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='ANGLE'
    return o


def tick(cx,cy,ang,r0,r1,w,z,h,m,bevel=0,w1=None):
    """ang in math degrees"""
    w1=w if w1 is None else w1
    return prism('tick',[(r0,-w/2),(r1,-w1/2),(r1,w1/2),(r0,w/2)],0,h,m,(cx,cy,z),math.radians(ang),bevel)


def text(s,x,y,z,size,f,m,align='CENTER',ext=0.006,rot=0,space=1.0,sx=1.0,bevel=0):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=font(f); c.size=size; c.align_x=align; c.align_y='CENTER'
    c.extrude=ext; c.space_character=space; c.resolution_u=12; c.bevel_depth=bevel
    c.materials.append(m)
    o=link(bpy.data.objects.new('t_'+s,c)); o.location=(x,y,z); o.rotation_euler[2]=rot; o.scale[0]=sx
    # optical vertical centring on cap height
    bpy.context.view_layer.update()
    bb=[Vector(b) for b in o.bound_box]; my=(min(b.y for b in bb)+max(b.y for b in bb))/2
    o.location.y=y-my*math.cos(rot); o.location.x=x+my*math.sin(rot)
    return o


def plate(name,outer,holes,z,thick,m,bevel=0.03,res=8):
    """panel with holes: filled 2D curve, bevelled edges"""
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'
    for ring in [outer]+holes:
        s=c.splines.new('POLY'); s.points.add(len(ring)-1); s.use_cyclic_u=True
        for i,(x,y) in enumerate(ring): s.points[i].co=(x,y,0,1)
    c.extrude=thick/2; c.bevel_depth=bevel; c.bevel_resolution=res; c.offset=-bevel
    c.materials.append(m); o=link(bpy.data.objects.new(name,c)); o.location=(0,0,z-thick/2-bevel)
    # mesh it for smooth bevels
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.materials.clear(); me.materials.append(m)
    o2=link(bpy.data.objects.new(name+'_m',me)); o2.location=o.location; bpy.data.objects.remove(o)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); return o2


def rrect(cx,cy,w,h,r,n=16):
    out=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); out.append((cx+sx*(w/2-r)+r*math.cos(a),cy+sy*(h/2-r)+r*math.sin(a)))
    return out


def dome(name,r,sag,m,loc,seg=180,rings=24):
    R=(r*r+sag*sag)/(2*sag); pr=[(r*i/rings,math.sqrt(R*R-(r*i/rings)**2)-(R-sag)) for i in range(rings+1)]
    pr[0]=(1e-4,pr[0][1]); o=lathe(name,pr[::-1],m,loc,seg=seg,r=0,angle=180); return o


def area(name,loc,target,sx,sy,power,color=(1,1,1),spread=180,glossy=True,diffuse=True):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=power; l.color=color; l.spread=math.radians(spread)
    o=link(bpy.data.objects.new(name,l)); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False; o.visible_glossy=glossy; o.visible_diffuse=diffuse; return o


def world(c,s):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s


def bezel(cx,cy,R,top,ZF,ring,slope,wall,w=0.115,n=9,taper=0.10):
    loc=(cx,cy,0); a=R-w; b=a-.03; c=b-.045
    lathe('ring',[(R,ZF-.2),(R,top-0.05,.05),(R-0.05,top,.05),(a,top,.012),(b,top-0.03,.012)],ring,loc,r=0.02)
    lathe('slope',[(b,top-0.03),(c,top-0.17,.02),(c-.02,top-0.18)],slope,loc,r=0.015)
    r1=c-.02; zt=top-.18; pr=[(r1,zt)]
    for i in range(n):
        z0=zt-(zt-ZF)*i/n; z1=zt-(zt-ZF)*(i+1)/n; r0=r1-taper*i/n
        pr+=[(r0-0.004,z0-0.01),(r0-0.004,z1+0.018),(r1-taper*(i+1)/n,z1)]
    lathe('wall',pr,wall,loc,r=0); return r1-taper


def draw_pointer(cx,cy,ang,L,hub,ZF,ndl,hubm,ringm,w=0.10,z=0.26,tipm=None,r0=None,cap=True):
    zb=ZF+z; r0=hub*0.55 if r0 is None else r0; t=w*.16
    V=[(r0,-w/2,0),(r0,w/2,0),(L,t,0),(L,-t,0),(r0,0,0.075),(L-0.02,0,0.03)]
    o=mesh_obj('needle',V,[(0,3,5,4),(1,4,5,2),(0,4,1),(3,2,5),(0,1,2,3)],ndl,(cx,cy,zb),smooth=False); o.rotation_euler[2]=math.radians(ang)
    if cap:
        lathe('hub',[(hub,ZF+.03),(hub,ZF+z+0.10,.05),(hub-.09,ZF+z+0.15,.05),(hub*.45,ZF+z+0.165,.05),(1e-4,ZF+z+0.165)],hubm,(cx,cy,0),r=0.03)
        if ringm: lathe('hubring',[(hub+.024,ZF+.02),(hub+.024,ZF+.10,.012),(hub-.005,ZF+.115)],ringm,(cx,cy,0),r=0.01)


def linear_brushed(name,color,rough=.34,metal=1.0):
    m=mat(name,color,metal,rough); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,60,1); L.new(g.outputs['Position'],mp.inputs[0])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.75; L.new(mp.outputs[0],n.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=rough-.12; mr.inputs['To Max'].default_value=rough+.14; L.new(n.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.0025; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Anisotropic'].default_value=.75; c=N.new('ShaderNodeCombineXYZ'); c.inputs[0].default_value=1; L.new(c.outputs[0],b.inputs['Tangent']); return m


def leather(name,color,scale=16):
    m=mat(name,color,0,.44,spec=.45); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale*.5; n.inputs['Detail'].default_value=3; L.new(g.outputs['Position'],n.inputs['Vector'])
    mx=N.new('ShaderNodeMix'); mx.data_type='VECTOR'; mx.inputs[0].default_value=.055; L.new(g.outputs['Position'],mx.inputs[4]); L.new(n.outputs['Color'],mx.inputs[5])
    v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=scale; L.new(mx.outputs[1],v.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Max'].default_value=.16; L.new(v.outputs[0],mr.inputs[0])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.012; L.new(mr.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m


reset(); ZF=-0.90
hide=leather('hide',(0.020,0.017,0.015),13)
trim=linear_brushed('trim',(0.30,0.29,0.275),.33)
wall=mat('wall',(0.012,0.012,0.012),0,0.34)
sun=brushed('sun',(0.135,0.13,0.13),0.34,'ray',260,0.10,0.75,bumpd=.0010)
track=mat('track',(0.010,0.0098,0.0095),0,0.42,bump=(120,.2,.003))
chrome=mat('chrome',(0.88,0.87,0.85),1,0.055)
satin=brushed('satin',(0.70,0.69,0.67),0.24,'circ',1100,0.08,0.75)
bat=mat('baton',(0.92,0.90,0.86),1,0.10)
white=mat('white',(0.9,0.8,0.62),0,0.5,emit=(1,0.74,0.42),es=2.6)
whdim=mat('whdim',(0.5,0.45,0.35),0,0.5,emit=(1,0.72,0.42),es=0.9)
red=mat('red',(0.6,0.03,0.01),0,0.5,emit=(1,0.045,0.01),es=1.7)
ndl=mat('needle',(0.95,0.90,0.80),0,0.28,emit=(1,0.80,0.55),es=1.25,coat=0.5)
hubm=mat('hub',(0.014,0.013,0.013),0,0.25,coat=0.6,coat_r=0.12)
glass=mat('glass',(0.004,0.004,0.005),0,0.12)
smoke=mat('smoke',(0.004,0.004,0.004),0,0.10,coat=1)
lens=lensmat(ior=1.27,rough=0.012)
if PASS=='A' and not POINTERS:
    for m in (white,whdim,red): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
def hub_only(cx,cy,hub,z=.27):
    lathe('hub',[(hub,ZF+.03),(hub,ZF+z+0.10,.05),(hub-.09,ZF+z+0.15,.05),(hub*.45,ZF+z+0.165,.05),(1e-4,ZF+z+0.165)],hubm,(cx,cy,0),r=0.03)
    lathe('hubring',[(hub+.024,ZF+.02),(hub+.024,ZF+.10,.012),(hub-.005,ZF+.115)],chrome,(cx,cy,0),r=0.01)
def needle(cx,cy,ang,L,hub,ZF,ndl,hubm,ringm,**k):
    speed=k.pop('cap',True)
    if POINTERS and (speed or cx<1): draw_pointer(cx,cy,POINTERS[0 if speed else 1],L,hub,ZF,ndl,hubm,None,cap=False,**k)
def dial(px,py,R,top,w=.12):
    cx,cy=P(px,py); rf=bezel(cx,cy,R,top,ZF,satin,chrome,wall,w); disc('f',rf+.05,sun,(cx,cy,ZF)); return cx,cy,rf
def lcd(name,cx,cy,w,h):
    lat=rrect(0,0,w+.10,h+.10,.09); prism('lf',lat,ZF-.02,ZF+.022,chrome,(cx,cy,0),bevel=.012); prism('lf2',rrect(0,0,w+.05,h+.05,.07),ZF,ZF+.024,smoke,(cx,cy,0))
    prism('glass',rrect(0,0,w,h,.02),ZF+.02,ZF+.0255,glass,(cx,cy,0))
def chapter(cx,cy,rf,w):     # black track carrying the printed scale, polished inner lip
    lathe('track',[(rf+.02,ZF+.07),(rf-w,ZF+.07,.01),(rf-w-.02,ZF)],track,(cx,cy,0),r=.008)
    lathe('lip',[(rf-w,ZF+.03),(rf-w,ZF+.085,.012),(rf-w-.035,ZF+.085,.012),(rf-w-.045,ZF)],chrome,(cx,cy,0),r=.008)
def baton(cx,cy,ang,r0,r1,w,m=None):
    prism('bt',[(r0,-w/2),(r1,-w/2),(r1,w/2),(r0,w/2)],ZF,ZF+.075,m or bat,(cx,cy,0),math.radians(ang),bevel=w*.30)
def fine(cx,cy,rf,n,a0,sw,maj,mid,rl=None):
    for i in range(n+1):
        M=i%maj==0; m2=mid and i%mid==0; k=.17 if M else .13 if m2 else .085
        tick(cx,cy,a0-sw*i/n,rf-.05-k,rf-.05,.038 if M else .022 if m2 else .015,ZF+.07,.008,red if rl is not None and i>=rl else white)
def nums(cx,cy,r,labs,a0,sw,size,rl=None):
    for i,s in enumerate(labs):
        t=math.radians(a0-sw*i/(len(labs)-1)); rr=r-(.06 if len(s)>2 else 0)
        text(s,cx+rr*math.cos(t),cy+rr*math.sin(t),ZF+.006,size,'jost-500',red if rl is not None and i>=rl else white,ext=.008)
def round_screen(name,cx,cy,r): disc(name,r,glass,(cx,cy,ZF+.13))
def hubring(cx,cy,r):       # turned, coin-edged collar around the round display
    lathe('col',[(r+.16,ZF),(r+.16,ZF+.10,.02),(r+.13,ZF+.14,.02),(r+.105,ZF+.14)],satin,(cx,cy,0),r=.012)
    knurl('kn',r+.105,.045,.06,150 if r<1.3 else 220,satin,(cx,cy,ZF+.135))
    lathe('col2',[(r+.045,ZF+.14),(r+.03,ZF+.15,.008),(r+.012,ZF+.15,.008),(r-.01,ZF+.12)],chrome,(cx,cy,0),r=.006)
SX,SY,SR=413,348,2.76; CX,CY,CR=960,394,2.29
# left: speedometer
cx,cy,rf=dial(SX,SY,SR,.13); chapter(cx,cy,rf,.29)
if KM: fine(cx,cy,rf,56,225,270,8,4); nums(cx,cy,rf-.86,[str(v) for v in range(0,281,40)],225,270,.40)
else: fine(cx,cy,rf,80,225,270,10,5); nums(cx,cy,rf-.86,[str(v) for v in range(0,161,20)],225,270,.40)
for i in range(8 if KM else 9): baton(cx,cy,225-270*i/(7 if KM else 8),rf-.58,rf-.38,.055)
hub_only(cx,cy,.36)
text('km/h' if KM else 'mph',cx,cy+.72,ZF+.006,.25,'jost-500',whdim)
lcd('B_l1',cx,cy-1.53,1.46,.60)
needle(cx,cy,225-270*64/160,rf-.10,.36,ZF,ndl,hubm,chrome,w=.105,z=.27); dome('lens',SR-.13,.17,lens,(cx,cy,.05))
# centre: tachometer with speed and gear
cx,cy,rf=dial(CX,CY,CR,.10); chapter(cx,cy,rf,.23)
fine(cx,cy,rf,80,225,270,10,5,rl=60); nums(cx,cy,rf-.47,[str(v) for v in range(9)],225,270,.32,rl=6)
round_screen('B_c',cx,cy,1.07); hubring(cx,cy,1.07)
needle(cx,cy,225-270*3760/8000,rf-.08,.3,ZF,ndl,hubm,None,w=.15,z=.20,r0=1.19,cap=False)
text('1/min x1000',cx,cy-1.50,ZF+.006,.15,'jost-500',whdim); dome('lens',CR-.13,.14,lens,(cx,cy,.03))
# right: fuel and coolant around the on-board computer
cx,cy,rf=dial(1920-SX,SY,SR,.13); chapter(cx,cy,rf,.24)
R2=1.55; round_screen('B_r',cx,cy,R2); hubring(cx,cy,R2)
for a0,sw,labs,hot,f in((232,104,['E','½','F'],lambda i:i<1,.74),(-52,-104,['70','100','130'] if KM else ['160','210','260'],lambda i:i>7,(194-160)/100)):
    for i in range(9):
        ang=a0-sw*i/8; M=i%4==0; tick(cx,cy,ang,rf-.05-(.16 if M else .10),rf-.05,.036 if M else .018,ZF+.07,.008,red if hot(i) else white)
    for i,s in enumerate(labs):
        t=math.radians(a0-sw*i/2); rr=rf-.475; text(s,cx+rr*math.cos(t),cy+rr*math.sin(t),ZF+.006,.22 if len(s)>2 else .28,'jost-500',red if hot(i*4) else white,ext=.008)
    needle(cx,cy,a0-sw*f,rf-.08,.3,ZF,ndl,hubm,None,w=.14,z=.20,r0=R2+.12,cap=False)
text('FUEL',cx-.56,cy-1.93,ZF+.006,.17,'jost-600',whdim); text('COOLANT',cx+.50,cy-1.93,ZF+.006,.17,'jost-600',whdim)
dome('lens',SR-.13,.17,lens,(cx,cy,.05))
# housing: leather cowl around a brushed trim plate
circle_at=lambda x,y,r: Point(*P(x,y)).buffer(r,quad_segs=64)
ring=lambda g: list(g.exterior.coords)[:-1]
D=unary_union([circle_at(SX,SY,SR),circle_at(CX,CY,CR),circle_at(1920-SX,SY,SR)])
opening=D.buffer(.80,quad_segs=48).buffer(-.62,quad_segs=48); big=[(-13,-6),(13,-6),(13,6),(-13,6)]
band=Polygon(rrect(0,-.55,17.6,3.7,.5)); opening=unary_union([opening,band]).buffer(.4).buffer(-.4)
opening=opening.buffer(-.25).buffer(.25)
plate('cowl',big,[ring(opening)],.20,.1,hide,bevel=.13)
plate('trim',big,[ring(circle_at(x,y,r-.03)) for x,y,r in((SX,SY,SR),(CX,CY,CR),(1920-SX,SY,SR))],-.02,.34,trim,bevel=.02)
# stitching follows the cowl edge
thr=mat('thread',(0.30,0.20,0.12),0,.7); st=opening.buffer(.30,quad_segs=48).exterior; L=st.length; n=int(L/.135)
for i in range(n):
    p=st.interpolate(i*L/n); q=st.interpolate((i+.66)*L/n)
    if abs(p.x)>10.6 or abs(p.y)>4.2: continue
    d=math.hypot(q.x-p.x,q.y-p.y); ang=math.atan2(q.y-p.y,q.x-p.x)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=((p.x+q.x)/2,(p.y+q.y)/2,.205)); o=bpy.context.object; o.scale=(d*.55,.021,.021); o.rotation_euler[2]=ang+.12; o.data.materials.append(thr); o.data.shade_smooth()
if PASS=='A':
    world((0.80,0.74,0.68),0.10)
    area('top',(0,15,8),(0,0,-.5),30,3.2,2600,(1,.94,.86))
    area('key',(-9,9,16),(-2,0,0),6,4,1300,(1,.95,.88),glossy=False)
    area('sunray',(-6,10,20),(0,0,0),5,3,1500,(1,.93,.84),diffuse=False)
    area('left',(-20,3,7),(-3,0,0),3,9,1200,(.95,.95,1))
    area('right',(20,3,7),(3,0,0),3,9,800,(1,.90,.78))
    area('low',(-3,-13,9),(0,0,0),16,1.6,420,(1,.93,.85),diffuse=False)
else: world((0,0,0),0)
sc=bpy.context.scene; D=38; up=5.0; TW,TH=2048,768
c=bpy.data.cameras.new('cam'); o=link(bpy.data.objects.new('cam',c)); sc.camera=o; o.location=(0,up,D); c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=36*D/(TW/100); c.shift_y=-up/(TW/100); c.clip_end=200
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=int(SAMPLES)
cy.use_adaptive_sampling=True; cy.adaptive_threshold=0.015
cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.denoising_prefilter='ACCURATE'
cy.max_bounces=8; cy.transparent_max_bounces=12; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=6
cy.pixel_filter_type='BLACKMAN_HARRIS'; cy.filter_width=1.2
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
if CROP:
    x0,y0,x1,y1=CROP; sc.render.use_border=True; sc.render.use_crop_to_border=True
    sc.render.border_min_x=x0/W; sc.render.border_max_x=x1/W; sc.render.border_min_y=1-y1/H; sc.render.border_max_y=1-y0/H
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'; sc.render.filepath=os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
