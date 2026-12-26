import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\rats.py').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
src = open(SP+r'\rats.py').read(); exec(src[src.index('def star('):src.index('def coupling(')])
final = 'final' in sys.argv
SKIN = wood('Peach', (.93, .70, .52), .16, .4, .2); ROSE = wood('Rose', (.86, .30, .46), .26); SKY = wood('Sky', (.50, .76, .90), .20)
HAIR = wood('Chestnut', (.47, .22, .09), .38); BLUSH = mat('Blush', (.85, .22, .22), 0, .45, 0, .2); INK_ = mat('EyeInk', (.012, .010, .014), 0, .12, 0, 1); GLINT = mat('EyeGlint', (.95, .95, .95), 0, .2)

def spline(prof):
    X_ = [p[0] for p in prof]; Y_ = [p[1] for p in prof]; g = lambda j: Y_[max(0, min(j, len(Y_)-1))]
    def f(x):
        i = max(0, min(int(np.searchsorted(X_, x))-1, len(X_)-2)); t = (x-X_[i])/(X_[i+1]-X_[i]); a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        return max(1e-4, .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return f
def curve(P, n=32):                                  # smooth curve through points
    Q = []
    for i in range(n+1):
        u = i/n*(len(P)-1); j = min(len(P)-2, int(u)); t = u-j; a, c, d, e = P[max(j-1, 0)], P[j], P[j+1], P[min(j+2, len(P)-1)]
        Q.append(.5*(2*c+(d-a)*t+(2*a-5*c+4*d-e)*t*t+(3*c-a-3*d+e)*t**3))
    return Q
def along(d): return d.to_track_quat('Z', 'Y').to_matrix().to_4x4()

def make_fairy():
    root = empty('WindupFairy'); HC = Vector((0, 0, .468)); HR_ = .098
    # ---- legs and slippers
    p = []
    for s in (1, -1):
        y = s*.036; p += [rod((0, y, .100), .0175, .16, CREAM, 'Z', .004, 28)]
        t = uv(lathe('toe', ball(.027, 0, 14, .8), ROSE, 28), 'X'); xform(t, T3((.014, y, .021)) @ Matrix.Diagonal((1.55, 1, 1, 1)))
        for v in t.data.vertices: v.co.z = max(v.co.z, .003)
        p += [t, sphere((.052, y, .030), .0095, YEL, 1, 10), xform(lathe('cuff', [(.017, -.005), (.0245, -.004), (.0245, .004), (.017, .005)], GOLD, 28), T3((0, y, .046)))]
    part('FairyLegs', p, root, (0, 0, .18))
    # ---- dress: turned body with two rows of painted petals
    CR = spline([(.135, .128), (.16, .122), (.20, .100), (.25, .068), (.282, .054), (.315, .060), (.345, .056), (.368, .034), (.385, .026)])
    zz = [.135+.25*k/40 for k in range(41)]
    b = [uv(lathe('dress', [(.02, .150), (.118, .138)]+[(CR(z), z) for z in zz], ROSE, 64), 'Z', True)]
    def petal(a0, half, z0, z1, off, m):
        rs = []
        for k in range(19):
            t = k/18; z = z0+(z1-z0)*t; w = half*(1 if t < .55 else max(.02, cos((t-.55)/.45*pi/2)**.65)); zc = max(z, .135); r = CR(zc)+off+(.012*t*t)+(.135-z)*.35*(z < .135)
            o = [Vector((r*cos(a0+w*u)+0, r*sin(a0+w*u), z)) for u in (-1, -.6, -.2, .2, .6, 1)]
            i = [Vector(((r-.0055)*cos(a0+w*u), (r-.0055)*sin(a0+w*u), z)) for u in (1, .6, .2, -.2, -.6, -1)]; rs.append(o+i)
        return uv(obj('petal', rings(rs), m, 50), 'Z')
    for k in range(9): b.append(petal(2*pi*(k+.5)/9, pi/9*.98, .262, .112, .004, CREAM))
    for k in range(9): b.append(petal(2*pi*k/9, pi/9*.90, .272, .150, .009, ROSE))
    b.append(lathe('sash', [(.050, .262), (CR(.264)+.013, .264), (CR(.28)+.013, .284), (.050, .288)], GOLD, 56))
    b.append(star((CR(.274)+.016, 0, .275), .021, .008, YEL))
    for k in range(10):                              # round beads for a collar
        a = 2*pi*k/10; b.append(sphere((.040*cos(a), .040*sin(a), .366), .0125, CREAM, 1, 10))
    b.append(rod((0, 0, .380), .020, .05, SKIN))
    part('FairyBody', b, root, (0, 0, .18))
    # ---- trumpet: a long herald's horn with a little banner, mouthpiece at the lips
    TD = Vector((cos(.14), 0, sin(.14))); M0 = Vector((HR_+.006, 0, .444)); TM = T3(M0) @ along(TD)
    tp = [lathe('horn', [(.0045, 0), (.0135, .001), (.0145, .006), (.0065, .018), (.0060, .040), (.0072, .15), (.0090, .205), (.0140, .240), (.0250, .265), (.0430, .283), (.0555, .289), (.0560, .292), (.0535, .293), (.0400, .286), (.0220, .267), (.0110, .240), (1e-4, .215)], GOLD, 48)]
    for z in (.052, .178): tp.append(lathe('ring', [(.006, z-.006), (.0115, z-.004), (.0115, z+.004), (.006, z+.006)], GOLD, 28))
    lp = [Vector((0, -x, z)) for x, z in ((.0, .068), (.012, .058), (.032, .060), (.040, .078), (.040, .115), (.040, .150), (.032, .168), (.012, .170), (0, .160))]
    tp.append(tube(curve(lp, 48), lambda t: .0052, GOLD, 12))       # the looped tube under it
    for o in tp: xform(o, TM)
    e = TD; dn = Vector((e.z, 0, -e.x)); q0 = M0+e*.112+dn*.046
    bp = [(-.040, 0), (.040, 0), (.040, .098), (0, .072), (-.040, .098)]; pts = [((q0+e*a+dn*d).x, (q0+e*a+dn*d).z) for a, d in bp]
    tp.append(prism(pts, -.0022, .0022, RED, 0, 'X'))
    for sd in (1, -1):
        st = prism([((q0+e*(r*sin(pi*k/5))+dn*(.036-r*cos(pi*k/5))).x, (q0+e*(r*sin(pi*k/5))+dn*(.036-r*cos(pi*k/5))).z) for k in range(10) for r in [.020 if k % 2 == 0 else .009]], sd*.0022, sd*.0050, YEL, 0); bm = bmesh.new(); bm.from_mesh(st.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(st.data); tp.append(st)
    trum = part('FairyTrumpet', tp, root, M0)
    # ---- arms: puffed sleeves, both hands on the horn
    for s, n, dist in ((1, 'L', .060), (-1, 'R', .172)):
        sh = Vector((0, s*.060, .336)); ha = M0+TD*dist+Vector((0, s*.018, -.004)); el = Vector((.050+.03*(s < 0), s*.112, .325)); Q = curve([sh, sh.lerp(el, .5)+Vector((0, s*.006, .004)), el, el.lerp(ha, .5)+Vector((.004, s*.004, 0)), ha])
        a = [tube(Q[:31], lambda t: .0165-.002*t, SKIN, 20), xform(uv(lathe('puff', ball(.037, 0, 14, .88), ROSE, 32), 'Z', True), T3(sh.lerp(el, .22))), xform(lathe('cuff', [(.015, -.005), (.026, -.004), (.026, .004), (.015, .005)], GOLD, 28), T3(Q[10]) @ along((Q[11]-Q[9]).normalized())), sphere(ha, .0205, SKIN, 1, 12)]
        for k in range(3): a.append(sphere(ha+TD*(.012*(k-1))+Vector((0, -s*.015, .012)), .0082, SKIN, 1, 8))
        part('FairyArm_'+n, a, root, sh)
    # ---- head
    h = [xform(uv(lathe('head', ball(HR_, 0, 24, .97), SKIN, 48), 'Z', True), T3(HC))]
    def on(az, elv, r=HR_): return HC+Vector((cos(elv)*cos(az), cos(elv)*sin(az), sin(elv)*.97))*r
    for s in (1, -1):
        p_ = on(s*.42, .10); d = (p_-HC).normalized(); L = along(d)
        up = Matrix((Vector((0, 0, 1)).cross(d).normalized(), d.cross(Vector((0, 0, 1)).cross(d).normalized()), d)).transposed().to_4x4()
        h.append(xform(lathe('eye', ball(.0135, 0, 12, .45), INK_, 24), T3(p_) @ up @ Matrix.Diagonal((1, 1.45, 1, 1))))
        h.append(sphere(p_+d*.0055+Vector((0, .004, .008)), .0036, GLINT, 1, 8))
        a1, a2 = on(s*.27, .37, HR_+.001), on(s*.60, .35, HR_+.001); h.append(tube([a1.lerp(a2, t/8)+Vector((.002, 0, .010*sin(pi*t/8))) for t in range(9)], lambda t: .0034, HAIR, 8))
        c = on(s*.52, -.27, HR_-.010); h.append(sphere(c, .0255, SKIN, 1, 14))       # cheeks full of air
        cd = (c-HC).normalized(); h.append(xform(lathe('blush', ball(.0145, 0, 10, .28), BLUSH, 24), T3(c+cd*.0235) @ along(cd)))
        er = HC+Vector((-.004, s*(HR_-.006), .000)); ed = Vector((-.35, s*1, .55)).normalized()      # pointed ears
        h.append(xform(uv(lathe('ear', [(1e-4, -.010), (.013, -.004), (.0165, .008), (.013, .026), (.006, .044), (1e-4, .054)], SKIN, 24), 'Z', True), T3(er) @ along(ed) @ Matrix.Diagonal((1, .62, 1, 1))))
    h.append(sphere(on(0, -.02, HR_+.002), .0095, SKIN, 1, 10))
    h.append(xform(lathe('lips', [(.004, -.004), (.013, -.002), (.0135, .003), (.006, .006)], ROSE, 24), T3(on(0, -.24, HR_-.002)) @ along(TD)))
    # hair: a turned cap with swept locks and a topknot
    cap = uv(lathe('cap', ball(HR_+.013, 0, 24, .98), HAIR, 48), 'Z', True); xform(cap, T3(HC+Vector((-.006, 0, .004)))); bm = bmesh.new(); bm.from_mesh(cap.data)
    nrm = Vector((.80, 0, -.60)); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=HC+Vector((.030, 0, .030)), plane_no=nrm, clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e_ for e_ in bm.edges if e_.is_boundary], sides=0); bm.to_mesh(cap.data); h.append(cap)
    for s in (1, -1):                                # fringe sweeping to both sides, and a curl by each ear
        for k in range(3):
            P = [on(s*(.02+.10*k), 1.02-.08*k, HR_+.004), on(s*(.20+.20*k), .72-.10*k, HR_+.007), on(s*(.62+.22*k), .42-.10*k, HR_+.006), on(s*(1.02+.16*k), .16-.12*k, HR_+.003)]
            h.append(tube(curve(P, 20), lambda t: .0165*max(.12, sin(pi*(.12+.86*t))**.7), HAIR, 14))
        P = [HC+Vector((-.020, s*(HR_+.000), -.012)), HC+Vector((-.012, s*(HR_+.012), -.052)), HC+Vector((-.004, s*(HR_+.002), -.088)), HC+Vector((.006, s*(HR_-.018), -.100)), HC+Vector((.010, s*(HR_-.022), -.086))]
        h.append(tube(curve(P, 24), lambda t: .0165*(1-.62*t), HAIR, 14))
    h.append(sphere(HC+Vector((-.018, 0, HR_+.030)), .036, HAIR, .92, 16)); h.append(xform(lathe('tie', [(.018, -.006), (.028, -.004), (.028, .004), (.018, .006)], GOLD, 32), T3(HC+Vector((-.014, 0, HR_+.006)))))
    # star tiara
    ti = [HC+Vector((.036+.040*cos(a), (HR_*.86)*sin(a), .079-.030*(1-cos(a)))) for a in [radians(-78+156*k/24) for k in range(25)]]
    h.append(tube(ti, lambda t: .0042, GOLD, 10)); h.append(xform(star((0, 0, 0), .028, .009, YEL), T3(HC+Vector((.080, 0, .098))) @ R3(-.25, 4, 'Y')))
    for s in (1, -1): h.append(sphere(HC+Vector((.074, s*.036, .088)), .0072, GOLD, 1, 10))
    part('FairyHead', h, root, (0, 0, .385))
    # ---- wings: painted wooden petals with gold rims (pivot = hinge)
    for s, n in ((1, 'L'), (-1, 'R')):
        hg = Vector((-.046, s*.027, .318)); w = []
        for ang, L, W, kn in ((.72, .300, .078, 3), (-.42, .205, .056, 2)):
            ax = Vector((cos(ang), sin(ang))); nv = Vector((-ax.y, ax.x)); N_ = 28
            shp = lambda t, sd: ax*(L*t)+nv*(sd*W*sin(pi*min(1, t)**1.35)**.8 if 0 < t < 1 else 0)
            ol = [shp(.5-.5*cos(pi*k/N_), 1) for k in range(N_+1)]+[shp(.5+.5*cos(pi*k/N_), -1) for k in range(1, N_)]
            th = .0035; dx = .004 if ang < 0 else 0
            g = [prism([(s*q.x, q.y) for q in ol], -th+dx, th+dx, SKY, 0, 'Z')]
            g.append(tube([Vector((s*q.x, dx, q.y)) for q in ol+ol[:1]], lambda t: .0052, GOLD, 10))
            for k in range(kn):                      # painted drops, both faces
                c = ax*(L*(.44+.17*k)); r = W*(.26-.03*k); g.append(rod((s*c.x, dx, c.y), r, 2*th+.003, CREAM if k % 2 == 0 else ROSE, 'Y', .001, 28, 'flat'))
            w += g
        for o in w: xform(o, T3(hg) @ R3(s*.38, 4, 'Z') @ R3(pi/2, 4, 'Z'))
        w.append(sphere(hg+Vector((-.002, s*.004, 0)), .0125, GOLD, 1, 12)); part('FairyWing_'+n, w, root, hg)
    # ---- wind-up key
    K = T3((-CR(.318)-.016, 0, .318)) @ R3(-pi/2, 4, 'Y') @ R3(pi/2, 4, 'Z') @ Matrix.Diagonal((.72, .72, .80, 1))
    k = [lathe('shaft', [(.0075, -.045), (.0075, .075)], GOLD, 20), lathe('col', [(.009, .010), (.022, .012), (.024, .017), (.022, .022), (.009, .024)], GOLD, 32), xform(lathe('hub', ball(.016, 0, 12), GOLD, 24), T3((0, 0, .078)))]
    for s in (1, -1): k.append(tube([Vector((0, s*.046+.034*cos(a), .088+.029*sin(a))) for a in [2*pi*j/40 for j in range(41)]], lambda t: .0092, GOLD, 14))
    part('FairyKey', [xform(o, K) for o in k], root, K.translation)
    face_front(root); return root

fairy = make_fairy(); bpy.context.view_layer.update()
ch = fairy.children_recursive; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]
print('SIZE', [(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), 'parts', [o.name for o in ch])
if final:
    for o in S.objects: o.select_set(o == fairy or o in ch)
    bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\windup_fairy.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG')
bpy.ops.wm.save_as_mainfile(filepath=SP+r'\fairy_only.blend')
# ---- test views
bg = mat('Backdrop', (.035, .04, .05), 0, .7); bm = bmesh.new(); prof = [(-4, 0), (1.0, 0)]+[(1.0+.6*sin(a), .6-.6*cos(a)) for a in [pi/2*k/12 for k in range(1, 13)]]+[(1.6, 4)]
A_ = [bm.verts.new((-7, y, z)) for y, z in prof]; B_ = [bm.verts.new((7, y, z)) for y, z in prof]
for k in range(len(prof)-1): bm.faces.new((A_[k], B_[k], B_[k+1], A_[k+1]))
obj('Sweep', bm, bg, 60); S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.12, .135, .16, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
for loc, e, sx, sy, col in (((-1.2, -1.6, 1.7), 34, .9, 1.5, (1, .95, .88)), ((1.3, -1.4, .9), 15, .6, 1.5, (.85, .92, 1)), ((0, .6, 2.2), 24, 1.6, .5, (1, 1, 1))):
    l = bpy.data.lights.new('A', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = col; aim(bpy.data.objects.new('Light', l), loc, (0, 0, .25))
c = bpy.data.cameras.new('c'); c.lens = 80; S.camera = aim(bpy.data.objects.new('c', c), (0, -2.35, .62), (0, 0, .315))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 40; S.cycles.use_denoising = True; S.render.resolution_x = 760; S.render.resolution_y = 800
for s_, n_ in ((1, 'L'), (-1, 'R')): bpy.data.objects['FairyWing_'+n_].rotation_euler.z = -s_*.0
for i, a in enumerate((205, 100, 180)):
    fairy.rotation_euler.z = radians(a); [setattr(bpy.data.objects['FairyWing_'+n_].rotation_euler, 'z', s_*(.3, 0, -.3)[i]) for s_, n_ in ((1, 'L'), (-1, 'R'))]; S.render.filepath = SP+rf'\fairy_{i}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
