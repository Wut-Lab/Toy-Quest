# Paper Dove: a folded-paper messenger bird with pleated wings and tail, and a sealed letter in its beak.
# blender -b --factory-startup --python dove.py            -> dove_only.blend and test pictures dove_0..2.png
# add "-- final" to also write assets\models\paper_dove.glb
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'; HERE = SP
exec(open(SP+r'\rats.py').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
s_ = open(SP+r'\fairy.py').read(); exec(s_[s_.index('def spline('):s_.index('def make_fairy(')])
final = 'final' in sys.argv

# ---- paper: faint fibres; the coloured sheets are printed with little dots
fibre = np.clip(.5+.22*noise(9, 1.2)+.16*noise(1.4, 7)+.12*noise(40, 40), 0, 1)
gx, gy = np.meshgrid(np.arange(N)/N, np.arange(N)/N)
def dots(n):                                         # n rows of dots, every other row shifted
    row = np.floor(gy*n); fx = (gx*n+.5*(row % 2)) % 1-.5; fy = (gy*n) % 1-.5
    return np.clip((.24-np.hypot(fx, fy))/.05, 0, 1)
def paper(name, col, depth=.07, print_=None):
    c = np.array(col)[None, None, :]; rgb = c*(1-depth*fibre[..., None])
    if print_ is not None: k = dots(18)[..., None]*.92; rgb = rgb*(1-k)+np.array(print_)[None, None, :]*k
    im = bpy.data.images.new('Paper_'+name, N, N); im.pixels.foreach_set(np.dstack([np.clip(rgb, 0, 1), np.ones((N, N))]).astype(np.float32).ravel()); im.pack()
    m = mat('Paper_'+name, (1, 1, 1), 0, .82, 0, 0); t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = im
    t.links.new(n.outputs[0], next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); return m
WHITE = paper('White', (.96, .945, .90), .10); CORAL = paper('Coral', (.89, .33, .27), .10, (.98, .90, .80)); SKYP = paper('Sky', (.33, .62, .80), .10); ROSEP = paper('Rose', (.89, .33, .27), .10)
KRAFT = paper('Kraft', (.93, .80, .58), .20); BEAK = paper('Beak', (.95, .56, .20), .12); SEAL = mat('Seal', (.72, .06, .08), 0, .28, 0, .5)
INK = mat('EyeInk', (.012, .010, .014), 0, .15, 0, .8); GLINT = mat('EyeGlint', (.95, .95, .95), 0, .2)

def clean(bm): bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def loft(rows, m, name='loft', size=.34):            # rows of points, closed at both ends, every fold left crisp
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rows]; n = len(rows[0])
    for a, b in zip(R, R[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j+1) % n], b[(j+1) % n], b[j]))
    for r in (R[0], R[-1]): bm.faces.new(r)
    return uv(obj(name, clean(bm), m, 1), 'X', size=size)
def fan(hinge, ray, folds, up, amp, zones, r0=.022, t=.0016):
    """pleated sheet: ray(u) = (direction, length) for u 0..1; zones = [(from, to, material)] along each ray"""
    out = []; n = folds*2
    for z0, z1, m in zones:
        bm = bmesh.new(); top = []; bot = []
        for k in range(n+1):
            d, L = ray(k/n); w = (1 if k % 2 else -1)*amp
            for lst, s in ((top, 1), (bot, -1)): lst.append([bm.verts.new(hinge+d*(r0+(L-r0)*z)+up*(w*(.12+.88*z)+s*t)) for z in (z0, z1)])
        for k in range(n):
            bm.faces.new((top[k][0], top[k][1], top[k+1][1], top[k+1][0])); bm.faces.new((bot[k][0], bot[k+1][0], bot[k+1][1], bot[k][1]))
            for e in (0, 1): bm.faces.new((top[k][e], top[k+1][e], bot[k+1][e], bot[k][e]))
        for k in (0, n): bm.faces.new((top[k][0], top[k][1], bot[k][1], bot[k][0]))
        out.append(uv(obj('pleats', clean(bm), m, 1), 'X'))
    return out
ZONES = [(0, .60, WHITE), (.60, .74, ROSEP), (.74, .82, WHITE), (.82, .93, SKYP), (.93, 1, WHITE)]

def make_dove():
    root = empty('PaperDove')
    # ---- body: one folded sheet with a crease down the back and a keel below
    rows = []
    for x, zt, zm, zb, w in ((-.150, .288, .274, .262, .016), (-.085, .312, .262, .212, .058), (.000, .328, .250, .160, .092), (.075, .330, .252, .152, .088), (.128, .300, .258, .190, .050), (.146, .272, .256, .232, .016)):
        half = [(w*.62, zt-(zt-zm)*.34), (w, zm), (w*.60, zb+(zm-zb)*.30)]
        rows.append([Vector((x, 0, zt))]+[Vector((x, y, z)) for y, z in half]+[Vector((x, 0, zb))]+[Vector((x, -y, z)) for y, z in half[::-1]])
    b = [loft(rows, WHITE, 'body')]
    for s in (1, -1):                                # little feet tucked up underneath
        for a in (-.35, 0, .35):
            c = Vector((-.012, s*.034, .172)); d = Vector((-cos(a), sin(a), -.42)).normalized(); q = Vector((0, .0065, 0)); h = Vector((0, 0, .005))
            b.append(loft([[c+q, c+h, c-q, c-h], [c+d*.050+q*.25, c+d*.050+h*.25, c+d*.050-q*.25, c+d*.050-h*.25]], BEAK, 'toe'))
    part('DoveBody', b, root, (0, 0, .24))
    # ---- head and neck
    rows = []
    for z, xc, lx, wy in ((.272, .068, .066, .062), (.330, .084, .049, .045), (.362, .096, .054, .050), (.400, .108, .071, .063), (.436, .107, .069, .059), (.464, .102, .050, .043), (.478, .098, .022, .020)):
        rows.append([Vector((xc+lx*cos(a), wy*sin(a), z)) for a in [2*pi*k/8 for k in range(8)]])
    h = [loft(rows, WHITE, 'head')]; HC = Vector((.108, 0, .410))
    h.append(loft([[Vector((.074+r*1.06*cos(a), r*sin(a), z+.16*(r*cos(a)))) for a in [2*pi*k/16 for k in range(16)]] for r, z in ((.050, .306), (.062, .308), (.060, .322), (.050, .324))], CORAL, 'collar', .20))
    for up in (1, -1):                               # beak: two folded triangles
        o = [Vector((.168, 0, .415+up*.004)), Vector((.170, .019, .413)), Vector((.170, 0, .413+up*.018)), Vector((.170, -.019, .413))]; e = Vector((.226 if up > 0 else .214, 0, .402-(up < 0)*.003))
        h.append(loft([o, [e+(p-o[0])*.06 for p in o]], BEAK, 'beak'))
    for s in (1, -1):
        p = Vector((.146, s*.0485, .424)); d = Vector((.52, s*.85, .10)).normalized(); up_ = along(d)
        h += [xform(lathe('ring', [(1e-4, 0), (.0190, 0), (.0190, .0022), (1e-4, .0030)], SKYP, 20, angle=30), T3(p) @ up_), xform(lathe('eye', ball(.0140, 0, 12, .50), INK, 24, angle=180), T3(p+d*.002) @ up_)]
        h.append(xform(lathe('glint', ball(.0036, 0, 6), GLINT, 10, angle=180), T3(p+d*.0085+Vector((.002, 0, .0050)))))
        c = Vector((.160, s*.0400, .390)); cd = Vector((.75, s*.62, -.18)).normalized(); h.append(xform(lathe('cheek', [(1e-4, 0), (.0105, 0), (.0105, .0020), (1e-4, .0026)], CORAL, 18, angle=30), T3(c+cd*.004) @ along(cd)))
    # ---- the letter, held by its top edge
    W, H = .062, .080; M = T3((.212, 0, .404)) @ R3(-.16, 4, 'Y'); l = [box((0, 0, -H/2), (.007, W*2, H), KRAFT, .0015)]
    def slab(pts, x0, x1, m):                        # flat shape on the front of the letter
        o = loft([[Vector((x0, y, z)) for y, z in pts], [Vector((x1, y, z)) for y, z in pts]], m, 'flap'); return o
    l.append(slab([(-W+.002, -.001), (W-.002, -.001), (.004, -H*.60), (-.004, -H*.60)], .0034, .0056, WHITE))
    hp = [(.0145*sin(a)**3, .0145*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16) for a in [2*pi*k/32 for k in range(32)]]
    l.append(slab([(y, z-H*.56) for y, z in hp], .0050, .0098, SEAL))
    for o in l: xform(o, M)
    part('DoveHead', h+l, root, (.070, 0, .295))
    # ---- wings: pleated fans, pivot = shoulder
    for s, n in ((1, 'L'), (-1, 'R')):
        hg = Vector((.040, s*.066, .306)); di = .42; o_ = Vector((0, s*cos(di), sin(di))); up = Vector((0, -s*sin(di), cos(di)))
        def ray(u):
            a = radians(112-100*u); return Vector((-cos(a), 0, 0))+o_*sin(a), .330-.140*u-.06*max(0, 1-u*4)**2
        w = fan(hg, ray, 9, up, .0125, ZONES); w.append(xform(lathe('pin', ball(.017, 0, 10, .6), CORAL, 20, angle=180), T3(hg+up*.006) @ along(up)))
        part('DoveWing_'+n, w, root, hg)
    # ---- tail: a wide fan
    tg = Vector((-.128, 0, .280)); ti = .50; bk = Vector((-cos(ti), 0, sin(ti))); up = Vector((sin(ti), 0, cos(ti)))
    part('DoveTail', fan(tg, lambda u: (bk*cos(radians(-66+132*u))+Vector((0, 1, 0))*sin(radians(-66+132*u)), .195+.035*sin(pi*u)), 8, up, .0110, ZONES), root, tg)
    face_front(root); return root

dove = make_dove(); bpy.context.view_layer.update()
ch = dove.children_recursive; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]
print('SIZE', [(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), [o.name for o in ch])
if final:
    for o in S.objects: o.select_set(o == dove or o in ch)
    bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\paper_dove.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG')
dove.location.z = .10                                # it hovers
v = s_[s_.index('# ---- test views'):s_.index("for s_, n_ in ((1, 'L')")]; exec(v)
S.cycles.samples = 48; c.lens = 92; S.render.resolution_x = 900
dove.rotation_euler.z = radians(32); bpy.ops.wm.save_as_mainfile(filepath=HERE+r'\dove_only.blend')
for i, a in enumerate((32, -75, 160)):
    if 'only' in sys.argv and sys.argv[-1] != str(i): continue
    dove.rotation_euler.z = radians(a); S.render.filepath = HERE+rf'\dove_{i}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
