# The Wooden Reindeer, a rare find in the wood around Lantern Village: carved and painted wood, with a saddle cloth and scarf in the town's purple and green, and a brass bell.
# blender -b --factory-startup --python reindeer.py             -> four test pictures in the folder NC_OUT
# add "-- final" to also write assets\models\wooden_reindeer.glb. Its four legs (ReindeerLeg_FL, FR, BR, BL) and its neck with the head (ReindeerNeck) are parts of their own.
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'; HERE = os.environ.get('NC_OUT', SP)
exec(open(SP+r'\rats.py').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
s_ = open(SP+r'\fairy.py').read(); final = 'final' in sys.argv
COAT = wood('DeerCoat', (.58, .33, .15), .34, .45, .2); PALE = wood('DeerPale', (.93, .80, .58), .22, .48, .15); HORN = wood('DeerHorn', (.80, .62, .38), .30, .5, .1); HOOF = wood('DeerHoof', (.20, .12, .08), .3, .45, .2)
LEAF = wood('LanternGreen', (.13, .40, .20), .26, .45, .2); PLUM = wood('LanternPlum', (.36, .17, .52), .24, .45, .2)
BRASSY = mat('LanternBrass', (.80, .56, .20), .25, .4, 0, .3); INK = mat('DeerInk', (.018, .014, .016), 0, .55, 0, .1); GLINT = mat('DeerWhite', (.93, .90, .84), 0, .55); NOSE = mat('DeerNose', (.62, .07, .06), 0, .45, 0, .2)

def along(d): return d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
# ---- carved, not turned: few sides, every cut left crisp; the eyes, the firs and the bands are painted on
from mathutils.bvhtree import BVHTree
SIDES = 10
def skin(rows, m, seg=SIDES):                                         # rows = (x, z, half width, half height), from back to front; flat on top, below and at the sides
    return uv(obj('skin', rings([[Vector((x, w*cos(2*pi*(k+.5)/seg), z+h*sin(2*pi*(k+.5)/seg))) for k in range(seg)] for x, z, w, h in rows]), m, 8), 'X')
def stick(pts, rad, m, seg=6):                                        # a whittled branch or leg
    o = tube(pts, rad, m, seg)
    for q in o.data.polygons: q.use_smooth = False
    return o
def knob(c, r, m, n=4, squash=1, seg=8):
    o = xform(uv(lathe('knob', ball(r, 0, n, squash), m, seg, angle=5), 'Z', True), T3(c)); return o
TORSO = [(-.186, .318, .026, .030), (-.172, .316, .060, .064), (-.120, .308, .090, .092), (-.030, .301, .082, .086), (.060, .302, .090, .092), (.130, .310, .084, .086), (.168, .320, .050, .052), (.178, .322, .024, .026)]
def torso(x):
    for a, b in zip(TORSO, TORSO[1:]):
        if x <= b[0]: t = max(0, (x-a[0])/(b[0]-a[0])); return [a[q]+(b[q]-a[q])*t for q in (1, 2, 3)]
    return TORSO[-1][1:]
def band(x0, x1, grow, m, k0=-1, k1=5):                               # cloth on the back, cut to the same sides as the body: from side to side k0..k1
    xs = [x0]+[r[0] for r in TORSO if x0 < r[0] < x1]+[x1]; A = [2*pi*(k+.5)/SIDES for k in range(k0, k1+1)]
    def row(x, g): z, w, h = torso(x); return [Vector((x, (w+g)*cos(a), z+(h+g)*sin(a))) for a in A]
    bm = bmesh.new(); O, I = [[[bm.verts.new(p) for p in row(x, g)] for x in xs] for g in (grow, -.006)]; n, c = len(xs)-1, len(A)-1
    for a in range(n):
        for b in range(c): bm.faces.new((O[a][b], O[a+1][b], O[a+1][b+1], O[a][b+1]))
        for b in (0, c): bm.faces.new((O[a][b], O[a+1][b], I[a+1][b], I[a][b]))
    for a in (0, n):
        for b in range(c): bm.faces.new((O[a][b], O[a][b+1], I[a][b+1], I[a][b]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return uv(obj('cloth', bm, m, 8), 'X')
def painted(shape, at, d, on, m, lift=.0009, cuts=0):                 # a flat shape (right, up) laid onto the wood like paint: every point of it lands on the surface
    me = on.data; tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(q.vertices) for q in me.polygons]); d = Vector(d).normalized(); r = Vector((0, 0, 1)).cross(d).normalized(); u = d.cross(r)
    bm = bmesh.new(); mid = bm.verts.new((sum(q[0] for q in shape)/len(shape), sum(q[1] for q in shape)/len(shape), 0)); V_ = [bm.verts.new((a, b, 0)) for a, b in shape]
    for k in range(len(V_)): bm.faces.new((mid, V_[k], V_[(k+1) % len(V_)]))
    if cuts: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        o = Vector(at)+r*v.co.x+u*v.co.y; hit = tree.ray_cast(o+d*.08, -d); v.co = (hit[0] if hit[0] else o)+d*lift
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(d) < 0: f.normal_flip()
    return uv(obj('paint', bm, m, 30), 'X')
def oval(a, b, n=20, x=0, y=0): return [(x+a*cos(2*pi*k/n), y+b*sin(2*pi*k/n)) for k in range(n)]

def make_deer():
    root = empty('WoodenReindeer'); body = skin(TORSO, COAT); cloth = band(-.080, .050, .0095, PLUM); b = [body, band(-.092, .062, .0060, LEAF), cloth]
    for x in (-.066, .036): b.append(band(x-.004, x+.004, .0110, PALE))
    for s in (1, -1):                                                 # a fir painted on each side of the cloth
        for z, w in ((.290, .032), (.310, .025), (.328, .018)): b.append(painted([(-w, 0), (w, 0), (0, .029)], (-.015, s*.09, z), (0, s, 0), cloth, PALE, .0011, 6))
        b.append(painted([(-.005, -.012), (.005, -.012), (.005, .002), (-.005, .002)], (-.015, s*.09, .290), (0, s, 0), cloth, PALE, .0011, 2))
    b.append(stick([(-.168, 0, .340), (-.196, 0, .352), (-.216, 0, .340)], lambda t: (.017, .024, .008)[round(t*2)], PALE)); part('ReindeerBody', b, root, (0, 0, .30))
    for n, x, s in (('FL', .108, 1), ('FR', .108, -1), ('BR', -.112, -1), ('BL', -.112, 1)):
        y = s*.055; l = [stick([(x, y*.85, .300), (x, y*1.02, .262), (x-.004, y*1.06, .190), (x, y*1.07, .150), (x, y*1.10, .034)], lambda t: (.026, .038, .025, .021, .017)[round(t*4)], COAT)]
        l += [stick([(x, y*1.09, .066), (x, y*1.09, .094)], lambda t: .0215, PALE), stick([(x+.004, y*1.10, 0), (x, y*1.10, .040)], lambda t: .027-.006*t, HOOF)]; part('ReindeerLeg_'+n, l, root, (x, y, .262))
    # ---- neck, head, scarf and bell
    P = (.120, 0, .345); h = [stick([(.098, 0, .315), (.138, 0, .395), (.160, 0, .460), (.168, 0, .495)], lambda t: .062-.020*t, COAT, 8)]
    h.append(stick([(.166, 0, .340), (.190, 0, .400), (.200, 0, .445)], lambda t: .034-.012*t, PALE, 6))
    head = skin([(.104, .516, .020, .022), (.122, .518, .046, .044), (.160, .516, .057, .055), (.205, .500, .046, .044), (.228, .492, .040, .037)], COAT); h.append(head)
    h.append(skin([(.220, .494, .0405, .0375), (.232, .492, .0415, .0385), (.268, .485, .032, .030), (.284, .483, .019, .018)], PALE)); h.append(knob((.283, 0, .497), .0175, NOSE, 4, .9, 7))
    for s in (1, -1):
        d = (.42, s*.90, .10); at = (.186, s*.05, .522); h += [painted(oval(.0120, .0160), at, d, head, INK, .0008, 2), painted(oval(.0036, .0044, 12, s*.0035, .0062), at, d, head, GLINT, .0013, 1)]
        h.append(stick([(.140, s*.040, .540), (.126, s*.070, .556), (.110, s*.110, .550)], lambda t: (.010, .0205, .003)[round(t*2)], COAT, 5)); h.append(stick([(.150, s*.044, .541), (.139, s*.070, .555), (.118, s*.102, .551)], lambda t: (.004, .0115, .002)[round(t*2)], PALE, 5))
        beam = [Vector((.140, s*.022, .550)), Vector((.122, s*.050, .610)), Vector((.104, s*.092, .665)), Vector((.112, s*.118, .725)), Vector((.142, s*.124, .782))]; h.append(stick(beam, lambda t: .0130-.0085*t, HORN, 5))
        for p, q, r in ((beam[1], (.170, s*.062, .648), .0095), (beam[2], (.064, s*.110, .718), .009), (beam[3], (.092, s*.154, .776), .008)): h.append(stick([p, p.lerp(Vector(q), .5)+Vector((.006, 0, -.006)), q], lambda t, r=r: r*(1-.6*t), HORN, 5))
    c, n = Vector((.143, 0, .405)), Vector((.35, 0, .94)).normalized(); u_ = Vector((n.z, 0, -n.x)); side = Vector((0, 1, 0))
    for k, (m, r) in enumerate(((LEAF, .0610), (PLUM, .0630), (LEAF, .0645))):      # the scarf: three carved rolls
        o = c-n*(.016*(k-1)+.008); h.append(uv(obj('roll', rings([[o+(u_*cos(a)+side*sin(a))*(r+.011*cos(v))+n*(.0115*sin(v)) for v in [2*pi*(j+.5)/6 for j in range(6)]] for a in [2*pi*j/12 for j in range(13)]]), m, 8), 'X'))
    bell = Vector((.226, 0, .345)); h.append(tube([bell+Vector((-.012, 0, .040)), bell+Vector((0, 0, .018))], lambda t: .005, BRASSY, 8)); h.append(sphere(bell, .0235, BRASSY, 1, 12)); h.append(xform(lathe('rim', [(.0235, -.003), (.0262, 0), (.0235, .003)], BRASSY, 24, angle=60), T3(bell))); h.append(box(tuple(bell+Vector((.0195, 0, -.010))), (.008, .004, .016), HOOF, .001))
    part('ReindeerNeck', h, root, P); face_front(root); return root
toy, NAME = make_deer(), 'wooden_reindeer'; exec(open(SP+r'\toy_views.py').read())
