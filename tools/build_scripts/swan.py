# Clockwork Swan: a white enamelled tin swan on four brass cogs, with a clock face on its chest, wings of overlapping tin feathers and a wind-up key in its back.
# blender -b --factory-startup --python swan.py            -> test pictures swan_0..3.png
# add "-- final" to also write assets\models\clockwork_swan.glb
# Parts the games move: SwanCogs_Front, SwanCogs_Back (roll), SwanKey (turns), SwanNeck, SwanWing_L, SwanWing_R (swing), SwanGear1, 2, 3 (turn inside its chest); SwanHands: the clock's
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'; HERE = SP
exec(open(SP+r'\rats.py').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
s_ = open(SP+r'\fairy.py').read(); exec(s_[s_.index('def spline('):s_.index('def make_fairy(')])
final = 'final' in sys.argv

PEARL = mat('SwanWhite', (.83, .82, .77), .12, .24, 0, .7); NIGHT = mat('SwanBlue', (.018, .050, .22), .25, .24, 0, .7)      # enamel on tin
BRASS = mat('SwanBrass', (.80, .43, .09), .30, .30, 0, .5); BEAK = mat('SwanBeak', (.86, .23, .022), .1, .28, 0, .6)
STEEL = mat('SwanSteel', (.52, .58, .64), .35, .30); COPPER = mat('SwanCopper', (.72, .26, .10), .30, .32); DARK = mat('SwanDark', (.020, .022, .035), 0, .7); DIAL = mat('SwanDial', (.93, .87, .70), 0, .4, 0, .4); INK = mat('EyeInk', (.012, .010, .014), 0, .15, 0, .8); GLINT = mat('EyeGlint', (.95, .95, .95), 0, .2)

def V(x, z, y=0): return Vector((x, y, z))
def blob(c, r, m, M=None, n=14, seg=28):
    o = xform(lathe('blob', ball(1, 0, n), m, seg, angle=180), Matrix.Diagonal((*r, 1)))
    if M: xform(o, M)
    return xform(o, T3(c))
def tangent(Q, i): return (Q[min(i+1, len(Q)-1)]-Q[max(i-1, 0)]).normalized()
def cog(R, teeth, th, m, hole=0, hub=0):             # a toothed wheel lying flat, round the origin; hole = radius of its opening, with four spokes to the hub
    bm = bmesh.new(); out = []; n = teeth*4
    for k in range(n): r = R if k % 4 in (1, 2) else R*.83; a = 2*pi*(k+(.22 if k % 4 == 1 else -.22 if k % 4 == 2 else 0))/n; out.append((r*cos(a), r*sin(a)))
    top, bot = [[bm.verts.new((x, y, z)) for x, y in out] for z in (th/2, -th/2)]
    for k in range(n): bm.faces.new((bot[k], bot[(k+1) % n], top[(k+1) % n], top[k]))
    if hole:
        it, ib = [[bm.verts.new((hole*cos(2*pi*k/n), hole*sin(2*pi*k/n), z)) for k in range(n)] for z in (th/2, -th/2)]
        for k in range(n): j = (k+1) % n; bm.faces.new((top[k], top[j], it[j], it[k])); bm.faces.new((bot[j], bot[k], ib[k], ib[j])); bm.faces.new((ib[j], ib[k], it[k], it[j]))
    else: bm.faces.new(top); bm.faces.new(bot[::-1])
    o = [obj('cog', bm, m, 30)]
    if hole:
        o += [box((0, 0, 0), (hole*2.06, .011, th*.7), m, .002, M=R3(pi/4+pi/2*k, 4, 'Z')) for k in range(2)]
        o.append(lathe('hub', [(1e-4, -hub*.55), (hub*.8, -hub*.55), (hub, -hub*.35), (hub, hub*.35), (hub*.8, hub*.55), (1e-4, hub*.55)], m, 20))
    return o
def hoop(prof, m, seg=44):                           # a ring turned from a closed profile (radius, z), open in the middle
    bm = bmesh.new(); V_ = [[bm.verts.new((r*cos(2*pi*k/seg), r*sin(2*pi*k/seg), z)) for k in range(seg)] for r, z in prof]
    for a, b in zip(V_, V_[1:]+V_[:1]):
        for k in range(seg): bm.faces.new((a[k], a[(k+1) % seg], b[(k+1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj('hoop', bm, m, 40)
def feather(L, w, tip):                              # a bowed tin feather along Z, blue from "tip" on
    f = lambda t: max(1e-4, w*(.40+.60*sin(pi/2*min(1, t/.62)))*max(0, 1-max(0, (t-.62)/.38)**2.2)**.5); ts = [.02+.12*k for k in range(6)]+[.62+.38*sin(pi/2*k/6) for k in range(1, 7)]
    a, b = [t for t in ts if t < tip]+[tip], [tip]+[t for t in ts if t > tip]; o = []
    if len(a) > 1: o.append(lathe('f', [(1e-4, 0)]+[(f(t), L*t) for t in a], PEARL, 12, angle=180))
    o.append(lathe('f', [(f(t)*1.004, L*t) for t in b], NIGHT, 12, angle=180))
    o.append(lathe('edge', [(f(tip)*1.01, L*(tip-.016)), (f(tip)*1.10, L*tip), (f(tip)*1.01, L*(tip+.016))], BRASS, 12))
    for q in o: q.data.transform(Matrix.Diagonal((1, .20, 1, 1)))
    return o

def make_swan():
    root = empty('ClockworkSwan')
    # ---- body: two pressed halves, held together by a brass seam
    BQ = curve([V(.132, .228), V(.09, .205), V(-.02, .200), V(-.120, .232), V(-.215, .325)], 48)
    BR = spline([(0, .002), (.025, .044), (.08, .076), (.19, .103), (.36, .112), (.56, .098), (.74, .066), (.90, .030), (.97, .014), (1, .001)])
    b = [tube(BQ, BR, PEARL, 40)]
    for up in (1, -1):
        P = []
        for i in range(1, 48, 2): t = tangent(BQ, i); u = Vector((-t.z, 0, t.x)); u = u if u.z > 0 else -u; P.append(BQ[i]+u*up*(BR(i/48)-.0008))
        b.append(tube(P, lambda t: .0042, BRASS, 8))
    for q in b:                                      # flat where the clock sits, so that nothing pokes into it
        for v in q.data.vertices: v.co.x = min(v.co.x, .160)
    for k, (a, L) in enumerate(((.95, .115), (.62, .105), (.62, .105))):             # tail feathers
        d = Vector((-cos(a), (0, .40, -.40)[k], sin(a))).normalized(); y_ = Vector((sin(a), 0, cos(a))); x_ = y_.cross(d).normalized(); M = T3(V(-.180, .285)) @ Matrix((x_, d.cross(x_), d)).transposed().to_4x4()
        b += [xform(q, M) for q in feather(L, .026, .60)]
    # ---- the clock on its chest: a brass rim, a cream ring with twelve marks, and an open middle where its gears show
    CM = T3(V(.1880, .186)) @ TO['X']; R = .074; RI = .051
    b += [xform(hoop([(R-.012, -.050), (R+.004, -.045), (R+.008, .004), (R+.006, .013), (R, .016), (R-.004, .010)], BRASS), CM), xform(hoop([(RI, .0060), (R-.002, .0060), (R-.002, .0108), (RI, .0108)], DIAL), CM),
        xform(hoop([(RI-.0035, .0040), (RI+.0005, .0040), (RI+.0005, .0125), (RI-.0020, .0125)], BRASS), CM), xform(lathe('hollow', [(1e-4, -.0165), (R-.006, -.0165)], DARK, 32, angle=1), CM)]
    for k in range(12): b.append(xform(box((0, R*.83, .0108), (.0065 if k % 3 == 0 else .0034, .015 if k % 3 == 0 else .010, .0022), INK, .0004), CM @ R3(2*pi*k/12, 4, 'Z')))
    # ---- what carries it: a blue keel with an axle at each end
    b += [prism([(.130, .100), (.150, .078), (.128, .044), (-.108, .044), (-.150, .080), (-.120, .128), (0, .110)], -.034, .034, NIGHT, .008), box((.004, 0, .058), (.225, .074, .008), BRASS, .002)]
    for x in (.088, -.082): b.append(rod((x, 0, .058), .0075, .168, BRASS, 'Y', .002, 14))
    part('SwanBody', b, root, (0, 0, .2))
    h = []
    for a, L, w in ((radians(150), .036, .0062), (radians(30), .050, .0042)):         # ten past ten, like all the clocks in the forest
        h.append(xform(prism([(-w*.45, -.010), (-w, L*.6), (0, L), (w, L*.6), (w*.45, -.010)], .0118, .0142, NIGHT, .0004), CM @ R3(a, 4, 'Z') @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))))
    for q in h: bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free()
    h.append(xform(lathe('pin', ball(.0065, .0135, 8, .6), BRASS, 16, angle=180), CM)); part('SwanHands', h, root, CM.to_translation())
    # ---- the gears behind them: each its own part, turning the other way round from its neighbour ("gears" in the games)
    for n, x, y, r_, teeth, z, m in ((1, -.014, -.011, .032, 12, -.0050, BRASS), (2, .0235, .0195, .0225, 8, -.0050, STEEL), (3, -.0300, .0300, .0165, 6, -.0050, COPPER)):
        M = CM @ T3((x, y, z)); part('SwanGear%d' % n, [xform(q, M) for q in cog(r_, teeth, .0060, m)]+[xform(lathe('hub', [(1e-4, .0030), (r_*.42, .0030), (r_*.36, .0052), (1e-4, .0056)], COPPER if n == 1 else BRASS, 16), M)]+[xform(lathe('rivet', ball(r_*.11, .0030, 6, .5), INK, 10, angle=180), M @ T3((r_*.60*cos(a), r_*.60*sin(a), 0))) for a in (0, 2*pi/3, 4*pi/3)], root, M.to_translation())
    # ---- brass cogs for wheels
    for x, n in ((.088, 'Front'), (-.082, 'Back')):
        w = []
        for s in (1, -1):
            M = T3((x, s*.070, .058)) @ R3(pi/2, 4, 'X'); w += [xform(q, M) for q in cog(.058, 12, .017, BRASS, .034, .013)]
            w.append(xform(lathe('cap', ball(.0090, 0, 8, .7), NIGHT, 16, angle=180), T3((x, s*.080, .058)) @ R3(pi/2, 4, 'X')))
        part('SwanCogs_'+n, w, root, (x, 0, .058))
    # ---- neck: a long S, brass rings where its pieces meet
    NQ = curve([V(.085, .245), V(.150, .305), V(.172, .375), V(.146, .438), V(.112, .500), V(.126, .562), V(.182, .590)], 48); NR = spline([(0, .070), (.12, .058), (.28, .043), (.5, .034), (.75, .029), (1, .030)])
    h = [tube(NQ, NR, PEARL, 24)]
    for i in (12, 18, 24, 30, 36): r = NR(i/48); h.append(xform(lathe('ring', [(r-.004, -.0050), (r+.0030, -.0040), (r+.0045, 0), (r+.0030, .0040), (r-.004, .0050)], BRASS, 24, angle=60), T3(NQ[i]) @ along(tangent(NQ, i))))
    i = 9; r = NR(i/48); h.append(xform(lathe('band', [(r-.004, -.012), (r+.0060, -.011), (r+.0040, .011), (r-.004, .012)], NIGHT, 32), T3(NQ[i]) @ along(tangent(NQ, i))))
    HC = V(.196, .592); tilt = R3(.22, 4, 'Y'); h.append(blob(HC, (.058, .043, .043), PEARL, tilt, 14, 28))
    q = []                                           # beak: long, a little spoon-shaped, bent down
    for k in range(19):
        t = k/18; w = (.0225-.007*sin(pi*min(1, t*1.5)))*(1 if t < .82 else max(.08, cos((t-.82)/.18*pi/2))**.6); hh = (.021*(1-t)**1.1+.0070)*(1 if t < .88 else max(.12, cos((t-.88)/.12*pi/2))**.6)
        q.append([Vector((.092*t, w*cos(a), hh*sin(a)*(1 if sin(a) > 0 else .62))) for a in [2*pi*j/24 for j in range(24)]])
    BM = T3(HC) @ R3(.34, 4, 'Y') @ T3((.040, 0, -.004)); h.append(xform(obj('beak', rings(q), BEAK, 60), BM))
    h += [xform(blob((.010, 0, .021), (.0150, .0125, .0125), INK, None, 12, 20), BM), xform(blob((.001, 0, .003), (.0165, .0325, .0290), INK, None, 10, 24), BM), xform(blob((.0905, 0, .001), (.0055, .0075, .0050), INK, None, 8, 14), BM)]
    for s in (1, -1):
        d = Vector((.60, s*.78, .30)).normalized(); p = HC+tilt.to_3x3() @ Vector((d.x*.058, d.y*.043, d.z*.043)); up_ = along(d)
        h += [xform(lathe('lid', [(1e-4, 0), (.0150, 0), (.0155, .0012), (.0135, .0036)], BRASS, 22), T3(p-d*.0042) @ up_), xform(lathe('eye', ball(.0125, 0, 8, .50), INK, 20, angle=180), T3(p-d*.0018) @ up_), blob(p+d*.0018+Vector((0, 0, .0044)), (.0026,)*3, GLINT, None, 6, 10)]
    CMt = T3(HC+Vector((-.012, 0, .046))) @ R3(-.10, 4, 'Y')                          # a little cog for a crown
    h += [xform(q, CMt) for q in cog(.030, 8, .010, BRASS)]+[xform(lathe('jewel', ball(.0115, .008, 10, .9), BEAK, 18, angle=180), CMt)]
    part('SwanNeck', h, root, (.100, 0, .262))
    # ---- wings: two rows of feathers, a cog at the shoulder
    for s, n in ((1, 'L'), (-1, 'R')):
        hg = Vector((.050, s*.090, .262)); w = []
        for row, (fs, W, tip) in enumerate(((((.92, .325), (.66, .335), (.40, .318), (.15, .280), (-.08, .228)), .038, .60), (((.80, .205), (.50, .205), (.20, .182), (-.10, .148)), .036, .74))):
            for k, (a, L) in enumerate(fs):
                d = Vector((-cos(a), s*(.20+.05*k), sin(a))).normalized(); y_ = (Vector((0, s, 0))-d*d.y*s).normalized(); x_ = y_.cross(d); M = T3(hg+y_*(.0050*row*1.9+.0032*k-.004)) @ Matrix((x_, y_, d)).transposed().to_4x4(); w += [xform(q, M) for q in feather(L, W, tip)]
        up_ = Vector((-.08, s, .12)).normalized(); o_ = T3(hg+up_*.024) @ along(up_)
        w += [xform(q, o_) for q in cog(.034, 10, .009, BRASS)]+[xform(lathe('cap', ball(.0145, .004, 10, .7), NIGHT, 18, angle=180), o_)]
        part('SwanWing_'+n, w, root, hg)
    # ---- the key in its back
    KP = V(-.045, .300); k = [xform(lathe('shaft', [(.017, -.004), (.017, .008), (.0075, .012), (.0075, .052), (1e-4, .054)], BRASS, 18), T3(KP))]
    for s in (1, -1): k.append(tube([KP+Vector((0, s*(.029+.024*cos(a)), .072+.026*sin(a))) for a in [2*pi*j/24 for j in range(25)]], lambda t: .0068, BRASS, 10))
    k.append(box(KP+Vector((0, 0, .066)), (.010, .020, .034), BRASS, .003)); part('SwanKey', k, root, KP)
    face_front(root); return root

swan = make_swan(); bpy.context.view_layer.update()
ch = swan.children_recursive; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]
print({o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ch}); print('SIZE', [(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), [o.name for o in ch])
if final:
    for o in S.objects: o.select_set(o == swan or o in ch)
    bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\clockwork_swan.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG')
v = s_[s_.index('# ---- test views'):s_.index("for s_, n_ in ((1, 'L')")]; exec(v)
S.cycles.samples = 24; c.lens = 86; S.render.resolution_x = 900
PICS = os.environ.get('NC_OUT', HERE)
for i, a in enumerate((32, -78, 160, 2)):
    swan.rotation_euler.z = radians(a); S.render.filepath = PICS+rf'\swan_{i}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
