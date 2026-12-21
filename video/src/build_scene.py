"""
Stickman reel — Blender scene builder (bpy 5.x).
2D flat stickmen + 3D sets + word-by-word rising subtitles in the screen centre.

    python build_scene.py -- out.blend
"""
import bpy, bmesh, math, json, random, sys, os
from math import radians as R, sin, cos, pi
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(HERE, '..', 'reel.blend')
FPS = 30
END_T = 37.0
NF = int(END_T * FPS)
WORDS = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf-8'))
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
SHIFT_Y = 0.30          # lens shift: pushes the stage into the lower half, text stays centred
FOCAL, SENSOR = 42.0, 36.0
TXT_DIST = 2.5
random.seed(7)


def fr(t): return int(round(t * FPS))


bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
COL = SC.collection

# ───────────────────────────── materials ─────────────────────────────
def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def lin(c): return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)
def rgba(h): return (*lin(hexc(h)), 1.0)

_mc = {}
def M_emit(col, strength=1.0, unique=False):
    key = ('e', col, strength)
    if not unique and key in _mc: return _mc[key]
    m = bpy.data.materials.new('E'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = rgba(col); em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    m.diffuse_color = rgba(col)
    if not unique: _mc[key] = m
    return m

def M_diff(col, rough=0.55, emit=0.0):
    key = ('d', col, rough, emit)
    if key in _mc: return _mc[key]
    m = bpy.data.materials.new('D'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = rgba(col)
    b.inputs['Roughness'].default_value = rough
    try: b.inputs['Specular IOR Level'].default_value = 0.08
    except KeyError: pass
    if emit:
        b.inputs['Emission Color'].default_value = rgba(col); b.inputs['Emission Strength'].default_value = emit
    _mc[key] = m; return m

def M_beam(col, alpha=0.12):
    m = bpy.data.materials.new('B'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = rgba(col); em.inputs[1].default_value = 1.5
    mix.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    return m

def M_grad(c_bottom, c_top):
    m = bpy.data.materials.new('G'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = rgba(c_bottom); ramp.color_ramp.elements[1].color = rgba(c_top)
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Y'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    return m

# ───────────────────────────── object helpers ─────────────────────────────
def add(kind, name='o', loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, smooth=True, **kw):
    if kind == 'cube': bpy.ops.mesh.primitive_cube_add(size=1); smooth = False
    elif kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(radius=kw.get('r', .5), depth=kw.get('d', 1), vertices=kw.get('v', 32))
    elif kind == 'sphere': bpy.ops.mesh.primitive_uv_sphere_add(radius=kw.get('r', .5), segments=24, ring_count=12)
    elif kind == 'ico': bpy.ops.mesh.primitive_ico_sphere_add(radius=kw.get('r', .5), subdivisions=2); smooth = False
    elif kind == 'cone': bpy.ops.mesh.primitive_cone_add(radius1=kw.get('r', .5), radius2=kw.get('r2', 0), depth=kw.get('d', 1), vertices=kw.get('v', 32))
    elif kind == 'torus': bpy.ops.mesh.primitive_torus_add(major_radius=kw.get('r', .5), minor_radius=kw.get('t', .1), major_segments=40, minor_segments=14)
    elif kind == 'plane': bpy.ops.mesh.primitive_plane_add(size=1); smooth = False
    o = bpy.context.active_object; o.name = name
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); COL.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def box(ox, x, y, z, sx, sy, sz, col, rough=.6, emit=0, rot=(0, 0, 0)):
    return add('cube', loc=(ox + x, y, z), scale=(sx, sy, sz), rot=rot, mat=M_diff(col, rough, emit))

def fcs(obj):
    ad = obj.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    if hasattr(a, 'fcurves'): return list(a.fcurves)
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(a, ad.action_slot)
    return list(cb.fcurves) if cb else []

def lin_interp(obj, contains='rotation'):
    for fc in fcs(obj):
        if contains in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def kf(o, path, f, val=None, idx=-1):
    if val is not None:
        if idx >= 0: getattr(o, path)[idx] = val
        else: setattr(o, path, val)
    o.keyframe_insert(path, index=idx, frame=f)

def pop(o, f, to=1.0, dur=9, over=1.18):
    o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=max(0, f - 1))
    o.scale = (to * over,) * 3; o.keyframe_insert('scale', frame=f + dur * 0.6)
    o.scale = (to,) * 3; o.keyframe_insert('scale', frame=f + dur)

def show_hide(o, f_on, f_off=None):
    o.hide_render = True; o.keyframe_insert('hide_render', frame=0)
    o.hide_render = False; o.keyframe_insert('hide_render', frame=max(1, f_on))
    if f_off is not None:
        o.hide_render = True; o.keyframe_insert('hide_render', frame=f_off)

# ───────────────────────────── 2D stickman rig ─────────────────────────────
CHAR_K = 1.15
FLAT = 0.38
LINE_R = 0.07
class Rig: pass

def cap(parent, L, r, mat, up=False, loc=(0, 0, 0), name='limb'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, vertices=14)
    o = bpy.context.active_object; o.name = name
    o.data.transform(Matrix.Translation((0, 0, L / 2 if up else -L / 2)))
    o.scale = (1, FLAT, 1); o.data.materials.append(mat); o.parent = parent; o.location = loc
    for z in (0, L if up else -L):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=12, ring_count=8)
        s = bpy.context.active_object; s.data.materials.append(mat); s.parent = o; s.location = (0, 0, z)
    return o

def stickman(name, ox, x, col='#111111', scale=1.0, y=0.0, belly=None, hands='#ffffff'):
    scale = scale * CHAR_K
    r = Rig(); r.name = name; r.x0 = ox + x; r.y0 = y; r.s0 = scale
    r.mat = M_emit(col, unique=True)
    r.root = empty(name + '_root', (ox + x, y, 0)); r.root.scale = (scale,) * 3
    r.hips = empty(name + '_hips', (0, 0, 1.2), r.root)
    cap(r.hips, 1.0, LINE_R, r.mat, up=True, name='torso')
    if belly:
        add('sphere', loc=(0, -0.02, 0.38), scale=(.62, .30, .66), mat=M_emit(belly), parent=r.hips, r=.5, name='belly')
    r.head = empty(name + '_head', (0, 0, 1.0), r.hips)
    cap(r.head, 0.14, LINE_R, r.mat, up=True, name='neck')
    hc = (0, 0, 0.14 + 0.34)
    add('cyl', loc=(hc[0], 0, hc[2]), rot=(R(90), 0, 0), mat=r.mat, parent=r.head, r=.35, d=.07, name='ring')
    add('cyl', loc=(hc[0], -0.03, hc[2]), rot=(R(90), 0, 0), mat=M_emit('#ffffff'), parent=r.head, r=.29, d=.07, name='face')
    r.eyes = empty(name + '_eyes', (0, -0.085, hc[2] + 0.06), r.head)
    for sx in (-1, 1):
        add('sphere', loc=(.105 * sx, 0, 0), scale=(.075, .035, .095), mat=M_emit('#111111'), parent=r.eyes, name='eye')
    r.mouth = add('sphere', loc=(0, -0.085, hc[2] - 0.12), scale=(.13, .03, .045), mat=M_emit('#111111'), parent=r.head, name='mouth')
    r.mouth.scale = (.13, .03, .018)
    # arms
    for side, sx in (('l', -1), ('r', 1)):
        sh = empty(f'{name}_{side}s', (0.05 * sx, 0, 1.0), r.hips); setattr(r, side + 's', sh)
        cap(sh, 0.55, LINE_R, r.mat, name='upper')
        el = empty(f'{name}_{side}e', (0, 0, -0.55), sh); setattr(r, side + 'e', el)
        cap(el, 0.5, LINE_R, r.mat, name='fore')
        add('sphere', loc=(0, 0, -0.5), scale=(.095, .06, .095), mat=M_emit(hands), parent=el, name='hand')
    # legs
    for side, sx in (('l', -1), ('r', 1)):
        hp = empty(f'{name}_{side}h', (0.1 * sx, 0, 1.2), r.root); setattr(r, side + 'h', hp)
        cap(hp, 0.6, LINE_R, r.mat, name='thigh')
        kn = empty(f'{name}_{side}k', (0, 0, -0.6), hp); setattr(r, side + 'k', kn)
        cap(kn, 0.6, LINE_R, r.mat, name='shin')
        add('sphere', loc=(0, -0.0, -0.62), scale=(.2, .09, .075), mat=r.mat, parent=kn, name='foot')
    rest(r, 0); A(r, 0, sc=0)
    return r

ROT = {'lean': 'hips', 'head': 'head', 'ls': 'ls', 'le': 'le', 'rs': 'rs', 're': 're',
       'lh': 'lh', 'lk': 'lk', 'rh': 'rh', 'rk': 'rk'}
def A(r, f, **kw):
    """key pose: angles in degrees, positive = limb end swings to SCREEN RIGHT."""
    for k, v in kw.items():
        if k in ROT:
            o = getattr(r, ROT[k]); o.rotation_euler[1] = -R(v); o.keyframe_insert('rotation_euler', index=1, frame=f)
        elif k == 'x':
            r.root.location[0] = r.x0 + v; r.root.keyframe_insert('location', index=0, frame=f)
        elif k == 'z':
            r.root.location[2] = v; r.root.keyframe_insert('location', index=2, frame=f)
        elif k == 'y':
            r.root.location[1] = r.y0 + v; r.root.keyframe_insert('location', index=1, frame=f)
        elif k == 'sc':
            r.root.scale = (v * r.s0,) * 3; r.root.keyframe_insert('scale', frame=f)
        elif k == 'spin':
            r.root.rotation_euler[2] = R(v); r.root.keyframe_insert('rotation_euler', index=2, frame=f)
        elif k == 'open':
            r.mouth.scale[2] = 0.018 + 0.05 * v; r.mouth.keyframe_insert('scale', index=2, frame=f)
        elif k == 'look':
            r.eyes.location[0] = v; r.eyes.keyframe_insert('location', index=0, frame=f)
        else: raise KeyError(k)

def rest(r, f, **o):
    d = dict(lean=0, head=0, ls=-12, le=8, rs=12, re=-8, lh=-4, lk=0, rh=4, rk=0, z=0, x=0, look=0)
    d.update(o); A(r, f, **d)

POSE = {
    'cheer': dict(ls=-150, le=-12, rs=150, re=12),
    'wide': dict(ls=-80, le=-25, rs=80, re=25),
    'hips': dict(ls=-35, le=100, rs=35, re=-100),
    'flex': dict(ls=-90, le=-95, rs=90, re=95),
    'pointR': dict(ls=-12, le=8, rs=88, re=2),
    'pointL': dict(ls=-88, le=-2, rs=12, re=-8),
    'pointUR': dict(ls=-12, le=8, rs=140, re=0),
    'think': dict(ls=-12, le=8, rs=40, re=150),
    'shrug': dict(ls=-60, le=-70, rs=60, re=70),
    'down': dict(ls=-5, le=2, rs=5, re=-2),
}
def pose(r, f, name, **o):
    d = dict(POSE[name]); d.update(o); A(r, f, **d)

def talk(r, f0, f1):
    random.seed(f0)
    for f in range(f0, f1, 3): A(r, f, open=random.choice([.25, .8, .5, 1.0, .15]))
    A(r, f1, open=0)

def idle(r, f0, f1, amp=.03, per=30, sway=3, base=None):
    base = base or dict(ls=-12, le=8, rs=12, re=-8)
    for j, f in enumerate(range(f0, f1 + 1, per // 2)):
        s = 1 if j % 2 else -1
        A(r, f, z=amp * (1 if j % 2 else 0), ls=base['ls'] + sway * s, rs=base['rs'] + sway * s,
          le=base['le'], re=base['re'])

def jump(r, f, h=0.9, dur=16, arms='cheer'):
    A(r, f - 4, z=-0.12, lh=-10, rh=10, lk=14, rk=-14)
    pose(r, f, arms); A(r, f, z=0, lh=-14, rh=14, lk=0, rk=0)
    A(r, f + dur // 2, z=h, lh=-22, rh=22, lk=24, rk=-24)
    A(r, f + dur, z=0, lh=-4, rh=4, lk=0, rk=0)
    A(r, f + dur + 4, z=-0.1, lh=-10, rh=10, lk=14, rk=-14)
    A(r, f + dur + 10, z=0, lh=-4, rh=4, lk=0, rk=0)

def wave(r, f0, f1, side='r'):
    for j, f in enumerate(range(f0, f1 + 1, 5)):
        e = 120 if j % 2 else 70
        if side == 'r': A(r, f, rs=125, re=e - 120 + 30)
        else: A(r, f, ls=-125, le=-(e - 120 + 30))

def appear(r, f, dur=9):
    A(r, max(0, f - 1), sc=0); A(r, f + int(dur * .6), sc=1.15); A(r, f + dur, sc=1.0)

def sit(r, f, facing=-1):
    A(r, f, z=-0.6, lh=facing * 90, rh=facing * 90, lk=-facing * 90, rk=-facing * 90)

def shake(r, f0, f1, amp=.06, per=3):
    for j, f in enumerate(range(f0, f1 + 1, per)): A(r, f, x=amp * (1 if j % 2 else -1))
    A(r, f1 + per, x=0)

def tag(ox, x, z, text, col, f, scale=1.0):
    root = empty('tag', (ox + x, 0, z))
    w = 0.18 * len(text) + 0.55
    add('cube', loc=(0, 0.05, 0), scale=(w, .08, .72), mat=M_emit(col), parent=root, name='plate')
    t = mk_text(text, .40, M_emit('#ffffff'), extr=0.0)
    t.parent = root; t.location = (0, -0.02, 0); t.rotation_euler = (R(90), 0, 0)
    bpy.context.view_layer.update()
    if t.dimensions.x > w - .3: t.scale = ((w - .3) / t.dimensions.x,) * 3
    pop(root, f, scale)
    return root

def mk_text(body, size, mat, extr=0.0, bevel=0.0):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = body
    cu.font = FONTOBJ; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = extr; cu.bevel_depth = bevel; cu.bevel_resolution = 2
    o = bpy.data.objects.new('txt', cu); COL.objects.link(o); cu.materials.append(mat)
    return o
FONTOBJ = bpy.data.fonts.load(FONT)

# ───────────────────────────── lite static figures (crowds) ─────────────────────────────
def lite_figure(col, arms=(-12, 8, 12, -8)):
    ang = lambda a: a
    mat = M_emit(col); white = M_emit('#ffffff'); parts = []
    def seg(p0, a, L, r=LINE_R):
        p1 = (p0[0] + L * sin(R(a)), 0, p0[2] - L * cos(R(a)))
        mid = ((p0[0] + p1[0]) / 2, 0, (p0[2] + p1[2]) / 2)
        c = add('cyl', loc=mid, rot=(0, -R(a), 0), scale=(1, FLAT, 1), mat=mat, r=r, d=L, v=12)
        parts.append(c); return p1
    hip = (0, 0, 1.2)
    for a1, a2, base in ((-4, 0, -0.1), (4, 0, 0.1)):
        k = seg((base, 0, 1.2), a1, .6); seg(k, a1 + a2, .6)
    parts.append(add('cyl', loc=(0, 0, 1.7), scale=(1, FLAT, 1), mat=mat, r=LINE_R, d=1.0, v=12))
    sh = (0, 0, 2.2)
    ls_, le_, rs_, re_ = arms
    e = seg((-.05, 0, 2.2), ls_, .55); seg(e, ls_ + le_, .5)
    e = seg((.05, 0, 2.2), rs_, .55); seg(e, rs_ + re_, .5)
    parts.append(add('cyl', loc=(0, 0, 2.55), rot=(R(90), 0, 0), mat=mat, r=.35, d=.07))
    parts.append(add('cyl', loc=(0, -.03, 2.55), rot=(R(90), 0, 0), mat=white, r=.29, d=.07))
    for sx in (-1, 1):
        parts.append(add('sphere', loc=(.105 * sx, -.085, 2.61), scale=(.075, .035, .095), mat=M_emit('#111111')))
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.active_object; o.hide_render = True; o.hide_viewport = True
    return o

def clone(proto, ox, x, y, s=1.0, z=0.0):
    o = bpy.data.objects.new('c', proto.data); COL.objects.link(o)
    o.location = (ox + x, y, z); o.scale = (s, s, s); o.hide_render = False
    return o

# ───────────────────────────── set building blocks ─────────────────────────────
def wall(ox, c_bottom, c_top, y=10, w=50, h=120):
    return add('plane', 'wall', loc=(ox, y, h / 2 - 3), rot=(R(90), 0, 0), scale=(w, h, 1), mat=M_grad(c_bottom, c_top))

def floor(ox, col, rough=.45, w=50, d=40):
    return add('plane', 'floor', loc=(ox, 0, 0), scale=(w, d, 1), mat=M_diff(col, max(rough, .85)))

LAMPS = []; CUR = [1]
def lamp(kind, loc, energy, col='#ffffff', size=6, rot=(0, 0, 0), spot=None):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = hexc(col)
    if kind == 'AREA': l.size = size
    if kind == 'SPOT': l.spot_size = R(spot or 50); l.spot_blend = .4; l.shadow_soft_size = .5
    if kind == 'POINT': l.shadow_soft_size = .12
    o = bpy.data.objects.new('lamp', l); COL.objects.link(o); o.location = loc; o.rotation_euler = rot
    LAMPS.append((o, CUR[0]))
    return o

def deco(ox, pal, n=18, zr=(5, 12), yr=(2, 9), xr=7, sz=(.55, 1.4), seed=1, front=0):
    random.seed(seed)
    out = []
    for i in range(n):
        k = random.choice(['ico', 'cube', 'torus', 'cone'])
        s = random.uniform(*sz); c = random.choice(pal)
        x = random.uniform(-xr, xr); y = random.uniform(*yr); z = random.uniform(*zr)
        if i < front: y = random.uniform(-3.2, -1.2); x = random.choice([-1, 1]) * random.uniform(3.6, 5.2); z = random.uniform(2, 9); s = s * .8
        o = add(k, 'deco', loc=(ox + x, y, z), rot=(random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6)),
                scale=(s, s, s), mat=M_diff(c, .35, emit=0.15), r=.5, t=.16, d=1)
        o.keyframe_insert('rotation_euler', frame=0)
        o.rotation_euler = tuple(a + random.choice([-1, 1]) * random.uniform(2.5, 6) for a in o.rotation_euler)
        o.keyframe_insert('rotation_euler', frame=NF)
        lin_interp(o); out.append(o)
    return out

def star_obj(col, size=.5, loc=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new('star'); bm = bmesh.new()
    pts = []
    for i in range(10):
        a = pi / 2 + i * pi / 5; rr = size if i % 2 == 0 else size * .45
        pts.append(bm.verts.new((rr * cos(a), 0, rr * sin(a))))
    f = bm.faces.new(pts)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]);
    vs = [v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=vs, vec=(0, .12, 0))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('star', me); COL.objects.link(o); me.materials.append(M_emit(col, 1.4))
    o.location = loc
    if parent: o.parent = parent
    return o

def clock(ox, x, z, f_spin0, f_spin1, parent_scale=1.0):
    root = empty('clock', (ox + x, 9.6, z)); root.scale = (parent_scale,) * 3
    add('cyl', rot=(R(90), 0, 0), mat=M_diff('#f8fafc', .4), parent=root, r=1.15, d=.15)
    add('torus', rot=(R(90), 0, 0), loc=(0, -.05, 0), mat=M_diff('#111827', .4), parent=root, r=1.15, t=.1)
    for i in range(12):
        a = i * pi / 6
        add('cube', loc=(.92 * sin(a), -.1, .92 * cos(a)), scale=(.06, .03, .16), rot=(0, -a, 0), mat=M_emit('#111827'), parent=root)
    hands = []
    for L, w, rev in ((.75, .07, 12), (.5, .1, 1)):
        piv = empty('hand', (0, -.12, 0), root)
        add('cube', loc=(0, 0, L / 2), scale=(w, .04, L), mat=M_emit('#ef4444' if rev > 1 else '#111827'), parent=piv)
        piv.rotation_euler[1] = 0; piv.keyframe_insert('rotation_euler', index=1, frame=0)
        piv.rotation_euler[1] = -R(360 * rev * (f_spin1 - f_spin0) / (FPS * 6));
        piv.keyframe_insert('rotation_euler', index=1, frame=f_spin1)
        piv.rotation_euler[1] = 0; piv.keyframe_insert('rotation_euler', index=1, frame=f_spin0)
        lin_interp(piv); hands.append(piv)
    return root

# ───────────────────────────── cameras ─────────────────────────────
CAMS = []
def make_cam(f_start):
    cd = bpy.data.cameras.new('cam'); cd.lens = FOCAL; cd.sensor_width = SENSOR; cd.sensor_fit = 'HORIZONTAL'
    cd.shift_y = SHIFT_Y; cd.clip_start = .1; cd.clip_end = 400
    co = bpy.data.objects.new('cam', cd); COL.objects.link(co); co.rotation_euler = (R(90), 0, 0)
    CAMS.append((co, f_start)); return co

def ease(u, mode):
    if mode == 'out': return 1 - (1 - u) ** 2
    if mode == 'io': return u * u * (3 - 2 * u)
    if mode == 'in': return u * u
    return u

def move(cam, ox, t0, t1, p0, p1, mode='out', sh=.035, step=3):
    f0, f1 = fr(t0), fr(t1)
    for f in range(f0, f1 + 1, step):
        u = (f - f0) / max(1, f1 - f0); e = ease(u, mode)
        p = [p0[i] + (p1[i] - p0[i]) * e for i in range(3)]
        p[0] += ox + sh * sin(f * .11) ; p[2] += sh * sin(f * .083 + 1.3)
        cam.location = p; cam.keyframe_insert('location', frame=f)
    cam.location = (ox + p1[0], p1[1], p1[2]); cam.keyframe_insert('location', frame=f1)

# ───────────────────────────── lighting / world ─────────────────────────────
def setup_world():
    w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.7, .7, .8, 1); bg.inputs[1].default_value = .12

_SUNS = []
def base_lights(ox, warm='#fff2dd'):
    if _SUNS: return
    _SUNS.append(1)
    for en, rot, nm in ((1.75, (R(52), 0, R(-14)), 'key'), (.65, (R(70), 0, R(40)), 'fill')):
        l = bpy.data.lights.new(nm, 'SUN'); l.energy = en; l.angle = R(4); l.color = hexc(warm)
        o = bpy.data.objects.new(nm, l); COL.objects.link(o); o.location = (ox, -5, 10); o.rotation_euler = rot

# ═════════════════════════════ SCENES ═════════════════════════════
setup_world()
JAR, LJU, DRA = '#ff7a1a', '#12b5a6', '#e0359b'
BLK, GRY = '#111111', '#7b8794'
CUT = {1: 0.0, 2: 7.62, 3: 11.46, 4: 14.74, 5: 21.52, 6: 24.93, 7: 30.90}   # scene start times (s)
scene_cams = {}

# ── S1: neon stage — three weird names ─────────────────────────────────
def scene1():
    CUR[0] = 1
    ox = 0; cam = make_cam(fr(CUT[1])); scene_cams[1] = cam
    wall(ox, '#ff3d9a', '#2b0a7a', y=12); floor(ox, '#1b1240', .3)
    base_lights(ox, '#ffd6f2'); lamp('POINT', (ox - 5, 3, 5), 2200, '#7c3aed'); lamp('POINT', (ox + 5, 3, 5), 2200, '#06b6d4')
    add('cyl', 'plat', loc=(ox, 0, .08), mat=M_diff('#2a1a66', .85), r=5.2, d=.16)
    add('torus', 'ring', loc=(ox, 0, .17), mat=M_emit('#22d3ee', 2.5), r=5.2, t=.06)
    for i, c in enumerate(['#22d3ee', '#f472b6', '#facc15', '#a78bfa', '#22d3ee', '#f472b6']):
        box(ox, -9 + i * 3.6, 9, 5.5 + (i % 2) * 2, .35, .35, 14 if i % 2 == 0 else 9, c, .3, 1.6)
    deco(ox, ['#22d3ee', '#f472b6', '#facc15', '#a78bfa', '#fb7185'], n=22, front=5, seed=3)
    chars = []
    for nm, x, c, w in (('JAROSLAV', -2.55, JAR, 0), ('LJUBIVOJE', 0, LJU, 1.16), ('DRAGOLJUB', 2.55, DRA, 2.16)):
        r = stickman(nm, ox, x, c, scale=.88); chars.append((r, w)); r.nm = nm
    for r, w in chars:
        f = fr(w); appear(r, f, 9); idle(r, f + 10, fr(7.6), amp=.04)
        jump(r, f + 1, .9, 14, 'cheer'); talk(r, f, fr(w + .7))
        tag(ox, r.x0 - ox, 3.7, r.nm, r.nm == 'JAROSLAV' and JAR or (LJU if r.nm == 'LJUBIVOJE' else DRA), f + 3, 1.0)
    # čudna imena: shrug together
    for r, w in chars:
        pose(r, fr(3.7), 'shrug'); A(r, fr(3.7), lean=0, head=0, lh=-4, rh=4); pose(r, fr(4.9), 'shrug'); A(r, fr(4.9))
        rest(r, fr(5.4)); A(r, fr(5.45), head=8)
        A(r, fr(6.0), head=-8); pose(r, fr(6.0), 'think') if r.nm == 'LJUBIVOJE' else None
    # bulb at "zapamtio" then stopwatch at "tri sekunde"
    bulb = empty('bulb', (ox, 1.5, 8.3))
    add('sphere', mat=M_emit('#fde047', 3), parent=bulb, r=.62)
    add('cyl', loc=(0, 0, -.78), mat=M_diff('#94a3b8', .3), parent=bulb, r=.28, d=.35)
    lamp('POINT', (ox, -1.5, 7.7), 1800, '#fde047'); pop(bulb, fr(5.56), 1.0, 10); bulb.scale = (0, 0, 0); bulb.keyframe_insert('scale', frame=fr(6.15))
    sw = empty('stopwatch', (ox, 1.5, 8.3))
    add('torus', rot=(R(90), 0, 0), mat=M_diff('#e2e8f0', .25), parent=sw, r=.85, t=.13)
    add('cyl', rot=(R(90), 0, 0), loc=(0, .05, 0), mat=M_diff('#ffffff', .4), parent=sw, r=.85, d=.12)
    add('cyl', loc=(0, 0, 1.05), mat=M_diff('#e2e8f0', .3), parent=sw, r=.14, d=.3)
    piv = empty('p', (0, -.1, 0), sw); add('cube', loc=(0, 0, .38), scale=(.08, .05, .76), mat=M_emit('#ef4444'), parent=piv)
    piv.rotation_euler[1] = 0; piv.keyframe_insert('rotation_euler', index=1, frame=fr(6.15))
    piv.rotation_euler[1] = -R(1080); piv.keyframe_insert('rotation_euler', index=1, frame=fr(7.6)); lin_interp(piv)
    pop(sw, fr(6.15), 1.15, 8)
    sw.scale = (0, 0, 0); sw.keyframe_insert('scale', frame=fr(7.62))
    move(cam, ox, 0, 3.3, (0, -9.8, 2.8), (0, -8.4, 2.8), 'out')
    move(cam, ox, 3.3, 7.62, (0, -8.4, 2.8), (0, -10.8, 3.0), 'io')

# ── S3: crowd — the different one is remembered ────────────────────────
def scene2():
    CUR[0] = 2
    ox = 60; cam = make_cam(fr(CUT[2])); scene_cams[2] = cam
    wall(ox, '#0f766e', '#0b1f3a', y=16); floor(ox, '#cbd5e1', .5)
    base_lights(ox, '#e0f2fe')
    for sx in (-1, 1):
        for i in range(5): box(ox, sx * 9, 2 + i * 4.5, 5, 1.2, 1.2, 10, '#134e4a', .5)
    protos = [lite_figure('#6b7280', a) for a in ((-12, 8, 12, -8), (-30, 10, 30, -10), (-35, 100, 35, -100))]
    n = 0
    for row, (y, s) in enumerate(((2.9, 1.0), (5.4, 1.0), (7.9, 1.0), (10.4, 1.0))):
        for i in range(-5, 6):
            x = i * 1.9 + (.95 if row % 2 else 0)
            if abs(x) > 7.6: continue
            c = clone(protos[(i + row) % 3], ox, x, y, s)
            c.location[2] = 0; c.keyframe_insert('location', index=2, frame=0)
            ph = random.randint(0, 20)
            for f in range(ph, NF, 36):
                c.location[2] = .07 if ((f - ph) // 18) % 2 else 0
            n += 1
            for k in range(0, 3):
                c.location[2] = 0.06 * (k % 2); c.keyframe_insert('location', index=2, frame=fr(CUT[2]) + ph + 18 * k)
            c.location[2] = 0; c.keyframe_insert('location', index=2, frame=fr(CUT[3]))
    hero = stickman('JAR2', ox, 0, JAR, scale=.95)
    A(hero, 0, sc=1.0)
    # gray first, orange at "drugačije"
    em = hero.mat.node_tree.nodes['Emission']
    em.inputs[0].default_value = rgba('#6b7280'); em.inputs[0].keyframe_insert('default_value', frame=fr(10.0))
    em.inputs[0].default_value = rgba(JAR); em.inputs[0].keyframe_insert('default_value', frame=fr(10.35))
    idle(hero, fr(7.62), fr(10.2), amp=.03)
    jump(hero, fr(10.28), 1.1, 18, 'cheer'); wave(hero, fr(10.9), fr(11.4))
    talk(hero, fr(8.8), fr(11.4))
    spot = lamp('SPOT', (ox, -4, 12), 0, '#fff7ed', rot=(R(15), 0, 0), spot=36)
    spot.data.energy = 0; spot.data.keyframe_insert('energy', frame=fr(10.0))
    spot.data.energy = 9000; spot.data.keyframe_insert('energy', frame=fr(10.3))
    star = star_obj('#fde047', .55, (ox, 0, 6.2)); pop(star, fr(10.35), 1.0, 10)
    star.keyframe_insert('rotation_euler', frame=fr(10.35)); star.rotation_euler[1] = R(360); star.keyframe_insert('rotation_euler', index=1, frame=fr(11.4)); lin_interp(star)
    move(cam, ox, 7.62, 10.2, (0, -9.4, 3.0), (0, -8.4, 2.9), 'io')
    move(cam, ox, 10.2, 11.46, (0, -8.4, 2.9), (0, -6.4, 2.5), 'out')

# ── S4: gym — "treniram sve" ────────────────────────────────────────
def scene3():
    CUR[0] = 3
    ox = 120; cam = make_cam(fr(CUT[3])); scene_cams[3] = cam
    wall(ox, '#ea580c', '#7c2d12', y=12); floor(ox, '#b4783c', .4)
    base_lights(ox, '#ffe8c2'); lamp('POINT', (ox, -2, 6), 1200, '#fdba74')
    for i in range(7): box(ox, -9 + i * 3, 11.5, 6, .25, .2, 12, '#9a3412', .5)
    box(ox, 0, 11, 8.5, 14, .2, 3.2, '#f59e6b', .15, .5)                   # mirror strip
    for sx in (-1, 1):                                                # racks
        box(ox, sx * 6.4, 5, 2.2, .25, .25, 4.4, '#334155'); box(ox, sx * 7.6, 5, 2.2, .25, .25, 4.4, '#334155')
        box(ox, sx * 7.0, 5, 2.8, 1.6, .2, .2, '#94a3b8'); box(ox, sx * 7.0, 5, 1.6, 1.6, .2, .2, '#94a3b8')
        for k in range(3): add('cyl', loc=(ox + sx * 6.2, 4.2, .3 + k * .02), rot=(R(90), 0, 0), mat=M_diff('#111827', .4), r=.3 + k * .06, d=.12)
    for i, x in enumerate((-4.6, 4.6)):
        add('cyl', loc=(ox + x, 1.8, .22), rot=(0, R(90), 0), mat=M_diff('#475569', .3), r=.07, d=1.1)
        for s in (-1, 1): add('cyl', loc=(ox + x + s * .5, 1.8, .22), rot=(0, R(90), 0), mat=M_diff('#111827', .4), r=.22, d=.16)
    deco(ox, ['#fb923c', '#fdba74', '#fde68a'], n=8, front=3, seed=11, zr=(7, 12))
    t = stickman('TRAINER', ox, 0, '#374151', scale=.95); A(t, 0, sc=1.0)
    idle(t, fr(CUT[3]), fr(14.0), amp=.03)
    talk(t, fr(11.6), fr(14.7))
    pose(t, fr(12.7), 'hips'); pose(t, fr(13.3), 'wide'); A(t, fr(13.3), head=8); pose(t, fr(13.9), 'wide'); A(t, fr(13.9), head=0)
    # props burst on "sve"
    random.seed(5); kinds = ['cube', 'sphere', 'cone', 'torus', 'cyl', 'ico']; cols = ['#ef4444', '#3b82f6', '#22c55e', '#facc15', '#a855f7', '#06b6d4']
    f0 = fr(13.95); props = []
    for i in range(16):
        k = kinds[i % 6]; c = cols[i % 6]
        o = add(k, 'prop', loc=(ox, -.3, 2.0), mat=M_diff(c, .35, .1), scale=(0, 0, 0), r=.5, t=.12, d=1)
        a = i / 16 * 2 * pi; tx = 2.9 * cos(a) + random.uniform(-.3, .3); tz = 2.0 + 2.2 * sin(a) + random.uniform(-.2, .4)
        s = random.uniform(.45, .8)
        o.keyframe_insert('location', frame=f0); o.keyframe_insert('scale', frame=f0)
        o.location = (ox + tx, -.8 + random.uniform(-.4, .4), tz); o.scale = (s, s, s)
        o.keyframe_insert('location', frame=f0 + 9); o.keyframe_insert('scale', frame=f0 + 9)
        # orbit drift
        o.location = (ox + tx * 1.06, o.location[1], tz + .25); o.keyframe_insert('location', frame=fr(14.8))
        o.rotation_euler = (0, 0, 0); o.keyframe_insert('rotation_euler', frame=f0)
        o.rotation_euler = (random.uniform(3, 7), random.uniform(3, 7), 0); o.keyframe_insert('rotation_euler', frame=fr(14.8)); lin_interp(o)
    pose(t, fr(14.05), 'cheer'); shake(t, fr(14.05), fr(14.7), .07, 2); A(t, fr(14.05), head=-10)
    move(cam, ox, 11.46, 13.9, (0, -7.8, 2.7), (0, -6.8, 2.6), 'io')
    move(cam, ox, 13.9, 14.74, (0, -6.8, 2.6), (0, -8.0, 2.8), 'out', sh=.09)

# ── S5: office — "treniram samo očeve preko četrdeset…" ─────────────
def scene4():
    CUR[0] = 4
    ox = 180; cam = make_cam(fr(CUT[4])); scene_cams[4] = cam
    wall(ox, '#1d4ed8', '#0b1d4d', y=12); floor(ox, '#64748b', .6)
    base_lights(ox, '#e0eeff'); lamp('POINT', (ox + 3, -1, 6), 900, '#93c5fd')
    box(ox, -6.2, 11.7, 7.6, 4.6, .15, 4.2, '#7dd3fc', .2, 1.2)             # window
    for i, (x, h) in enumerate(((-7.6, 2.0), (-6.7, 3.0), (-5.6, 2.2), (-4.7, 2.8))): box(ox, x, 11.5, 5.5 + h / 2, .8, .1, h, '#1e3a8a', .6)
    box(ox, 1.9, 1.5, .55, 3.2, 1.3, .12, '#92400e', .5); box(ox, 1.9, 1.5, .3, 3.0, 1.1, .6, '#78350f', .5)       # desk
    box(ox, 1.5, 1.55, 1.25, 1.2, .1, .8, '#0f172a', .3); box(ox, 1.5, 1.5, 1.28, 1.05, .06, .65, '#38bdf8', .3, 1.2)  # monitor
    box(ox, 1.5, 1.6, 1.05, .15, .12, .25, '#1f2937')
    box(ox, 3.2, 0.4, .5, 1.1, 1.0, .12, '#dc2626', .5); box(ox, 3.65, .4, 1.0, .12, 1.0, 1.0, '#dc2626', .5)    # chair
    add('cyl', loc=(ox + 3.2, .4, .22), mat=M_diff('#111827', .4), r=.08, d=.44)
    add('cyl', 'plant', loc=(ox - 7, 5, .6), mat=M_diff('#7c2d12', .5), r=.5, d=1.2); add('ico', loc=(ox - 7, 5, 1.9), mat=M_diff('#16a34a', .5), r=1.0)
    deco(ox, ['#60a5fa', '#a5b4fc', '#e0f2fe'], n=8, front=2, seed=21, zr=(8, 13))
    jar = stickman('JAR3', ox, -2.3, JAR, scale=.95)
    dad = stickman('DAD', ox, 3.0, '#475569', scale=.95, belly='#475569')
    dad.x0 = ox + 2.1; dad.root.location[0] = ox + 2.1
    # Jaroslav
    appear(jar, fr(14.8), 8); jump(jar, fr(14.86), .8, 14, 'cheer')
    tag(ox, -2.3, 3.85, 'JAROSLAV', JAR, fr(14.9), 1.0)
    talk(jar, fr(14.9), fr(21.5)); idle(jar, fr(15.9), fr(21.5), amp=.025, sway=2)
    pose(jar, fr(15.7), 'think'); pose(jar, fr(16.6), 'wide'); pose(jar, fr(17.5), 'pointR'); pose(jar, fr(19.2), 'pointR'); pose(jar, fr(20.0), 'hips'); pose(jar, fr(21.2), 'hips')
    # dad appears at "očeve"
    sit(dad, 0); A(dad, 0, sc=0)
    appear(dad, fr(17.55), 9)
    for j, f in enumerate(range(fr(17.9), fr(19.9), 6)):                       # typing
        A(dad, f, ls=-30 - 4 * (j % 2), le=60, rs=30 + 4 * (j % 2), re=-60, z=-0.6, head=-6)
        dad.root.location[2] = -0.6
    A(dad, fr(19.95), head=-6, lean=0)
    A(dad, fr(20.55), head=-26, lean=-10, ls=-12, le=8, rs=12, re=-8)           # slumps
    A(dad, fr(21.4), head=-30, lean=-12)
    # 40+ and the clock
    n40 = mk_text('40+', 1.8, M_emit('#fde047', 2.0), extr=.0); n40.rotation_euler = (R(90), 0, 0); n40.location = (ox - 2.4, 5.0, 9.3)
    pop(n40, fr(18.4), 1.0, 10)
    c = clock(ox, 3.2, 9.3, fr(19.92), fr(21.5), 1.0); c.location[1] = 5.0; pop(c, fr(19.85), 1.0, 10)
    c.scale = (0, 0, 0); c.keyframe_insert('scale', frame=fr(21.5))
    move(cam, ox, 14.74, 17.4, (-0.2, -10.2, 2.7), (0.0, -9.4, 2.7), 'out')
    move(cam, ox, 17.4, 21.5, (0.0, -9.4, 2.7), (0.4, -8.8, 2.6), 'io')

# ── S6: arena — who will you remember? ─────────────────────────────
def scene5():
    CUR[0] = 5
    ox = 240; cam = make_cam(fr(CUT[5])); scene_cams[5] = cam
    wall(ox, '#064e3b', '#020617', y=12); floor(ox, '#0f172a', .3)
    base_lights(ox, '#d1fae5');
    for sx in (-1, 1):
        add('cyl', 'ped', loc=(ox + sx * 2.5, 0, .14), mat=M_diff('#1e293b', .3), r=1.55, d=.28)
        add('torus', loc=(ox + sx * 2.5, 0, .29), mat=M_emit('#34d399' if sx > 0 else '#64748b', 2.2), r=1.55, t=.05)
    beam = add('cone', 'beam', loc=(ox + 2.5, 0, 6.5), rot=(0, 0, 0), mat=M_beam('#fef9c3', .0), r=.4, r2=1.7, d=13, v=48)
    bm = beam.data.materials[0].node_tree.nodes['Mix Shader'].inputs[0]
    bm.default_value = 0; bm.keyframe_insert('default_value', frame=fr(23.3)); bm.default_value = .09; bm.keyframe_insert('default_value', frame=fr(23.6))
    sp = lamp('SPOT', (ox + 2.5, -3, 11), 0, '#fef9c3', rot=(R(12), 0, 0), spot=30)
    sp.data.energy = 0; sp.data.keyframe_insert('energy', frame=fr(23.3)); sp.data.energy = 8000; sp.data.keyframe_insert('energy', frame=fr(23.6))
    deco(ox, ['#34d399', '#6ee7b7', '#fde047', '#94a3b8'], n=16, front=4, seed=31)
    g = stickman('GEN', ox, -2.5, GRY, scale=.9); jar = stickman('JAR5', ox, 2.5, JAR, scale=.9)
    for r in (g, jar): A(r, 0, sc=1.0, z=.28); r.root.location[2] = .28
    idle(g, fr(21.5), fr(25), amp=.02)
    for r, z in ((g, .28), (jar, .28)):
        pass
    # jaroslav acts on "zapamtiti" and "preporučiti"
    A(jar, fr(21.5), z=.28); pose(jar, fr(21.95), 'flex'); A(jar, fr(21.95), z=.28); pose(jar, fr(22.8), 'flex'); A(jar, fr(23.4), z=.28)
    jump(jar, fr(23.55), .8, 16, 'cheer');
    for f in range(fr(23.55) - 4, fr(23.55) + 40): pass
    A(jar, fr(23.55) + 40, z=.28); pose(jar, fr(24.3), 'cheer')
    # question marks
    qs = []
    for x, z, d in ((-2.5, 7.2, 21.56), (2.5, 7.2, 22.0), (-.2, 8.6, 23.09)):
        q = mk_text('?', 2.4, M_emit('#fde047', 1.6), extr=.12); q.rotation_euler = (R(90), 0, 0); q.location = (ox + x, 0, z)
        pop(q, fr(d), 1.0, 9); q.scale = (0, 0, 0); q.keyframe_insert('scale', frame=fr(23.5)); qs.append(q)
    # stars rain over Jaroslav at "preporučiti"
    random.seed(9)
    for i in range(10):
        s = star_obj(random.choice(['#fde047', '#fb923c', '#f472b6']), random.uniform(.3, .5), (ox + 2.5 + random.uniform(-1.8, 1.8), -.5, 6.5 + random.uniform(-.6, 1.6)))
        pop(s, fr(23.6) + i * 2, 1.0, 8)
        s.keyframe_insert('rotation_euler', frame=fr(23.6)); s.rotation_euler[1] = R(random.choice([-1, 1]) * 360); s.keyframe_insert('rotation_euler', index=1, frame=fr(25)); lin_interp(s)
    move(cam, ox, 21.52, 23.4, (0, -8.3, 2.7), (.6, -7.8, 2.7), 'io')
    move(cam, ox, 23.4, 24.93, (.6, -7.8, 2.7), (1.2, -6.8, 2.5), 'out')

# ── S7: mentorship steps + clone army ──────────────────────────────
def scene6():
    CUR[0] = 6
    ox = 300; cam = make_cam(fr(CUT[6])); scene_cams[6] = cam
    wall(ox, '#fbbf24', '#7c3aed', y=26, w=70); floor(ox, '#4c1d95', .7, d=60)
    base_lights(ox, '#ffd9a8'); lamp('POINT', (ox, 10, 6), 3500, '#fb923c')
    add('cyl', 'sun', loc=(ox, 24.5, 11), rot=(R(90), 0, 0), mat=M_emit('#fff7ad', 2.5), r=4.4, d=.1)
    for x, s, c in ((-12, 7, '#6d28d9'), (-3, 5, '#7c3aed'), (10, 8, '#6d28d9'), (3, 4, '#8b5cf6')):
        add('sphere', 'hill', loc=(ox + x, 26, 6), scale=(s * 2.2, s * 1.1, s * .9), mat=M_diff(c, .8), r=1)
    th = math.atan(.4)
    add('plane', 'slope', loc=(ox, 3 + 20 * cos(th), 20 * sin(th)), rot=(th, 0, 0), scale=(60, 40, 1), mat=M_diff('#5b21b6', .8))
    steps = []
    for i in range(6):
        h = .5 * (i + 1)
        steps.append(box(ox, -4.6 + i * 1.55, 0, h / 2, 1.55, 3.0, h, ['#fb7185', '#f97316', '#facc15', '#a3e635', '#22d3ee', '#a78bfa'][i], .5))
    mentor = stickman('MENTOR', ox, 2.9, JAR, scale=1.0); mentee = stickman('MENTEE', ox, -1.45, LJU, scale=.78)
    mz, nz = .5 * 6, .5 * 3
    for r, z in ((mentor, mz), (mentee, nz)): A(r, 0, sc=r.s0 / r.s0, z=z); r.root.location[2] = z
    idle(mentor, fr(CUT[6]), fr(31), amp=0.0, sway=2);
    for f in range(fr(CUT[6]), fr(31), 15): A(mentor, f, z=mz + (.03 if (f // 15) % 2 else 0)); A(mentee, f, z=nz + (.03 if (f // 15) % 2 else 0))
    talk(mentor, fr(25.9), fr(27.4)); talk(mentor, fr(27.5), fr(30.9))
    pose(mentor, fr(25.6), 'pointL'); A(mentor, fr(25.6), z=mz); pose(mentor, fr(26.7), 'pointL'); pose(mentor, fr(27.4), 'wide'); A(mentor, fr(27.4), z=mz)
    pose(mentor, fr(27.55), 'cheer'); A(mentor, fr(27.55), z=mz); pose(mentor, fr(28.1), 'shrug'); A(mentor, fr(28.1), z=mz); pose(mentor, fr(29.4), 'hips'); A(mentor, fr(29.4), z=mz)
    pose(mentee, fr(26.0), 'cheer'); A(mentee, fr(26.0), z=nz); pose(mentee, fr(26.8), 'down'); A(mentee, fr(26.8), z=nz)
    jump(mentee, fr(26.1), .35, 12, 'cheer')
    for f in range(fr(26.1) - 4, fr(26.1) + 30): pass
    A(mentee, fr(26.1) + 30, z=nz)
    # clone army
    proto = lite_figure('#9ca3af'); proto2 = lite_figure('#9ca3af', (-35, 100, 35, -100))
    k = 0; random.seed(4)
    rows = [(4.6, 9), (6.4, 11), (8.2, 13), (10.0, 15), (11.8, 17), (13.6, 19)]
    for ri, (y, n) in enumerate(rows):
        for i in range(n):
            x = (i - (n - 1) / 2) * 1.25 + random.uniform(-.1, .1)
            c = clone(proto if (i + ri) % 2 else proto2, ox, x, y, .8, (y - 3) * .4)
            f = fr(28.6) + int((k / 84.0) * fr(2.2)); k += 1
            show_hide(c, f)
            c.scale = (0, 0, 0); c.keyframe_insert('scale', frame=max(0, f - 1)); c.scale = (.9, .9, .9); c.keyframe_insert('scale', frame=f + 4); c.scale = (.8, .8, .8); c.keyframe_insert('scale', frame=f + 8)
    move(cam, ox, 24.93, 28.5, (.5, -8.0, 3.0), (.3, -7.4, 3.0), 'io')
    move(cam, ox, 28.5, 30.9, (.3, -8.3, 3.4), (0, -12.0, 4.0), 'io')

# ── S8: podium finale ──────────────────────────────────────────────
def scene7():
    CUR[0] = 7
    ox = 360; cam = make_cam(fr(CUT[7])); scene_cams[7] = cam
    wall(ox, '#6d28d9', '#050b24', y=14); floor(ox, '#0b1224', .22)
    base_lights(ox, '#ddd6fe')
    box(ox, 0, 0, .4, 2.8, 2.4, .8, '#f8fafc', .35); box(ox, -2.9, 0, .28, 2.6, 2.2, .56, '#e2e8f0', .35); box(ox, 2.9, 0, .17, 2.6, 2.2, .34, '#cbd5e1', .35)
    add('torus', loc=(ox, -1.21, 1.19), rot=(R(90), 0, 0), mat=M_emit('#f472b6', 2.4), r=.001, t=.001)
    box(ox, 0, -1.21, .45, 2.0, .03, .22, '#f97316', .3, 1.4)
    for sx, c in ((-1, '#22d3ee'), (1, '#f472b6')):
        b = add('cone', 'beam', loc=(ox + sx * 4.8, 3, 7), rot=(0, R(sx * -22), 0), mat=M_beam(c, .13), r=.3, r2=2.0, d=15, v=40)
        lamp('SPOT', (ox + sx * 6, -2, 11), 7000, c, rot=(R(35), 0, R(sx * -18)), spot=45)
    deco(ox, ['#22d3ee', '#f472b6', '#facc15', '#a78bfa'], n=18, front=4, seed=41, zr=(3, 13))
    hero = stickman('JAR7', ox, 0, JAR, scale=.9); hz = .8
    A(hero, 0, sc=1.0, z=hz); hero.root.location[2] = hz
    def hj(f, **k): A(hero, f, z=hz, **k)
    talk(hero, fr(CUT[7]), fr(35.3)); talk(hero, fr(35.4), fr(36.5))
    idle(hero, fr(CUT[7]), fr(31.0), amp=0)
    pose(hero, fr(30.95), 'hips'); hj(fr(30.95))
    pose(hero, fr(31.15), 'flex'); hj(fr(31.15)); pose(hero, fr(31.7), 'flex'); hj(fr(31.7), lean=4); hj(fr(32.1), lean=-4)
    # spin on "drugačiji"
    pose(hero, fr(32.5), 'cheer'); hj(fr(32.5), lean=0)
    for f, s in ((fr(32.52), 0), (fr(32.52) + 14, 360)): A(hero, f, spin=s)
    A(hero, fr(32.52) - 1, spin=0)
    for f in (fr(32.5), fr(32.5) + 7, fr(32.5) + 14): hj(f, lh=-10, rh=10)
    pose(hero, fr(33.1), 'hips'); hj(fr(33.1))
    # crown + confetti on "zapamćen"
    crown = empty('crown', (0, 0, 0.14 + 0.34 + .3), hero.head)
    add('cyl', loc=(0, 0, .02), rot=(R(90), 0, 0), mat=M_emit('#fbbf24', 1.6), parent=crown, r=.26, d=.1)
    for i in range(5):
        a = (i - 2) * .17; add('cone', loc=(a * 1.2, 0, .17), mat=M_emit('#fde047', 1.8), parent=crown, r=.065, d=.2, v=12)
    pop(crown, fr(34.14), 1.0, 9)
    jump(hero, fr(34.15), 1.0, 18, 'cheer')
    for f in range(fr(34.15) - 4, fr(34.15) + 30): pass
    hj(fr(34.15) + 30, lh=-4, rh=4); pose(hero, fr(34.9), 'cheer'); hj(fr(34.9))
    random.seed(77)
    for i in range(110):
        c = random.choice(['#facc15', '#f472b6', '#22d3ee', '#a3e635', '#fb923c', '#ffffff'])
        o = add('cube', 'cf', loc=(0, 0, 0), scale=(.16, .02, .26), mat=M_emit(c, 1.6))
        f0 = fr(34.15) + random.randint(0, 10)
        x = random.uniform(-4.5, 4.5); y = random.uniform(-2, 2)
        o.location = (ox + x, y, 11 + random.uniform(0, 2)); o.keyframe_insert('location', frame=f0)
        o.location = (ox + x + random.uniform(-1.2, 1.2), y, .1); o.keyframe_insert('location', frame=f0 + random.randint(55, 95))
        o.rotation_euler = (0, 0, 0); o.keyframe_insert('rotation_euler', frame=f0)
        o.rotation_euler = (random.uniform(5, 14), random.uniform(5, 14), random.uniform(5, 14)); o.keyframe_insert('rotation_euler', frame=f0 + 95); lin_interp(o)
        show_hide(o, f0, f0 + 100)
    # follow button
    btn = empty('btn', (ox + 2.5, 0, 8.3))
    add('cyl', rot=(R(90), 0, 0), mat=M_emit('#ef4444', 1.4), parent=btn, r=.95, d=.2)
    add('cube', loc=(0, -.12, 0), scale=(.9, .08, .2), mat=M_emit('#ffffff'), parent=btn); add('cube', loc=(0, -.12, 0), scale=(.2, .08, .9), mat=M_emit('#ffffff'), parent=btn)
    pop(btn, fr(35.4), 1.0, 10)
    for j, f in enumerate(range(fr(36.0), fr(37.0), 8)):
        btn.scale = ((1.12 if j % 2 else 1.0),) * 3; btn.keyframe_insert('scale', frame=f)
    pose(hero, fr(35.4), 'pointUR'); hj(fr(35.4)); pose(hero, fr(36.6), 'pointUR'); hj(fr(36.6))
    move(cam, ox, 30.9, 34.1, (0, -8.4, 3.0), (0, -6.6, 2.8), 'io')
    move(cam, ox, 34.1, 37.0, (0, -6.6, 2.8), (0, -7.8, 3.0), 'out')

# ═════════════════════════════ SUBTITLES ═════════════════════════════
EMPH = {'jaroslav', 'ljubivoje', 'dragoljub', 'čudna', 'drugačije', 'sve', 'četrdeset', 'osam', 'sati', 'zapamtiti', 'preporučiti',
        'mentor', 'trener', 'specifičan', 'drugačiji', 'zapamćen', 'hiljadu', 'očeve', 'prati', 'još', 'jaroslava', 'trenera'}
def build_subtitles():
    sx = SHIFT_Y * SENSOR / FOCAL * TXT_DIST
    root = empty('TXT', (0, 0, 0))
    for j, (cam, fs) in enumerate(CAMS):
        c = root.constraints.new('COPY_TRANSFORMS'); c.name = f'cam{j}'; c.target = cam
        c.influence = 1.0 if j == 0 else 0.0; c.keyframe_insert('influence', frame=0)
        c.influence = 1.0; c.keyframe_insert('influence', frame=fs)
        if j + 1 < len(CAMS):
            c.influence = 0.0; c.keyframe_insert('influence', frame=CAMS[j + 1][1])
    for fc in fcs(root):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    # group very short words with their neighbour so nothing flashes by (max 2 words per caption)
    G = []; i = 0
    while i < len(WORDS):
        g = [WORDS[i]]
        while (g[-1]['e'] - g[-1]['s'] < .17 and len(g) < 2 and i + len(g) < len(WORDS)
               and len(WORDS[i + len(g)]['t']) <= 9):
            g.append(WORDS[i + len(g)])
        G.append({'t': ' '.join(x['t'] for x in g), 's': g[0]['s'], 'e': g[-1]['e']}); i += len(g)
    n = len(G)
    W_MAX = 1.66
    for i, w in enumerate(G):
        body = w['t'].upper().replace('.', '').replace(',', '').replace(':', '').strip()
        s = fr(w['s']); e = w['e']
        nxt = G[i + 1]['s'] if i + 1 < n else e + .4
        hold = (nxt - .1) if (nxt - e) < .3 else e + .25
        f_in = max(0, s - 2); f_out = max(f_in + 9, fr(hold))
        hot = any(b.lower() in EMPH for b in body.split())
        mats = []
        objs = []
        for layer in (0, 1):
            col = '#000000' if layer == 1 else ('#ffe03a' if hot else '#ffffff')
            m = bpy.data.materials.new('sub'); m.use_nodes = True
            nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
            tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
            em.inputs[0].default_value = rgba(col); em.inputs[1].default_value = 1.0
            nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
            mats.append(mix.inputs[0])
            cu = bpy.data.curves.new('s', 'FONT'); cu.body = body; cu.font = FONTOBJ; cu.size = .385
            cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0
            cu.bevel_depth = 0.03 if layer == 1 else 0.0; cu.bevel_resolution = 2
            cu.materials.append(m)
            o = bpy.data.objects.new('sub', cu); COL.objects.link(o); objs.append(o)
        fill, outl = objs
        outl.parent = fill; outl.location = (0, 0, -0.07)
        fill.parent = root; fill.location = (0, sx - .6, -TXT_DIST)
        bpy.context.view_layer.update()
        fit = min(1.0, W_MAX / max(.01, fill.dimensions.x)); base = fit
        for o in objs: o.hide_render = True; o.keyframe_insert('hide_render', frame=0)
        def key(f, dy, a, sc):
            fill.location = (0, sx + dy, -TXT_DIST); fill.keyframe_insert('location', frame=f)
            fill.scale = (base * sc,) * 3; fill.keyframe_insert('scale', frame=f)
            for sock in mats: sock.default_value = a; sock.keyframe_insert('default_value', frame=f)
        key(f_in, -.62, 0.0, .78)
        for o in objs: o.hide_render = False; o.keyframe_insert('hide_render', frame=f_in)
        key(f_in + 3, -.1, 1.0, 1.08)
        key(f_in + 6, .0, 1.0, 1.0)
        key(f_out, .0, 1.0, 1.0)
        key(f_out + 5, .5, 0.0, .94)
        for o in objs: o.hide_render = True; o.keyframe_insert('hide_render', frame=f_out + 6)

# ═════════════════════════════ BUILD ═════════════════════════════
for fn in (scene1, scene2, scene3, scene4, scene5, scene6, scene7): fn()
# gate local lights to their own scene (keeps light sampling clean)
for o, sid in LAMPS:
    t0 = fr(CUT[sid]); t1 = fr(CUT[sid + 1]) if sid + 1 in CUT else NF + 5
    o.hide_render = True; o.keyframe_insert('hide_render', frame=0)
    o.hide_render = False; o.keyframe_insert('hide_render', frame=max(1, t0 - 1))
    o.hide_render = True; o.keyframe_insert('hide_render', frame=t1)
# camera cut markers
CAMS.sort(key=lambda c: c[1])
for j, (cam, fs) in enumerate(CAMS):
    m = SC.timeline_markers.new(f'cut{j}', frame=fs); m.camera = cam
SC.camera = CAMS[0][0]
build_subtitles()

SC.frame_start = 0; SC.frame_end = NF - 1
r = SC.render; r.fps = FPS; r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = 100
r.engine = 'CYCLES'; r.image_settings.file_format = 'PNG'
SC.view_settings.view_transform = 'Standard'; SC.view_settings.look = 'None'
cy = SC.cycles; cy.device = 'CPU'; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
try: cy.denoising_quality = 'FAST'
except Exception: pass
r.use_persistent_data = True
cy.max_bounces = 2; cy.diffuse_bounces = 0; cy.glossy_bounces = 0; cy.transmission_bounces = 0; cy.transparent_max_bounces = 6
cy.sample_clamp_indirect = 4.0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT))
print('SAVED', OUT, 'objects:', len(bpy.data.objects))
