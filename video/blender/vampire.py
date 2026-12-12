"""Test karakteri: genç vampir (orijinal tasarım). Blender 5.x / bpy.
Kullanım: python vampire.py -- <cikti_klasoru> [preview]"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp'
PREVIEW = 'preview' in args
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection


# ---------------- yardımcılar ----------------
def mat(name, color, rough=.5, metal=0., sss=0., coat=0., sheen=0., emit=None, emit_s=0., alpha=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, .35, .25)
        b.inputs['Subsurface Scale'].default_value = .05
    if coat: b.inputs['Coat Weight'].default_value = coat
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = emit_s
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    return m


def link(o, m=None, smooth=True):
    if o.name not in col.objects: col.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    return o


def sphere(name, loc, r, scale=(1, 1, 1), m=None, seg=48, rings=32):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = scale
    return link(o, m)


def mods_subsurf(o, lvl=2):
    s = o.modifiers.new('sub', 'SUBSURF'); s.levels = lvl; s.render_levels = lvl
    return s


def curve(name, pts, radius, m, radii=None, res=12, bev_res=4, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = bev_res; cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = radii[i] if radii else 1
    sp.use_endpoint_u = True; sp.order_u = min(4, len(pts)); sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu); link(o, m, smooth=False)
    return o


def skin_object(name, verts, edges, radii, m, sub=2):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, edges, []); me.update()
    o = bpy.data.objects.new(name, me); link(o, m)
    sk = o.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True
    for i, r in enumerate(radii):
        o.data.skin_vertices[0].data[i].radius = r if isinstance(r, tuple) else (r, r)
    o.data.skin_vertices[0].data[0].use_root = True
    mods_subsurf(o, sub)
    return o


# ---------------- malzemeler ----------------
SKIN = mat('skin', (.80, .80, .88), rough=.42, sss=.25, coat=.1)
LIP = mat('lip', (.32, .03, .09), rough=.3, coat=.4)
WHITE = mat('eyewhite', (.95, .95, .97), rough=.15, coat=1)
IRIS = mat('iris', (.75, .02, .06), rough=.1, coat=1, emit=(.6, .0, .05), emit_s=.6)
PUPIL = mat('pupil', (.01, .0, .01), rough=.1, coat=1)
HL = mat('hl', (1, 1, 1), emit=(1, 1, 1), emit_s=6)
LASH = mat('lash', (.01, .01, .015), rough=.4)
HAIR = mat('hair', (.11, .004, .025), rough=.25, coat=.6, sheen=.4)
HAIR_R = mat('hair_dark', (.05, .002, .012), rough=.25, coat=.6)
FANG = mat('fang', (1, 1, 1), rough=.2, coat=1)
TOP = mat('top', (.28, .02, .06), rough=.85, sheen=.6)
LEATHER = mat('leather', (.015, .015, .02), rough=.32, coat=.5)
LINING = mat('lining', (.45, .0, .05), rough=.4, sheen=.5)
TIGHTS = mat('tights', (.05, .045, .06), rough=.55, sheen=.3)
SOLE = mat('sole', (.03, .03, .03), rough=.7)
SILVER = mat('silver', (.85, .85, .9), rough=.18, metal=1)
GEM = mat('gem', (.8, .0, .05), rough=.05, emit=(.8, 0, .05), emit_s=1.5)
# ekose etek: dalga dokulu prosedürel malzeme
PLAID = bpy.data.materials.new('plaid'); PLAID.use_nodes = True
nt = PLAID.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .8; b.inputs['Sheen Weight'].default_value = .5
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
def stripe(axis, freq):
    w = nt.nodes.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = freq; nt.links.new(sep.outputs[axis], w.inputs[0])
    s = nt.nodes.new('ShaderNodeMath'); s.operation = 'SINE'; nt.links.new(w.outputs[0], s.inputs[0])
    g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .75; nt.links.new(s.outputs[0], g.inputs[0]); return g
sx, sz = stripe('X', 40), stripe('Z', 40)
mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(sx.outputs[0], mx.inputs[0]); nt.links.new(sz.outputs[0], mx.inputs[1])
mr = nt.nodes.new('ShaderNodeMix'); mr.data_type = 'RGBA'; mr.inputs[6].default_value = (.06, .06, .08, 1); mr.inputs[7].default_value = (.5, .02, .06, 1)
nt.links.new(mx.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[2], b.inputs['Base Color'])

# ---------------- beden (skin modifier iskeleti) ----------------
V = [  # 0 pelvis
    (0, 0, 3.05), (0, 0, 3.45), (0, 0, 3.92), (0, 0, 4.32), (0, 0, 4.62), (0, 0, 4.98),          # 0-5 gövde+boyun
    (.36, 0, 4.42), (.62, .02, 3.82), (.38, -.04, 3.28), (.33, -.06, 3.18),                     # 6-9 sağ kol (kalçada)
    (-.38, 0, 4.42), (-.52, .02, 3.72), (-.58, -.02, 3.08), (-.6, -.04, 2.9),                   # 10-13 sol kol
    (.19, 0, 2.95), (.22, -.02, 1.68), (.24, .02, .42), (.25, -.24, .14),                         # 14-17 sağ bacak
    (-.19, 0, 2.95), (-.22, -.02, 1.68), (-.24, .02, .42), (-.25, -.24, .14),                    # 18-21 sol bacak
]
E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (6, 7), (7, 8), (8, 9), (3, 10), (10, 11), (11, 12), (12, 13),
     (0, 14), (14, 15), (15, 16), (16, 17), (0, 18), (18, 19), (19, 20), (20, 21)]
R = [(.36, .25), (.26, .19), (.31, .22), (.34, .22), (.095, .09), (.075, .075),
     .085, .062, .045, .055, .085, .062, .045, .055,
     .17, .095, .06, .055, .17, .095, .06, .055]
body = skin_object('body', V, E, R, SKIN)

# ---------------- kafa ----------------
HZ = 5.47
me = bpy.data.meshes.new('head'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=48, radius=.62)
for v in bm.verts:
    x, y, z = v.co
    if z < 0:   # yanaklar dolgun, çene küçük
        k = (-z / .62)
        v.co.x *= 1 - .55 * k ** 2.4; v.co.y *= 1 - .3 * k ** 2.2
        if y < 0: v.co.y -= .03 * k ** 2
        v.co.z *= .86
    v.co.x *= .93; v.co.y *= .92
bm.to_mesh(me); bm.free()
head = link(bpy.data.objects.new('head', me), SKIN); head.location = (0, 0, HZ)

# gözler (iri, badem)
for s in (-1, 1):
    ex, ey, ez = s * .2, -.455, HZ - .06
    e = sphere(f'eyeW{s}', (ex, ey + .01, ez), .185, (.92, .5, .8), WHITE); e.rotation_euler = (0, 0, s * -.35)
    i_ = sphere(f'iris{s}', (ex - s * .012, ey - .052, ez - .01), .125, (.9, .38, 1.0), IRIS); i_.rotation_euler = (0, 0, s * -.35)
    sphere(f'pupil{s}', (ex - s * .014, ey - .085, ez - .01), .055, (.9, .3, 1.1), PUPIL)
    sphere(f'hl{s}', (ex + s * .03, ey - .1, ez + .055), .03, (1, .5, 1), HL)
    sphere(f'hl2{s}', (ex - s * .045, ey - .1, ez - .055), .014, (1, .5, 1), HL)
    # kirpik çizgisi (kanatlı)
    pts = [(ex - s * .18, ey - .0, ez + .0), (ex - s * .11, ey - .06, ez + .12), (ex + s * .02, ey - .07, ez + .16), (ex + s * .14, ey - .03, ez + .11), (ex + s * .25, ey + .02, ez + .13)]
    curve(f'lash{s}', pts, .02, LASH, radii=[.3, .9, 1.2, 1.1, .2])
    pts = [(ex - s * .13, ey - .05, ez - .09), (ex, ey - .07, ez - .135), (ex + s * .14, ey - .03, ez - .08)]
    curve(f'lowlash{s}', pts, .006, LASH, radii=[.2, 1, .2])
    # kaş
    pts = [(ex - s * .12, ey - .06, ez + .27), (ex + s * .03, ey - .06, ez + .31), (ex + s * .17, ey - .02, ez + .29)]
    curve(f'brow{s}', pts, .014, LASH, radii=[.6, 1, .3])
    # sivri kulak
    bpy.ops.mesh.primitive_cone_add(radius1=.1, radius2=0, depth=.32, location=(s * .56, .05, HZ - .05))
    ear = bpy.context.object; ear.rotation_euler = (0, s * math.radians(-70), 0); ear.scale = (.45, 1, 1); link(ear, SKIN); mods_subsurf(ear, 1)
    sphere(f'earring{s}', (s * .55, -.02, HZ - .18), .03, (1, 1, 1), GEM)
sphere('nose', (0, -.545, HZ - .22), .03, (1, .8, .8), SKIN)
sphere('lipU', (0, -.475, HZ - .335), .06, (1.15, .45, .3), LIP)
sphere('lipL', (0, -.465, HZ - .37), .052, (1, .45, .33), LIP)
for s in (-1, 1):
    bpy.ops.mesh.primitive_cone_add(radius1=.012, radius2=0, depth=.045, location=(s * .03, -.5, HZ - .36))
    f = bpy.context.object; f.rotation_euler = (math.pi, 0, 0); link(f, FANG)

# ---------------- saç ----------------
me = bpy.data.meshes.new('haircap'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=48, radius=.645)
kill = [v for v in bm.verts if (v.co.y < -.2 and v.co.z < .34) or v.co.z < -.15 or (v.co.y < .05 and v.co.z < .1)]
bmesh.ops.delete(bm, geom=kill, context='VERTS')
for v in bm.verts: v.co.x *= .95; v.co.y *= .945
bm.to_mesh(me); bm.free()
cap = link(bpy.data.objects.new('haircap', me), HAIR); cap.location = (0, .01, HZ + .02)
sol = cap.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = .012; mods_subsurf(cap, 1)
import random
random.seed(4)
n = 90
for i in range(n):
    phi = math.radians(-128 + 256 * i / (n - 1)) + random.uniform(-.02, .02)   # arkadan ölçülen açı (+Y arka)
    sx_, sy_ = math.sin(phi), math.cos(phi)
    front = max(0, -sy_)               # yüzün yanlarına gelenler
    L = 3.55 + random.uniform(-.12, .12) + front * .35
    r0 = .1
    pts = [(sx_ * r0, sy_ * r0 + .05, HZ + .62), (sx_ * .5, sy_ * .48 + .02, HZ + .5), (sx_ * .7, sy_ * .66, HZ + .12),
           (sx_ * .74, sy_ * .64, HZ - .4), (sx_ * .78, sy_ * .58 + .05, HZ - 1.1), (sx_ * .8, sy_ * .55 + .1, L)]
    if front > .3:   # öne düşen tutamlar omuzun önüne
        pts[-1] = (sx_ * .62, -.25, L); pts[-2] = (sx_ * .72, -.05, HZ - 1.0)
    red = i % 3 == 0
    if front > .3: continue
    curve(f'h{i}', pts, .06, HAIR_R if red else HAIR, radii=[.5, .9, 1.0, .95, .8, .25], res=10, bev_res=2)

for s_ in (-1, 1):
    for j in range(9):
        o = j / 8
        pts = [(s_ * .02, -.25 + o * .1, HZ + .64), (s_ * (.18 + o * .1), -.55 + o * .08, HZ + .38 - o * .05), (s_ * (.4 + o * .1), -.5 + o * .1, HZ + .05 - o * .05),
               (s_ * (.5 + o * .1), -.42 + o * .1, HZ - .35), (s_ * (.5 + o * .12), -.38 + o * .12, HZ - .8 - o * .3), (s_ * (.48 + o * .1), -.32 + o * .1, HZ - 1.45 - o * .3)]
        curve(f'bang{s_}{j}', pts, .055, HAIR_R if j % 3 == 1 else HAIR, radii=[.4, .8, 1, .95, .8, .2], res=10, bev_res=2)

# ---------------- kıyafetler ----------------
top = skin_object('top', [V[i] for i in range(5)] + [V[6], V[7], V[8], V[10], V[11], V[12]],
                  [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (5, 6), (6, 7), (3, 8), (8, 9), (9, 10)],
                  [(.4, .29), (.3, .23), (.355, .26), (.385, .26), (.125, .12), .105, .08, .062, .105, .08, .062], TOP)
jacket = skin_object('jacket', [(0, 0, 3.6), (0, 0, 3.95), (0, 0, 4.35), V[6], V[7], V[10], V[11]],
                     [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6)],
                     [(.335, .26), (.375, .285), (.405, .285), .125, .1, .125, .1], LEATHER)
# yüksek vampir yakası
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.2, depth=.5, location=(0, .04, 4.78), end_fill_type='NOTHING')
collar = bpy.context.object; link(collar, LEATHER)
bm = bmesh.new(); bm.from_mesh(collar.data)
kill = [v for v in bm.verts if v.co.y < -.08]
bmesh.ops.delete(bm, geom=kill, context='VERTS')
for v in bm.verts:
    t = (v.co.z + .25) / .5
    v.co.x *= 1 + 1.3 * t; v.co.y *= 1 + 1.1 * t
    v.co.z += .08 * abs(v.co.x) * t
bm.to_mesh(collar.data); bm.free()
s = collar.modifiers.new('sol', 'SOLIDIFY'); s.thickness = .025; mods_subsurf(collar, 2)
collar.data.materials.append(LINING); s.material_offset = 1
for p in collar.data.polygons: p.use_smooth = True
# etek (pileli)
bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=.6, radius2=.36, depth=.62, location=(0, 0, 2.86), end_fill_type='NOTHING')
skirt = bpy.context.object; link(skirt, PLAID)
for v in skirt.data.vertices:
    a = math.atan2(v.co.y, v.co.x); bottom = (.31 - v.co.z) / .62
    k = 1 + .06 * math.sin(a * 24) * bottom
    v.co.x *= k; v.co.y *= k * .85
s = skirt.modifiers.new('sol', 'SOLIDIFY'); s.thickness = .02; mods_subsurf(skirt, 1)
for p in skirt.data.polygons: p.use_smooth = True
# kemer + toka
bpy.ops.mesh.primitive_torus_add(major_radius=.355, minor_radius=.03, location=(0, 0, 3.17)); belt = bpy.context.object; belt.scale = (1, .8, 1); link(belt, LEATHER)
sphere('buckle', (0, -.3, 3.17), .045, (1.2, .4, 1), SILVER)
# tayt (bacak örtüsü)
for s_ in (1, -1):
    i0 = 14 if s_ > 0 else 18
    skin_object(f'tights{s_}', [V[i0], V[i0 + 1], V[i0 + 2]], [(0, 1), (1, 2)], [.175, .1, .066], TIGHTS)
    # platform bot
    x = V[i0 + 2][0]
    skin_object(f'boot{s_}', [(x, .02, .95), (x, .02, .4), (x, -.24, .16)], [(0, 1), (1, 2)], [.11, .09, .095], LEATHER)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -.1, .06)); sole = bpy.context.object; sole.scale = (.22, .52, .14); link(sole, SOLE)
    bv = sole.modifiers.new('bv', 'BEVEL'); bv.width = .03; bv.segments = 3
    bpy.ops.mesh.primitive_torus_add(major_radius=.105, minor_radius=.012, location=(x, .02, .8)); link(bpy.context.object, SILVER)
# gerdanlık + yarasa kolye
bpy.ops.mesh.primitive_torus_add(major_radius=.1, minor_radius=.018, location=(0, 0, 4.82)); link(bpy.context.object, LEATHER)
sphere('pend', (0, -.27, 4.45), .03, (1.4, .5, 1.2), GEM)

# ---------------- stüdyo ----------------
bgm = mat('bg', (.035, .015, .055), rough=.9)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); link(bpy.context.object, bgm)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 6, 10), rotation=(math.pi / 2, 0, 0)); link(bpy.context.object, bgm)

def area(name, loc, energy, size, color, target=(0, 0, 4)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); o.location = loc; col.objects.link(o)
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
area('key', (-3, -5, 6.5), 700, 3, (1, .95, .92))
area('fill', (4, -5, 3.5), 150, 4, (.85, .85, 1))
area('rimR', (3.5, 3, 5.5), 1300, 1.5, (1, .1, .15), (0, 0, 4.5))
area('rimL', (-3.5, 3, 5), 1200, 1.5, (.55, .25, 1), (0, 0, 4.5))
area('hairtop', (0, 1, 9), 500, 2, (.8, .8, 1), (0, 0, 5.5))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .01, .03, 1)

# ---------------- render ----------------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 24 if PREVIEW else 128; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.film_transparent = False


def shot(name, loc, target, lens, res):
    cam = bpy.data.cameras.new(name); cam.lens = lens
    o = bpy.data.objects.new(name, cam); o.location = loc; col.objects.link(o)
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = o
    f = .5 if PREVIEW else 1
    sc.render.resolution_x, sc.render.resolution_y = int(res[0] * f), int(res[1] * f)
    sc.render.filepath = os.path.join(OUT, f'vamp_{name}.png')
    bpy.ops.render.render(write_still=True)


shot('portrait', (1.1, -4.4, 5.55), (0, 0, 5.35), 85, (1080, 1350))
shot('full', (2.2, -11, 3.6), (0, 0, 3.15), 50, (1080, 1920))
print('done')
