# The Plush Yeti, a rare find close to the rat soldiers' hideout; see "Design - Plush Yeti.md".
# blender -b --factory-startup --python yeti.py              -> pictures of it in the folder NC_OUT. It has the parts a toy needs (body, head, two arms, two legs), turning about its joints.
# blender -b --factory-startup --python yeti.py -- game      -> the same with fewer, bigger tufts for the games, four test pictures (NC_OUT); add "final" to also write assets\models\plush_yeti.glb
# Cloth, fluff and stitches come from bear.py.
import os, sys
GAME = 'game' in sys.argv
src_ = open(r'C:\BlenderAndAI\tools\build_scripts\bear.py').read(); src_ = src_[:src_.index("RUBBER = mat(")].replace("Vector((0, 0, -.35))", "Vector((0, 0, -FALL))"); FALL = .35; exec(src_)
SNOWY = cloth('SnowPlush', (.96, .98, 1.0), PILE, N_PILE, .30, .40); SKIN = cloth('IceFelt', (.36, .53, .66), FELT, N_FELT, .24, .3); PATCH = cloth('PatchFelt', (.16, .27, .50), FELT, N_FELT, .25, .3); HORN = cloth('HornFelt', (.80, .68, .50), FELT, N_FELT, .25, .3); KNIT = cloth('RedKnit', (.74, .09, .09), FELT, N_FELT, .40, .3); KNITW = cloth('WhiteKnit', (.95, .93, .87), FELT, N_FELT, .30, .3); KNITB = cloth('BlueKnit', (.10, .25, .62), FELT, N_FELT, .35, .3)
SHAG = dict(dens=3000, L=.031, w=.0108) if GAME else dict(dens=15000, L=.021, w=.0046)                   # long, soft and hanging down

PROF = [(1e-3, .070), (.090, .076), (.145, .108), (.170, .170), (.166, .235), (.148, .295), (.124, .345), (.095, .385), (.055, .412), (1e-3, .420)]
def round_(z):                                             # how wide the body is at this height
    for (r0, z0), (r1, z1) in zip(PROF, PROF[1:]):
        if z0 <= z <= z1: return r0+(r1-r0)*(z-z0)/(z1-z0)
    return .05
def skin_at(a, z, off=0): r = round_(z); return Vector(((.94*r+off)*cos(a), (r+off)*sin(a), z))
def sheet_(rows, m):                                       # an open piece of cloth, from rows of points
    n = len(rows[0]); me = bpy.data.meshes.new('cloth'); me.from_pydata([p for q in rows for p in q], [], [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(len(rows)-1) for i in range(n-1)]); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('cloth', me); S.collection.objects.link(o); return o
STRIPES = ((.30, None), (.46, 'white'), (.56, None), (.72, 'blue'), (2, None))
def stripe(u): return {None: KNIT, 'white': KNITW, 'blue': KNITB}[next(c for e, c in STRIPES if u < e)]      # which wool, so far across the scarf
def scarf(pairs, th, n=25, mid_=None):                                # a flat band between two edges, a little rounded, in coloured rows
    V, F, C = [], [], []; m = 2*(n+1)
    for i, (p, q) in enumerate(pairs):
        t_ = (pairs[min(i+1, len(pairs)-1)][0]-pairs[max(i-1, 0)][0]).normalized(); o = t_.cross(q-p).normalized(); mid = (p+q)/2
        if o.dot(mid-mid_ if mid_ else Vector((mid.x+.02, mid.y, 0))) < 0: o = -o
        rib = 1+.10*sin(i*2.1); f = lambda u: th*rib*(1-abs(2*u-1)**4)**.5
        V += [p+(q-p)*(j/n)+o*f(j/n) for j in range(n+1)]+[p+(q-p)*(1-j/n)-o*(f(1-j/n)*.5+.0005) for j in range(n+1)]
    for i in range(len(pairs)-1):
        for j in range(m): F.append((i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j)); C.append(stripe((j+.5)/n if j <= n else 1-(j-n-.5)/n))
    F += [tuple(range(m)), tuple(range((len(pairs)-1)*m, len(pairs)*m))]; C += [KNIT, KNIT]
    me = bpy.data.meshes.new('scarf'); me.from_pydata(V, [], F); mats = [KNIT, KNITW, KNITB]; [me.materials.append(x) for x in mats]
    for p, c in zip(me.polygons, C): p.use_smooth = True; p.material_index = mats.index(c)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('scarf', me); S.collection.objects.link(o); return uv(o, 'X', False, CS)
def make_yeti(hug):
    global FALL
    root = empty('PlushYeti'); NOFUR.clear(); FALL = 1.1
    for s, n in ((1, 'L'), (-1, 'R')):                     # short legs, big felt feet
        y = s*.088; leg = limb([(-.004, y, .150), (.002, y*1.04, .100), (.008, y*1.06, .045)], lambda t: .068, SNOWY); foot = egg((.034, y*1.10, .030), (.092, .062, .034), SKIN, n=16, seg=36)
        toes = [egg((.114, y*1.10+k*.033, .026), (.024, .0185, .023), SKIN, n=12, seg=22) for k in (-1, 0, 1)]; part('YetiLeg_'+n, fluffy([leg], **SHAG)+[foot]+toes, root, (0, y, .150))
    q = curve([Vector((r, 0, z)) for r, z in PROF], 40); body = lathe('body', [(max(p.x, 1e-4), p.z) for p in q], SNOWY, 48, angle=180); xform(body, Matrix.Diagonal((.94, 1, 1, 1))); uv(body, 'X', False, CS)
    pa, pz, w, h = .34, .185, .28, .048                    # a square patch on its belly, sewn on by somebody who meant well
    for i in range(3):
        for j in range(3): NOFUR.append((skin_at(pa+(i-1)*w*.75, pz+(j-1)*h*.8), .036))
    b = fluffy([body], **SHAG); g = [[skin_at(pa+w*(i/6-1), pz+h*(j/6-1), .007) for i in range(13)] for j in range(13)]; b.append(uv(sheet_(g, PATCH), 'X', False, CS))
    for k in range(6):
        t = -1+(k+.5)/3
        for m in (1, -1): b += [thread([skin_at(pa+w*t, pz+m*h*1.16, .006), skin_at(pa+w*t, pz+m*h*1.0, .013), skin_at(pa+w*t, pz+m*h*.80, .008)], .0026, 6), thread([skin_at(pa+m*w*1.16, pz+h*t, .006), skin_at(pa+m*w*1.0, pz+h*t, .013), skin_at(pa+m*w*.80, pz+h*t, .008)], .0026, 6)]
    # a wide, flat knitted scarf with a white and a blue stripe, lying round the neck and over the shoulders, and tied in front
    A0 = -.32; edges = lambda a: (Vector((.112*cos(a)+.012, .118*sin(a), .418-.010*cos(a))), Vector((.178*cos(a)+.010, .194*sin(a), .322+.034*sin(a)**2-.008*cos(a)))); wrap = []
    for k in range(97):                                    # it is gathered in where the knot holds it
        a = A0+2*pi*k/96; e = min(k, 96-k)/96*2*pi; g = .60*math.exp(-(e/.30)**2); p, q = edges(a); mid = (p+q)/2; wrap.append((p.lerp(mid, g), q.lerp(mid, g)))
    b.append(scarf(wrap, .012)); p, q = edges(A0); C = (p+q)/2; d = (q-p).normalized(); h = Vector((-math.sin(A0), cos(A0), 0)); N = h.cross(d).normalized(); N = N if N.x > 0 else -N; C = C+N*.004
    loop = []
    for k in range(25):                                    # the knot: the scarf laid over itself once, from behind the top edge to behind the bottom edge
        f = radians(-125+250*k/24); m_ = C+N*.031*cos(f)+d*.045*math.sin(f)+h*.007*math.sin(f); w_ = .029+.005*math.sin(f); loop.append((m_+h*w_-d*.004, m_-h*w_+d*.004))
    b.append(scarf(loop, .008, mid_=C))
    def end(P, w0, w1, th=.007):                           # a loose end: narrow where it comes out of the knot, wide at its fringe
        Q = curve([Vector(v) for v in P], 26); rs = []
        for i, c_ in enumerate(Q): t_ = (Q[min(i+1, 26)]-Q[max(i-1, 0)]).normalized(); s_n = (h-t_*h.dot(t_)).normalized(); u = min(1, i/26*1.7); w_ = w0+(w1-w0)*(u*u*(3-2*u)); rs.append((c_+s_n*w_, c_-s_n*w_))
        b.append(scarf(rs, th)); (p, q), down = rs[-1], (Q[-1]-Q[-3]).normalized()
        for k in range(9): v = (k+.5)/9; r0 = p.lerp(q, v); b.append(tube([r0-down*.004, r0+down*.016+N*.002, r0+down*.034+(r0-(p+q)/2)*.08], lambda t: .0036, stripe(v), 8))
    end([C+d*.015-N*.012, C+d*.050-N*.006, (.180, -.040, .272), (.188, -.027, .236), (.188, -.018, .208)], .018, .033)      # the short one, behind
    end([C+d*.010-N*.002, C+d*.046+N*.004, (.196, -.084, .264), (.204, -.102, .212), (.197, -.117, .160)], .021, .039)      # the long one, on top
    part('YetiBody', b, root, (0, 0, .15))
    for s, n in ((1, 'L'), (-1, 'R')):                     # long arms, felt mittens
        sh = Vector((0, s*.128, .335)); P = [sh, Vector((.070, s*.232, .318)), Vector((.182, s*.232, .335))] if hug else [sh, Vector((.028, s*.222, .235)), Vector((.066, s*.226, .128))]
        arm = limb(P, lambda t: .050+.012*sin(pi*t), SNOWY); d = (P[2]-P[1]).normalized(); M = along(d); hc = P[2]+d*.040
        side = Vector((0, -s, 0)) if hug else Vector((.55, -s*.8, 0)).normalized(); hand = egg(hc, (.044, .046, .056), SKIN, M, 16, 30); fing = [egg(hc+d*.045+Vector((0, 0, k*.026) if hug else (k*.026, 0, 0)), (.0165, .0165, .024), SKIN, M, 10, 18) for k in (-1, 0, 1)]
        thumb = limb([hc-d*.012+side*.024, hc+d*.004+side*.052, hc+d*.026+side*.060], lambda t: .0155, SKIN, 14); part('YetiArm_'+n, fluffy([arm], **SHAG)+[hand, thumb, egg(hc+d*.026+side*.060, (.0158, .0158, .0158), SKIN, n=10, seg=18)]+fing, root, sh)
    # ---- the head sits low between the shoulders
    HC, HR = Vector((.028, 0, .478)), Vector((.112, .130, .108)); head = egg(HC, HR, SNOWY, n=28, seg=54); fc, fr = HC+Vector((.070, 0, -.012)), Vector((.052, .090, .070)); face = egg(fc, fr, SKIN, n=22, seg=44)
    for k in range(14): a = 2*pi*k/14; NOFUR.append((fc+Vector((.030, .055*cos(a), .038*sin(a))), .040))
    NOFUR.append((fc+Vector((.05, 0, 0)), .052)); hh = fluffy([head], **SHAG)
    def on(y, z, off=0): u = max(.02, 1-(y/fr.y)**2-(z/fr.z)**2)**.5; return fc+Vector((fr.x*u+off, y, z))
    f = [face]
    for s in (1, -1):
        p = on(s*.036, .014, .001); nr = Vector((1, s*.35, .12)).normalized(); f += [xform(lathe('eye', ball(.0165, 0, 12, .62), BUTTON, 28), T3(p) @ along(nr)), sphere(p+nr*.0095+Vector((0, .005, .006)), .0040, GLINT, 1, 8)]
        f.append(egg(on(s*.036, .049, .004), (.015, .028, .012), SNOWY, R3(-s*.22, 4, 'X'), 12, 22)); f.append(fur(f[-1], 9000 if GAME else 42000, L=.012, w=.0045 if GAME else .003))      # bushy brows
        f += [thread([on(s*x, y_, .003) for x, y_ in ((0, -.022), (.018, -.030), (.036, -.027), (.047, -.013))], .0026, 18), egg(on(s*.020, -.036, .001), (.005, .0062, .0095), WEB, n=8, seg=14)]      # a shy smile and two teeth
        H = curve([HC+Vector((-.006, s*.085, .072)), HC+Vector((-.004, s*.122, .098)), HC+Vector((.004, s*.134, .140))], 20); f.append(uv(tube(H, lambda t: .021*(1-t)**.8+.004, HORN, 18), 'X', False, CS)); f += [tube([p_+Vector((r_*1.02*cos(a), r_*1.02*sin(a)*.8, r_*.6*sin(a)*-s)) for a in [2*pi*k/18 for k in range(19)]], lambda t: .0017, THREAD, 6) for p_, r_ in ((H[7], .0165), (H[12], .0125))]
    f.append(egg(on(0, -.004, .003), (.012, .019, .0125), PATCH, n=12, seg=22)); FALL = -.6
    tuft = [limb([HC+Vector((.012*k, .016*k, .095)), HC+Vector((.004+.020*k, .024*k, .130)), HC+Vector((.030+.02*k, .040*k, .150))], lambda t: .011*(1-.8*t), SNOWY, 12) for k in (-1, 0, 1)]; hh += fluffy(tuft, dens=7000 if GAME else 30000, L=.016, w=.005 if GAME else .0035)
    part('YetiHead', hh+f, root, (0, 0, .400)); face_front(root); return root
if GAME:
    final = 'final' in sys.argv; HERE = os.environ.get('NC_OUT', '.'); toy, NAME = make_yeti(False), 'plush_yeti'; exec(open(r'C:\BlenderAndAI\tools\build_scripts\toy_views.py').read())
else:                                                      # pictures
    v = s_[s_.index('# ---- test views'):s_.index("for s_, n_ in ((1, 'L')")]; made = {}
    for hug in (True, False):
        y_ = make_yeti(hug); made[hug] = y_; bpy.context.view_layer.update(); ch = y_.children_recursive; P = [o.matrix_world @ p.co for o in ch for p in o.data.vertices]
        print('SIZE', [(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), [o.name for o in ch])
    exec(v); S.cycles.samples = 40; S.render.resolution_x, S.render.resolution_y = 900, 900; OUT_ = os.environ['NC_OUT']
    for name, hug, a in (('front', True, 12), ('rest', False, 38), ('back', False, 150)):
        for k, o in made.items(): [setattr(x, 'hide_render', k != hug) for x in [o]+o.children_recursive]
        c.lens = float(os.environ.get('NC_LENS', 108)); S.camera.rotation_euler = (Vector((0, 0, .30))-S.camera.location).to_track_quat('-Z', 'Y').to_euler(); made[hug].rotation_euler.z = radians(a); S.render.filepath = OUT_+rf'\yeti_{name}.png'; bpy.ops.render.render(write_still=True)
    [setattr(x, 'hide_render', k) for k, o in made.items() for x in [o]+o.children_recursive]; S.render.resolution_x = S.render.resolution_y = 700
    for k, a in enumerate((-20, 20, 60)): c.lens = 290; S.camera.rotation_euler = (Vector((0, 0, .33))-S.camera.location).to_track_quat('-Z', 'Y').to_euler(); made[False].rotation_euler.z = radians(a); S.render.filepath = OUT_+rf'\yeti_tie{k}.png'; bpy.ops.render.render(write_still=True)
    print('ALLDONE')
