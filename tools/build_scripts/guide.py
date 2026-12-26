# The guide: a wiser denizen (darker wood, gray hair and beard, gray coat, dark cape, top hat with a paper owl, gold glasses, candy-cane walking stick).
# Made from the blue denizen, so it shares the same rig and moves (Idle, Walk, Jump, Chomp) and size.
# blender -b assets\blender\nutcracker_minis.blend --python guide.py -- <picture folder> [final]
import bpy, bmesh, sys, os, math, re
from mathutils import Matrix, Vector, Euler
OUT = r'C:\BlenderAndAI'; A = sys.argv[sys.argv.index('--')+1:]; PIC = A[0]; FINAL = 'final' in A
sc = bpy.context.scene; mm = .001
arm = bpy.data.objects['Mini_Blue_Rig']; arm.location = (0, 0, 0)
friend = bpy.data.objects['Mini_Red_Rig']                     # stays in the picture only, to compare
for o in [o for o in bpy.data.objects if o.name.startswith(('MGreen', 'Mini_Green'))]: bpy.data.objects.remove(o)
bpy.context.view_layer.update()

# ---------- colours ----------
GRAY = {'NC2_JacketBlue': (.15, .155, .17), 'NC2_DeepBlueLacquer': (.075, .078, .088), 'NC2_Cream.002': (.36, .365, .38), 'NC2_BandBrown.002': (.045, .047, .053),
        'NC2_Silk.002': (.19, .193, .205), 'NC2_MustachePaint.002': (.25, .254, .27), 'NC2_BlackLacquer.002': None, 'NC2_Leather.002': (.075, .038, .016)}
FLAT = {'NC2_Face.002': (.80, .52, .38), 'NC2_Lid.002': (.74, .45, .33), 'NC2_Nose.002': (.82, .47, .34), 'NC2_Wood.002': (.78, .58, .38)}
DARKER = (.60, .52, .46)                                      # skin: a slightly darker, browner wood
bsdf = lambda m: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for n, c in GRAY.items():
    if c: bsdf(bpy.data.materials[n]).inputs['Base Color'].default_value = (*c, 1); bpy.data.materials[n].diffuse_color = (*c, 1)
b = bsdf(bpy.data.materials['NC2_Silk.002'])
if 'Emission Color' in b.inputs: b.inputs['Emission Color'].default_value = (*GRAY['NC2_Silk.002'], 1); b.inputs['Emission Strength'].default_value *= .3
flat = {}
for n, c in FLAT.items():
    m = bpy.data.materials[n]; flat[n] = tuple(a*k for a, k in zip(c, DARKER))
    for r in [x for x in m.node_tree.nodes if x.type == 'VALTORGB']:
        for e in r.color_ramp.elements: e.color = (*[a*k for a, k in zip(e.color[:3], DARKER)], 1)
def mat(name, col, rough=.55, metal=0, coat=0):
    m = bpy.data.materials.new('Guide_'+name); m.use_nodes = True; p = bsdf(m)
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat; m.diffuse_color = (*col, 1); return m
BROW = mat('Brow', (.20, .203, .215), .5); CAPE = mat('Cape', (.032, .034, .040), .85); HAT = mat('Hat', (.095, .098, .11), .32, 0, .4); BAND = mat('HatBand', (.17, .075, .028), .5)
GOLD = mat('GoldWire', (.95, .62, .20), .2, 1); RED = mat('CandyRed', (.62, .012, .018), .15, 0, .7); WHITE = mat('CandyWhite', (.90, .88, .84), .15, 0, .7)
KRAFT = mat('PaperKraft', (.46, .31, .18), .95); WING = mat('PaperWing', (.24, .145, .08), .95); CREAM = mat('PaperCream', (.70, .56, .40), .95); FACE = mat('PaperWhite', (.93, .92, .89), .95)
SLATE = mat('PaperSlate', (.13, .22, .27), .95); STRAP = mat('GoggleStrap', (.040, .020, .010), .6); BRASS = mat('GoggleBrass', (.72, .40, .13), .28, 1); LENS = mat('GoggleLens', (.010, .11, .12), .06, 0, 1)
INK = mat('PaperBlack', (.012, .012, .014), .8); AMBER = mat('PaperAmber', (.85, .40, .04), .9)

# ---------- take off the soldier's hat, epaulettes and mouth lever (it would poke through the cape) ----------
def strip(name, test):
    me = bpy.data.objects[name].data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); seen = set(); kill = []
    M = bpy.data.objects[name].matrix_world
    for f in bm.faces:
        if f in seen: continue
        isl = []; todo = [f]; seen.add(f)
        while todo:
            g = todo.pop(); isl.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h not in seen: seen.add(h); todo.append(h)
        by = {}
        for g in isl: by.setdefault(me.materials[g.material_index].name.split('.')[0], []).append(g)
        for mn, fs in by.items():
            P = [M@v.co for g in fs for v in g.verts]
            if test(mn, [min(p[i] for p in P)/mm for i in range(3)], [max(p[i] for p in P)/mm for i in range(3)]): kill += fs
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free(); print('STRIP', name, len(kill))
strip('MBlue_Head', lambda m, lo, hi: m in ('NC2_HatBlack', 'NC2_VisorGloss', 'NC2_Plume', 'NC2_GoldGloss'))
strip('MBlue_Spine', lambda m, lo, hi: m.startswith(('NC2_Gold', 'NC2_Band')))          # epaulettes, and the bars and buttons on the chest
strip('MBlue_Jaw', lambda m, lo, hi: hi[1] > 24)
o = bpy.data.objects['MBlue_Beard']; Mw = o.matrix_world.copy(); Mi = Mw.inverted()            # a long beard, down past the belt
for v in o.data.vertices:
    p = Mw@v.co; t = max(0, (.088-p.z)/.035); p.z -= .0235*t; p.y += .0035*t*t; v.co = Mi@p
o.data.update()
me = bpy.data.objects['MBlue_Head'].data                      # gray eyebrows; the lash line stays dark
i0 = me.materials.find('NC2_BlackLacquer.002'); me.materials.append(BROW)
for p in me.polygons:
    if p.material_index == i0 and p.center.z+0 > -1 and (bpy.data.objects['MBlue_Head'].matrix_world@p.center).z > .1215: p.material_index = len(me.materials)-1

# ---------- small modelling kit (millimetres in, rig space) ----------
new = {}
def add(bone, name, verts, faces, mats, idx=None, smooth=True, M=None):
    me = bpy.data.meshes.new(name); M = M or Matrix()
    me.from_pydata([M@(Vector(v)*mm) for v in verts], [], faces)
    for m in (mats if isinstance(mats, list) else [mats]): me.materials.append(m)
    if idx: me.polygons.foreach_set('material_index', idx)
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); new.setdefault(bone, []).append(o); return o
def recalc(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def lathe(rings, seg=48, c=(0, 0)):                           # rings: (rx, ry, z or f(angle))
    V = []; F = []
    for rx, ry, z in rings:
        for k in range(seg):
            a = 2*math.pi*k/seg; V.append((c[0]+rx*math.cos(a), c[1]+ry*math.sin(a), z(a) if callable(z) else z))
    for i in range(len(rings)-1):
        for k in range(seg): j = (k+1) % seg; F.append((i*seg+k, i*seg+j, (i+1)*seg+j, (i+1)*seg+k))
    F += [tuple(range(seg))[::-1], tuple(range((len(rings)-1)*seg, len(rings)*seg))]
    return V, F
def tube(pts, r, seg=10, closed=False, twist=0):
    P = [Vector(p) for p in pts]; n = len(P); V = []; F = []; up = None; w = 0
    for i, p in enumerate(P):
        t = (P[(i+1) % n]-P[i-1] if closed else P[min(i+1, n-1)]-P[max(i-1, 0)]).normalized()
        up = (up-t*up.dot(t)).normalized() if up else t.orthogonal().normalized()
        s = t.cross(up); R = r[i] if isinstance(r, list) else r
        w += twist*(p-P[i-1]).length if i else 0; V += [p+(up*math.cos(2*math.pi*k/seg+w)+s*math.sin(2*math.pi*k/seg+w))*R for k in range(seg)]
    for i in range(n if closed else n-1):
        for k in range(seg): j = (k+1) % seg; q = (i+1) % n; F.append((i*seg+k, i*seg+j, q*seg+j, q*seg+k))
    if not closed: F += [tuple(range(seg))[::-1], tuple(range((n-1)*seg, n*seg))]
    return V, F

# ---------- top hat, leaning a touch like the soldiers' hats ----------
HM = Matrix.Translation(Vector((-2.5, -5.5, 134.5))*mm)@Matrix.Rotation(math.radians(-2.4), 4, 'Y')
curl = lambda h, k: (lambda a: h+k*math.cos(a)**2-1.2*math.sin(a)**2*(k > 0))
add('Head', 'TopHat', *lathe([(30, 28, -1), (39, 37, curl(-.6, 2.4)), (43.4, 41.4, curl(.2, 5.2)), (44.4, 42.4, curl(1.4, 5.6)), (43.6, 41.6, curl(2.6, 5.4)), (38, 36, curl(1.8, 2.6)), (33.2, 31.4, 2.4),
    (32.4, 30.6, 5), (32.4, 30.6, 14), (33, 31.2, 26), (34.6, 32.8, 38), (36.2, 34.4, 43.4), (36.4, 34.6, 44.6), (35.6, 33.8, 45.6), (20, 19, 46)], 64), HAT, M=HM)
add('Head', 'HatBand', *lathe([(32.3, 30.5, 2.6), (33.6, 31.8, 2.8), (33.9, 32.1, 3.6), (33.9, 32.1, 11.6), (33.6, 31.8, 12.4), (32.3, 30.5, 12.6)], 64), BAND, M=HM)

# ---------- goggles pushed up on the hat: strap over the hat band, two brass cups in front ----------
GZ = 9.6
add('Head', 'GoggleStrap', *lathe([(33.6, 31.8, GZ-3), (34.9, 33.1, GZ-2.8), (34.9, 33.1, GZ+2.8), (33.6, 31.8, GZ+3)], 64), STRAP, M=HM)
def on_hat(deg, z, out=0):                                    # frame on the crown: x = along the hat, y = up, z = outwards; 0 = front, + = his left
    a = math.radians(deg); N = Vector((math.sin(a), -math.cos(a), 0)); T = Vector((math.cos(a), math.sin(a), 0)); P = Vector((34.4*N.x, 32.6*N.y, z))+N*out
    return HM@Matrix.Translation(P*mm)@Matrix((T, Vector((0, 0, 1)), N)).transposed().to_4x4()
for s in (-1, 1):
    M = on_hat(17.5*s, GZ+1)
    add('Head', 'GogglePad', *lathe([(8.2, 8.2, -3), (9, 9, -2), (9, 9, .8), (8, 8, 1.6)], 32), STRAP, M=M)
    add('Head', 'GoggleCup', *lathe([(7.9, 7.9, 0), (7.9, 7.9, 5), (8.9, 8.9, 5.4), (8.9, 8.9, 7.6), (8.3, 8.3, 8.2), (7, 7, 8.2), (6.8, 6.8, 6.6), (6.6, 6.6, 6.4)], 40), BRASS, M=M)
    add('Head', 'GoggleLens', *lathe([(6.9, 6.9, 6.5), (6.8, 6.8, 6.9), (5.4, 5.4, 7.7), (3, 3, 8.3), (.6, .6, 8.5)], 32), LENS, M=M)
    for k in range(8):
        q = math.radians(45*k+22.5); add('Head', 'GoggleBolt', *lathe([(.62, .62, 7.8), (.62, .62, 8.5), (.35, .35, 8.8)], 8, (7.65*math.cos(q), 7.65*math.sin(q))), GOLD, M=M)
    add('Head', 'GoggleKnob', *tube([(0, 8.4, 6.5), (0, 10.4, 6.5)], [1.5, 1.2], 10), GOLD, M=M)
    add('Head', 'GoggleHinge', *tube([(s*8, 0, 1.2), (s*12.2, 0, .6)], 1.6, 8), BRASS, M=M)
add('Head', 'GoggleBridge', *tube([(-4, 0, 4), (-1.6, .9, 5), (1.6, .9, 5), (4, 0, 4)], 1.1, 10), BRASS, M=on_hat(0, GZ+1))

# ---------- three folded paper feathers tucked behind the strap, on his left ----------
for ang, tilt, L_, W_, off, m in ((58, 50, 38, 7.4, -.6, SLATE), (53, 29, 47, 8, .1, KRAFT), (48, 9, 41, 7.4, .8, CREAM)):
    M = on_hat(ang, 6, off)@Matrix.Rotation(math.radians(-34), 4, 'Y')@Matrix.Rotation(math.radians(-tilt), 4, 'Z'); n = 22; V = []; F = []
    mid_ = lambda t: Vector((0, L_*t, L_*(.20*t+.06*t*t)))
    for i in range(n+1):
        t = i/n; w = W_*max(0, math.sin(math.pi*min(1, max(0, (t-.2)/.8))**.8))**.75 if t > .2 else .5
        c = mid_(t); V.append(c+Vector((0, 0, .5)))
        for e in (-1, 1):
            cut = .5 if (i in (9, 14) if e < 0 else i in (11, 17)) else 1      # snips along the edges
            V.append(c+Vector((e*w*cut, -w*.55*cut, -w*.30*cut)))
    for i in range(n):
        a = 3*i; F += [(a, a+3, a+4, a+1), (a, a+2, a+5, a+3)]
    add('Head', 'Feather', V, F, m, smooth=False, M=M)
    add('Head', 'FeatherStem', *tube([mid_(k/8)+Vector((0, 0, .7)) for k in range(8)], [.6-.05*k for k in range(8)], 6), FACE, M=M)

# ---------- gold glasses ----------
for sx, cx, cz in ((-1, -13.1, 116.4), (1, 10.5, 117.9)):
    R = Matrix.Rotation(math.radians(17*sx), 3, 'Z'); c = Vector((cx, -36.6, cz)); rim = lambda a, r=9.1: c+R@Vector((r*math.cos(a), 0, r*math.sin(a)))
    add('Head', 'Rim', *tube([rim(2*math.pi*k/40) for k in range(40)], .95, 10, True), GOLD)
    h = rim(math.radians(25 if sx > 0 else 155), 9.6)
    add('Head', 'Temple', *tube([h, h+Vector((sx*2.6, 1.5, .4)), Vector((sx*31.5-1.2, -22, cz+4.4)), Vector((sx*33-1.2, -8, cz+4)), Vector((sx*33-1.2, 6, cz+2))], .85, 8), GOLD)
    if sx < 0: p0 = rim(math.radians(28), 9.1)
    else: p1 = rim(math.radians(152), 9.1)
mid = (p0+p1)/2+Vector((0, -2.6, 2.4))
add('Head', 'Bridge', *tube([p0*(1-t)**2+(mid*2-(p0+p1)/2)*2*t*(1-t)+p1*t*t for t in [k/8 for k in range(9)]], .95, 10), GOLD)

# ---------- the paper owl: flat folded facets ----------
OM = HM@Matrix.Translation(Vector((0, -2, 45.8))*mm)@Matrix.Rotation(math.radians(6), 4, 'Z')@Matrix.Scale(1.06, 4)
def octo(rings, name, m):
    V, F = [], []
    for rx, ry, z, *d in rings:
        for k in range(8): a = math.pi*(k+.5)/4; V.append((rx*math.cos(a), (d[0] if d else 0)+ry*math.sin(a), z))
    for i in range(len(rings)-1):
        for k in range(8):                                    # each panel folded once, corner to corner
            j = (k+1) % 8; a, b_, c_, d_ = i*8+k, i*8+j, i*8+8+j, i*8+8+k; F += [(a, b_, c_), (a, c_, d_)] if (k+i) % 2 else [(a, b_, d_), (b_, c_, d_)]
    F += [tuple(range(8))[::-1], tuple(range(len(rings)*8-8, len(rings)*8))]
    return add('Head', name, V, F, m, smooth=False, M=OM)
octo([(7.5, 7, 1), (12, 10.5, 7), (12.6, 10.8, 14), (9.8, 8.8, 21)], 'OwlBody', KRAFT)
octo([(9.8, 8.4, 20), (13.6, 10.6, 25.5), (13.8, 10.4, 32), (9.5, 7, 36)], 'OwlHead', KRAFT)
paper = lambda name, V, F, m, idx=None: add('Head', name, V, F, m, idx, False, OM)
for s in (-1, 1):
    paper('OwlEar', [(s*5, -8.4, 34.2), (s*13.6, -4, 31), (s*7.5, 1.5, 35.5), (s*14.2, -5.5, 43.5)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], WING)
    # white face: one lobe each side of the middle fold
    ring = [(0, -13.4, 22.2), (s*4.5, -12.8, 20.9), (s*9.4, -11.3, 23), (s*12, -9.9, 27.4), (s*10.6, -10.2, 32), (s*6.4, -11.4, 34.6), (s*2.2, -12.8, 33.6), (0, -13.6, 31)]
    paper('OwlFace', ring+[(s*5.6, -13, 28)], [(i, (i+1) % 8, 8) for i in range(8)], FACE)
    for r, y, m in ((3.7, -13.5, AMBER), (2.5, -13.9, INK)): paper('OwlEye', [(s*5.5+r*math.cos(k*math.pi/8), y+.13*s*r*math.cos(k*math.pi/8), 28.4+r*math.sin(k*math.pi/8)) for k in range(16)], [tuple(range(16))], m)
    paper('OwlGlint', [(s*5.5+.9+.75*math.cos(k*math.pi/4), -14.3, 29.5+.75*math.sin(k*math.pi/4)) for k in range(8)], [tuple(range(8))], FACE)
    # wings: three folded sheets, each with a pointed tip
    for q, (z0, z1, o_, m) in enumerate(((19.5, 1.5, 0, WING), (20, 6.5, .8, KRAFT), (20.5, 11.5, 1.6, WING))):
        paper('OwlWing', [(s*(9.4+o_), -6.8-o_*.6, z0), (s*(14+o_), 0, z0-3), (s*(9.6+o_), 7.4, z0), (s*(13.4+o_), -5.4, z1+6), (s*(15+o_), .8, z1+4), (s*(12.8+o_), 7.4, z1+5), (s*(13.8+o_), 4.2, z1-.6)],
              [(0, 3, 1), (1, 3, 4), (1, 4, 5), (1, 5, 2), (3, 6, 4), (4, 6, 5)], m)
    paper('OwlFoot', [(s*2.2, -8, 0), (s*7.4, -8, 0), (s*7.8, -13.6, .3), (s*4.8, -11.6, 1.3), (s*4.8, -14.8, .3), (s*1.8, -13.6, .3), (s*4.8, -7.6, 3)], [(6, 0, 5), (6, 5, 3), (6, 3, 4), (6, 4, 2), (6, 2, 1)], AMBER)
paper('OwlBeak', [(-2, -13.4, 27), (2, -13.4, 27), (0, -16.6, 25.4), (0, -13.6, 21.8)], [(0, 1, 2), (0, 2, 3), (2, 1, 3)], AMBER)
for q, (z, w, y) in enumerate(((7.5, 7.6, -11.2), (12.2, 8.2, -11.9), (16.9, 7.4, -11.5))):       # chest: rows of cut points
    n = 4; V = []; F = []
    for k in range(n):
        x0 = -w+2*w*k/n; x1 = -w+2*w*(k+1)/n; yy = lambda x: y+abs(x)*.17; i = len(V)
        V += [(x0, yy(x0), z+4.4), (x1, yy(x1), z+4.4), (x1, yy(x1)-.3, z), ((x0+x1)/2, yy((x0+x1)/2)-.8, z-3.2), (x0, yy(x0)-.3, z)]; F.append((i, i+4, i+3, i+2, i+1))
    paper('OwlChest', V, F, CREAM if q % 2 == 0 else KRAFT)
paper('OwlTail', [(-5, 8.6, 9), (5, 8.6, 9), (8, 13.5, 1), (2.8, 15.4, -.1), (0, 14, 1.4), (-2.8, 15.4, -.1), (-8, 13.5, 1), (0, 10.6, 9)], [(0, 7, 5, 6), (7, 4, 5), (7, 3, 4), (7, 1, 2, 3)], WING)

# ---------- cape: over the shoulders, open in front, soft folds towards the hem ----------
prof = [(15, 13, 95.4, 152), (24, 16, 97, 146), (34, 22, 96.6, 128), (42.5, 26, 92.5, 118), (46.5, 28, 85, 111), (48.5, 30, 74, 106), (50, 32.5, 60, 103), (52, 34, 44, 102), (54.5, 38, 28, 100), (57, 42, 13, 98)]
N = 72; V = []; F = []; L = len(prof)
def cape(i, k, off=0):
    rx, ry, z, an = prof[i]; u = 2*k/N-1; a = math.radians(an)*u; t = max(0, (i-3)/(L-4)); w = 1+.085*t*math.cos(a*9)
    return ((rx+off)*w*math.sin(a), (ry+off)*w*math.cos(a), z+(1.1*math.cos(a*9) if i == L-1 else 0)-(0 if i > 2 else off))
for off in (0, -1.5): V += [cape(i, k, off) for i in range(L) for k in range(N+1)]
W = N+1; S_ = L*W; q = lambda i, k, s=0: s*S_+i*W+k
for i in range(L-1):
    for k in range(N): F += [(q(i, k), q(i+1, k), q(i+1, k+1), q(i, k+1)), (q(i, k, 1), q(i, k+1, 1), q(i+1, k+1, 1), q(i+1, k, 1))]
    F += [(q(i, 0), q(i, 0, 1), q(i+1, 0, 1), q(i+1, 0)), (q(i, N), q(i+1, N), q(i+1, N, 1), q(i, N, 1))]
for k in range(N): F += [(q(0, k), q(0, k+1), q(0, k+1, 1), q(0, k, 1)), (q(L-1, k), q(L-1, k, 1), q(L-1, k+1, 1), q(L-1, k+1))]
recalc(add('Spine', 'Cape', V, F, CAPE))
for s in (0, N):
    c = Vector(cape(3, s)); d = Vector((c.x*.25, -1, .35)).normalized()
    add('Spine', 'Clasp', *lathe([(3.4, 3.4, -.8), (3.4, 3.4, .5), (2.7, 2.7, 1.2), (1.4, 1.4, 1.3), (1.1, 1.1, 2)], 20), GOLD, M=Matrix.Translation(c*mm)@d.to_track_quat('Z', 'Y').to_matrix().to_4x4())

# ---------- right arm holds the stick: one steady pose, a little life while walking ----------
UP, FO = -.35, -.90
for a in bpy.data.actions:
    cb = a.layers[0].strips[0].channelbags[0]; T = {}
    for f in list(cb.fcurves):
        for bn in ('UpperArm_R', 'ForeArm_R'):
            if f.data_path == f'pose.bones["{bn}"].rotation_euler' and f.array_index == 0:
                if a.name.startswith('Walk') and bn == 'UpperArm_R': T = {k.co.x: k.co.y*.3 for k in f.keyframe_points}
                cb.fcurves.remove(f)
    if not T: T = {x: 0 for x in a.frame_range}
    for bn, base, k_ in (('UpperArm_R', UP, 1), ('ForeArm_R', FO, -.8)):
        f = cb.fcurves.new(f'pose.bones["{bn}"].rotation_euler', index=0)
        for t, v in T.items(): f.keyframe_points.insert(t, base+k_*v)
        f.update()
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis = Matrix()
arm.pose.bones['UpperArm_R'].rotation_euler[0] = UP; arm.pose.bones['ForeArm_R'].rotation_euler[0] = FO
bpy.context.view_layer.update()
G = arm.data.bones['ForeArm_R'].matrix_local@arm.pose.bones['ForeArm_R'].matrix.inverted()     # posed place -> rest place
fo = bpy.data.objects['MBlue_ForeArm_R']; wi = fo.data.materials.find('NC2_Wood.002'); P = [fo.data.vertices[i].co for p in fo.data.polygons if p.material_index == wi for i in p.vertices]
hand = fo.matrix_world@((Vector([min(p[i] for p in P) for i in range(3)])+Vector([max(p[i] for p in P) for i in range(3)]))/2)/mm; print('HAND', hand[:])
r = 7.4; top = 79; X, Y = hand.x, hand.y
path = [(X, Y, 1.2+(top-1.2)*k/60) for k in range(61)]+[(X-r+r*math.cos(t), Y, top+r*math.sin(t)) for t in [math.pi*k/28 for k in range(1, 29)]]+[(X-2*r, Y, top-1.1*k) for k in range(1, 6)]
seg = 20; R = 2.7; V, F = tube(path, [R*.72]+[R]*(len(path)-2)+[R*.72], seg, twist=2*math.pi/30); ix = [0 if k % 10 < 4 else 1 for i in range(len(path)-1) for k in range(seg)]+[1, 1]      # stripes wind with the mesh, so their edges are clean
add('ForeArm_R', 'CandyCane', V, F, [RED, WHITE], ix, M=G)

# ---------- join to the rig, one mesh per bone ----------
bpy.context.view_layer.update(); arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
for bone, obs in new.items():
    main = bpy.data.objects['MBlue_'+bone]
    for o in obs: recalc(o) if not o.name.startswith(('OwlF', 'OwlE', 'OwlW', 'OwlC', 'OwlT', 'OwlB', 'OwlG')) or o.name.startswith('OwlBody') else None
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs+[main]: o.select_set(True)
    bpy.context.view_layer.objects.active = main; bpy.ops.object.join()
arm.data.pose_position = 'POSE'; arm.name = 'Guide_Rig'
kids = list(arm.children)
for o in kids: o.name = o.data.name = o.name.replace('MBlue', 'Guide')
for o in kids:                                                # drop unused material slots
    used = sorted({p.material_index for p in o.data.polygons}); ms = [o.data.materials[i] for i in used]; id_ = [used.index(p.material_index) for p in o.data.polygons]
    o.data.materials.clear(); [o.data.materials.append(m) for m in ms]; o.data.polygons.foreach_set('material_index', id_)
print('GUIDE tris', sum(len(p.vertices)-2 for o in kids for p in o.data.polygons), 'top', max((o.matrix_world@Vector(c)).z for o in kids for c in o.bound_box))

# ---------- pictures ----------
cam = bpy.data.objects['Camera']; sc.camera = cam
def shot(name, frm, at, w, h, lens=80, n=40):
    cam.constraints.clear(); cam.location = frm; cam.rotation_euler = (Vector(at)-Vector(frm)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.cycles.samples = n; sc.cycles.use_denoising = True
    sc.render.filepath = os.path.join(PIC, name); bpy.ops.render.render(write_still=True)
if not FINAL:
    shot('g_front.png', (.10, -.85, .17), (-.004, 0, .106), 640, 900)
    for o in [o for o in sc.objects if o.name == 'Sweep']: o.hide_render = True
    shot('g_back.png', (-.62, .55, .20), (-.004, 0, .104), 640, 900)
else:
    keep = [o for o in sc.objects if o.name.startswith('MRed') or o == friend]
    for t in list(bpy.data.texts): bpy.data.texts.remove(t)           # the old export note is for the other denizens
    friend.animation_data.action = None
    for pb in friend.pose.bones: pb.matrix_basis = Matrix()
    arm.location.x = .055; friend.location.x = -.085
    shot('guide.png', (.10, -1.0, .165), (-.014, 0, .112), 1200, 1000, 104, 96)
    arm.location.x = 0
    for o in keep: bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=OUT+r'\assets\blender\nutcracker_guide.blend')
    for n, c in flat.items():                                 # the game file carries plain colours, like the other denizens
        m = bpy.data.materials[n]; p = bsdf(m)
        for l in list(p.inputs['Base Color'].links): m.node_tree.links.remove(l)
        p.inputs['Base Color'].default_value = (*c, 1)
    arm.animation_data.action = None
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in [arm, *kids]: o.select_set(True)
    bpy.context.view_layer.objects.active = arm; f = OUT+r'\assets\models\nutcracker_mini_guide.glb'
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_apply=True, export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
        export_frame_range=False, export_yup=True, export_materials='EXPORT', export_texcoords=False)
    print('EXPORTED', round(os.path.getsize(f)/1e6, 2), 'MB')
