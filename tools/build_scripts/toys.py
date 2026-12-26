import sys, os
SP = os.path.dirname(os.path.abspath(__file__))
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])   # shared materials + mesh helpers
import numpy as np, random
OUT = r"C:\BlenderAndAI"; random.seed(4)
R3 = Matrix.Rotation; T3 = Matrix.Translation

# ------------------------------------------------ painted-wood textures (tileable, grain along U)
N = 512; rng = np.random.default_rng(7)
def noise(su, sv):                                  # periodic smooth noise; su/sv = feature size along/across the grain
    f = np.fft.fftfreq(N)[:, None]; g = np.fft.fftfreq(N)[None, :]
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N)))*np.exp(-2*(pi**2)*((f*sv)**2+(g*su)**2))).real
    return a/a.std()
V = (np.arange(N)/N)[:, None]
ringsv = .5+.5*np.sin(2*pi*(7*V+.55*noise(110, 45)))
grain = np.clip(.55*ringsv**3+.22*(.5+.35*noise(60, 1.6))+.16*np.clip(noise(26, .9)-.9, 0, 2), 0, 1)
def wood(name, col, depth, rough=.42, coat=.25):
    c = np.array(col)[None, None, :]; k = grain[..., None]
    rgb = np.clip(c*(1-depth*k)*(1+.03*noise(90, 60)[..., None])+c*np.array([.05, .0, -.04])*(1-k), 0, 1)
    im = bpy.data.images.new('Wood_'+name, N, N); im.pixels.foreach_set(np.dstack([rgb, np.ones((N, N))]).astype(np.float32).ravel()); im.pack()
    m = mat('Wood_'+name, (1, 1, 1), 0, rough, 0, coat); t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = im; n.location = (-400, 200)
    t.links.new(n.outputs[0], next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); return m
PINE = wood('Pine', (.86, .66, .42), .42, .5, .1); RED = wood('Red', (.76, .10, .09), .30); GREEN = wood('Green', (.10, .44, .20), .34)
BLUE = wood('Blue', (.12, .33, .66), .32); YEL = wood('Yellow', (.95, .70, .14), .24); DARK = wood('Charcoal', (.17, .17, .19), .35)
GREY = wood('Grey', (.43, .43, .48), .34); PINK = wood('Pink', (.90, .55, .55), .22); CREAM = wood('Cream', (.95, .91, .80), .14)

def uv(o, axis='X', cyl=False, size=.34):
    me = o.data; L = me.uv_layers.new(name='UVMap').data; du, dv = random.random(), random.random(); A = 'XYZ'.index(axis)
    rm = max((v.co.xy.length for v in me.vertices), default=1); rep = max(1, round(2*pi*rm/size))
    for p in me.polygons:
        n = [abs(x) for x in p.normal]; d = n.index(max(n))
        if cyl and n[2] < .9:
            c = p.center; a0 = math.atan2(c.y, c.x)
            for i in p.loop_indices:
                q = me.vertices[me.loops[i].vertex_index].co; a = math.atan2(q.y, q.x) if q.xy.length > 1e-3 else a0
                a = a0+(a-a0+pi) % (2*pi)-pi; L[i].uv = (q.z/size+du, a/(2*pi)*rep+dv)
        else:
            ax = [k for k in range(3) if k != d]
            if A in ax: ax.remove(A); ax = [A]+ax
            for i in p.loop_indices:
                q = me.vertices[me.loops[i].vertex_index].co; L[i].uv = (q[ax[0]]/size+du, q[ax[1]]/size+dv)
    return o
def bev(bm, w, seg=3): bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=w, segments=seg, affect='EDGES', profile=.5); return bm
def box(c, s, m, b=.008, axis=None, M=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))
    o = uv(obj('box', bev(bm, b), m, 40), axis or 'XYZ'[list(s).index(max(s))]); return xform(o, T3(c) @ (M or Matrix()))
def prism(pts, y0, y1, m, b=.006, axis='X'):        # outline in XZ, extruded along Y
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in r['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.y = y1
    return uv(obj('prism', bev(bm, b) if b else bm, m, 40), axis)
TO = {'X': R3(pi/2, 4, 'Y'), 'Y': R3(pi/2, 4, 'X'), 'Z': Matrix()}
def rod(c, r, l, m, to='Z', b=.005, seg=40, grain='cyl'):
    """turned dowel, centred on c"""
    b = min(b, l*.45, r*.45); h = l/2
    p = [(1e-4, -h), (r-b, -h), (r-.3*b, -h+.3*b), (r, -h+b), (r, h-b), (r-.3*b, h-.3*b), (r-b, h), (1e-4, h)]
    o = uv(lathe('rod', p, m, seg), 'X' if grain != 'cyl' else 'Z', grain == 'cyl'); return xform(o, T3(c) @ TO[to])
def sphere(c, r, m, squash=1, n=16): return xform(uv(lathe('ball', ball(r, 0, n, squash), m, 32), 'Z', True), T3(c))
def tube(pts, rad, m, seg=16):
    P = [Vector(p) for p in pts]; rs = []; up = None
    for i, p in enumerate(P):
        t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized()
        if up is None: up = t.orthogonal().normalized()
        up = (up-t*up.dot(t)).normalized(); s = t.cross(up); r = rad(i/(len(P)-1))
        rs.append([p+up*r*cos(2*pi*k/seg)+s*r*sin(2*pi*k/seg) for k in range(seg)])
    return uv(obj('tube', rings(rs), m, 60), 'X')
def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .03; e.location = loc; e.parent = parent; S.collection.objects.link(e); return e
def part(name, os_, parent, pivot=(0, 0, 0)):
    """join pieces into one object whose origin sits at pivot (so it can spin / swing there)"""
    o = join(name, os_) if len(os_) > 1 else os_[0]; o.name = o.data.name = name
    o.data.transform(T3(-Vector(pivot))); o.location = pivot; o.parent = parent; return o
def face_front(root):                                # built facing +X; the nutcrackers face -Y
    M = R3(-pi/2, 4, 'Z')
    for o in root.children_recursive:
        o.location = M @ o.location
        if o.data: o.data.transform(M)

# ------------------------------------------------ 1. CANDY CANE STAFF (hand = origin)
WHITE = mat('SugarWhite', (.86, .84, .79), 0, .16, 0, .6)
STRIPE = {'Green': mat('CaneStripe_Green', (.004, .24, .05), 0, .12, .04, 1), 'Red': mat('CaneStripe_Red', (.50, .006, .012), 0, .12, .04, 1),
          'Blue': mat('CaneStripe_Blue', (.006, .06, .52), 0, .12, .04, 1)}
def make_cane():
    root = empty('CandyCane'); r0 = .021; H = .092; zt = .45; z0 = -.30; n = 48; path = []
    for k in range(76): path.append((Vector((0, 0, z0+(zt-z0)*k/75)), Vector((1, 0, 0))))
    for k in range(1, 53):
        a = radians(205)*k/52; path.append((Vector((H-H*cos(a), 0, zt+H*sin(a))), Vector((cos(a), 0, -sin(a)))))
    s = 0; rs = []
    for i, (p, u) in enumerate(path):
        if i: s += (p-path[i-1][0]).length
        rs.append((p, u, s))
    p, u, s = rs[-1]; t = Vector((u.z, 0, -u.x))*-1       # rounded sugar tip
    t = (path[-1][0]-path[-2][0]).normalized()
    R = [(p, u, s, r0) for p, u, s in rs]+[(p+t*r0*.8*sin(a), u, s+r0*.8*sin(a), max(r0*cos(a), 2e-4)) for a in [pi/2*j/8 for j in range(1, 9)]]
    pts = [[p+(u*cos(b)+Vector((0, 1, 0))*sin(b))*r for b in [2*pi*(k/n+s/.20) for k in range(n)]] for p, u, s, r in R]
    col = lambda k: (k % 24) < 10 or 16 <= (k % 24) < 18
    out = []
    for name, want, m in (('CaneStripes', True, STRIPE['Green']), ('CaneWhite', False, WHITE)):
        bm = bmesh.new(); vs = [[bm.verts.new(q) for q in ring] for ring in pts]
        for a, b in zip(vs, vs[1:]):
            for k in range(n):
                if col(k) == want: bm.faces.new((a[k], a[(k+1) % n], b[(k+1) % n], b[k]))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        o = obj(name, bm, m, 180); part(name, [o], root)
    # consistent outward normals (open surfaces can come out flipped)
    for o in root.children:
        f = o.data.polygons[0]; c = f.center
        if (c.x*f.normal.x+c.y*f.normal.y) < 0: o.data.flip_normals()
    g = []
    for z in (-.088, .088): g.append(lathe('Ring', [(.018, z-.010), (.025, z-.008), (.0285, z), (.025, z+.008), (.018, z+.010)], GOLD))
    g.append(lathe('Foot', [(.018, -.285), (.026, -.288), (.028, -.296), (.026, -.304), (.023, -.312), (.024, -.324), (.018, -.336), (1e-4, -.341)], GOLD, 40))
    g.append(lathe('BowBand', [(.020, .402), (.0245, .404), (.0245, .428), (.020, .430)], GOLD))
    # ribbon bow on the front, with a jingle bell
    for sx in (1, -1):
        L = []
        for k in range(41):
            t = pi*k/40; w = .008+.021*sin(t)**.8 if 0 < k < 40 else .008; x = sx*.088*sin(t); y = -.030+.026*sin(2*t)
            z = .415+.18*abs(x); L.append((Vector((x, y, z)), w))
        q = []
        for i, (p, w) in enumerate(L):
            d = (L[min(i+1, 40)][0]-L[max(i-1, 0)][0]).normalized(); nn = d.cross(Vector((0, 0, 1))).normalized()*.0013
            q.append([p+nn+Vector((0, 0, w)), p+nn-Vector((0, 0, w)), p-nn-Vector((0, 0, w)), p-nn+Vector((0, 0, w))])
        g.append(obj('Loop', rings(q), GOLD, 50)); q = []
        for k in range(17):
            t = k/16; c = Vector((sx*(.004+.050*t), -.032-.007*sin(t*5), .408-.105*t)); d = Vector((cos(.45), 0, sx*sin(.45))); w = .007+.010*t; cut = Vector((0, 0, .012 if k == 16 else 0))
            q.append([c-d*w, c-d*0+cut, c+d*w, c+d*w+Vector((0, .0022, 0)), c+Vector((0, .0022, 0))+cut, c-d*w+Vector((0, .0022, 0))])
        g.append(obj('Tail', rings(q), GOLD, 50))
    g.append(xform(lathe('Knot', ball(.0165, 0, 12, .8), GOLD, 20), T3((0, -.034, .415))))
    b = [lathe('Bell', [(1e-4, .024), (.010, .0225), (.018, .016), (.0225, .006), (.0225, .002), (.0245, .0015), (.0245, -.0015), (.0225, -.002), (.0225, -.006), (.018, -.016), (.010, -.0225), (1e-4, -.024)], GOLD, 32)]
    b.append(xform(box((0, 0, 0), (.004, .036, .012), BLACK, .0015), T3((0, -.004, -.0165))))
    b.append(xform(lathe('Loop', [(.004, .022), (.004, .046)], GOLD, 12), Matrix()))
    for o in b: xform(o, T3((0, -.046, .358)))
    part('CaneBell', b, root, (0, -.040, .404)); part('CaneGold', g, root)
    core = lathe('Core', [(.0220, -.080), (.0230, -.076), (.0230, .076), (.0220, .080)], LEATHER, 32)
    part('CaneWrap', [core, helix('Wrap', .0225, -.071, .071, 8, .0172, .0042, LEATHER)], root); return root

# ------------------------------------------------ 2. TOY TRAIN (built facing +X)
W = .118                                             # wheel plane
def axle(name, x, r, m, parent):
    p = [rod((x, 0, r), .012, 2*W, PINE, 'Y')]
    for s in (1, -1):
        p.append(rod((x, s*W, r), r, .034, m, 'Y', .007, 48, 'flat')); p.append(rod((x, s*(W+.017), r), r*.62, .010, PINE, 'Y', .004, 40, 'flat'))
        p.append(rod((x, s*(W+.024), r), .015, .016, YEL, 'Y', .005, 24))
        for k in range(4): p.append(rod((x+r*.40*cos(pi/2*k+.785), s*(W+.0215), r+r*.40*sin(pi/2*k+.785)), r*.11, .004, DARK, 'Y', .001, 16))
    return part(name, p, parent, (x, 0, r))
def star(c, R, th, m):                               # flat star facing +X
    o = prism([((R if k % 2 == 0 else R*.45)*sin(pi*k/5), (R if k % 2 == 0 else R*.45)*cos(pi*k/5)) for k in range(10)], -th/2, th/2, m, .0025)
    return xform(o, T3(c) @ R3(pi/2, 4, 'Z'))
def coupling(x0, x1): return [box(((x0+x1)/2, 0, .098), (abs(x1-x0), .034, .016), PINE, .006), rod((x0+.018, 0, .110), .0095, .030, RED), rod((x1-.018, 0, .110), .0095, .030, RED)]
def make_train():
    root = empty('ToyTrain'); e = empty('Engine', root); z = .125
    b = [box((0, 0, z-.022), (.54, .19, .044), PINE)]
    b += [rod((.095, 0, z+.092), .088, .30, GREEN, 'X', .008, 56)]
    for x in (0, .19): b.append(rod((x, 0, z+.092), .0915, .020, YEL, 'X', .004, 56))
    b += [rod((.258, 0, z+.092), .078, .030, DARK, 'X', .008, 48, 'flat'), star((.276, 0, z+.092), .046, .014, YEL)]
    b += [box((.10, 0, z+.010), (.28, .11, .03), RED, .005)]
    b += [rod((.185, 0, z+.215), .027, .10, RED, 'Z', .004), rod((.185, 0, z+.275), .041, .032, DARK, 'Z', .009), sphere((.085, 0, z+.176), .036, YEL), rod((.02, 0, z+.198), .012, .05, PINE), sphere((.02, 0, z+.226), .017, RED)]
    # cab: block, four posts, roof
    b += [box((-.165, 0, z+.078), (.17, .19, .156), RED, .010, 'Z')]
    for x in (-.235, -.095):
        for y in (-.080, .080): b.append(box((x, y, z+.205), (.028, .028, .11), PINE, .004))
    q = [(.128*sin(a), .262+z-.10+.10*cos(a)*1.0) for a in [radians(-62+124*k/14) for k in range(15)]]
    roof = prism([(x, zz) for x, zz in q]+[(q[-1][0], q[-1][1]-.022), (q[0][0], q[0][1]-.022)], -.12, .12, BLUE, .006, 'Y')
    lo = min(v.co.z for v in roof.data.vertices); xform(roof, T3((-.165, 0, z+.252-lo))); b.append(roof)
    # cow-catcher wedge
    b.append(prism([(.262, .030), (.345, .030), (.262, z+.005)], -.085, .085, RED, .006, 'Y'))
    part('EngineBody', b, e); axle('EngineWheels_Back', -.165, .090, RED, e); axle('EngineWheels_Mid', .045, .062, RED, e); axle('EngineWheels_Front', .195, .062, RED, e)
    # wagon with loose blocks
    c = empty('Wagon', root, (-.53, 0, 0)); zf = z
    b = [box((0, 0, z-.022), (.40, .19, .044), PINE)]+coupling(.18, .285)
    for y in (-.086, .086): b.append(box((0, y, zf+.040), (.38, .018, .080), BLUE, .005))
    for x in (-.182, .182): b.append(box((x, 0, zf+.040), (.018, .154, .080), BLUE, .005))
    for x in (-.182, .182):
        for y in (-.086, .086): b.append(box((x, y, zf+.048), (.026, .026, .100), YEL, .005))
    part('WagonBody', b, c); L = zf+.002
    k = [box((-.105, .015, L+.055), (.108, .108, .108), RED, .009, 'X', R3(.12, 4, 'Z')), rod((.020, -.030, L+.060), .042, .120, YEL), rod((.110, .025, L+.048), .046, .096, GREEN), sphere((.110, .025, L+.096+.040), .042, RED), box((.022, .045, L+.03), (.06, .05, .06), PINE)]
    arch = prism([(-.055, 0), (.055, 0), (0, .078)], -.035, .035, GREEN, .006); k.append(xform(arch, T3((-.105, .015, L+.110)) @ R3(.12, 4, 'Z')))
    part('WagonBlocks', k, c, (0, 0, L)); axle('WagonWheels_Back', -.115, .062, YEL, c); axle('WagonWheels_Front', .115, .062, YEL, c)
    # caboose
    c = empty('Caboose', root, (-1.0, 0, 0))
    b = [box((0, 0, z-.022), (.40, .19, .044), PINE)]+coupling(.18, .255)
    b += [box((0, 0, z+.075), (.29, .165, .150), GREEN, .010), box((0, 0, z+.163), (.36, .20, .026), RED, .009), box((0, 0, z+.205), (.13, .12, .062), YEL, .008), box((0, 0, z+.246), (.175, .155, .022), RED, .008)]
    for y in (-1, 1):
        for x in (-.082, 0, .082): b += [box((x, y*.083, z+.092), (.056, .010, .060), CREAM, .004), box((x, y*.0855, z+.092), (.040, .010, .044), DARK, .003)]
    for x in (-.182,):
        for y in (-.080, .080): b.append(rod((x, y, z+.075), .008, .150, PINE))
        b.append(box((x, 0, z+.060), (.014, .165, .014), RED, .004))
    b.append(rod((-.10, .045, z+.200), .014, .07, DARK)); part('CabooseBody', b, c)
    axle('CabooseWheels_Back', -.115, .062, BLUE, c); axle('CabooseWheels_Front', .115, .062, BLUE, c)
    face_front(root); return root

# ------------------------------------------------ 3. WIND-UP MOUSE (built facing +X)
def make_mouse():
    root = empty('WindupMouse'); cz = .185
    EYE = mat('MouseEyeGlow', (.75, .004, .002), 0, .15, .5, 1)
    prof = [(-.245, 0), (-.238, .045), (-.215, .088), (-.17, .128), (-.11, .152), (-.05, .160), (.01, .155), (.07, .140), (.13, .116), (.19, .086), (.24, .060), (.275, .040), (.292, .022), (.297, 0)]
    xs = np.array([p[0] for p in prof]); rs_ = np.array([p[1] for p in prof])
    def Rr(x):                                       # Catmull-Rom through the profile
        i = int(np.clip(np.searchsorted(xs, x)-1, 0, len(xs)-2)); t = (x-xs[i])/(xs[i+1]-xs[i]); g = lambda j: rs_[int(np.clip(j, 0, len(xs)-1))]
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2); return max(1e-4, .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    drop = lambda x: -.045*max(0, x/.3)**1.5         # nose dips a little
    def on(x, a, off=0): r = Rr(x)+off; return Vector((x, r*sin(a), cz+drop(x)+r*cos(a)))   # a = angle from the top, + = his left
    xx = [-.245+.542*(.5-.5*cos(pi*k/56)) for k in range(57)]
    hull = lathe('hull', [(Rr(x), x) for x in xx], GREY, 64, 0, 0, 40); uv(hull, 'Z', True)
    hull.data.transform(Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1))))
    for v in hull.data.vertices: v.co.z = max(v.co.z+cz+drop(v.co.x), .062)
    b = [hull, box((-.03, 0, .056), (.36, .16, .030), RED)]
    b.append(sphere(on(.297, 0)+Vector((.008, 0, .004)), .030, RED))
    # face: eyes, brows, teeth, whiskers
    for s in (1, -1):
        p = on(.165, s*.62, -.010); d = Vector((.62, s*.50, .42)).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        b.append(xform(uv(lathe('white', ball(.041, 0, 16, .75), CREAM, 32)), T3(p) @ q))
        look = (d+Vector((.55, -s*.40, -.18))).normalized(); q2 = look.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        b.append(xform(uv(lathe('pupil', ball(.020, 0, 12, .5), EYE, 24)), T3(p+look*.0315) @ q2))
        a, c = p+Vector((.036, -s*.022, .014)), p+Vector((.004, s*.034, .042)); m = (a+c)/2; ax = (c-a).normalized(); up = Vector((.5, 0, 1)); up = (up-ax*up.dot(ax)).normalized()
        M = Matrix((ax, up.cross(ax), up)).transposed().to_4x4(); b.append(box(m, ((c-a).length+.022, .030, .018), DARK, .006, 'X', M))
        for k in range(3):
            p0 = on(.250, s*1.75, -.006)+Vector((0, 0, .012*(1-k))); p1 = p0+Vector((-.045+.02*k, s*.120, .038*(1-k))); b.append(tube([p0.lerp(p1, t/6)+Vector((0, 0, -.012*(t/6)**2)) for t in range(7)], lambda t: .0028*(1-.6*t), DARK, 8))
        b.append(box((.245, s*.0135, cz+drop(.245)-.066), (.013, .024, .046), CREAM, .004))
    part('MouseBody', b, root)
    for s, n in ((1, 'L'), (-1, 'R')):               # big round ears, pivot at the skull
        base = on(.045, s*.62, -.012); M = T3(base) @ R3(-s*.45, 4, 'X') @ R3(s*.35, 4, 'Z') @ R3(-.18, 4, 'Y')
        e = [rod((0, 0, .080), .088, .026, GREY, 'X', .009, 48, 'flat'), rod((.011, 0, .080), .062, .012, PINK, 'X', .004, 40, 'flat')]
        for o in e: xform(o, M)
        part('MouseEar_'+n, e, root, base)
    # wind-up key in his back (spins about its shaft)
    K = T3(on(-.135, 0, -.01)) @ R3(-.30, 4, 'Y')
    k = [lathe('shaft', [(.0105, 0), (.0105, .10)], GOLD, 20), lathe('col', [(.012, .010), (.028, .012), (.030, .018), (.028, .024), (.012, .028)], GOLD, 32), xform(lathe('hub', ball(.022, 0, 12), GOLD, 24), T3((0, 0, .105)))]
    for s in (1, -1):
        ring = [Vector((0, s*.062+.046*cos(a), .118+.040*sin(a))) for a in [2*pi*j/40 for j in range(41)]]
        k.append(tube(ring, lambda t: .0125, GOLD, 14))
    for o in k: xform(o, K)
    kp = part('MouseKey', k, root); kp.data.transform(K.inverted()); kp.matrix_local = K
    # little crooked crown
    n = 48; C = T3(on(.045, 0, -.010)) @ R3(.20, 4, 'X') @ R3(.10, 4, 'Y'); top = lambda k: .034+.034*(1-abs(((k % 8)/4)-1)); rad = lambda z: .046+z*.22
    ring = lambda r, z: [(r(k)*cos(2*pi*k/n), r(k)*sin(2*pi*k/n), z(k)) for k in range(n)]
    c = [obj('Crown', rings([ring(lambda k: .043, lambda k: 0), ring(lambda k: .049, lambda k: 0), ring(lambda k: .051, lambda k: .012), ring(lambda k: rad(.014)+.002, lambda k: .014), ring(lambda k: rad(top(k))+.002, top), ring(lambda k: rad(top(k))-.002, top), ring(lambda k: .043, lambda k: .014)]), GOLD, 30)]
    for k in range(6):
        a = 2*pi*(k*8+4)/n; c.append(xform(lathe('b', ball(.0085, 0, 8), GOLD, 14), T3((rad(.07)*cos(a), rad(.07)*sin(a), .070))))
        c.append(xform(lathe('j', ball(.006, 0, 8), EYE if k % 2 else GOLD, 12), T3((.050*cos(a), .050*sin(a), .020))))
    for o in c: xform(o, C)
    part('MouseCrown', c, root, C.translation)
    t0 = Vector((-.232, 0, .165)); pts = [t0+Vector((-.20*t-.03*sin(3*t), .055*sin(5.2*t), -.045*sin(pi*min(1, t*1.6))+.20*t**2.4)) for t in [j/40 for j in range(41)]]
    part('MouseTail', [tube(pts, lambda t: .015*(1-.55*t), PINK), sphere(pts[-1], .013, RED)], root, t0)
    for n, x in (('Back', -.135), ('Front', .085)):
        p = [rod((x, 0, .055), .010, .20, PINE, 'Y')]
        for s in (1, -1): p += [rod((x, s*.102, .055), .055, .032, RED, 'Y', .007, 40, 'flat'), rod((x, s*.119, .055), .032, .008, PINE, 'Y', .003, 32, 'flat'), rod((x, s*.124, .055), .012, .012, YEL, 'Y', .004, 20)]
        part('MouseWheels_'+n, p, root, (x, 0, .055))
    M = R3(-pi/2, 4, 'Z'); km = kp.matrix_local.copy(); face_front(root); kp.data.transform(M.inverted()); kp.matrix_local = M @ km
    return root

cane, train, mouse = make_cane(), make_train(), make_mouse(); bpy.context.view_layer.update()
for r, f in ((cane, 'candy_cane'), (train, 'toy_train'), (mouse, 'windup_mouse')):
    ch = [o for o in r.children_recursive if o.data]; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]
    print('SIZE', r.name, [(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), 'parts', len(ch))
    if final:
        for o in S.objects: o.select_set(o == r or o in r.children_recursive)
        bpy.ops.export_scene.gltf(filepath=OUT+rf'\assets\models\{f}.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG')

# ------------------------------------------------ show scene
X = {'cane': -2.3, 'train': 0, 'mouse': 2.2}
for n in ('Red', 'Blue'):
    e = empty('CandyCane_'+n)
    for c in cane.children:
        d = c.copy(); S.collection.objects.link(d); d.parent = e
        if c.name.startswith('CaneStripes'): d.material_slots[0].link = 'OBJECT'; d.material_slots[0].material = STRIPE[n]
    e.location = (X['cane']+(-.40 if n == 'Red' else .40), 0, .342)
cane.location = (X['cane'], 0, .342); cane.name = 'CandyCane_Green'
train.location = (X['train']-.36, .0, 0); train.rotation_euler.z = radians(62); mouse.location = (X['mouse'], 0, 0); mouse.rotation_euler.z = radians(32)
train.location = (.40, -.16, 0)
bg = mat('Backdrop', (.035, .04, .05), 0, .7)
prof = [(-4, 0), (1.0, 0)]+[(1.0+.6*sin(a), .6-.6*cos(a)) for a in [pi/2*k/12 for k in range(1, 13)]]+[(1.6, 4)]
bm = bmesh.new(); L = [bm.verts.new((-7, y, z)) for y, z in prof]; Rr_ = [bm.verts.new((7, y, z)) for y, z in prof]
for k in range(len(prof)-1): bm.faces.new((L[k], Rr_[k], Rr_[k+1], L[k+1]))
obj('Sweep', bm, bg, 60)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.12, .135, .16, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
def area(x, loc, tgt, e, sx, sy, col=(1, 1, 1)):
    l = bpy.data.lights.new('A', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = col; aim(bpy.data.objects.new('Light', l), Vector(loc)+Vector((x, 0, 0)), Vector(tgt)+Vector((x, 0, 0)))
for x in X.values():
    area(x, (-1.2, -1.6, 1.7), (0, 0, .25), 34, .9, 1.5, (1, .95, .88)); area(x, (1.3, -1.4, .9), (0, 0, .25), 15, .6, 1.5, (.85, .92, 1)); area(x, (0, .6, 2.2), (0, 0, .25), 24, 1.6, .5)
def camera(n, loc, tgt, lens): c = bpy.data.cameras.new(n); c.lens = lens; return aim(bpy.data.objects.new(n, c), loc, tgt)
CA = camera('Cam_All', (0, -7.6, 1.5), (0, 0, .40), 50)
C = {'candy_cane': camera('Cam_Cane', (X['cane'], -3.6, .75), (X['cane']+.03, 0, .47), 80), 'toy_train': camera('Cam_Train', (.35, -3.1, 1.15), (.0, .02, .18), 62), 'windup_mouse': camera('Cam_Mouse', (X['mouse'], -2.2, .72), (X['mouse'], 0, .20), 85)}
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 200 if final else 32; S.cycles.use_denoising = True; S.render.resolution_x = 1500; S.render.resolution_y = 1050
S.camera = CA; bpy.context.preferences.filepaths.save_version = 0
if final: bpy.ops.wm.save_as_mainfile(filepath=OUT+r"\assets\blender\toy_assets.blend")
S.render.resolution_percentage = 100 if final else 60
for n, c in C.items():
    S.camera = c; S.render.filepath = (OUT+rf"\renders\{n}.png") if final else SP+rf"\t_{n}.png"; bpy.ops.render.render(write_still=True)
print('ALLDONE')
