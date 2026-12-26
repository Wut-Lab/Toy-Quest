import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'; HERE = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\rats.py').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
src = open(SP+r'\rats.py').read(); exec(src[src.index('def star('):src.index('def coupling(')])
s_ = open(SP+r'\fairy.py').read(); exec(s_[s_.index('def curve('):s_.index('def make_fairy(')])
final = 'final' in sys.argv; frng = np.random.default_rng(11)

# ------------------------------------------------ cloth: colour + bump pictures, so it looks the same in the game
def image(name, rgb, data=False):
    im = bpy.data.images.new(name, N, N); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    im.pixels.foreach_set(np.dstack([np.clip(rgb, 0, 1), np.ones((N, N))]).astype(np.float32).ravel()); im.pack(); return im
def bumps(h, k):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; l = np.sqrt(dx*dx+dy*dy+1)
    return np.dstack([.5-.5*dx/l, .5-.5*dy/l, .5+.5/l])
PILE = .8*noise(5, 5)+.5*noise(2.4, 2.4); FELT = .6*noise(2, 2)+.5*noise(9, 1.2)+.5*noise(1.2, 9)
N_PILE = image('Plush_bumps', bumps(PILE, .6), True); N_FELT = image('Felt_bumps', bumps(FELT, .30), True)
def cloth(name, col, h, nm, depth, sheen):
    c = np.array(col)[None, None, :]; k = np.clip(.5+.22*h, 0, 1)[..., None]
    im = image('Cloth_'+name, c*(1-depth+depth*1.25*k)*(1+.035*noise(60, 60)[..., None]))
    m = mat('Cloth_'+name, (1, 1, 1), 0, .95); t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
    a = t.nodes.new('ShaderNodeTexImage'); a.image = im; a.location = (-500, 250); t.links.new(a.outputs[0], b.inputs['Base Color'])
    g = t.nodes.new('ShaderNodeTexImage'); g.image = nm; g.location = (-700, -150); q = t.nodes.new('ShaderNodeNormalMap'); q.location = (-350, -150)
    t.links.new(g.outputs[0], q.inputs['Color']); t.links.new(q.outputs[0], b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .5; b.inputs['Sheen Tint'].default_value = (*[min(1, x*1.1+.1) for x in col], 1); return m
FUR = cloth('HoneyPlush', (.90, .64, .36), PILE, N_PILE, .34, .35); MUZ = cloth('CreamPlush', (.95, .84, .66), PILE, N_PILE, .25, .3)
RFELT = cloth('RedFelt', (.74, .09, .09), FELT, N_FELT, .25, .3); WEB = cloth('Webbing', (.93, .89, .78), FELT, N_FELT, .22, .2)
THREAD = mat('Thread', (.10, .045, .025), 0, .8); BUTTON = mat('EyeInk', (.012, .010, .014), 0, .12, 0, 1); GLINT = mat('EyeGlint', (.95, .95, .95), 0, .2)
CS = .17                                             # cloth picture size in metres

NOFUR = []                                           # (centre, radius) kept clear of fluff
def egg(c, r, m, M=None, n=20, seg=40):              # soft stuffed ellipsoid
    n = max(8, int(n*.6)); seg = max(14, int(seg*.6)); o = lathe('egg', ball(1, 0, n), m, seg, angle=180); xform(o, Matrix.Diagonal((*r, 1)))
    if M: xform(o, M)
    return uv(xform(o, T3(c)), 'X', False, CS)
def limb(P, rad, m, n=16):                            # stuffed limb: rounded ends, varying width
    Q = curve([Vector(p) for p in P], n); rs = lambda t: rad(t)*max(.03, (1-max(0, 1-t/.10)**2)**.5)*max(.03, (1-max(0, 1-(1-t)/.10)**2)**.5)
    o = tube(Q, rs, m, 18); o.data.uv_layers.remove(o.data.uv_layers[0]); return uv(o, 'X', False, CS)
def fur(o, dens, L=.0042, w=.0021):
    """short fluff: little three-sided tufts sharing the surface's own shading"""
    dens *= .40; L *= 1.15; w *= 1.45; me = o.data; me.calc_loop_triangles(); V_ = [v.co.copy() for v in me.vertices]; T = me.loop_triangles
    A = np.array([t.area for t in T]); n = int(A.sum()*dens); pick = frng.choice(len(T), n, p=A/A.sum()); vs = []; fs = []; nn = []
    VN = [v.normal.copy() for v in me.vertices]
    for i in pick:
        t = T[int(i)]; a, b = frng.random(2); a, b = (1-a, 1-b) if a+b > 1 else (a, b); q = [t.vertices[j] for j in range(3)]
        p = V_[q[0]]*(1-a-b)+V_[q[1]]*a+V_[q[2]]*b; nr = (VN[q[0]]*(1-a-b)+VN[q[1]]*a+VN[q[2]]*b).normalized()
        if any((p-c).length < r for c, r in NOFUR): continue
        lean = (nr+Vector(frng.normal(0, .30, 3))+Vector((0, 0, -.35))).normalized(); u = nr.orthogonal().normalized(); v = nr.cross(u); r0 = frng.random()*2*pi; k0 = len(vs); ll = L*(.7+.6*frng.random())
        for j in range(3): vs.append(p-nr*.0008+(u*cos(r0+2*pi*j/3)+v*sin(r0+2*pi*j/3))*w)
        vs.append(p+lean*ll); nn += [nr]*4; fs += [(k0, k0+1, k0+3), (k0+1, k0+2, k0+3), (k0+2, k0, k0+3)]
    m2 = bpy.data.meshes.new('fur'); m2.from_pydata(vs, [], fs); m2.materials.append(me.materials[0]); uvl = m2.uv_layers.new(name='UVMap').data
    g = frng.random((len(fs)//3, 2))
    for p in m2.polygons:
        p.use_smooth = True; b = g[p.index//3]
        for j, li in enumerate(p.loop_indices): uvl[li].uv = (b[0]+.004*(j == 1), b[1]+.004*(j == 2))
    f = bpy.data.objects.new('fur', m2); S.collection.objects.link(f); return f
def fluffy(os_, dens=28000, **k): return os_+[fur(o, dens, **k) for o in os_]
def hoop(prof, m, seg=56): return obj('hoop', rings([[(q*cos(2*pi*k/seg), q*sin(2*pi*k/seg), z) for k in range(seg)] for q, z in prof+prof[:1]], False), m, 35)
def thread(P, r=.0019, n=24): return tube(curve([Vector(p) for p in P], n), lambda t: r, THREAD, 8)

RUBBER = mat('WhiteRubber', (.90, .89, .85), 0, .42)
def shoe(cy, s):
    """red canvas shoe: thick rubber sole, rolled collar, white laces"""
    def oval(cx, a, b, z, n=48):                     # a little squarer than an ellipse, wider at the toe
        r = []
        for k in range(n):
            u = 2*pi*k/n; c_, s_n = cos(u), sin(u); e = .86; r.append(Vector((cx+a*math.copysign(abs(c_)**e, c_), cy+b*math.copysign(abs(s_n)**e, s_n)*(1+.05*c_), z)))
        return r
    sole = obj('sole', rings([oval(.0235, a+.0055, b, z) for a, b, z in ((.066, .048, 0), (.0705, .0525, .003), (.0715, .0535, .010), (.0715, .0535, .017), (.0695, .0515, .020), (.060, .045, .0205))]), RUBBER, 50)
    welt = tube([p*1 for p in oval(.0235, .0777, .0542, .0115)]+[oval(.0235, .0777, .0542, .0115)[0]], lambda t: .0016, RED, 8)
    A = curve([Vector(v) for v in ((.0227, .0733, .0500), (.0227, .0742, .0510), (.0187, .0698, .0510), (.0092, .0618, .0510), (.0043, .0552, .0515), (.003, .0535, .0520))], 24); Z = [.016+.066*k/24 for k in range(25)]
    up = uv(obj('upper', rings([oval(v.x, v.y, v.z, z) for v, z in zip(A, Z)]), RFELT, 60), 'X', False, CS)
    def at(z, y, off=.0015):
        k = max(0, min(23.999, (z-.016)/.066*24)); v = A[int(k)].lerp(A[int(k)+1], k % 1); e = .86; q = min(1, abs(y)/v.z)**(1/e); return Vector((v.x+v.y*math.sqrt(1-q*q)**e+off, cy+y, z))
    col = oval(.003, .0535, .0520, .082); g = [sole, welt, up, uv(tube(col+col[:1], lambda t: .0055, RFELT, 12), 'X', False, CS)]
    for z in (.047, .056, .065): g += [tube([at(z+.0015*cos(pi*w), .021*w) for w in [j/6-1 for j in range(13)]], lambda t: .0027, WEB, 8)]+[sphere(at(z-.0015, m*.022), .0036, GOLD, 1, 8) for m in (1, -1)]
    K = at(.074, 0, .003); g.append(sphere(K, .0052, WEB, 1, 10))
    for m in (1, -1):                                # bow: loop and loose end each side
        g.append(tube(curve([K+Vector(v) for v in ((0, 0, 0), (.005, m*.012, .008), (.005, m*.025, .006), (.005, m*.024, -.003), (.003, m*.010, -.002), (0, 0, 0))], 20), lambda t: .0023, WEB, 8))
        g.append(tube(curve([K+Vector(v) for v in ((0, 0, 0), (.006, m*.008, -.007), (.010, m*.015, -.017))], 10), lambda t: .0023, WEB, 8))
    return g

def make_bear():
    root = empty('TeddyDrummer'); HC = Vector((.004, 0, .392)); HR = Vector((.098, .112, .097))
    def on(az, el, off=0): d = Vector((cos(el)*cos(az), cos(el)*sin(az), sin(el))); n = Vector((d.x/HR.x, d.y/HR.y, d.z/HR.z)).normalized(); return HC+Vector((d.x*HR.x, d.y*HR.y, d.z*HR.z))+n*off, n
    # ---- legs
    for s, n in ((1, 'L'), (-1, 'R')):
        y = s*.058; leg = limb([(-.004, y, .155), (.000, y*1.05, .10), (.004, y*1.08, .035)], lambda t: .046, FUR)
        NOFUR.append((Vector((.004, y*1.08, .028)), .060)); g = fluffy([leg])+shoe(y*1.10, s)
        part('BearLeg_'+n, g, root, (0, y, .135))
    # ---- body: a stuffed pear
    prof = spline_r = [(1e-3, .088), (.045, .092), (.082, .112), (.104, .150), (.108, .185), (.098, .225), (.080, .262), (.062, .292), (.045, .312), (1e-3, .322)]
    q = curve([Vector((r, 0, z)) for r, z in prof], 36); body = lathe('body', [(max(p.x, 1e-4), p.z) for p in q], FUR, 28, angle=180); xform(body, Matrix.Diagonal((.92, 1, 1, 1))); uv(body, 'X', False, CS)
    b = fluffy([body]); tail = egg((-.108, 0, .135), (.028, .028, .028), FUR, n=12, seg=24); b += fluffy([tail])
    # sewn-in label on the side
    b.append(box((-.020, .112, .150), (.003, .034, .024), WEB, .001)); b.append(box((-.020, .124, .150), (.0038, .005, .0243), RED, .0004))
    DM = T3((.166, 0, .178)) @ R3(.20, 4, 'Y'); H = .050
    # webbing straps from the drum up over the shoulders
    def bodyr(z):
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z0 <= z <= z1: return r0+(r1-r0)*(z-z0)/(z1-z0)
        return .045
    for s in (1, -1):
        P = []
        for yy, z in ((.074, .205), (.069, .232), (.062, .258), (.054, .282)): r = bodyr(z)+.0085; P.append((Vector((.92*math.sqrt(max(r*r-yy*yy, 1e-5)), s*yy, z)), None))
        P = [DM @ Vector((-.050, s*.050, H+.012)), Vector((.096, s*.066, .256))]+[p for p, _ in P[2:]]+[Vector((.004, s*.050, .311)), Vector((-.036, s*.046, .291))]
        for z, yy in ((.255, .036), (.215, .018), (.175, 0)): r = bodyr(z)+.0085; P.append(Vector((-.92*math.sqrt(r*r-yy*yy), s*yy, z)))
        Q = curve(P, 48); rs = []; w = .0105
        for i, p in enumerate(Q):
            t = (Q[min(i+1, 48)]-Q[max(i-1, 0)]).normalized(); d = Vector((0, 1, 0)); d = (d-t*d.dot(t)).normalized(); o_ = d.cross(t)
            rs.append([p+d*w+o_*.002, p-d*w+o_*.002, p-d*w-o_*.004, p+d*w-o_*.004])
        b.append(uv(obj('strap', rings(rs), WEB, 50), 'X', False, CS)); b.append(sphere(Q[1]+Vector((0, 0, .002)), .0085, GOLD, 1, 10))
    b.append(sphere((-.92*(bodyr(.180)+.010), 0, .180), .0115, GOLD, 1, 12))
    # bow under the chin
    bc = Vector((.080, 0, .290))
    for s in (1, -1):
        rs = []
        for k in range(17):
            t = k/16; yy = s*(.004+.050*t); h = .008+.017*sin(min(1, t*1.15)*pi/2); th = .006+.008*sin(pi*t); x = bc.x-.012*t
            rs.append([Vector((x+th*cos(a), yy, bc.z+.003*t+h*sin(a))) for a in [2*pi*j/16 for j in range(16)]])
        b.append(uv(obj('bow', rings(rs), RFELT, 60), 'Y', False, CS))
    b.append(egg(bc+Vector((.004, 0, 0)), (.0125, .0125, .0145), RFELT, n=10, seg=20)); part('BearBody', b, root, (0, 0, .16))
    # ---- drum (tipped so its skin shows)
    DM = T3((.166, 0, .178)) @ R3(.20, 4, 'Y'); R = .072; H = .050; d = [uv(lathe('shell', [(1e-4, -H), (R, -H), (R, H), (1e-4, H)], BLUE, 56), 'Z', True)]
    for z in (1, -1):
        d.append(hoop([(R-.004, z*H-.008), (R+.0065, z*H-.008), (R+.008, z*H-.005), (R+.008, z*H+.005), (R+.0065, z*H+.008), (R-.004, z*H+.008)], RED)); d.append(lathe('skin', [(1e-4, z*(H+.0005)), (1e-4, z*(H+.004)), (R-.003, z*(H+.004)), (R-.003, z*H)] if z > 0 else [(1e-4, -H-.004), (R-.003, -H-.004), (R-.003, -H), (1e-4, -H+.0005)], CREAM, 48))
        d.append(lathe('trim', [(R, z*(H-.014)-.002), (R+.0025, z*(H-.014)-.002), (R+.0025, z*(H-.014)+.002), (R, z*(H-.014)+.002)], GOLD, 56))
    K = 10
    for k in range(K):                               # zig-zag cords and brass pegs
        a0, a1, a2 = [2*pi*(k+f)/K for f in (0, .5, 1)]; rr = R+.0042
        for a, bb, z0, z1 in ((a0, a1, -.040, .040), (a1, a2, .040, -.040)): d.append(tube([Vector((rr*cos(a+(bb-a)*t), rr*sin(a+(bb-a)*t), z0+(z1-z0)*t)) for t in [j/8 for j in range(9)]], lambda t: .0024, WEB, 8))
        d += [sphere((rr*cos(a0), rr*sin(a0), -.040), .0052, GOLD, 1, 8), sphere((rr*cos(a1), rr*sin(a1), .040), .0052, GOLD, 1, 8)]
    d.append(star((R+.0065, 0, -.004), .025, .007, YEL))
    for o in d: xform(o, DM)
    part('BearDrum', d, root, DM.translation)
    # ---- arms with sticks: one tapping, one lifted
    for s, n, el, ha, tip in ((1, 'L', (.046, .156, .262), (.104, .150, .326), Vector((.150, .112, .440))), (-1, 'R', (.040, -.150, .222), (.104, -.118, .256), DM @ Vector((.010, -.018, H+.011)))):
        sh = Vector((0, s*.078, .280)); ha = Vector(ha); arm = limb([sh, Vector(el), ha], lambda t: .034+.004*sin(pi*t), FUR); paw = egg(ha, (.035, .033, .034), FUR, n=14, seg=28); g = fluffy([arm, paw])
        e = (tip-ha).normalized(); grip = ha+Vector((.012, -s*.008, .026)); e = (tip-grip).normalized(); P0 = grip-e*.040; L_ = (tip-P0).length
        st = [xform(uv(lathe('stick', [(1e-4, 0), (.0055, .001), (.0065, .006), (.0060, .05), (.0045, L_-.012), (.0040, L_-.006), (1e-4, L_-.005)], PINE, 20), 'Z', True), T3(P0) @ along(e)), sphere(tip, .0105, PINE, 1, 12)]
        thumb = limb([grip+e*.004+Vector((-.012, -s*.012, -.012)), grip+e*.004+Vector((-.006, -s*.010, .010)), grip+e*.004+Vector((.012, s*.004, .008))], lambda t: .0115, FUR, 14)
        part('BearArm_'+n, g+st+fluffy([thumb], L=.005), root, sh)
    # ---- head
    head = egg(HC, HR, FUR, n=26, seg=52); mc = HC+Vector((.078, 0, -.026)); mr = Vector((.044, .050, .037)); muz = egg(mc, mr, MUZ, n=18, seg=36)
    h = []; eyes = []
    for s in (1, -1):
        p, nr = on(s*.40, .16, .002); NOFUR.append((p, .0165)); eyes += [xform(lathe('eye', ball(.0155, 0, 12, .62), BUTTON, 28), T3(p) @ along(nr)), sphere(p+nr*.0085+Vector((0, .0045, .0055)), .0036, GLINT, 1, 8)]
        p2, n2 = on(s*.40, .47, .006); q0, _ = on(s*.27, .48, .006); q1, _ = on(s*.56, .43, .006); NOFUR.append((p2, .009)); eyes.append(thread([q0, p2+Vector((0, 0, .003)), q1], .0032, 12))
    np_ = mc+Vector((mr.x*.90, 0, mr.z*.50)); NOFUR.append((np_, .018)); nose = xform(uv(lathe('nose', ball(1, 0, 14), BUTTON, 28, angle=180), 'Z', True), Matrix.Diagonal((.011, .019, .0125, 1)))
    for v in nose.data.vertices: v.co.y *= 1+.35*v.co.z/.0125
    xform(nose, T3(np_) @ R3(-.45, 4, 'Y'))
    def mz(y, z, off=.002): u = max(.02, 1-(y/mr.y)**2-(z/mr.z)**2)**.5; return mc+Vector((mr.x*u+off, y, z))
    mouth = [thread([mz(0, .010), mz(0, 0), mz(0, -.008)], .0021, 10)]+[thread([mz(0, -.008), mz(s*.009, -.0155), mz(s*.019, -.0145), mz(s*.026, -.006)], .0021, 18) for s in (1, -1)]
    for P in [mz(0, 0), mz(0, -.008), mz(.012, -.015), mz(-.012, -.015), mz(.021, -.012), mz(-.021, -.012), mz(.026, -.006), mz(-.026, -.006), mz(0, .008)]: NOFUR.append((P, .0062))
    NOFUR.append((HC+Vector((-.005, 0, HR.z)), .050))
    h += fluffy([head])+fluffy([muz], L=.0048)+eyes+[nose]+mouth
    for s in (1, -1):                                # round ears, cream inside
        ec = HC+Vector((-.010, s*.093, .072)); M = R3(s*.35, 4, 'Z') @ R3(-s*.45, 4, 'X'); ear = egg(ec, (.021, .040, .040), FUR, M, 16, 32); inn = egg(ec+M @ Vector((.0125, 0, -.002)), (.0125, .027, .027), MUZ, M, 12, 28); h += fluffy([ear])+fluffy([inn], L=.0045)
    # drummer's shako
    HM = T3(HC+Vector((-.004, 0, HR.z-.010))) @ R3(-.10, 4, 'Y') @ R3(.09, 4, 'X'); c = [uv(lathe('hat', [(1e-4, 0), (.050, 0), (.0525, .030), (.0575, .072), (.0565, .077), (.052, .0785), (1e-4, .0765)], RFELT, 48), 'Z', False, CS)]
    for r, z, t in ((.0505, .008, .007), (.0575, .071, .0045)): c.append(lathe('band', [(r-.004, z-t), (r+.0025, z-t), (r+.0035, z), (r+.0025, z+t), (r-.004, z+t)], GOLD, 48))
    for k in range(8):                               # cream braid in swags
        a = [2*pi*(k+t/8)/8 for t in range(9)]; c.append(tube([Vector(((.0575-.0035*sin(pi*t/8))*cos(x), (.0575-.0035*sin(pi*t/8))*sin(x), .062-.016*sin(pi*t/8))) for t, x in enumerate(a)], lambda t: .0021, WEB, 8))
    vs = []
    for k in range(25):                              # peak over the brow
        a = -1.15+2.3*k/24; w = .028*cos(a/1.15*pi/2)**.7 if abs(k-12) < 12 else 0; ca, sa = cos(a), sin(a); vs.append([Vector((.049*ca, .049*sa, .005)), Vector(((.051+w)*ca, (.051+w)*sa, .003-w*.42)), Vector(((.051+w)*ca, (.051+w)*sa, -.0005-w*.42)), Vector((.049*ca, .049*sa, .001))])
    c.append(obj('peak', rings(vs), BUTTON, 40)); c.append(star((.0600, 0, .038), .021, .007, YEL)); c.append(lathe('cup', [(.004, .076), (.010, .078), (.008, .092), (.004, .092)], GOLD, 20))
    c += fluffy([egg((0, 0, .110), (.0225, .0225, .026), MUZ, n=14, seg=28)], L=.0048, dens=45000)
    for o in c: xform(o, HM)
    part('BearHead', h+c, root, (0, 0, .315))
    face_front(root); return root

bear = make_bear(); bpy.context.view_layer.update()
ch = bear.children_recursive; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]
print('SIZE', [(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), [o.name for o in ch])
if final:
    for o in S.objects: o.select_set(o == bear or o in ch)
    bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\teddy_drummer_game.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG')
bpy.ops.wm.save_as_mainfile(filepath=HERE+r'\bear_game.blend')
v = s_[s_.index('# ---- test views'):s_.index("for s_, n_ in ((1, 'L')")]; exec(v)
S.cycles.samples = 32
for i, a, z, ln in ((4, 26, .315, 112),):
    c.lens = ln; S.camera.rotation_euler = (Vector((0, 0, z))-S.camera.location).to_track_quat('-Z', 'Y').to_euler(); bear.rotation_euler.z = radians(a); S.render.filepath = HERE+rf'\bear_{i}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
