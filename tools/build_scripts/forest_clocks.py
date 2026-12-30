# The clocks that got lost in the dark forest, half buried and overgrown, and the great clock, a stone statue in the clearing on the right. Old-fashioned ones with Roman numerals (clock_dials.py);
# the lost ones all say ten past ten, the great one tells the player's own time.
# Where they are: forest_shape.py.      blender -b --factory-startup --python forest_clocks.py      -> assets\models\forest_clocks.glb; then run forest.py, which puts them into the forest
# Parts of the great clock that move, each about its own middle or hook: GreatHour, GreatMinute, GreatKey, GreatCog1, 2 and GreatPendulum. With NC_OUT set it also takes pictures.
import sys, os, ast
exec(open(r'C:\BlenderAndAI\tools\build_scripts\forest.py', encoding='utf8').read().split('\nCAPS = [')[0]); root.name = 'forest_clocks'
for n in ast.parse(open(BS+'swan.py').read()).body:
    if isinstance(n, ast.FunctionDef) and n.name == 'cog': exec(ast.get_source_segment(open(BS+'swan.py').read(), n))
from mathutils import noise as lump
lathe = _lathe; r = random.Random(9)                       # rounder than the village's pieces: you see them from close by
MAHOG = wood('Mahogany', (.27, .085, .045), .45, .36, .4); NUT = wood('OldWalnut', (.21, .115, .055), .45, .40, .3); BLACKF = wood('BlackForest', (.115, .062, .034), .45, .5, .15); LIME = wood('Limewood', (.42, .27, .145), .45, .5, .1)
BRASS = mat('OldBrass', (.56, .36, .11), .28, .40); BRONZE = mat('Bronze', (.23, .135, .055), .28, .45); BLUED = mat('BluedSteel', (.012, .016, .035), .2, .35); BONE = mat('Bone', (.82, .74, .56), 0, .5); ENAMEL = mat('OldEnamel', (.30, .030, .026), .1, .35, 0, .4); GLASSD = mat('DarkGlass', (.020, .026, .030), .1, .10, 0, 1)
SOIL = natural('Soil', 'dirt_patch.png', None, 1, False); MOSS = natural('Moss', 'grass_ground.jpg', None, 1); LEAVES = natural('Leaves_Oak', 'twig_oak.png', .4, .6, False)
for m in (SOIL,):                                          # (only its colours: the picture fades out at its edge)
    for l in [l for l in m.node_tree.links if l.to_socket.name == 'Alpha']: m.node_tree.links.remove(l)
def dial_mat(k, glow):                                     # they shine a little, or nobody would find them in the dark
    m = mat('Dial_'+k, (1, 1, 1), 0, .5); t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(OUT+r'\assets\textures\clocks\dial_'+k+'.jpg')
    t.links.new(i.outputs[0], b.inputs['Base Color']); t.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; return m
i_ = bpy.data.images.load(TEX+'rock.jpg'); a_ = np.array(i_.pixels[:]).reshape(-1, 4); a_[:, :3] = np.clip(a_[:, :3]*1.45+.03, 0, 1); i_ = i_.copy(); i_.name = 'rock_pale'; i_.pixels = a_.ravel().tolist(); i_.pack(); PALE = tex_mat('StatueStone', 'rock.jpg', .95); next(q for q in PALE.node_tree.nodes if q.type == 'TEX_IMAGE').image = i_
CREAMD, DARKD, STONED = dial_mat('cream', .34), dial_mat('dark', .30), dial_mat('stone', .42)
# ------------------------------------------------ pieces they share; fronts face -Y
def bake(obs):
    for q in obs: q.data.transform(q.matrix_basis); q.matrix_basis = Matrix()
    return obs
def moved(obs, M): return [q.data.transform(M) or q for q in bake(obs)]
def face(c, r_, m, seg=44):
    bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((c[0]+r_*sin(2*pi*k/seg), c[1], c[2]+r_*cos(2*pi*k/seg))) for k in range(seg)][::1])
    for l in f.loops: l[u].uv = (.5+.5*(l.vert.co.x-c[0])/r_, .5+.5*(l.vert.co.z-c[2])/r_)
    if f.normal.y > 0: f.normal_flip()
    f.normal_update(); return obj('face', bm, m, 30) if f.normal.y <= 0 else [f.normal_flip(), obj('face', bm, m, 30)][1]
def hand(c, L, w, a, m, y):                                # a spade hand, a = clockwise from twelve
    P = [(-w*.30, -L*.18), (-w*.30, L*.52), (-w*.9, L*.62), (-w, L*.70), (-w*.35, L*.78), (0, L), (w*.35, L*.78), (w, L*.70), (w*.9, L*.62), (w*.30, L*.52), (w*.30, -L*.18)]
    q = prism(P, y-.004, y+.004, m, 0); q.data.transform(T3((c[0], c[1], c[2])) @ R3(a, 4, 'Y')); return q
def round_(c, r_, m=CREAMD, ring=BRASS, hm=BLUED, hands=True):      # dial, a turned rim round it, the hands and their pin
    q = [face((c[0], c[1]-.004, c[2]), r_, m), turned([(r_*.97, 0), (r_*1.13, 0), (r_*1.15, r_*.05), (r_*1.09, r_*.12), (r_*1.02, r_*.13), (r_*.97, r_*.05), (r_*.97, 0)], ring, c, 'Y', 44)]
    return q+([hand(c, r_*.56, r_*.10, radians(305), hm, -r_*.035), hand(c, r_*.82, r_*.065, radians(60), hm, -r_*.06), turned([(1e-4, 0), (r_*.05, 0), (r_*.04, r_*.09), (1e-4, r_*.10)], ring, c, 'Y', 12)] if hands else [])
def ball_(c, r_, m, sq=1, n=12): return sphere(c, r_, m, sq, n)
def finial(c, h, m): return turned([(1e-4, 0), (h*.22, 0), (h*.24, h*.10), (h*.10, h*.22), (h*.26, h*.42), (h*.27, h*.52), (h*.12, h*.70), (h*.05, h*.86), (1e-4, h)], m, c, 'Z', 14)
def column(x, y, z0, z1, r_, m, cap): h = z1-z0; return [turned([(r_*1.5, 0), (r_*1.5, h*.05), (r_, h*.08), (r_*1.12, h*.40), (r_*.85, h*.90), (r_*1.5, h*.95), (r_*1.5, h)], cap if k else m, (x, y, z0), 'Z', 12) for k in (0,)]+[cyl((x, y, q), r_*1.6, .022, cap, 'Z', 12) for q in (z0+.012, z1-.012)]
def mould(w, d, z, h, m, out=.03): return [bx((0, 0, z+h*.25), (w+out, d+out, h*.5), m, .006), bx((0, 0, z+h*.75), (w+2*out, d+2*out, h*.5), m, .010)]
def pendulum(c, L, r_): return [cyl((c[0], c[1], c[2]-L/2), .008, L, BRASS, 'Z', 6), turned([(1e-4, -.012), (r_, -.006), (r_, .006), (r_*.55, .018), (1e-4, .022)], BRASS, (c[0], c[1]-.004, c[2]-L), 'Y', 24)]
def alarm(col):
    c = (0, 0, .47); q = [turned([(1e-4, -.17), (.24, -.165), (.34, -.13), (.36, -.09), (.36, .10), (.34, .13), (.30, .13)], col, c, 'Y', 44)]+round_((0, -.128, .47), .30)
    for s in (1, -1):
        q += moved([turned([(1e-4, .135), (.06, .130), (.13, .092), (.168, .030), (.176, -.012), (.160, -.012), (.02, .06)], BRASS, (0, 0, 0), 'Z', 28), ball_((0, 0, .145), .026, BRASS), cyl((0, 0, -.05), .016, .15, BRASS, 'Z', 8)], T3((s*.215, 0, .87)) @ R3(s*.42, 4, 'Y'))
        q += [pipe([(s*.20, 0, .19), (s*.27, -.02, .06), (s*.31, -.03, 0)], .026, BRASS, 8), ball_((s*.315, -.03, .0), .042, BRASS)]
    q += [cyl((0, 0, .89), .012, .16, BRASS, 'Z', 8), turned([(1e-4, -.045), (.034, -.045), (.034, .045), (1e-4, .045)], BRASS, (0, 0, .965), 'X', 12), pipe([(-.10, .03, .82), (-.13, .03, 1.04), (-.07, .03, 1.13), (.07, .03, 1.13), (.13, .03, 1.04), (.10, .03, .82)], .014, BRASS, 8)]
    q += [cyl((s*.14, .18, .47), .010, .10, BRASS, 'Y', 6) for s in (1, -1)]+[turned([(1e-4, 0), (.05, 0), (.05, .02), (1e-4, .02)], BRASS, (s*.14, .23, .47), 'Y', 12) for s in (1, -1)]; return q
def leaf_(c, L, a, m, y): w = L*.26; P = [(0, 0), (-w*.7, L*.18), (-w*.45, L*.30), (-w, L*.48), (-w*.5, L*.62), (-w*.55, L*.80), (0, L), (w*.55, L*.80), (w*.5, L*.62), (w, L*.48), (w*.45, L*.30), (w*.7, L*.18)]; q = prism(P, y-.016, y+.010, m, 0); q.data.transform(T3((c[0], 0, c[2])) @ R3(a, 4, 'Y')); return q
def cuckoo(wood_, carved, hang=False):                     # a little chalet with carved leaves, and a bird on its roof
    q = [bx((0, 0, .31), (.58, .32, .62), wood_, .008), prism([(-.29, .60), (.29, .60), (0, .90)], -.16, .16, wood_, 0), bx((0, 0, .02), (.68, .40, .04), carved, .008)]
    for s in (1, -1):
        for k in range(4): t = (k+.5)/4; q.append(bx(None, (.135, .46, .022), LIME if carved is LIME and k % 2 else wood_, .003, 0, T3((s*(.44-.44*t), -.01, .535+.44*t+.012)) @ R3(s*(pi/4+.12), 4, 'Y')))      # shingles
        q += [bx(None, (.62, .030, .045), carved, .006, 0, T3((s*.215, -.24, .745)) @ R3(s*pi/4, 4, 'Y'))]
        q += [leaf_((s*(.40-.115*k), 0, .53+.115*k), .20, s*(2.0-.20*k), carved, -.235) for k in range(3)]+[leaf_((s*(.10+.12*k), 0, .06), .17, s*(1.1+.45*k), carved, -.185) for k in range(2)]+[leaf_((s*.30, 0, .30), .22, s*.35, carved, -.180)]
    q += round_((0, -.165, .29), .185, DARKD, carved, BONE)+[bx((0, -.163, .60), (.15, .02, .17), BLUED), bx(None, (.10, .012, .17), carved, .004, 0, T3((-.115, -.20, .60)) @ RZ(.9)), ball_((0, -.20, .585), .036, carved, 1.1, 10), ball_((0, -.222, .632), .026, carved, 1, 10), turned([(.012, 0), (1e-4, .034)], BONE, (0, -.244, .632), 'Y', 6)]
    b = (0, -.10, .985); q += [moved([ball_((0, 0, 0), .062, carved, .8, 12)], T3(b) @ Matrix.Diagonal((1.7, 1, 1, 1)))[0], ball_((.095, -.10, 1.045), .042, carved, 1, 10), bx(None, (.16, .050, .018), carved, .004, 0, T3((-.135, -.10, .985)) @ R3(-.25, 4, 'Y')), pipe([(.13, -.10, 1.05), (.165, -.10, 1.04)], .010, BONE, 5)]+[prism([(-.07, .97), (.03, 1.03), (-.03, 1.13), (-.12, 1.10)], y-.008, y+.008, carved, .003) for y in (-.045, -.155)]
    if hang:
        for x, L in ((-.13, .34), (.13, .52)): q += [cyl((x, -.08, -L/2), .006, L, BRASS, 'Z', 5), turned([(1e-4, -.17), (.030, -.15), (.046, -.09), (.040, -.03), (.014, 0), (1e-4, .005)], BLACKF, (x, -.08, -L), 'Z', 10)]      # pine cones for weights
        q += [cyl((0, -.05, -.17), .007, .34, carved, 'Z', 5), leaf_((0, 0, -.26), .16, pi, carved, -.055)]
    return q
def longcase(w_):
    q = [bx((0, 0, .06), (.74, .48, .12), w_, .012), bx((0, 0, .32), (.64, .40, .42), w_, .008), bx((0, -.205, .32), (.46, .02, .27), w_, .012), *mould(.60, .36, .52, .07, w_), bx((0, .06, 1.13), (.50, .22, 1.10), w_, .006)]
    for x in (-.215, .215): q += [bx((x, -.10, 1.13), (.07, .12, 1.10), w_, .008), *column(x, -.165, .64, 1.62, .018, w_, BRASS)]
    q += [bx((0, -.10, z), (.37, .12, .09), w_, .006) for z in (.625, 1.635)]+[bx((0, -.045, 1.13), (.36, .01, .92), GLASSD)]+pendulum((0, -.085, 1.60), .72, .085)+[cyl((x, -.09, z), .036, .22, BRASS, 'Z', 14) for x, z in ((-.115, 1.28), (.115, 1.12))]+[cyl((x, -.09, (z+.11+1.6)/2), .004, 1.6-z-.11, BRASS, 'Z', 4) for x, z in ((-.115, 1.28), (.115, 1.12))]
    q += [*mould(.52, .36, 1.68, .08, w_, .045), bx((0, .02, 2.08), (.62, .36, .66), w_, .008), bx((0, -.170, 2.07), (.52, .02, .52), BRASS, .004)]+round_((0, -.184, 2.07), .222)+[ball_((sx*.215, -.182, 2.07+sz*.215), .030, BRASS, .5, 8) for sx in (1, -1) for sz in (1, -1)]
    for x in (-.315, .315): q += column(x, -.17, 1.78, 2.40, .024, w_, BRASS)
    q += mould(.66, .42, 2.40, .07, w_, .03)
    for s in (1, -1): q += [prism([(s*.37, 2.47), (s*.37, 2.52), (s*.28, 2.55), (s*.19, 2.62), (s*.12, 2.71), (s*.055, 2.72), (s*.05, 2.65), (s*.09, 2.60), (s*.05, 2.47)][::s], -.21, -.13, w_, .006), turned([(1e-4, -.05), (.040, -.05), (.040, .05), (1e-4, .05)], BRASS, (s*.085, -.17, 2.675), 'Y', 14), finial((s*.33, -.13, 2.47), .20, BRASS)]
    return q+[bx((0, -.13, 2.52), (.09, .10, .12), w_, .006), finial((0, -.13, 2.58), .26, BRASS)]
def regulator(w_):                                         # a wall clock from Vienna: tall, with a glass door
    q = [bx((0, .04, .62), (.44, .14, 1.00), w_, .006), bx((0, -.035, .62), (.36, .01, .92), GLASSD)]+[bx((s*.20, -.06, .62), (.045, .08, 1.00), w_, .006) for s in (1, -1)]+[bx((0, -.06, z), (.44, .08, .05), w_, .006) for z in (.145, 1.095)]+pendulum((0, -.06, .80), .48, .088)+round_((0, -.062, .86), .155)
    for s in (1, -1): q += [*column(s*.20, -.115, .20, 1.06, .017, w_, BRASS), finial((s*.21, -.05, 1.20), .15, w_), turned([(1e-4, -.12), (.018, -.09), (.030, -.05), (.015, 0)], w_, (s*.18, -.04, .10), 'Z', 10)]
    return q+mould(.46, .24, 1.12, .08, w_, .03)+[prism([(-.17, 1.20), (.17, 1.20), (.11, 1.27), (.05, 1.30), (0, 1.38), (-.05, 1.30), (-.11, 1.27)], -.10, -.04, w_, .006), finial((0, -.07, 1.36), .20, w_), prism([(-.17, .12), (.17, .12), (.10, .02), (.03, -.05), (-.03, -.05), (-.10, .02)][::-1], -.08, .08, w_, .008), finial((0, -.02, .0), -.16, w_)]
def station(w_): c = (0, 0, .82); return [turned([(1e-4, -.16), (.66, -.16), (.76, -.12), (.80, -.04), (.80, .05), (.76, .11), (.70, .13), (.68, .10), (.66, .10)], w_, c, 'Y', 52), turned([(.795, -.02), (.815, 0), (.795, .02)], BRASS, c, 'Y', 52)]+round_((0, -.10, .82), .64)
def school(w_):                                            # from a schoolroom: eight sides, and a little window for the pendulum
    q = [moved([turned([(1e-4, -.10), (.50, -.10), (.52, -.07), (.52, .05), (.47, .09), (.40, .10), (.38, .07)], w_, (0, 0, 0), 'Z', 8, 20)], T3((0, 0, .78)) @ TO['Y'] @ RZ(pi/8))[0]]+round_((0, -.075, .78), .345)
    q += [prism([(-.25, .36), (.25, .36), (.25, .10), (.14, 0), (-.14, 0), (-.25, .10)][::-1], -.09, .10, w_, .012), turned([(.10, 0), (.135, 0), (.135, .02), (.10, .02), (.10, 0)], BRASS, (0, -.09, .19), 'Y', 28), cyl((0, -.092, .19), .10, .008, GLASSD, 'Y', 28)]
    return q+[turned([(1e-4, 0), (.055, .004), (.055, .012), (1e-4, .018)], BRASS, (0, -.10, .17), 'Y', 20)]+[leaf_((s*.26, 0, .34), .17, s*.5, w_, -.085) for s in (1, -1)]
def mantel(w_):
    top = [(.50*cos(pi*k/40) if False else -.50+k/40, 0) for k in range(41)]; ol = [(x, .12+.10*(1-min(1, abs(x)/.5)**2)+.36*max(0, 1-(x/.29)**2)**.5*(abs(x) < .29)) for x, _ in top]
    q = [prism([(-.50, .06), *ol, (.50, .06)][::-1], -.13, .13, w_, .010), bx((0, 0, .045), (1.10, .34, .05), w_, .010), bx((0, 0, .075), (1.04, .30, .03), BRASS, .004)]+round_((0, -.135, .32), .205)
    for s in (1, -1): q += [ball_((s*.46, y, .012), .036, BRASS, .8, 10) for y in (-.11, .11)]+[leaf_((s*.24, 0, .12), .19, s*1.45, BRASS, -.128)]
    return q
def carriage():                                            # a brass travelling clock: glass sides, a handle on top, its wheels showing
    q = [bx((0, 0, .035), (.50, .42, .07), BRASS, .012), bx((0, 0, .085), (.45, .37, .03), BRASS, .008), bx((0, .01, .38), (.36, .28, .56), GLASSD), *mould(.42, .34, .66, .07, BRASS, .02), bx((0, 0, .745), (.36, .28, .03), BRASS, .010), bx((0, -.140, .50), (.36, .012, .33), LIME)]
    for sx in (1, -1):
        for sy in (1, -1): q += [*column(sx*.195, sy*.155, .10, .66, .024, BRASS, BRASS), ball_((sx*.21, sy*.17, .0), .034, BRASS, .8, 8)]
    q += round_((0, -.148, .50), .145)+[pipe([(-.15, 0, .75), (-.17, 0, .86), (-.11, 0, .93), (.11, 0, .93), (.17, 0, .86), (.15, 0, .75)], .018, BRASS, 8)]
    for x, z, r_, n in ((-.045, .215, .085, 14), (.075, .25, .060, 10)): q += moved(cog(r_, n, .018, BRASS, r_*.62, r_*.22), T3((x, -.145, z)) @ TO['Y'])
    return q
def bigcog(): return moved(cog(.62, 18, .13, BRONZE, .45, .13), T3((0, 0, .62)) @ TO['Y'])+moved([hoop_ for hoop_ in [turned([(.45, -.075), (.50, -.075), (.50, .075), (.45, .075), (.45, -.075)], BRASS, (0, 0, 0), 'Z', 44)]], T3((0, 0, .62)) @ TO['Y'])
cord = lambda z: [cyl((0, .02, z+1.3), .014, 2.6, UMBER, 'Z', 6)]      # up into the branches
KINDS = {'alarm_red': lambda: alarm(ENAMEL), 'alarm_brass': lambda: alarm(BRASS), 'cuckoo_dark': lambda: cuckoo(BLACKF, LIME), 'cuckoo_light': lambda: cuckoo(NUT, BLACKF), 'cuckoo_hung': lambda: cuckoo(BLACKF, LIME, True)+cord(.95), 'longcase_red': lambda: longcase(MAHOG), 'longcase_nut': lambda: longcase(NUT),
         'regulator': lambda: regulator(NUT)+cord(1.42), 'station': lambda: station(MAHOG), 'school': lambda: school(NUT), 'cog': bigcog, 'mantel_red': lambda: mantel(MAHOG), 'mantel_nut': lambda: mantel(NUT), 'carriage': carriage}
def mossy(o, much=.05, low=-9):                            # a skin of moss on whatever faces up: ragged, thicker in the middle of a patch
    bm = bmesh.new(); bm.from_mesh(o.data); o.data.materials.append(MOSS); k = len(o.data.materials)-1; bare = {i for i, m in enumerate(o.data.materials) if m.name.startswith(('Dial', 'DarkGlass'))}
    top = [f for f in bm.faces if f.normal.z > .62 and f.calc_area() > .0008 and f.material_index not in bare and f.calc_center_median().z > low]
    if not top: bm.free(); return o
    new = bmesh.ops.duplicate(bm, geom=top)['geom']; fs = [f for f in new if isinstance(f, bmesh.types.BMFace)]
    for _ in range(3):
        long_ = [e for e in {e for f in fs for e in f.edges} if e.calc_length() > .11]
        if not long_: break
        out = bmesh.ops.subdivide_edges(bm, edges=long_, cuts=1, use_grid_fill=True); fs = [f for f in {*fs, *(g for g in out['geom'] if isinstance(g, bmesh.types.BMFace))} if f.is_valid]
    gone = [f for f in fs if lump.noise(f.calc_center_median()*3.1)+.35*lump.noise(f.calc_center_median()*9) < much]; fs = [f for f in fs if f not in set(gone)]; bmesh.ops.delete(bm, geom=gone, context='FACES'); L = bm.loops.layers.uv.active
    for f in fs: f.material_index = k; f.smooth = True
    for v in {v for f in fs for v in f.verts}: v.co += Vector((0, 0, 1))*(-.004 if v.is_boundary else .016+.012*lump.noise(v.co*14))
    for f in fs:
        for l in f.loops: l[L].uv = (l.vert.co.x*.8, l.vert.co.y*.8)
    bm.to_mesh(o.data); bm.free()
    if o.data.has_custom_normals: bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    return o
def mound(x, z, p, q_, H, seed, turn=None):                         # earth heaped up round something of half size p, q, lower in front of its face (turn): with stones, roots and fallen leaves
    out = []; N_, K_ = 34, 9; W = .42; tri = lambda v: abs((v*.42+seed*.31) % 2-1)*.44+.28; bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); base = fhill(x, z)
    def at(a, t):                                          # t = 0 middle, .4 where the thing ends, 1 the edge
        e = 1/hypot(cos(a)/(p*1.12), sin(a)/(q_*1.12)); w = W*(1+.30*lump.noise((cos(a)*1.3, sin(a)*1.3, seed*3.7))); d = e*t/.4 if t < .4 else e+w*(t-.4)/.6; X, Z = x+cos(a)*d, z+sin(a)*d
        k = 1 if t < .4 else max(0, 1-(t-.4)/.6); k = k*k*(3-2*k)*(1 if turn is None else 1-.55*max(0, cos(a)*sin(turn)+sin(a)*cos(turn))); h = H*k*(1+.38*lump.noise((X*1.7, Z*1.7, seed)))+.045*k*lump.noise((X*6, Z*6, seed))-.05*(1-k)**6; return Vector((X, -Z, max(fhill(X, Z), 0)+h))
    V = [[bm.verts.new(at(2*pi*j/N_, .22+.78*i/K_)) for j in range(N_)] for i in range(K_+1)]
    for i in range(K_):
        for j in range(N_): f = bm.faces.new((V[i][j], V[i+1][j], V[i+1][(j+1) % N_], V[i][(j+1) % N_])); f.smooth = True
    f = bm.faces.new(V[0]); f.smooth = True
    for f in bm.faces:
        for l in f.loops: l[u].uv = (tri(l.vert.co.x), tri(l.vert.co.y))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); out.append(obj('mound', bm, SOIL, 180)); rr = random.Random(seed)
    for _ in range(6): s = rr.uniform(.035, .10); c = at(rr.uniform(0, 6.28), rr.uniform(.48, .95)); q = sphere(tuple(c+Vector((0, 0, s*.15))), s, ROCK, rr.uniform(.6, .85), 7); out.append(suv(bake([q])[0], 1.1))
    for _ in range(4):                                     # roots that have crept over it
        a = rr.uniform(0, 6.28); b = a+rr.uniform(.5, 1.1)*rr.choice((1, -1)); P = [at(a+(b-a)*k/8, 1.0-.52*sin(pi*(k/8)**.8*.72))+Vector((0, 0, .012+.022*sin(k*1.9+a))) for k in range(9)]; w0 = rr.uniform(.020, .036); out.append(tube(P, lambda t: w0*(1-.72*t), BARK_F, 10))
    bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap')
    for _ in range(9):                                     # leaves from the oaks
        c = at(rr.uniform(0, 6.28), rr.uniform(.42, 1.0))+Vector((0, 0, .022)); a = rr.uniform(0, 6.28); s = rr.uniform(.13, .22); X = Vector((cos(a), sin(a), rr.uniform(-.25, .25)))*s; Y = Vector((-sin(a), cos(a), rr.uniform(-.1, .35)))*s; f = bm.faces.new([bm.verts.new(c+X*i+Y*j) for i, j in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))])
        for l, w in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[u].uv = w
    out.append(obj('leaves', bm, LEAVES, 30)); return bake(out)
only = lambda o: o.data.uv_layers and [setattr(l, 'active_render', l.name == 'UVMap') for l in o.data.uv_layers]
groups = {}
for n_, (g, k, x, z, t, s, back, side, deep, solid) in enumerate(FCLOCKS):
    M = G(x, z, fhill(x, z)-deep) @ RZ(radians(t)) @ R3(-radians(back), 4, 'X') @ R3(radians(side), 4, 'Y') @ Matrix.Scale(s, 4); o = join('clock', moved(KINDS[k](), M)); only(o)
    groups.setdefault(g, []).append(mossy(o, .02, fhill(x, z)+.05) if solid else o)
    if solid: a_, b_, p, q_, h = solid; groups[g] += mound(x+a_, z+b_, p, q_, .17 if h > .5 else .07, n_+1, radians(t))
for g, obs in groups.items(): only(join('Clocks'+g, obs))
# ------------------------------------------------ the great clock: a stone statue. Three round steps, a pillar with its works in a niche, and on top of it a dial almost as tall as you are; two stone swans keep watch
def own(name, obs, M=Matrix(), parent=None): q = join(name, bake(obs)); q.parent = parent or root; q.matrix_local = M; only(q); return q
rock = lambda obs, tile=1.25: [suv(q, tile) for q in bake(obs)]
GR = empty('GreatClockWorks'); GR.parent = root; GR.matrix_local = G(*FGREAT[:2]) @ RZ(radians(FGREAT[2])); D_ = 3.02
q = [turned([(1e-4, z1), (a-.55, z1), (a-.38, z1), (a-.22, z1), (a-.05, z1), (a, z1-.045), (a-.015, z0+.05), (a+.02, z0), (a+.02, z0-.1)], PALE, (0, 0, 0), 'Z', 40) for a, z0, z1 in ((1.30, 0, .17), (1.10, .17, .33), (.90, .33, .47))]
q += [bx((0, .10, 1.26), (.74, .34, 1.62), PALE, .02), bx((0, 0, .56), (.92, .66, .20), PALE, .03), bx((0, 0, .70), (.84, .58, .08), PALE, .02), bx((0, 0, 2.12), (.86, .60, .08), PALE, .02), bx((0, 0, 2.20), (.98, .68, .10), PALE, .03)]
q += [bx((s*.31, -.12, 1.42), (.14, .24, 1.36), PALE, .02) for s in (1, -1)]+[bx((0, -.12, .90), (.56, .24, .32), PALE, .02), prism([(-.25, 2.09), (-.25, 1.86), *[(-.25*cos(pi*k/12), 1.86+.17*sin(pi*k/12)) for k in range(1, 12)], (.25, 1.86), (.25, 2.09)], -.24, 0, PALE, 0)]      # the niche, round at the top
for s in (1, -1):                                          # scrolls that carry the dial
    P = [Vector((s*(.30+.0*k), 0, 2.24)) for k in (0,)]+[Vector((s*x, -.04, z)) for x, z in ((.62, 2.28), (.86, 2.42), (.98, 2.64), (.90, 2.78), (.80, 2.70), (.86, 2.62))]; q.append(tube(curve(P, 26), lambda t: .115*(1-.45*t), PALE, 14))
q += [bx((0, .04, 2.30), (.70, .46, .16), PALE, .03), turned([(1e-4, -.26), (.70, -.26), (.92, -.20), (1.00, -.10), (1.00, .06), (.95, .14), (.88, .17), (.84, .13), (.78, .13), (.745, .09), (.74, .05), (1e-4, .05)], PALE, (0, 0, D_), 'Y', 56)]
for k in range(12): a = 2*pi*k/12; q.append(moved([ball_((0, 0, 0), .045, PALE, .6, 8)], T3((.905*sin(a), -.165, D_+.905*cos(a))) @ TO['Y'])[0])
q += moved(cog(.24, 10, .20, PALE), T3((0, 0, D_+1.10)) @ TO['Y'])+[bx((0, 0, D_+.98), (.30, .26, .12), PALE, .02), ball_((0, -.02, D_+1.10), .135, PALE, 1, 14)]
for s, r_, x, z, n in ((1, .20, .24, 1.05, 11), (-1, .15, .28, .95, 9)): q += moved(cog(r_, n, .07, PALE), T3((s*x, -.245, z+.02)) @ TO['Y'])      # carved cogs below it
q = rock(q); had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\clockwork_swan.glb'); bpy.context.view_layer.update(); sw = [o for o in bpy.data.objects if o not in had and o.type == 'MESH']
for o in sw: M = o.matrix_world.copy(); o.parent = None; o.matrix_basis = Matrix(); o.data.transform(M); o.data.materials.clear(); o.data.materials.append(PALE); [setattr(p, 'material_index', 0) for p in o.data.polygons]
sw = join('swan', sw); d = sw.modifiers.new('d', 'DECIMATE'); d.ratio = .30; me = bpy.data.meshes.new_from_object(sw.evaluated_get(bpy.context.evaluated_depsgraph_get())); print('SWAN', len(me.polygons))
for s in (1, -1): o = bpy.data.objects.new('stoneswan', me.copy()); S.collection.objects.link(o); o.data.transform(T3((s*.68, -.12, .34)) @ RZ(s*1.0) @ Matrix.Scale(1.75, 4)); q += rock([o])
bpy.data.objects.remove(sw); body = own('GreatClockBody', q, parent=GR); mossy(body, .06, .52)
own('GreatDial', [face((0, 0, 0), .745, STONED, 56)], T3((0, -.056, D_)), GR)
own('GreatHour', [hand((0, 0, 0), .44, .085, 0, BRONZE, 0)], T3((0, -.085, D_)), GR); own('GreatMinute', [hand((0, 0, 0), .64, .055, 0, BRONZE, 0), turned([(1e-4, -.02), (.055, -.01), (.045, .03), (1e-4, .04)], BRONZE, (0, 0, 0), 'Y', 16)], T3((0, -.105, D_)), GR)
own('GreatNiche', [bx((0, 0, 0), (.50, .01, .98), GLASSD)], T3((0, -.072, 1.55)), GR)
for i, (x, z, r_, n) in enumerate(((-.07, 1.38, .165, 14), (.105, 1.61, .115, 10))): own('GreatCog%d' % (i+1), moved(cog(r_, n, .035, BRONZE, r_*.66, r_*.2), TO['Y']), T3((x, -.115, z)), GR)
own('GreatPendulum', [cyl((0, 0, -.26), .011, .52, BRONZE, 'Z', 8), turned([(1e-4, -.015), (.085, -.008), (.085, .008), (.04, .026), (1e-4, .030)], BRASS, (0, 0, -.55), 'Y', 26)], T3((0, -.175, 1.93)), GR)
own('GreatKey', [cyl((0, -.10, 0), .024, .24, BRASS, 'Y', 12), turned([(1e-4, 0), (.055, 0), (.055, .02), (1e-4, .03)], BRASS, (0, -.01, 0), 'Y', 18), ball_((0, -.225, 0), .040, BRASS)]+[pipe([(s*(.115+.085*cos(a)), -.225, .070*sin(a)) for a in [2*pi*j/20 for j in range(21)]], .020, BRASS, 10) for s in (1, -1)], T3((0, -.27, .90)), GR)
q = own('GreatEarth', mound(*FGREAT[:2], 1.24, 1.24, .055, 77)); q.name = 'ClocksEarth'      # earth and leaves against the lowest step
for m in bpy.data.materials:                               # shiny metal turns black in here: there is no sky for it to mirror
    for n in (m.node_tree.nodes if m.node_tree else []):
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Metallic'].default_value = min(.28, n.inputs['Metallic'].default_value)
bpy.context.view_layer.update(); keep = {root, *root.children_recursive}
for q in [q for q in bpy.data.objects if q not in keep]: bpy.data.objects.remove(q)
for i in {n.image for q in keep if q.data for m in q.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    lim = 512 if 'dial' in i.name or 'rock' in i.name else 256
    if i.size[0] > lim: i.scale(lim, lim)
    i.pack()
bpy.ops.object.select_all(action='SELECT'); f_ = OUT+r'\assets\models\forest_clocks.glb'
bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO', export_image_quality=85); print('GLB', os.path.getsize(f_)//1024, 'KB', {q.name: sum(len(p.vertices)-2 for p in q.data.polygons) for q in root.children_recursive if q.data})
if 'NC_OUT' in os.environ:
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.6; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.7, -.3, .5); S.collection.objects.link(lo); S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .5, 1)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); pl = bpy.context.object; pl.data.materials.append(mat('Ground', (.06, .08, .035), 0, 1)); c = bpy.data.cameras.new('c'); c.lens = 42; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
    S.render.engine = 'CYCLES'; S.cycles.samples = 20; S.render.resolution_x, S.render.resolution_y = 560, 560
    for i, (k, x, z, t, h, d) in enumerate([(q[1], q[2], q[3], q[4], 1.0 if q[9] else 2.9, 3.0 if 'longcase' not in q[1] else 4.4) for q in FCLOCKS]+[('great', *FGREAT, 2.0, 7.0)]):
        a = radians(t)-.35; co.location = Vector((x, -z, 0))+Vector((sin(a), -cos(a), 0))*d+Vector((0, 0, h+(.7 if h < 2 else .1))); co.rotation_euler = (Vector((x, -z, h*.45 if h < 2 else h))-co.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.environ['NC_OUT']+'\\fc_%02d_%s.png' % (i, k); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
