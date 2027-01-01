# Three women among the denizens in the same outfit, in purple, red and yellow: a scarf wound up over the jaws with one end down the front (over the jaw's slot) and one
# down the back, black hair, a hat with a folded paper bird on it, and black boots with gold buckles. Face, hair shell and skirt are viola.py's.
# blender -b --factory-startup --python scarf_ladies.py -- purple|red|yellow            -> assets\models\scarf_<colour>.glb; set NC_OUT to a folder for pictures
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'; WHO = next(k for k in ('purple', 'red', 'yellow') if k in sys.argv); read = lambda f: open(BS+f, encoding='utf8').read()
COAT_, SCARF_, STRIPE_ = {'purple': ((.130, .022, .270), (.400, .200, .640), (.90, .84, .70)), 'red': ((.420, .010, .014), (.760, .085, .060), (.90, .84, .70)), 'yellow': ((.830, .540, .015), (.940, .760, .300), (.96, .92, .80))}[WHO]
v_ = read('viola.py'); src = v_.split('# ---- her hair')[0]
for a, b in (("(.008, .165, .185)", repr(COAT_)), ("(.36, .075, .016)", "(.010, .009, .012)"), ("(.17, .035, .010)", "(.012, .010, .012)"), ("(.10, .27, .07)", "(.20, .085, .025)"), ("s*.0215, .1055", "s*.0225, .1085")): assert a in src, a; src = src.replace(a, b)
exec(src); SCARF, STRIPE, PAPER = mat('ScarfWool', SCARF_, 0, .85), mat('ScarfStripe', STRIPE_, 0, .85), mat('BirdPaper', (.94, .92, .86), 0, .8); BOOT = mat('BuckleStrap', (.045, .020, .010), 0, .45)
if WHO == 'purple':                                         # she has dark brown skin: face, nose and hands, and a deeper blush
    for n_, c_ in (('GAME_NC2_Face', (.150, .058, .026)), ('GAME_NC2_Nose', (.175, .066, .030)), ('GAME_NC2_Wood', (.150, .058, .026))): paint(n_, c_, .45)
    next(n for n in ROSE.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.36, .060, .045, 1)
# ---- black hair: the smooth shell, a fringe swept to one side, and a knot low at the back
exec(v_.split('# ---- her hair')[1].split('\n', 1)[1].split('for s in (1, -1):')[0].replace('.1375-.35*abs(c.x)', '(.1375-.35*abs(c.x) if abs(c.x) > .013 else .1445)'))
on_ = lambda x, k=0: cy-(max(0, .0345**2-min(abs(x), .0345)**2)**.5)*.97-k
for pts, r in (([(-.0120, .1415), (-.0020, .1400), (.0120, .1365), (.0240, .1300), (.0320, .1200)], .0056), ([(-.0110, .1405), (.0010, .1365), (.0130, .1315), (.0245, .1235), (.0322, .1120)], .0046), ([(-.0060, .1405), (.0100, .1400), (.0220, .1360), (.0325, .1290)], .0050),
  ([(-.0100, .1415), (-.0190, .1380), (-.0265, .1310), (-.0322, .1190)], .0054), ([(-.0090, .1405), (-.0170, .1350), (-.0250, .1260), (-.0322, .1120)], .0042), ([(-.0110, .1420), (-.0220, .1400), (-.0325, .1310)], .0046)):
    p_ = smooth([(x, on_(x, .0006), z) for x, z in pts]); n_ = len(p_); new.append(tube(p_, [r*(.45+.55*sin(pi*(.12+.80*i/(n_-1)))) for i in range(n_)], HAIR, 10, .55))
for s in (1, -1):                                          # a lock down each side, into the scarf
    for a0, r in ((1.00, .0050), (1.16, .0058), (1.32, .0058), (1.48, .0058), (1.62, .0050)):
        p_ = smooth([(s*q*sin(a), cy-q*cos(a), z) for a, z, q in ((a0+.10, .1395-s*.0028, .0270), (a0+.08, .1365-s*.0024, .0322), (a0+.03, .1260, .0345), (a0, .1120, .0345), (a0+.03, .1030, .0335), (a0+.03, .0950, .0300))]); n_ = len(p_); new.append(tube(p_, [r*(.88+.12*sin(pi*i/(n_-1))) for i in range(n_)], HAIR, 10, .6))
BUN = Vector((0, .0300, .1230)); new.append(egg(BUN, (.0135, .0100, .0120), HAIR))
for k in range(3): new.append(tube([BUN+Vector(((.0122-.0034*k)*cos(b), .0028+.0034*k, (.0110-.0032*k)*sin(b))) for b in [2*pi*q/16 for q in range(17)]], .0027, HAIR, 8))
# ---- the hat: a round crown, a brim that dips in front, a band, and the bird on top
H_ = T3((0, -.0040, .1448)) @ R3(radians(-5), 4, 'X') @ R3(radians(5), 4, 'Y')
def brim(r, z, n=64): return [Vector((r*cos(2*pi*k/n), r*sin(2*pi*k/n), z-.0045*(r/.046)**3*abs(sin(2*pi*k/n)))) for k in range(n)]
hat = [obj('brim', rings([brim(r, z) for r, z in ((.0250, .0000), (.0450, .0000), (.0468, .0010), (.0450, .0024), (.0270, .0030))], False), TEAL, 60), obj('edge', rings([brim(r, z) for r, z in ((.0452, -.0004), (.0474, .0002), (.0474, .0020), (.0452, .0028), (.0452, -.0004))], False), GOLD, 60),
  lathe('crown', [(.0001, .0005), (.0325, .0005), (.0318, .0120), (.0308, .0162), (.0296, .0188), (.0274, .0211), (.0240, .0227), (.0190, .0235), (.0120, .0238), (.0001, .0236)], TEAL, 48), lathe('band', [(.0322, .0024), (.0336, .0026), (.0332, .0086), (.0316, .0088)], SCARF, 48)]
def fold(tris, m, t=.0005):                                # folded paper: flat facets, each with a little thickness
    bm = bmesh.new()
    for a, b, c in tris:
        a, b, c = Vector(a), Vector(b), Vector(c); n_ = (b-a).cross(c-a).normalized()*t; A = [bm.verts.new(p+n_) for p in (a, b, c)]; B = [bm.verts.new(p-n_) for p in (a, b, c)]; bm.faces.new(A); bm.faces.new(B[::-1])
        for i in range(3): bm.faces.new((A[i], B[i], B[(i+1) % 3], A[(i+1) % 3]))
    return obj('bird', bm, m, 1)
tris = []                                                  # she looks to -y; x is the span
for s in (1, -1):
    keel, back, nose_, rump, side_ = (0, -.001, 0), (0, .001, .0125), (0, -.0110, .0080), (0, .0110, .0080), (s*.0062, 0, .0070)
    tris += [(keel, side_, nose_), (keel, rump, side_), (nose_, side_, back), (rump, back, side_)]
    nb, nt = (s*.0026, -.0090, .0090), (0, -.0185, .0235); tris += [(nose_, nb, nt), (nb, (0, -.0070, .0115), nt)]                # neck
    tris += [(nt, (s*.0019, -.0180, .0205), (0, -.0262, .0190)), (nt, (0, -.0175, .0190), (s*.0019, -.0180, .0205))]             # head and beak, folded down
    tb = (s*.0032, .0085, .0095); tris += [(rump, (0, .0245, .0225), tb), (tb, (0, .0245, .0225), (0, .0060, .0118))]            # tail
    w0, w1, tip, mid = (s*.0030, -.0075, .0100), (s*.0030, .0075, .0100), (s*.0290, .0045, .0250), (s*.0150, -.0010, .0195); tris += [(w0, mid, w1), (w1, mid, tip), (w0, (s*.0200, -.0060, .0200), mid), (mid, (s*.0200, -.0060, .0200), tip)]      # wings
bird = xform(fold(tris, PAPER), T3((0, -.002, .0222)) @ R3(radians(28), 4, 'Z') @ Matrix.Scale(1.12, 4)); hat.append(bird)
new += [xform(o, H_) for o in hat]
# ---- the scarf: four soft turns; the two upper ones cover both jaws and go with the head, the lower ones lie on the shoulders
def turn(z, rx, ry, h_, th, tilt, ph, n=72, seg=14):
    rs = []
    for k in range(n):
        a = 2*pi*k/n; d = Vector((cos(a), sin(a), 0)); zz = z+tilt[0]*cos(a)+tilt[1]*sin(a); c = Vector((rx*cos(a), -.0040+ry*sin(a), zz)); r_ = []
        for q in range(seg):
            f = 2*pi*q/seg; wr = 1+.16*sin(3*a+ph+2*f)+.10*sin(7*a+ph*2-3*f); r_.append(c+d*th*cos(f)*wr+Vector((0, 0, h_*sin(f)*(1+.07*sin(4*a+ph)))))
        rs.append(r_)
    return obj('turn', rings(rs+[rs[0]], False), SCARF, 80)
new += [turn(.1000, .0352, .0342, .0062, .0046, (.0012, .0006), .4), turn(.0935, .0362, .0352, .0062, .0052, (-.0016, 0), 2.1)]
wool = [turn(.0875, .0368, .0352, .0058, .0056, (.0014, .0008), 3.6), turn(.0815, .0330, .0318, .0050, .0050, (-.0010, 0), 5.0)]
def tail(path, w0, w1, side=-1, folds=2.5, th=.0011, nx=18):   # a hanging end: soft folds, two stripes, a fringe; side -1 = in front, 1 = behind
    way = smooth(path, 6); n_ = len(way); out = []
    def row(i):
        u = i/(n_-1); w = w0+(w1-w0)*min(1, u*1.6); amp = .0013*(1-.35*u); f = [(-1+2*q/nx) for q in range(nx+1)]; y = lambda x: side*(amp*cos(folds*pi*x+.5)-.0016*x*x)
        return [way[i]+Vector((x*w, y(x)+side*th, 0)) for x in f]+[way[i]+Vector((x*w, y(x)-side*th, 0)) for x in f[::-1]]
    cuts = [0, n_-8, n_-6, n_-4, n_-2, n_-1]
    for j, (a, b) in enumerate(zip(cuts, cuts[1:])): out.append(obj('tail', rings([row(i) for i in range(a, b+1)]), STRIPE if j in (1, 3) else SCARF, 60))
    last = row(n_-1)
    for q in range(0, nx+1, 2): p = (last[q]+last[2*nx+1-q])/2; out.append(tube([p+Vector((0, 0, .0006)), p+Vector((.0002*(q % 3-1), side*.0003, -.0030)), p+Vector((.0005*(q % 3-1), side*.0005, -.0058))], [.0009, .0010, .0005], SCARF, 6))
    return out
wool += tail([(0, -.0375, .0870), (0, -.0418, .0810), (.0004, -.0385, .0720), (.0008, -.0370, .0620), (.0010, -.0385, .0540), (.0010, -.0410, .0470)], .0148, .0156)
wool += tail([(.0205, .0275, .0865), (.0210, .0318, .0805), (.0212, .0305, .0720), (.0214, .0300, .0620), (.0216, .0330, .0540), (.0218, .0365, .0450)], .0092, .0098, 1, 2.0)
onto('Head', new); onto('Spine', wool)
# ---- the pleated skirt with its gold hem
exec(v_.split('# ---- a pleated skirt')[1].split('\n', 1)[1].split('# ---- lace')[0])
# ---- boots: a strap across each, with a big gold buckle in front
for s, k in ((1, 'Leg_L'), (-1, 'Leg_R')):
    o = P[k]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if o.data.materials[f.material_index].name == 'NC2_GoldGloss'], context='FACES'); bm.to_mesh(o.data); bm.free()      # the soldier's small side buckle goes
    bt = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [list(f.vertices) for f in o.data.polygons]); cx = s*.01430
    def R_(a, z): d = Vector((sin(a), -cos(a), 0)); q = bt.ray_cast(Vector((cx, 0, z))+d*.06, -d); return (.06-q[3]) if q[0] else .0138
    def at_(a, z, e=0): r = R_(a, z)+e; return Vector((cx+r*sin(a), -r*cos(a), z))
    Z0, n_ = .0178, 40; A_ = [2*pi*q/n_ for q in range(n_)]
    strap = obj('strap', rings([[at_(a, Z0+dz, e) for a in A_] for dz, e in ((-.0021, -.0006), (-.0021, .0009), (.0021, .0009), (.0021, -.0006))], False), BOOT, 40)
    bw, bh = .0052, .0042; yb = min(at_(a, Z0+dz).y for a in (-.3, 0, .3) for dz in (-bh, 0, bh))-.0016; c_ = Vector((cx, yb, Z0)); q_ = [c_+Vector((x*bw, 0, z*bh)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fr = [tube([q_[i], q_[(i+1) % 4]], .00125, GOLD, 8) for i in range(4)]+[egg(p, (.00145, .00135, .00145), GOLD, None, 6, 10) for p in q_]+[tube([c_+Vector((-bw, -.0004, 0)), c_+Vector((bw*.95, -.0008, 0))], .0009, GOLD, 8)]; onto(k, [strap]+fr)
# ---- saved with the denizens' own clips
NAME = 'Scarf'+WHO.capitalize()
g_ = read('gregg.py').split("# ---- saved with the denizens' own clips")[1].replace("'Gregg_", "'"+NAME+"_").replace(r'\gregg.glb', r'\scarf_'+WHO+'.glb').replace("'GREGG tris'", "'SCARF tris'").replace(r'\\gregg_', r'\\scarf_'+WHO+'_')
exec(g_.replace("('3walk', -.7, 'Walk', 7)", "('3walk', -.7, 'Walk', 7), ('4chomp', .35, 'Chomp', 6), ('5chomp', -1.2, 'Chomp', 10)")
  .replace('(.42, .48, .55, 1)', '(.20, .26, .30, 1)').replace('l.energy = 3.2', "l.energy = 4.2; S.view_settings.view_transform = 'Standard'").replace("q.mute = q.name != act", "q.mute = not act or not q.name.startswith(act)"))
