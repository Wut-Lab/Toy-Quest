# The dark forest behind Clock Repair (where everything is: forest_shape.py): its glowing mushrooms, the fallen trees, the lost clocks (forest_clocks.py, run that first) and the two ways out. The trees and boulders come from the village's own pieces.
# blender -b --factory-startup --python forest.py      -> assets\models\forest_inside.glb and a picture       (origin = its middle, on the ground)
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
sys.argv.append('kit'); exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
exec(open(BS+'forest_shape.py', encoding='utf8').read()); exec(open(BS+'forest_gate.py', encoding='utf8').read())
_m = open(BS+'mountains.py', encoding='utf8').read(); exec(_m[_m.index('def boulder('):_m.index('def capped(')]); ROCK = tex_mat('Rock', 'rock.jpg', .95)
root = empty('forest_inside'); G = lambda x, z, y=0: T3((x, -z, y))                       # the game's x and z -> here
def join(name, obs):
    bpy.ops.object.select_all(action='DESELECT')
    for q in obs: q.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); q = obs[0]; q.name = q.data.name = name; q.parent = root; return q
def lit(name, col, glow, k):
    m = mat(name, col, 0, .5); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*glow, 1); b.inputs['Emission Strength'].default_value = k; return m
CAPS = [lit('CapTeal', (.05, .30, .30), (.06, .75, .70), .75), lit('CapViolet', (.20, .08, .34), (.42, .16, .95), .8)]; GILLS = [lit('GillTeal', (.35, .75, .70), (.25, 1.0, .85), 1.9), lit('GillViolet', (.6, .4, .8), (.70, .40, 1.0), 1.9)]
STEM = lit('ShroomStem', (.62, .66, .60), (.20, .42, .40), .35); DOT = lit('ShroomDot', (.8, .95, .9), (.55, 1.0, .90), 2.2)
few = lathe                                                # (the village's pieces have fewer corners)
def shroom(h, r, k, lean, turn):                           # a bent stem, a cap that glows from below, and a few pale dots
    global lathe; top = Vector((sin(lean)*h*.35, 0, h)); st = pipe([(0, 0, -.03), (sin(lean)*h*.06, 0, h*.45), tuple(top)], r*.17+.008, STEM, 8)
    lathe = _lathe                                         # the caps are really round: you see them from close by
    cap = [turned([(1e-4, r*.62), (r*.42, r*.54), (r*.78, r*.31), (r*.97, r*.05), (r, -.02*r), (r*.93, -.06*r)], CAPS[k], (0, 0, 0), 'Z', 18), turned([(r*.93, -.06*r), (r*.55, .02*r), (r*.16, .05*r)], GILLS[k], (0, 0, 0), 'Z', 18)]
    lathe = few; cap += [sphere((r*.62*cos(a)*f, r*.62*sin(a)*f, r*(.60-.36*f*f)), r*s, DOT, .5, 6) for a, f, s in ((.3, .9, .09), (2.2, .75, .11), (3.9, 1.0, .08), (5.2, .55, .10))]
    M = T3(tuple(top)) @ Matrix.Rotation(lean, 4, 'Y'); [q.data.transform(q.matrix_basis) or setattr(q, 'matrix_basis', Matrix()) for q in [st]+cap]; [q.data.transform(M) for q in cap]; [q.data.transform(RZ(turn)) for q in [st]+cap]; return [st]+cap
r = random.Random(12); g = []
for x, z, turn, s, k in FSHROOMS:
    for i in range(r.choice((4, 5, 6))):
        a, d = radians(turn)+i*2.4, 0 if i == 0 else r.uniform(.13, .36); h = (.42 if i == 0 else r.uniform(.12, .28))*s
        for q in shroom(h, h*r.uniform(.42, .58), k, r.uniform(.05, .28), a): q.data.transform(G(x+cos(a)*d*s, z+sin(a)*d*s, fhill(x+cos(a)*d*s, z+sin(a)*d*s))); g.append(q)
join('Mushrooms', g)
# light on the ground under them
n = 128; v, u = (np.mgrid[0:n, 0:n]+.5)/n*2-1; a = np.clip(1-np.hypot(u, v), 0, 1)**2; i_ = bpy.data.images.new('glow_spot', n, n, alpha=True); p = np.ones((n, n, 4)); p[..., 3] = a; i_.pixels = p.ravel().tolist(); i_.filepath_raw = TEX+'glow_spot.png'; i_.file_format = 'PNG'; i_.save()
for k, c in ((0, (.05, .55, .50)), (1, (.34, .14, .80))):
    m = lit('Pool%d' % k, (0, 0, 0), c, .30); nt = m.node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = i_; nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    bm = bmesh.new(); uv_ = bm.loops.layers.uv.new('UVMap')
    for j, q in enumerate(FSHROOMS):
        if q[4] == k:
            n_ = 10 if fmossy(q[0], q[1]) else 1; at = lambda a, b: (q[0]+(2*a/n_-1)*1.5*q[3], q[1]+(2*b/n_-1)*1.5*q[3])      # (finer where the ground isn't flat)
            V = [[bm.verts.new((at(a, b)[0], -at(a, b)[1], .045+.002*j+fhill(*at(a, b)))) for b in range(n_+1)] for a in range(n_+1)]
            for a in range(n_):
                for b in range(n_):
                    f = bm.faces.new((V[a][b+1], V[a+1][b+1], V[a+1][b], V[a][b]))
                    for l, c_ in zip(f.loops, ((a, b+1), (a+1, b+1), (a+1, b), (a, b))): l[uv_].uv = (c_[0]/n_, c_[1]/n_)
    me = bpy.data.meshes.new('PoolGlass%d' % k); bm.to_mesh(me); bm.free(); me.materials.append(m); q = bpy.data.objects.new('PoolGlass%d' % k, me); S.collection.objects.link(q); q.parent = root
# fallen trees: bark, a splintered end, stubs of branches, and moss along the top
WOOD = mat('BrokenWood', (.40, .27, .15), 0, .9); MOSS = natural('Moss', 'grass_ground.jpg', None, 1); g = []
def trunk(l, w, seed, moss=((2, 7, 3, 14), (3, 6, 16, 23))):
    r = random.Random(seed); N, M_ = 26, 16; bm = bmesh.new(); uv_ = bm.loops.layers.uv.new('UVMap'); rad = lambda i, j: w*(1.12-.34*i/N)*(1+.05*sin(3*j*2*pi/M_+i*.4)+.03*sin(i*1.3+j)); mid = lambda i: Vector((-l/2+l*i/N, .06*sin(i*.35+seed), w*.86+.03*sin(i*.5)))
    V = [[bm.verts.new(mid(i)+Vector((0, cos(j*2*pi/M_), sin(j*2*pi/M_)))*rad(i, j)+Vector(((r.uniform(0, .34) if i == N else -r.uniform(0, .20) if i == 0 else 0), 0, 0))) for j in range(M_)] for i in range(N+1)]
    for i in range(N):
        for j in range(M_):
            f = bm.faces.new((V[i][j], V[i+1][j], V[i+1][(j+1) % M_], V[i][(j+1) % M_])); f.smooth = True
            for q, (a, b) in zip(f.loops, ((i, j), (i+1, j), (i+1, j+1), (i, j+1))): q[uv_].uv = (b/M_*1.0, a/N*l/1.2)
    for i, k in ((0, 1), (N, -1)):                         # the broken ends, hollowed out a little
        c = bm.verts.new(mid(i)+Vector((k*.16, 0, 0)))
        for j in range(M_): f = bm.faces.new((V[i][j], V[i][(j+1) % M_], c) if k > 0 else (V[i][(j+1) % M_], V[i][j], c)); f.material_index = 1
    m0 = len(bm.faces)
    for j0, j1, i0, i1 in moss:      # moss: a second skin on top, with a ragged edge
        W = {(i, j): bm.verts.new(mid(i)+Vector((0, cos(j*2*pi/M_), sin(j*2*pi/M_)))*(rad(i, j)+(.030 if j0 < j < j1 and i0 < i < i1 else -.02))+Vector((r.uniform(-.05, .05), 0, 0))) for i in range(i0, i1+1) for j in range(j0, j1+1)}
        for i in range(i0, i1):
            for j in range(j0, j1):
                f = bm.faces.new((W[i, j], W[i+1, j], W[i+1, j+1], W[i, j+1])); f.material_index = 2; f.smooth = True
                for q, (a, b) in zip(f.loops, ((i, j), (i+1, j), (i+1, j+1), (i, j+1))): q[uv_].uv = (a/N*l/1.1, b*.10)
    me = bpy.data.meshes.new('trunk'); bm.normal_update(); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in (BARK_F, WOOD, MOSS)]; o = bpy.data.objects.new('trunk', me); S.collection.objects.link(o); out = [o]
    for i in range(int(l*1.6)):                            # stubs
        x = r.uniform(-l*.32, l*.44); a = r.choice((r.uniform(.2, 1.2), r.uniform(1.9, 2.9))); d = Vector((r.uniform(.1, .5), cos(a), sin(a))).normalized(); b = Vector((x, 0, w*.86))+Vector((0, cos(a), sin(a)))*w*.75; e = r.uniform(.16, .42)
        out.append(pipe([tuple(b), tuple(b+d*e*.6+Vector((0, 0, .02))), tuple(b+d*e)], .030, BARK_F, 7)); out[-1].data.transform(out[-1].matrix_basis); out[-1].matrix_basis = Matrix()
    return out
for i, (x, z, t, l, w) in enumerate(FLOGS):
    for q in trunk(l, w, i+3, ((1, 8, 2, 13), (2, 7, 14, 24)) if fmossy(x, z) else ((2, 7, 3, 14), (3, 6, 16, 23))): q.data.transform(G(x, z) @ RZ(radians(t))); g.append(q)
# the pile of boulders on the hill and the other mossy ones: a stone with a skin of moss on top, thicker in the hollows
g_, pile = g, []; g = []; from mathutils import noise
SIZE = {'rock_round': (4, .95, .80, .78, 9), 'rock_tall': (11, .72, .66, 1.22, 11)}
for n_, (x, z, s, turn, sx, k) in enumerate(q for q in FROCKS if fmossy(q[0], q[1])):
    b_ = boulder('mossy', *SIZE[k]); o = b_.children[0]; o.data.materials.append(MOSS); at = Vector((x, z, n_)); bm = bmesh.new(); bm.from_mesh(o.data)
    top = [f for f in bm.faces if f.normal.z+.55*noise.noise(f.calc_center_median()*2.3+at) > .30]; new = bmesh.ops.duplicate(bm, geom=top)['geom']
    for f in new:
        if isinstance(f, bmesh.types.BMFace): f.material_index = 1; f.smooth = True
    for v in {v for f in new if isinstance(f, bmesh.types.BMFace) for v in f.verts}: v.co += v.normal*(-.015 if v.is_boundary else .035+.02*noise.noise(v.co*6))
    bm.to_mesh(o.data); bm.free(); o.data.transform(G(x, z, fhill(x, z)-.05) @ RZ(radians(turn)) @ Matrix.Diagonal((s*sx, s, s, 1))); o.matrix_basis = Matrix(); pile += [o] if hypot(x-FHILL[0], z-FHILL[1]) < 2.6 else []; g.append(o)
# the leaning tree: it lies as steep as the boulders under it make it
x, z, turn, l, w = FLEAN; d_ = Vector((cos(radians(turn)), -sin(radians(turn)), 0)); side = Vector((-d_.y, d_.x, 0)); foot = Vector((x, -z, fhill(x, z))); lean = 0
for o in pile:
    for v in o.data.vertices:
        p = v.co-foot; u = p.dot(d_)
        if .8 < u < l and abs(p.dot(side)) < w*.8: lean = max(lean, math.atan((p.z-.10+.25*w)/u))
print('LEAN', round(lean*180/pi, 1))
T_ = trunk(l, w, 21, ((1, 8, 1, 12), (2, 8, 13, 25))); r = random.Random(8)
for i in range(9):                                         # torn roots at its foot
    a = i*2*pi/9+r.uniform(-.2, .2); e = r.uniform(.35, .75); v = Vector((0, cos(a), sin(a))); b = Vector((-l/2+.1, 0, w*.86))+v*w*.7; q = pipe([tuple(b), tuple(b+v*e*.55+Vector((-.10, 0, 0))), tuple(b+v*e+Vector((-.30-r.uniform(0, .2), 0, r.uniform(-.1, .1))))], r.uniform(.035, .06), BARK_F, 7); q.data.transform(q.matrix_basis); q.matrix_basis = Matrix(); T_.append(q)
for q in T_: q.data.transform(T3(tuple(foot)) @ RZ(-radians(turn)) @ Matrix.Rotation(-lean, 4, 'Y') @ T3((l/2, 0, -.10))); g_.append(q)
join('Boulders', g); join('Logs', g_)
# the treasure chest: painted boards, brass bands and a lock, straw inside; its lid is a part of its own with its hinge at the back
CRED = mat('ChestRed', (.42, .030, .028), 0, .42); CREAM_ = mat('ChestCream', (.86, .73, .48), 0, .5); CWOOD = mat('ChestInside', (.33, .18, .08), 0, .8); CBRASS = mat('ChestBrass', (.90, .60, .20), .9, .30); STRAW = mat('ChestStraw', (.72, .52, .20), 0, .95); DARKK = mat('ChestKeyhole', (.01, .01, .01), 0, .9)
def own(name, obs, parent):
    for q in obs: q.data.transform(q.matrix_basis); q.matrix_basis = Matrix()
    q = join(name, obs); q.parent = parent; return q
def chest_at(k): x, z, t = FCHESTS[k][:3]; q = empty('Chest'+k); q.parent = root; q.matrix_local = G(x, z, fhill(x, z)-.01) @ RZ(radians(t)); return q
CH = chest_at('Clearing'); W_, D_, H_ = .88, .56, .36
c = [bx((0, s*(D_/2-.022), H_/2+.03), (W_, .044, H_), CRED, .008) for s in (1, -1)]+[bx((s*(W_/2-.022), 0, H_/2+.03), (.044, D_-.06, H_), CRED, .008) for s in (1, -1)]+[bx((0, 0, .055), (W_-.04, D_-.04, .05), CWOOD)]
c += [bx((0, 0, .24), (W_-.09, D_-.09, .03), STRAW)]+[bx((s*(W_/2-.05), y*(D_/2-.05), .02), (.10, .10, .05), CBRASS, .008) for s in (1, -1) for y in (1, -1)]
c += [bx((0, -D_/2-.002, zz), (W_+.012, .012, .035), CREAM_, .004) for zz in (.085, H_+.005)]+[bx((s*.27, -D_/2-.006, H_/2+.03), (.055, .016, H_), CBRASS, .004) for s in (1, -1)]
r = random.Random(4)
for i in range(46): a = r.uniform(0, 6.28); p_ = Vector((r.uniform(-.34, .34), r.uniform(-.18, .18), .258)); d_ = Vector((cos(a), sin(a), r.uniform(.0, .5)))*r.uniform(.05, .10); c.append(pipe([tuple(p_-d_*.5), tuple(p_+d_*.5+Vector((0, 0, .008)))], .004, STRAW, 4))
body = own('ClearingBody', c, CH)
prof = [(D_/2*cos(pi*i/14), .02+.20*sin(pi*i/14)) for i in range(15)]; inn = [(y*.86, q*.80) for y, q in prof]      # (seen from the hinge, which is at the back edge)
def shell(x0, x1, P, Q, m):
    bm = bmesh.new(); A = [[bm.verts.new((x, y, q)) for y, q in L] for x in (x0, x1) for L in (P, Q)]; n = len(P)
    for i in range(n-1):
        for a, b in ((A[0], A[2]), (A[3], A[1]), (A[1], A[0]), (A[2], A[3])): bm.faces.new((a[i], a[i+1], b[i+1], b[i]))
    for i in (0, n-1): bm.faces.new([A[0][i], A[1][i], A[3][i], A[2][i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj('shell', bm, m, 35)
big = lambda P, k: [(y*k, (q-.02)*k+.02) for y, q in P]
l_ = [shell(-W_/2, W_/2, prof, inn, CRED)]+[shell(s*(W_/2-.02)-.022, s*(W_/2-.02)+.022, big(prof, 1.02), [(y*.03, .02+q*.02) for y, q in prof], CRED) for s in (1, -1)]
l_ += [shell(s*.27-.0275, s*.27+.0275, big(prof, 1.035), prof, CBRASS) for s in (1, -1)]+[shell(s*(W_/2-.012)-.02, s*(W_/2-.012)+.02, big(prof, 1.04), prof, CREAM_) for s in (1, -1)]
l_ += [bx((0, -D_/2-.014, .005), (.12, .022, .13), CBRASS, .008), cyl((0, -D_/2-.026, .012), .015, .006, DARKK, 'Y', 14), bx((0, -D_/2-.026, -.010), (.012, .006, .032), DARKK)]
for q in l_: q.data.transform(q.matrix_basis); q.matrix_basis = Matrix(); q.data.transform(T3((0, -D_/2, 0)))
lid = own('ClearingLid', l_, CH); lid.matrix_local = T3((0, D_/2, H_+.03))
for i, k in enumerate(('spare_spring', 'patch_kit')):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+'\\assets\\models\\'+k+'.glb'); new = [q for q in bpy.data.objects if q not in old]; bpy.context.view_layer.update(); ms = [q for q in new if q.type == 'MESH']
    for q in ms: M = q.matrix_world.copy(); q.parent = None; q.matrix_basis = Matrix(); q.data.transform(M)
    q = join('ClearingLoot%d' % i, ms); v = [p.co for p in q.data.vertices]; mid = [(min(p[a] for p in v)+max(p[a] for p in v))/2 for a in range(3)]; q.data.transform(T3((-mid[0], -mid[1], -mid[2]))); q.parent = CH; q.matrix_local = T3((-.21+.42*i, 0, .42))
CH2 = chest_at('GreatClock')                                # the same chest again. What may come out of it, one model each, in the order of PRIZES: the games show the ones you get
for q, n in ((body, 'Body'), (lid, 'Lid')): d = q.copy(); S.collection.objects.link(d); d.name = 'GreatClock'+n; d.parent = CH2; d.matrix_local = q.matrix_local
def prize(i, obs): q = own('GreatClockLoot%d' % i, obs, CH2); q.matrix_local = T3((0, 0, .42)); return q
GOLD_ = mat('ChestGold', (1.0, .62, .06), .25, .30); k_ = []
for i, (cx, cy) in enumerate(((0, 0), (.018, -.012), (-.012, .014), (.010, .010))): k_ += [cyl((cx, cy, -.09+.036*i), .115, .030, GOLD_, 'Z', 28), cyl((cx, cy, -.09+.036*i), .085, .036, GOLD_, 'Z', 28)]
prize(0, k_+[cyl((0, 0, .135), .115, .030, GOLD_, 'Y', 28), cyl((0, 0, .135), .085, .036, GOLD_, 'Y', 28)])       # the fifth stands on top
SCRAP = {k: mat('Scrap_'+k, c, m_, o_) for k, c, m_, o_ in (('plush', (.78, .27, .45), 0, .9), ('glass', (.05, .55, .62), 0, .08), ('tin', (.30, .42, .54), .3, .35), ('paper', (.84, .72, .40), 0, .8))}; STITCH = mat('Scrap_thread', (.95, .85, .75), 0, .8); r = random.Random(2)
prize(1, [xform(sphere((0, 0, 0), .12, SCRAP['plush'], .55, 14), Matrix.Diagonal((1.15, .95, 1, 1))), sphere((0, 0, .062), .020, STITCH, .5, 8)]+[pipe([(.125*cos(a), .105*sin(a), 0), (.145*cos(a), .120*sin(a), .012), (.15*cos(a), .125*sin(a), -.010)], .006, STITCH, 5) for a in [2*pi*k/14 for k in range(14)]])      # a pad of plush with stitches round it
prize(2, [pr([(-.05, -.10), (.045, -.12), (.075, .03), (.01, .14), (-.06, .05)], -.03, .03, SCRAP['glass'], .010), pr([(.05, -.11), (.12, -.10), (.13, .0), (.09, .06)], -.022, .022, SCRAP['glass'], .008)])
prize(3, [cyl((0, 0, 0), .105, .030, SCRAP['tin'], 'Y', 24), cyl((0, 0, 0), .045, .046, SCRAP['tin'], 'Y', 18)]+[bx(None, (.044, .030, .050), SCRAP['tin'], .004, 0, R3(2*pi*k/10, 4, 'Y') @ T3((0, 0, .115))) for k in range(10)])
prize(4, [bx((0, 0, -.045), (.26, .11, .075), PINE, .012), bx(None, (.22, .10, .070), OAK, .012, 0, T3((.01, 0, .032)) @ RZ(.35))])
prize(5, [pr([(-.09, -.11), (.09, -.11), (.09, .07), (.05, .12), (-.09, .12)], -.006, .006, SCRAP['paper']), bx(None, (.012, .16, .22), SCRAP['paper'], 0, 0, T3((-.03, .02, .01)) @ RZ(.35)), pr([(.05, .12), (.05, .07), (.09, .07)], -.012, .012, SCRAP['paper'])])
for i, k in ((6, 'ClearingLoot1'), (7, 'ClearingLoot0')): d = bpy.data.objects[k].copy(); S.collection.objects.link(d); d.name = 'GreatClockLoot%d' % i; d.parent = CH2; d.matrix_local = T3((0, 0, .42))
old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+'\\assets\\models\\snow_globe.glb'); new = [q for q in bpy.data.objects if q not in old]; bpy.context.view_layer.update(); ms = [q for q in new if q.type == 'MESH']
for q in ms: M = q.matrix_world.copy(); q.parent = None; q.matrix_basis = Matrix(); q.data.transform(T3((0, 0, -.19)) @ M)
prize(9, ms)
PRINT = mat('BlueprintBlue', (.020, .085, .34), 0, .8); LINE = mat('BlueprintLine', (.80, .90, 1.0), 0, .8); k_ = []      # a blueprint: blue paper that curls at both ends, with a cog drawn on it
sheet_ = [(-.15-.024*sin(a), -.024+.024*cos(a)) for a in [1.6*pi*(1-i/12) for i in range(13)]]+[(.15+.024*sin(a), -.024+.024*cos(a)) for a in [1.6*pi*i/12 for i in range(13)]]
bm = bmesh.new(); V = [[bm.verts.new((u, w-.01, y)) for y in (-.125, .125)] for u, w in sheet_]
for a, b in zip(V, V[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
k_.append(obj('sheet', bm, PRINT, 60)); PRINT.use_backface_culling = False
ring_ = lambda R, w, y: turned([(R-w, 0), (R, 0), (R, .002), (R-w, .002), (R-w, 0)], LINE, (0, y, 0), 'Y', 28)
for s in (-.0115, -.0085): k_ += [ring_(.066, .006, s), ring_(.026, .005, s)]+[bx(None, (.018, .002, .018), LINE, 0, 0, T3((0, s, 0)) @ R3(2*pi*k/10, 4, 'Y') @ T3((0, 0, .072))) for k in range(10)]+[bx((0, s, z), (.24, .002, .004), LINE) for z in (-.108, .108)]
prize(8, k_)
old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\forest_clocks.glb')      # the lost clocks and the great one, already in place
q = next(q for q in bpy.data.objects if q not in old and q.name.startswith('forest_clocks')); q.parent = root; q.name = 'Clocks'
for key, (x, z, t) in FGATES.items(): w_ = forest_gate(key); w_.parent = root; w_.matrix_local = G(x, z) @ RZ(radians(t)+0)
bpy.context.view_layer.update(); keep = {root, *root.children_recursive}; print('CHEST', [q.name for c in (CH, CH2) for q in c.children])
for q in [q for q in S.objects if q not in keep]: bpy.data.objects.remove(q)
for i in {n.image for q in keep if q.data for m in q.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    if i.size[0] > 512: i.scale(512, 512); i.pack()
for q in S.objects: q.select_set(True)
same = {}                                                  # the pieces from other files brought pictures along that are in here already: use each only once
def one_of(i):
    k = (i.name.split('.')[0], *i.size); px = np.array(i.pixels[:])[::97]
    for q, p_ in same.setdefault(k, []):
        if np.abs(px-p_).mean() < .01: return q
    same[k].append((i, px)); return i
for m in bpy.data.materials:
    for n in (m.node_tree.nodes if m.node_tree else []):
        if n.type == 'TEX_IMAGE' and n.image: n.image = one_of(n.image)
f_ = OUT+r'\assets\models\forest_inside.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO', export_image_quality=85); print('GLB', os.path.getsize(f_)//1024, 'KB', {q.name: len(q.data.polygons) for q in root.children_recursive if q.data})
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
