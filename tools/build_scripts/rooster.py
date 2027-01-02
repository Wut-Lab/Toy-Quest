# The Patchwork Rooster, the toy Dill gives you the blueprint of: a stuffed rooster sewn from colourful patches, with real feathers in all colours for a tail, standing on legs and toes made of sticks.
# blender -b --factory-startup --python rooster.py             -> four test pictures in the folder NC_OUT
# add "-- final" to also write assets\models\patchwork_rooster.glb (then slim_all.ps1). Neck with head (RoosterNeck, and the beak's lower half RoosterJaw on it), wings (RoosterWing_L, _R) and legs (RoosterLeg_L, _R) are parts of their own.
# Cloth and stitches come from bear.py.
import os, sys
src_ = open(r'C:\BlenderAndAI\tools\build_scripts\bear.py').read(); exec(src_[:src_.index("RUBBER = mat(")]); HERE = os.environ.get('NC_OUT', SP)
from mathutils.kdtree import KDTree
G = random.Random(12)

# ---- the cloths: one picture each, woven and printed
X_, Y_ = np.meshgrid(np.arange(N)/N, np.arange(N)/N)
def printed(name, col, col2=None, how=None, bump=None):
    k = np.clip(.5+.22*FELT, 0, 1)[..., None]; c = np.array(col)[None, None, :]*np.ones((N, N, 1)); d = np.array(col2 or col)[None, None, :]; n = 6
    if how == 'dots': u, v = (X_*n) % 1-.5, (Y_*n+.5*(np.floor(X_*n) % 2)) % 1-.5; m = (u*u+v*v < .055)
    elif how == 'stripes': m = (X_*9) % 1 < .36
    elif how == 'gingham': a, b = (X_*8) % 1 < .5, (Y_*8) % 1 < .5; m = .5*a+.5*b
    elif how == 'plaid': a, b = (X_*4) % 1, (Y_*4) % 1; m = .55*((a < .3) | ((a > .6) & (a < .66)))+.45*((b < .3) | ((b > .6) & (b < .66)))
    elif how == 'flowers':
        u, v = (X_*5) % 1-.5, (Y_*5+.5*(np.floor(X_*5) % 2)) % 1-.5; r, a = np.hypot(u, v), np.arctan2(v, u); m = (r < .15+.09*np.cos(5*a))*(r > .06)
    else: m = np.zeros((N, N))
    m = np.asarray(m, float)[..., None]; h = np.sin(2*pi*X_*34) if how == 'cord' else None
    rgb = (c*(1-m)+d*m)*(.80+.28*k)*(1+.03*noise(60, 60)[..., None])*(1 if h is None else (.86+.14*h)[..., None])
    im = image('Patch_'+name, rgb); q_ = mat('Patch_'+name, (1, 1, 1), 0, .95); t = q_.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
    a = t.nodes.new('ShaderNodeTexImage'); a.image = im; t.links.new(a.outputs[0], b.inputs['Base Color'])
    g = t.nodes.new('ShaderNodeTexImage'); g.image = N_FELT; q = t.nodes.new('ShaderNodeNormalMap'); t.links.new(g.outputs[0], q.inputs['Color']); t.links.new(q.outputs[0], b.inputs['Normal']); return q_
CREAMY = (.93, .86, .70)
CLOTH = [printed('RedDots', (.72, .07, .08), CREAMY, 'dots'), printed('MustardCord', (.86, .56, .10), None, 'cord'), printed('TealStripe', (.05, .42, .44), CREAMY, 'stripes'), printed('GreenPlaid', (.16, .44, .17), (.80, .74, .22), 'plaid'), printed('Blue', (.10, .25, .62)),
         printed('PurpleFlowers', (.36, .15, .50), (.95, .70, .78), 'flowers'), printed('Orange', (.88, .34, .07), None, 'cord'), printed('CreamStripe', CREAMY, (.15, .32, .66), 'stripes'), printed('PinkGingham', (.96, .80, .82), (.82, .20, .38), 'gingham')]
RED, GOLD, NATURAL = cloth('CombFelt', (.78, .05, .06), FELT, N_FELT, .28, .3), cloth('BeakFelt', (.93, .58, .10), FELT, N_FELT, .28, .3), mat('CreamThread', (.90, .84, .68), 0, .8)
BARK = wood('TwigBark', (.34, .22, .13), .62, .85, 0); CUT = wood('TwigCut', (.80, .62, .40), .3, .7, 0); TWINE = mat('Twine', (.66, .50, .28), 0, .9); AMBER = mat('AmberGlass', (.86, .36, .02), 0, .08, 0, 1)

# ---- patchwork: a closed shape is cut along straight seams into patches, each a little puffed up, with stitches across the seams
def loop_shape(rows, m=None, seg=52):                      # rows of rings -> a smooth closed bmesh
    o = obj('shape', rings(rows), CLOTH[0], 180); bm = bmesh.new(); bm.from_mesh(o.data); bpy.data.objects.remove(o); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); return bm
def patchwork(bm, n, puff=.0055, seed=1, stitch=.0165, avoid=()):
    q = random.Random(seed); bm.verts.ensure_lookup_table(); V_ = [v.co.copy() for v in bm.verts]; kd = KDTree(len(V_)); [kd.insert(v.co, v.index) for v in bm.verts]; kd.balance(); NR = [v.normal.copy() for v in bm.verts]
    def nrm(p): return sum((NR[i]/(d+1e-4) for _, i, d in kd.find_n(p, 4)), Vector()).normalized()
    P = [q.choice(V_)]
    while len(P) < n: c = q.sample(V_, min(len(V_), 90)); P.append(max(c, key=lambda v: min((v-s).length for s in P)))      # spread out, but not evenly
    cut = {(i, j): ((P[i]+P[j])/2, (P[j]-P[i]).normalized()) for i in range(n) for j in range(n) if i != j}; away = lambda i, j, p: (cut[i, j][0]-p).dot(cut[i, j][1])
    cells, used, out = [], {}, []
    for i in range(n):
        b = bm.copy()
        for j in range(n):
            if j != i: bmesh.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], dist=1e-6, plane_co=cut[i, j][0], plane_no=cut[i, j][1], clear_outer=True)
        near = [j for j in range(n) if j != i and any(away(i, j, v.co) < 1e-4 for v in b.verts)]
        for j in near:
            for off in (.0045, .0115): bmesh.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], dist=1e-5, plane_co=cut[i, j][0]-cut[i, j][1]*off, plane_no=cut[i, j][1])
        cells.append((b, near))
    for i, (b, near) in enumerate(cells):
        free = [k for k in range(len(CLOTH)) if k not in [used.get(j) for j in near]] or list(range(len(CLOTH))); few = {k: list(used.values()).count(k) for k in free}; least = min(few.values()); used[i] = q.choice([k for k in free if few[k] == least])
        for j in near:                                     # the stitches
            if j < i: continue
            line = [v.co.copy() for v in b.verts if abs(away(i, j, v.co)) < 2e-5]
            if len(line) < 2: continue
            nn = nrm(sum(line, Vector())/len(line)); u = nn.cross(cut[i, j][1]).normalized(); line.sort(key=lambda p: p.dot(u)); run = stitch*.5
            for a, c in zip(line, line[1:]):
                L = (c-a).length
                while run < L:
                    p = a.lerp(c, run/L); m = nrm(p); t = (cut[i, j][1]-m*cut[i, j][1].dot(m)).normalized(); t = (t+u*q.uniform(-.25, .25)).normalized(); w = .0075; run += stitch
                    if any((p-c_).length < r_ for c_, r_ in avoid): continue
                    out.append(tube(curve([p-t*w+m*(puff*.55), p-t*w*.5+m*(puff*.95), p+m*(puff*.80), p+t*w*.5+m*(puff*.95), p+t*w+m*(puff*.55)], 5), lambda t_: .00145, NATURAL, 5))
                run -= L
        for v in b.verts:
            d = min((away(i, j, v.co) for j in near), default=1); v.co = v.co+nrm(v.co)*(puff*(1-math.exp(-max(d, 0)/.0065))-.0022)
        out.append(uv(obj('patch', b, CLOTH[used[i]], 180), 'XYZ'[i % 3], False, CS))
    return out
def ring_x(x, z, r, wy=.93, n=52): return [Vector((x, r*wy*cos(2*pi*k/n), z+r*sin(2*pi*k/n))) for k in range(n)]
def through(rows, n):                                      # smooth steps between a few given rows of numbers
    A = curve([Vector(r[:3]) for r in rows], n); return A

# ---- a real feather: a thin shaft, and a vane of fine barbs that has split open here and there. Its colours are strips of one picture
HUES = [((.74, .06, .05), 0), ((.93, .36, .04), 0), ((.95, .70, .08), 1), ((.42, .66, .10), 0), ((.03, .40, .17), 0), ((.02, .50, .52), 1), ((.06, .24, .72), 0), ((.34, .12, .58), 0), ((.84, .14, .42), 0), ((.93, .90, .82), 2), ((.45, .19, .06), 1), ((.05, .12, .12), 3)]
def plumage():
    H, W = 768, 1024; rgb = np.zeros((H, W, 3)); rn = np.random.default_rng(5); n = len(HUES); h = H//n; x = np.arange(W)/W
    for k, (c, how) in enumerate(HUES):
        v = np.abs((np.arange(h)+.5)/h*2-1)[:, None]; along_ = x[None, :]-v*.12; f = np.cumsum(rn.normal(0, 1, W*2)); f = rn.normal(0, 1, W*2); i = np.clip(((along_+.2)*W).astype(int), 0, 2*W-1)
        barb = .45*f[i]+.75*np.sin(along_*2*pi*62)+.35*np.sin(along_*2*pi*23+k); base = np.array(c)[None, None, :]*np.ones((h, W, 1)); base = base*(1+.20*barb[..., None])*(1.12-.30*v[..., None])
        if how == 1: m = np.clip((x-.80)/.10, 0, 1)[None, :, None]; base = base*(1-m*.75)      # a dark tip
        if how == 2: m = ((along_*11) % 1 < .42)[..., None]; base = base*(1-m*.88)             # barred
        if how == 3: base = base+np.array([0, .16, .13])*np.clip(1-v*1.4, 0, 1)[..., None]     # a green sheen along the middle
        down = np.clip((.16-x)/.14, 0, 1)[None, :, None]; rgb[k*h:(k+1)*h] = base*(1-down*.75)+np.array([.80, .77, .70])*down*.75
    im = bpy.data.images.new('Plumage', W, H); im.pixels.foreach_set(np.dstack([np.clip(rgb, 0, 1), np.ones((H, W))]).astype(np.float32).ravel()); im.pack()
    m = mat('Feather', (1, 1, 1), 0, .55); t = m.node_tree; b = next(z for z in t.nodes if z.type == 'BSDF_PRINCIPLED'); a = t.nodes.new('ShaderNodeTexImage'); a.image = im; t.links.new(a.outputs[0], b.inputs['Base Color']); m.use_backface_culling = False; return m
PLUME = plumage(); SHAFT = mat('FeatherShaft', (.86, .80, .66), 0, .5)
def feather(P, w, k, side, rows=64):                       # P = its curve, w = half width, k = which colour, side = which way its broad face lies
    Q = curve([Vector(p) for p in P], rows); V_, F, U = [], [], []; q = random.Random(k*7+3); L = sum((b-a).length for a, b in zip(Q, Q[1:])); n = len(Q)-1; split = {s: q.sample(range(int(n*.35), int(n*.90)), 2) for s in (1, -1)}
    for s in (1, -1):
        k0 = len(V_)
        for i, p in enumerate(Q):
            t = i/n; T = (Q[min(i+1, n)]-Q[max(i-1, 0)]).normalized(); d = (Vector(side)-T*T.dot(Vector(side))).normalized(); nn = T.cross(d)
            wide = w*(.30+.70*min(1, t/.35))*(max(1e-3, 1-max(0, (t-.60)/.40)**2.2)**.5)*(1 if t > .07 else .12)*(1+.03*math.sin(i*.7+s)+.022*(-1)**i); gap = .62 if i in split[s] else 1
            for c in range(4):
                e = c/3; V_.append(p+d*s*wide*e*(gap if c == 3 else 1)+T*(wide*.62*e*e)+nn*(-.16*wide*e*e))      # barbs sweep forward and droop a little
                U.append((min(.995, t*.97+.015), (k+.5+s*.47*e)/len(HUES)))
        for i in range(n):
            for c in range(3): f = (k0+i*4+c, k0+(i+1)*4+c, k0+(i+1)*4+c+1, k0+i*4+c+1); F.append(f if s > 0 else f[::-1])
    me = bpy.data.meshes.new('vane'); me.from_pydata(V_, [], F); me.materials.append(PLUME); l = me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices: l[li].uv = U[me.loops[li].vertex_index]
    o = bpy.data.objects.new('vane', me); S.collection.objects.link(o); return [o, tube(Q[::2], lambda t: .0026*(1-.75*t), SHAFT, 5)]

def twig(P, r0, r1, n=14, seg=8, seed=0):                  # a stick: crooked, knobbly, with its bark on
    q = random.Random(seed); Q = curve([Vector(p) for p in P], n); Q = [Q[0]]+[p+Vector((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-.4, .4)))*r0*.16 for p in Q[1:-1]]+[Q[-1]]; k = [1+q.uniform(-.10, .14) for _ in range(99)]
    return tube(Q, lambda t: (r0+(r1-r0)*t)*k[int(t*n)], BARK, seg)
def wrap(c, d, r, turns=4, h=.016):                        # twine wound round a joint
    M = T3(Vector(c)) @ along(Vector(d).normalized()); return tube([M @ Vector((r*cos(2*pi*k/9), r*math.sin(2*pi*k/9), h*(k/(9*turns)-.5))) for k in range(9*turns+1)], lambda t: .0024, TWINE, 5)
def leaf(L, w, m, th=.0035):                               # a pointed tongue of felt, along -Z
    return prism([(0, .006), (w*.7, 0), (w, -L*.45), (w*.55, -L*.80), (0, -L), (-w*.55, -L*.80), (-w, -L*.45), (-w*.7, 0)], -th, th, m, .0022)
def glass_eye(c, d, r):                                    # an old-fashioned toy's eye: a dome of amber glass, a round black pupil, a spot of light
    M = T3(Vector(c)) @ along(Vector(d).normalized()); cap = lambda R, a, m: lathe('eye', [(max(1e-4, R*math.sin(a*q/9)), R*cos(a*q/9)) for q in range(10)], m, 26, angle=180)
    g = [cap(r, pi/2, AMBER), cap(r*1.035, .62, BUTTON), xform(cap(r*.24, pi/2, GLINT), T3((0, 0, r*.94)))]; g[2] = xform(g[2], R3(.42, 4, 'X') @ R3(.20, 4, 'Y')); return [xform(xform(o, Matrix.Diagonal((1, 1, .62, 1))), M) for o in g]

UP = .038                                                  # how much longer the sticks are than they were drawn
def make_rooster():
    root = empty('PatchworkRooster')
    # ---- the body: a full chest, and a back that rises towards the tail
    A = [(.158, .292, .008), (.150, .290, .046), (.118, .276, .092), (.055, .262, .124), (-.020, .264, .128), (-.090, .286, .108), (-.145, .316, .076), (-.182, .338, .046), (-.194, .344, .008)]
    bm = loop_shape([ring_x(*p) for p in curve([Vector(a) for a in A], 40)]); b = patchwork(bm, 24, seed=4)
    # ---- the tail: twelve real feathers, no two alike, sewn in under a band of felt
    order = [6, 1, 4, 8, 2, 11, 0, 5, 9, 7, 3, 10]
    for i, k in enumerate(order):
        u = i/11; e = radians(96-80*u); s = (-1)**i*(.35+.65*((i*5) % 4)/3); L = (.35, .31, .36, .32)[i % 4]*(1-.20*u); d = Vector((-cos(e), s*.20, math.sin(e))); p0 = Vector((-.165-.012*math.sin(pi*u), s*.018, .372-.060*u)); back = Vector((-1, s*.16, 0)); fall = Vector((0, 0, -1))
        P = [p0, p0+d*L*.34, p0+d*L*.66+back*L*.11, p0+d*L*.86+back*L*.32+fall*L*.03, p0+d*L*.90+back*L*.50+fall*L*.20]; b += feather(P, .0215+.004*(i % 3), k, (.25*s, .10+.5*s, 1) if e < .5 else (1, .9*s, .5))
    b += [xform(leaf(.050, .017, (RED, GOLD)[i % 2]), T3((-.158, 0, .335)) @ R3(.42, 4, 'Y') @ R3(2*pi*i/9, 4, 'X') @ T3((-.006, 0, -.052)) @ R3(-1.05, 4, 'Y') @ R3(pi/2, 4, 'Z')) for i in range(9)]      # felt tongues where the tail begins
    part('RoosterBody', b, root, (0, 0, .25))
    # ---- legs: a stuffed thigh, then sticks: shank, three toes in front, one behind, and a spur, bound with twine
    for s, n in ((1, 'L'), (-1, 'R')):
        y = s*.062; rows = [ring for ring in ([Vector((.004+.012*(1-t)+r*cos(2*pi*k/30), y+r*.86*math.sin(2*pi*k/30), .232+UP-.100*t)) for k in range(30)] for t, r in ((0, .008), (.06, .036), (.25, .058), (.5, .056), (.75, .040), (.93, .024), (1, .006)))]
        g = patchwork(loop_shape(rows), 5, .004, 20+s, .0145); k_ = Vector((-.004, y*1.02, .136+UP)); f_ = Vector((.006, y*1.06, .016)); g += [twig([k_+Vector((.006, 0, .020)), k_.lerp(f_, .5)+Vector((-.007, s*.003, 0)), f_], .0108, .0092, seed=3+s), wrap(k_+Vector((0, 0, -.010)), (0, 0, 1), .0118, 4), wrap(f_+Vector((0, 0, .010)), (-.05, 0, 1), .0116, 3, .012)]
        for j, (a, L) in enumerate(((.0, .092), (.62, .078), (-.62, .078), (pi+.15*s, .050))):      # toes, pointed like claws
            d = Vector((cos(a), math.sin(a), 0)); g += [twig([f_, f_+d*L*.42+Vector((0, 0, .004)), f_+d*L*.80-Vector((0, 0, .004)), f_+d*L-Vector((0, 0, .0135))], .0086, .0032, 9, 7, 10*j+s)]
            if j < 3: p = f_+d*L*.50+Vector((0, 0, .002)); g.append(xform(sphere((0, 0, 0), .0092, BARK, .9, 6), T3(p)))      # a knot for a knuckle
        p = k_.lerp(f_, .62); g += [twig([p, p+Vector((-.016, 0, .002)), p+Vector((-.028, 0, .010))], .0062, .0022, 5, 6, 5), xform(rod((0, 0, 0), .0058, .003, CUT, 'Z', .0005, 9), T3(k_.lerp(f_, .38)+Vector((.002, s*.0125, 0))) @ R3(-s*1.25, 4, 'X'))]
        part('RoosterLeg_'+n, g, root, (0, y, .205+UP))
    # ---- wings: flat and stuffed, patched as well, with felt fingers at the back
    for s, n in ((1, 'L'), (-1, 'R')):
        B = curve([Vector(a) for a in ((.080, .292, .006), (.070, .290, .034), (.030, .280, .060), (-.020, .276, .062), (-.065, .280, .046), (-.092, .287, .026), (-.100, .290, .005))], 20); rows = []
        for p in B: x, z, r = p; rows.append([Vector((x, s*(.124-.25*max(0, -x-.02)+.028*(r/.062)*cos(2*pi*k/32)), z+r*math.sin(2*pi*k/32))) for k in range(32)])
        g = patchwork(loop_shape(rows), 6, .004, 31+2*s, .0150)
        for j, (z, L, m) in enumerate(((.303, .070, CLOTH[4]), (.283, .082, CLOTH[6]), (.262, .070, CLOTH[3]))): g.append(xform(leaf(L, .0165, m, .0042), T3((-.058, s*(.117+.004*j), z)) @ R3(s*.16, 4, 'Z') @ R3(pi/2+.10*(j-1)+.10, 4, 'Y')))
        part('RoosterWing_'+n, g, root, (.062, s*.112, .305))
    # ---- neck and head, with a collar of felt tongues, a comb, wattles, a beak that opens, and glass eyes
    C = [(.068, .285, .010), (.072, .295, .070), (.085, .325, .091), (.105, .370, .078), (.125, .415, .064), (.140, .452, .060), (.150, .486, .063), (.153, .518, .054), (.153, .540, .030), (.153, .546, .006)]
    rows = [[Vector((x+r*cos(2*pi*k/44), r*.92*math.sin(2*pi*k/44), z-.30*r*cos(2*pi*k/44)*(z < .44))) for k in range(44)] for x, z, r in curve([Vector(a) for a in C], 30)]; EY = [Vector((.172, s*.052, .492)) for s in (1, -1)]
    h = patchwork(loop_shape(rows), 15, .0045, 8, .0155, [(e, .022) for e in EY])
    for row, (z, x, r, L, cnt) in enumerate(((.345, .094, .083, .066, 14), (.392, .113, .070, .056, 12))):
        for i in range(cnt):
            a = 2*pi*(i+.5*row)/cnt; c = CLOTH[(i*4+row*5+(i == cnt-1)) % 9]; h.append(xform(leaf(L, .0195, c), T3((x+r*cos(a), r*.92*math.sin(a), z-.30*r*cos(a))) @ R3(a-pi/2, 4, 'Z') @ R3(.48, 4, 'X')))
    comb = [(-.062, .500), (-.070, .532), (-.050, .536), (-.044, .575), (-.022, .556), (-.004, .602), (.018, .562), (.040, .588), (.046, .548), (.064, .540), (.056, .515), (.0, .520)]
    h.append(xform(prism([(x+.150, z) for x, z in comb], -.0095, .0095, RED, .006), T3((0, 0, .006)))); h += [thread([(.150+x, s*.0098, z), (.150+x, s*.0098, z+.011)], .0015, 4) for s in (1, -1) for x, z in ((-.045, .545), (-.025, .548), (-.004, .556), (.018, .552), (.038, .548))]
    for s in (1, -1):
        h += [egg((.206, s*.013, .433), (.011, .0095, .027), RED, n=12, seg=20)]; d = (.38, s, .10); c = EY[0 if s > 0 else 1]; h += [xform(lathe('patch', [(1e-4, .003), (.0215, .003), (.0235, 0), (1e-4, 0)], RED, 24, angle=50), T3(c+Vector((.0005, s*.0035, 0))) @ along(Vector(d).normalized()))]+glass_eye(c+Vector((.0008, s*.0058, 0)), d, .0158)
    def beak(top):                                         # half a stuffed cone
        rows = [(.196, .030, .024), (.216, .025, .0205), (.238, .015, .013), (.254, .005, .004)]; t_ = 1 if top else -1
        return uv(obj('beak', rings([[Vector((x+(.006 if top else -.010)*(i/3), w*cos(a), .481+t_*(hh*(1 if top else .62)*max(0, math.sin(a)) if math.sin(a) > 0 else 0)-(.012*(i/3)**2 if top else .006*(i/3)))) for a in [2*pi*k/20 for k in range(20)]] for i, (x, w, hh) in enumerate(rows)]), GOLD, 50), 'X', False, CS)
    jaw = beak(False); h.append(beak(True)); h += [sphere((.222, s*.0165, .494), .0030, BUTTON, .7, 6) for s in (1, -1)]
    for o in root.children:                                # everything above the legs moves up with them
        if 'Leg' not in o.name: o.location.z += UP
    neck = part('RoosterNeck', h, root, (.060, 0, .315)); neck.location.z += UP; part('RoosterJaw', [jaw], root, (.198, 0, .480)).location.z += UP; face_front(root)
    j = bpy.data.objects['RoosterJaw']; bpy.context.view_layer.update(); j.location = j.location-neck.location; j.parent = neck; return root
toy, NAME = make_rooster(), 'patchwork_rooster'; exec(open(SP+r'\toy_views.py').read())
