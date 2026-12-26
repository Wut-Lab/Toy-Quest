import bpy, bmesh, sys, math
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix
OUT = r"C:\BlenderAndAI"; GD = OUT + r"\godot"
final = 'final' in sys.argv; prev = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def mat(name, col, metal=0, rough=.5, emit=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs
    i['Base Color'].default_value = (*col, 1); i['Metallic'].default_value = metal
    i['Roughness'].default_value = rough; i['Coat Weight'].default_value = coat
    if emit: i['Emission Color'].default_value = (*col, 1); i['Emission Strength'].default_value = emit
    m.use_fake_user = True
    return m
GOLD = mat('Gold', (.95, .60, .16), 1, .22)
GOLDD = mat('GoldDark', (.62, .34, .07), 1, .38)
BLACK = mat('BlackGrip', (.012, .012, .014), 0, .38)
STEEL = mat('Steel', (.74, .77, .82), 1, .2)
LEATHER = mat('BrownLeather', (.12, .040, .013), 0, .62)
GEMS = {'Green': mat('SwordGem_Green', (.004, .27, .05), 0, .06, .10, 1),
        'Red': mat('SwordGem_Red', (.48, .004, .010), 0, .06, .10, 1),
        'Blue': mat('SwordGem_Blue', (.005, .05, .55), 0, .06, .10, 1)}

def obj(name, bm, m, angle=35):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(m)
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=radians(angle))
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
def rings(rs, cap=True):
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in rs]; n = len(rs[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k+1) % n], b[(k+1) % n], b[k]))
    if cap: bm.faces.new(vs[0]); bm.faces.new(vs[-1])
    return bm
def lathe(name, prof, m, seg=40, flute=0, depth=0, angle=35):
    """prof = [(radius, z)...]"""
    return obj(name, rings([[(r*(1-depth*(.5+.5*cos(flute*2*pi*k/seg)))*cos(2*pi*k/seg),
        r*(1-depth*(.5+.5*cos(flute*2*pi*k/seg)))*sin(2*pi*k/seg), z) for k in range(seg)] for r, z in prof]), m, angle)
def ball(r, z, n=14, squash=1): return [(max(r*sin(pi*k/n), 1e-4), z-r*squash*cos(pi*k/n)) for k in range(n+1)]
def helix(name, r, z0, z1, turns, w, h, m, start=0):
    """flat band (width w, thickness h) wound round Z"""
    N = int(turns*28); rs = []
    for k in range(N+1):
        t = k/N; a = start+2*pi*turns*t; z = z0+(z1-z0)*t
        rs.append([((r+h*u)*cos(a), (r+h*u)*sin(a), z+w*v) for u, v in ((-.3, -.5), (.55, -.48), (1, -.2), (1, .2), (.55, .48), (-.3, .5))])
    return obj(name, rings(rs), m, 50)
def xform(o, M): o.data.transform(M); return o
def join(name, os):
    with bpy.context.temp_override(active_object=os[0], object=os[0], selected_objects=os, selected_editable_objects=os):
        bpy.ops.object.join()
    os[0].name = name; os[0].data.name = name; return os[0]

# ------------------------------------------------ SWORD (grip centre = origin, blade up)
def blade():
    z0, L, W, T = .098, .62, .036, .0085; rs = []
    zs = [0, .03, .2, .4, .5, .54, .58, .62, .66, .70, .75, .80, .87, .93, .97, .995]
    for t in zs:
        w = W*(1-.22*t) if t < .8 else W*.824*max(0, 1-((t-.8)/.2)**1.6)+.0003
        th = T*(1-.35*t) if t < .8 else T*.72*max(0, 1-((t-.8)/.2)**1.5)+.0002
        u = min(1, max(0, (t-.5)/.2)); f = .4+.6*u*u; g = .16*(1-u**2)**.5+.004      # fuller fades out before the tip
        half = [(w, 0), (w*.62, th*.8), (w*.30, th), (w*g, th*f), (-w*g, th*f), (-w*.30, th), (-w*.62, th*.8)]
        rs.append([(x, y, z0+L*t) for x, y in half]+[(-x, -y, z0+L*t) for x, y in half])
    o = obj('Blade', rings(rs), STEEL, 180); v = o.data.vertices      # crisp ridges, smooth along the length
    for e in o.data.edges: e.use_edge_sharp = abs(v[e.vertices[0]].co.z-v[e.vertices[1]].co.z) > 1e-5
    return o
def sword_gold():
    p = []
    # cross guard: turned bar along X, swept up toward the blade
    q = [(1e-4, -.150), (.008, -.148), (.0135, -.141), (.0135, -.135), (.0085, -.127), (.011, -.123), (.0085, -.119), (.0095, -.09), (.0125, -.05), (.015, -.025)]
    q = q+[(r, -x) for r, x in reversed(q)]
    bar = lathe('Bar', q, GOLD, 24)
    xform(bar, Matrix.Rotation(pi/2, 4, 'Y'))
    for v in bar.data.vertices: v.co.y *= .85; v.co.z += .09+1.5*v.co.x**2
    p.append(bar)
    hub = lathe('Hub', [(.022, -.021), (.029, -.019), (.031, -.012), (.031, .012), (.029, .019), (.022, .021)], GOLD, 40)
    xform(hub, Matrix.Translation((0, 0, .092)) @ Matrix.Rotation(pi/2, 4, 'X')); p.append(hub)
    for s in (1, -1):                                          # beaded bezel on both faces
        for k in range(16):
            a = 2*pi*k/16
            b = lathe('b', ball(.0030, 0, 6), GOLD, 8)
            xform(b, Matrix.Translation((.0262*cos(a), s*.0195, .092+.0262*sin(a)))); p.append(b)
    p.append(lathe('Collar', [(.018, .058), (.0235, .061), (.0235, .066), (.020, .068), (.0225, .072), (.0225, .078)], GOLD))
    p.append(lathe('Collar2', [(.018, -.082), (.0235, -.079), (.0235, -.073), (.018, -.070)], GOLD))
    p.append(lathe('Pommel', [(.013, -.080), (.013, -.088)]+[(r, z) for r, z in reversed(ball(.028, -.111, 16, .9)) if z < -.09]+[], GOLD, 48, 8, .10, 50))
    p.append(lathe('PommelTip', ball(.0085, -.139, 10), GOLD, 16))
    p.append(helix('Wire', .0195, -.069, .057, 5.5, .0042, .0028, GOLD))
    return p
def gem():
    bm = None; os = []
    for s in (1, -1):
        prof = [(.0205, .017), (.0205, .021), (.0165, .0265), (.0105, .029)]
        g = obj('g', rings([[(r*cos(2*pi*(k+.5)/8), s*y, .092+r*sin(2*pi*(k+.5)/8)) for k in range(8)] for r, y in prof]), GEMS['Green'], 5)
        os.append(g)
    return join('SwordGem', os)
def make_sword():
    grip = lathe('Grip', [(.0165, -.075), (.0185, -.05), (.0200, 0), (.0185, .04), (.0170, .062)], BLACK, 32)
    root = bpy.data.objects.new('Sword', None); S.collection.objects.link(root)
    for o in (blade(), grip, join('SwordGold', sword_gold()), gem()): o.parent = root
    return root
# ------------------------------------------------ SCEPTER (hand position = origin)
def make_scepter():
    g = []
    g.append(lathe('Shaft', [(.0135, -.30), (.0135, -.085), (.0135, .085), (.0125, .40), (.0125, .43)], GOLD, 32))
    for z in (-.088, .088, -.255, .36): g.append(lathe('Ring', [(.012, z-.010), (.019, z-.008), (.0215, z), (.019, z+.008), (.012, z+.010)], GOLD))
    for z in (.105, -.105, .345, .375): g.append(lathe('Ring2', [(.012, z-.004), (.0165, z-.002), (.0165, z+.002), (.012, z+.004)], GOLDD))
    g.append(lathe('Foot', [(.012, -.262), (.020, -.285), (.025, -.300), (.020, -.316), (.010, -.326)], GOLD, 48, 8, .08, 50))
    g.append(lathe('FootTip', ball(.0105, -.332, 10), GOLD, 20))
    # head: fluted cup, orb with bands, crown and star
    g.append(lathe('Cup', [(.012, .40), (.017, .412), (.024, .425), (.038, .440), (.046, .456), (.044, .459), (.03, .452)], GOLD, 64, 16, .07, 60))
    orb = lathe('ScepterOrb', ball(.047, .492, 24), GEMS['Green'], 48)
    g.append(lathe('OrbBand', [(.046, .485), (.0505, .487), (.0505, .497), (.046, .499)], GOLDD, 48))
    for k in range(2):                                         # arches over the orb
        a = [[((.0465+u)*cos(t)*cos(k*pi/2)-w*sin(k*pi/2), (.0465+u)*cos(t)*sin(k*pi/2)+w*cos(k*pi/2), .492+(.0465+u)*sin(t))
              for u, w in ((0, -.004), (.0035, -.004), (.0035, .004), (0, .004))] for t in [pi*j/28 for j in range(29)]]
        g.append(obj('Arch', rings(a), GOLDD, 40))
    for k in range(12):
        b = lathe('b', ball(.0042, 0, 8), GOLD, 12)
        xform(b, Matrix.Translation((.0510*cos(2*pi*(k+.5)/12), .0510*sin(2*pi*(k+.5)/12), .492))); g.append(b)
    # crown: band with 8 points, each tipped by a ball
    n = 64; top = lambda k: .556+.022*(1-abs(((k % 8)/4)-1))
    rad = lambda z: .024+(z-.536)*.34
    g.append(obj('Crown', rings([[(r(k)*cos(2*pi*k/n), r(k)*sin(2*pi*k/n), z(k)) for k in range(n)] for r, z in
        ((lambda k: .024, lambda k: .534), (lambda k: .0265, lambda k: .536), (lambda k: .0275, lambda k: .543), (lambda k: rad(.545)+.0015, lambda k: .545),
         (lambda k: rad(top(k))+.0015, top), (lambda k: rad(top(k))-.0015, top), (lambda k: .021, lambda k: .545))]), GOLD, 30))
    for k in range(8):
        a = 2*pi*(k*8+4)/n; r = rad(.580)
        b = lathe('b', ball(.0045, 0, 8), GOLD, 12); xform(b, Matrix.Translation((r*cos(a), r*sin(a), .581))); g.append(b)
    g.append(lathe('Finial', [(.014, .538), (.012, .555), (.006, .568), (.005, .590), (.009, .594), (.0055, .598), (.0050, .620)], GOLD, 24))
    c = .628; ring = [((.031 if k % 2 == 0 else .0135)*sin(pi*k/5), (.031 if k % 2 == 0 else .0135)*cos(pi*k/5)) for k in range(10)]
    bm = bmesh.new(); f = bm.verts.new((0, -.011, c)); bk = bm.verts.new((0, .011, c)); vs = [bm.verts.new((x, 0, c+z)) for x, z in ring]
    for k in range(10): bm.faces.new((f, vs[k], vs[(k+1) % 10])); bm.faces.new((bk, vs[(k+1) % 10], vs[k]))
    g.append(obj('Star', bm, GOLD, 5))
    root = bpy.data.objects.new('Scepter', None); S.collection.objects.link(root)
    core = lathe('LeatherCore', [(.0145, -.080), (.0165, -.076), (.0165, .076), (.0145, .080)], LEATHER, 32)
    wrap = helix('LeatherWrap', .0160, -.071, .071, 8, .0172, .0042, LEATHER)
    for o in (orb, join('ScepterGold', g), join('ScepterWrap', [core, wrap])): o.parent = root
    return root

sword, scepter = make_sword(), make_scepter()
bpy.context.view_layer.update()
for r in (sword, scepter):
    P = [o.matrix_world @ v.co for o in r.children for v in o.data.vertices]
    print('SIZE', r.name, 'z', round(min(p.z for p in P), 3), round(max(p.z for p in P), 3), 'tris', sum(len(p.vertices)-2 for o in r.children for p in o.data.polygons))
if final:
    for r, f in ((sword, 'sword'), (scepter, 'scepter')):
        for o in S.objects: o.select_set(o == r or o.parent == r)
        bpy.ops.export_scene.gltf(filepath=f'{GD}\\{f}.glb', use_selection=True, export_format='GLB', export_animations=False)
# ------------------------------------------------ show scene
def place(r, x, tilt=0): r.location = (x, 0, .147 if r.name.startswith('Sword') else .343); r.rotation_euler = (0, tilt, 0)
def variants(root, part):
    out = {'Green': root}
    for n in ('Red', 'Blue'):
        e = bpy.data.objects.new(f'{root.name}_{n}', None); S.collection.objects.link(e); out[n] = e
        for c in root.children:
            d = c.copy(); S.collection.objects.link(d); d.parent = e
            if c.name.startswith(part): d.material_slots[0].link = 'OBJECT'; d.material_slots[0].material = GEMS[n]
    root.name += '_Green'; return out
for v, xs in ((variants(sword, 'SwordGem'), (-.80, -.47, -.14)), (variants(scepter, 'ScepterOrb'), (.20, .45, .70))):
    for n, x in zip(('Red', 'Green', 'Blue'), xs): place(v[n], x); v[n].rotation_euler.z = radians(-14)
for o in S.objects: o.empty_display_size = .02
bg = mat('Backdrop', (.035, .04, .05), 0, .7)
prof = [(-3, 0), (.5, 0)]+[(.5+.6*sin(a), .6-.6*cos(a)) for a in [pi/2*k/12 for k in range(1, 13)]]+[(1.1, 4)]
bm = bmesh.new(); L = [bm.verts.new((-5, y, z)) for y, z in prof]; R = [bm.verts.new((5, y, z)) for y, z in prof]
for k in range(len(prof)-1): bm.faces.new((L[k], R[k], R[k+1], L[k+1]))
obj('Sweep', bm, bg, 60)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True
S.world.node_tree.nodes['Background'].inputs[0].default_value = (.10, .115, .14, 1)
def area(loc, tgt, e, sx, sy, col=(1, 1, 1)):
    l = bpy.data.lights.new('A', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = col
    o = bpy.data.objects.new('A', l); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
area((-1.6, -1.5, 1.6), (0, 0, .4), 38, .7, 1.8, (1, .95, .88)); area((1.7, -1.1, .9), (0, 0, .4), 22, .5, 1.8, (.85, .92, 1))
area((0, .4, 2.3), (0, 0, .4), 26, 2, .5); area((0, -2.6, .5), (0, 0, .45), 7, .5, 1.6)
def camera(n, loc, tgt, lens):
    c = bpy.data.cameras.new(n); c.lens = lens; o = bpy.data.objects.new(n, c); o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
C1 = camera('Wide', (-.05, -4.3, .62), (-.05, 0, .485), 90)
C2 = camera('SwordClose', (-.13, -1.3, .32), (-.47, 0, .245), 100)
C3 = camera('ScepterClose', (.60, -2.0, 1.02), (.45, 0, .90), 85)
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 200 if final else 24; S.cycles.use_denoising = True
S.camera = C1; bpy.context.preferences.filepaths.save_version = 0
if final: bpy.ops.wm.save_as_mainfile(filepath=OUT+r"\nutcracker_weapons.blend")
for c, n, x, y in ((C1, 'wide', 1800, 1350), (C2, 'sword', 1300, 1000), (C3, 'scepter', 1400, 1000)):
    if c is C2: continue
    S.camera = c; S.render.resolution_x = x; S.render.resolution_y = y; S.render.resolution_percentage = 100 if final else 45
    S.render.filepath = (OUT+rf"\weapons_{n}.png") if final else prev+f"_{n}.png"
    bpy.ops.render.render(write_still=True)
print('ALLDONE')
