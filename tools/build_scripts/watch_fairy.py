# Pocket Watch Fairy: a pocket watch that floats on two pairs of big glass wings. No face, only its dial; its chain hangs down below it.
# blender -b --factory-startup --python watch_fairy.py            -> test pictures watch_fairy_0..3.png       (needs the dials of clock_dials.py)
# add "-- final" to also write assets\models\watch_fairy.glb
# Parts the games move: WatchWing_L, _R (flutter), WatchHour, WatchMinute (turn), WatchChain (swings)
exec(open(r'C:\BlenderAndAI\tools\build_scripts\swan.py').read().split('\ndef make_swan(')[0])
bev.__defaults__ = (1,)                                    # (there are many tiny pieces)
GOLD_ = mat('WatchGold', (.86, .52, .12), .30, .26, 0, .6); BLUEH = mat('WatchBlue', (.012, .035, .20), .1, .25, 0, .6)
def pane(name, col, a):                                    # tinted glass that lets some light through
    m = mat(name, col, 0, .12, 0, 1); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value = a; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = .18; m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; return m
GLASS1, GLASS2 = pane('WatchGlassBlue', (.16, .52, .78), .66), pane('WatchGlassRose', (.70, .30, .62), .66)
FACE = mat('WatchDial', (1, 1, 1), 0, .4, 0, .5); nt = FACE.node_tree; t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = bpy.data.images.load(OUT+r'\assets\textures\clocks\dial_cream.jpg'); t_.image.scale(256, 256); t_.image.pack(); nt.links.new(t_.outputs[0], next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
def dial_disc(r, m, seg=48):                               # a round picture facing +X
    bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((0, r*cos(2*pi*k/seg), r*sin(2*pi*k/seg))) for k in range(seg)])
    for l in f.loops: l[u].uv = (.5+.5*l.vert.co.y/r, .5+.5*l.vert.co.z/r)
    return obj('dial', bm, m, 30)
def make_watch():
    root = empty('PocketWatchFairy'); C = V(0, .400); F = T3(C) @ TO['X']; R = .118
    # ---- the case: round and flat like a pebble, a rim in front, a winding crown and a ring on top
    b = [xform(lathe('case', [(1e-4, -.040), (R*.55, -.038), (R*.84, -.029), (R*.97, -.012), (R, 0), (R*.97, .012), (R*.90, .021), (R*.82, .021), (R*.82, .010), (1e-4, .010)], GOLD_, 56), F), xform(hoop([(R*.80, .012), (R*.93, .014), (R*.955, .021), (R*.92, .029), (R*.85, .030), (R*.80, .024)], GOLD_, 56), F)]
    for k in range(48): a = 2*pi*k/48; b.append(xform(box((R*.992*cos(a), R*.992*sin(a), 0), (.0055, .0065, .016), GOLD_, .0012, M=R3(a, 4, 'Z')), F))      # milled edge
    b += [xform(dial_disc(R*.835, FACE), T3(C+V(.0125, 0)))]+[rod(C+V(0, R+.010), .0135, .026, GOLD_), rod(C+V(0, R+.032), .021, .020, GOLD_, 'Z', .004, 24)]+[box(C+Vector((.0212*cos(a), .0212*sin(a), R+.032)), (.0032, .0034, .017), GOLD_, .0008, M=R3(a, 4, 'Z')) for a in (2*pi*k/16 for k in range(16))]
    b.append(tube([C+Vector((0, .038*sin(a), R+.050-.034*cos(a))) for a in [.55+(2*pi-1.1)*k/32 for k in range(33)]], lambda t: .0062, GOLD_, 12)); b.append(tube([C+Vector((0, .0135*cos(a), -R-.006+.0135*sin(a))) for a in [2*pi*k/20 for k in range(21)]], lambda t: .0036, GOLD_, 8))
    b.append(xform(lathe('back', ball(.030, 0, 10, .35), BLUEH, 24, angle=180), T3(C+V(-.036, 0)) @ TO['X']))
    for k in range(6): b.append(xform(lathe('petal', ball(.014, 0, 8, .4), GLASS2, 12, angle=180), T3(C+Vector((-.034, .046*cos(k*pi/3), .046*sin(k*pi/3)))) @ TO['X']))      # an enamelled flower on its back
    part('WatchBody', b, root, C).data.uv_layers['UVMap'].active_render = True      # (joining switches the dial's picture off)
    for n, a, L, w, x in (('Hour', radians(150), .052, .0085, .0150), ('Minute', radians(30), .076, .0055, .0185)):      # ten past ten; blued steel, with a spade on the short one
        P = [(-w*.35, -.012), (-w*.35, L*.55), (-w, L*.70), (0, L), (w, L*.70), (w*.35, L*.55), (w*.35, -.012)]; q = prism([(p, z) for p, z in P], -.0012, .0012, BLUEH, .0004); q.data.transform(R3(pi/2, 4, 'Z')); q = xform(q, T3(C+V(x, 0)) @ R3(a-pi/2, 4, 'X'))
        part('Watch'+n, [q, xform(lathe('pin', ball(.0070 if n == 'Hour' else .0060, 0, 8, .5), GOLD_, 16, angle=180), T3(C+V(x+.001, 0)) @ TO['X'])], root, C+V(x, 0))
    # ---- wings: panes of coloured glass in gold, two on each side
    for s, n in ((1, 'L'), (-1, 'R')):
        hg = C+Vector((-.034, s*.060, .020)); w = []
        for ang, L, W, m, kn in ((.80, .400, .118, GLASS1, 3), (-.30, .275, .085, GLASS2, 2)):
            ax = Vector((cos(ang), sin(ang))); nv = Vector((-ax.y, ax.x)); N_ = 26; dx = .004 if ang < 0 else 0
            def shp(t, sd): return ax*(L*t)+nv*(sd*W*sin(pi*min(1, t)**1.45)**.75+.10*L*t*t*(1 if ang > 0 else -1) if 0 < t < 1 else .10*L*t*t*(1 if ang > 0 else -1))
            ol = [shp(.5-.5*cos(pi*k/N_), 1) for k in range(N_+1)]+[shp(.5+.5*cos(pi*k/N_), -1) for k in range(1, N_)]
            g = [prism([(s*q.x, q.y) for q in ol], -.0022+dx, .0022+dx, m, 0, 'Z'), tube([Vector((s*q.x, dx, q.y)) for q in ol+ol[:1]], lambda t: .0050, GOLD_, 8)]
            for f_ in (-.62, 0, .62): g.append(tube([Vector((s*q.x, dx, q.y)) for q in [shp(.02+.10*k, 0)+(shp(.02+.10*k, 1)-shp(.02+.10*k, 0))*f_*min(1, k/5) for k in range(9)]], lambda t: .0034*(1-.7*t), GOLD_, 6))      # veins
            for k in range(kn): c = shp(.93-.0*k, 0) if k == 0 else shp(.60+.0*k, .80 if k == 1 else -.80); g.append(xform(lathe('dew', ball(.0085, 0, 8, .6), GOLD_, 12, angle=180), T3((s*c.x, dx, c.y)) @ R3(pi/2, 4, 'X')))
            w += g
        for o in w: xform(o, T3(hg) @ R3(s*.34, 4, 'Z') @ R3(pi/2, 4, 'Z'))
        w.append(sphere(hg, .0140, GOLD_, 1, 12)); part('WatchWing_'+n, w, root, hg)
    # ---- the chain below it, with a little key at its end
    top = C+V(0, -R-.018); g = []
    for k in range(7):
        c = top+V(.010*sin(k*.9), -.0185*k); t = k % 2; g.append(tube([c+Vector((0 if t else .0080*cos(a), .0080*cos(a) if t else 0, .0135*sin(a))) for a in [2*pi*j/16 for j in range(17)]], lambda t: .0030, GOLD_, 7))
    e = top+V(.004, -.0185*7-.004); g += [tube([e+Vector((0, .0165*cos(a), .010*sin(a)-.004)) for a in [2*pi*j/24 for j in range(25)]], lambda t: .0042, GOLD_, 8), rod(e+V(0, -.040), .0052, .054, GOLD_, 'Z', .001, 12), box(e+Vector((0, .010, -.058)), (.0060, .016, .011), GOLD_, .001), box(e+Vector((0, .008, -.042)), (.0060, .012, .006), GOLD_, .001)]
    part('WatchChain', g, root, top); face_front(root); return root
toy, NAME = make_watch(), 'watch_fairy'
exec(open(SP+r'\toy_views.py').read())
