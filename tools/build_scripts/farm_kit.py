# The small farm in Lantern Village: a straw-bed shelter for Wheat the yeti, the gate with its sign, a scarecrow, a straw bale, a wheelbarrow, a ridge of earth, the crops (wheat, cabbage, carrots, pumpkin), and Wheat's straw hat.
# blender -b --factory-startup --python farm_kit.py          -> assets\models\farm_kit.glb (then town_kit.py); set NC_OUT to a folder for a picture of all pieces
# Plants look real (plant_textures.py farm), made things look like painted toys. Lengths here are metres; toy size is a fifth of that.
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'; exec(open(BS+'forest_village.py', encoding='utf8').read().split('\ndef cottage_forest')[0])
U = .2; v3 = lambda p: tuple(q*U for q in p)
bb = lambda c, s, m, e=.02, ax=None: box(v3(c), v3(s), m, e*U, *([ax] if ax else []))
rr = lambda c, r, l, m, ax='Z', seg=12: rod(v3(c), r*U, l*U, m, ax, min(.004, r*U*.3), seg)
pipe = lambda P, r, m, n=8: tube([v3(p) for p in P], lambda t: r*U, m, n)
STRAW, STRAW2, STRAWD = mat('Straw', (.72, .50, .17), 0, .85), mat('StrawLight', (.84, .64, .27), 0, .85), mat('StrawDark', (.50, .32, .10), 0, .9)
SACK, INKY, SOIL = mat('Sackcloth', (.62, .50, .33), 0, .9), mat('LampBlack', (.02, .022, .028), 0, .4), mat('FarmSoil', (.135, .082, .048), 0, .95)
ORANGE, LEAFY = mat('PaintOrange', (.80, .27, .03), 0, .4), mat('PaintLeaf', (.10, .30, .06), 0, .5); RIND, RIND2, STALK = mat('PumpkinRind', (.74, .235, .025), 0, .42), mat('PumpkinRindPale', (.70, .33, .06), 0, .45), mat('PumpkinStalk', (.20, .23, .085), 0, .8); ROOT = mat('CarrotRoot', (.78, .25, .035), 0, .55)
SIGNP, SIGNC, SIGNG, GRAIN = wood('FarmSignPurple', (.34, .12, .42), .34, .6, .1), wood('FarmSignCream', (.86, .78, .60), .3, .6, .1), wood('FarmSignGreen', (.09, .33, .13), .34, .6, .1), mat('FarmSignGrain', (.84, .60, .20), 0, .6)      # the signs: these are never trimmed (slim_all.ps1)
EAR = natural('Crop_Wheat', 'wheat_bunch.png', .4, .75); BROAD = natural('Crop_Leaf', 'leaf_broad.png', .4, .6); TOPS = natural('Crop_Tops', 'grass_tuft.png', .4, .75)
G = random.Random(31)
def straws(n, where, l=.34, ms=None):                      # loose straws: where() = a point and roughly which way is out
    out = []
    for _ in range(n):
        p, o = where(); d = (rvec()+o*.55).normalized(); q = Vector(p); L = l*G.uniform(.6, 1.2); m = G.choice(ms or (STRAW, STRAW2, STRAW2)); a = d.orthogonal().normalized()*.011; b = d.cross(a); P = [v3(q+d*(-L*.3)+a), v3(q+d*(-L*.3)-a*.5+b), v3(q+d*(-L*.3)-a*.5-b), v3(q+d*L*.7)]
        out.append(raw('straw', [Vector(k) for k in P], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [(0, 0)]*4, m))
    return out
def upright(name, w, h, m, n, lean=.10, low=0, seed=1):    # a bunch of standing cards, lit like the ground they stand on, like the grass: the picture's bottom is on the ground
    r = random.Random(seed); vs, fs, uv, nr = [], [], [], []
    for k in range(n):
        a = pi*k/n+r.uniform(-.2, .2); d = Vector((cos(a), sin(a), 0)); o = Vector((-d.y, d.x, 0)); t = o*lean*r.choice((-1, 1)); c = o*r.uniform(-.06, .06)
        for e in (1, -1):                                  # a front and a back, each lit from above: one card seen from behind would be dark
            b = len(vs)
            for x, z in ((-.5, 0), (.5, 0), (.5, 1), (-.5, 1)): vs.append(Vector(v3(c-o*e*.004+d*x*w+t*z*h+Vector((0, 0, low+z*h))))); uv.append((x+.5, z)); nr.append(Vector((0, 0, 1)))
            fs.append((b, b+1, b+2, b+3)[::e])
    return raw(name, vs, fs, uv, m, nr)
def leaf_at(p, out, up, w, l, cup=.25, rows=4):            # one broad leaf that bends over outwards
    out = out.normalized(); side = out.cross(Vector((0, 0, 1))).normalized(); vs, fs, uv = [], [], []
    for i in range(rows+1):
        t = i/rows; a = up*(1-t*1.15); c = Vector(p)+out*l*t*cos(up*.55)*(.55+.45*t)+Vector((0, 0, l*(sin(up)*t-.55*t*t*(1.3-up*.7))))
        for j in (-1, 0, 1): vs.append(Vector(v3(c+side*j*w/2+Vector((0, 0, cup*w*.5*abs(j)))-out*cup*.3*w*abs(j)))); uv.append((.5+j*.5, t))
    for i in range(rows):
        for j in range(2): b = i*3+j; fs.append((b, b+1, b+4, b+3))
    return raw('leaf', vs, fs, uv, BROAD)

def crop_wheat(): root = empty('crop_wheat'); part('CropWheatMesh', [upright('w', .66, 1.02, EAR, 3, .07, -.02, 3)], root); return root
def crop_cabbage():
    root = empty('crop_cabbage'); g = []
    for ring_, n, w, l, up, z in ((0, 7, .30, .32, .55, .02), (1, 6, .27, .27, .95, .05), (2, 5, .22, .22, 1.35, .09)):
        for k in range(n): a = 2*pi*(k+.37*ring_)/n; o = Vector((cos(a), sin(a), 0)); g.append(leaf_at(o*(.03+.015*(2-ring_))+Vector((0, 0, z)), o, up, w, l, .35))
    g.append(sphere(v3((0, 0, .165)), .125*U, mat('CabbageHeart', (.33, .46, .17), 0, .6), .92, 12)); part('CropCabbageMesh', g, root); return root
def crop_carrot(): root = empty('crop_carrot'); part('CropCarrotMesh', [upright('c', .34, .38, TOPS, 3, .12, 0, 5), lathe('c', [(1e-4, 0), (.034*U, .002*U), (.040*U, .030*U), (.022*U, .052*U), (1e-4, .054*U)], ROOT, 9)], root); return root
def gourd(x, y, r, m, a0=0, tilt=0):                       # ribs all round, a dent at the top and a bent, woody stalk
    n, k = 40, 9; R = []
    for j in range(k+1):
        b = -pi/2+pi*j/k; w = lambda c: r*(cos(b)+.02)*(1-.09*(1-abs(sin(5*c))**.55)*cos(b)); z = r*.78*(sin(b)-.24*max(0, sin(b))**6)+r*.72; R.append([Vector((w(c)*cos(c), w(c)*sin(c), z)) for c in [2*pi*i/n for i in range(n)]])
    o = obj('gourd', rings([[q*U for q in ring_] for ring_ in R]), m, 70); s = pipe([(0, 0, r*1.28), (.01, 0, r*1.52), (.05*r/.25, .01, r*1.74)], r*.12, STALK, 6); return put([o, s], T3(v3((x, y, 0))) @ RZ(a0) @ R3(tilt, 4, 'X'))
def crop_pumpkin():
    root = empty('crop_pumpkin'); g = gourd(0, 0, .25, RIND, .4, .10)+gourd(.38, .22, .15, RIND2, 1.4, -.12); g.append(pipe([(.05, .01, .40), (-.10, .20, .22), (-.35, .28, .05), (-.55, .12, .05)], .012, STALK, 5))
    for x, y, a, s in ((-.34, .20, 2.2, 1), (-.48, -.02, 3.4, .85), (.12, .36, 1.3, 1), (-.10, -.36, 4.6, .9), (.42, -.14, 5.6, .8), (.58, .34, .4, .7)): g.append(pipe([(x*.8, y*.8, .02), (x, y, .17*s)], .008, STALK, 4)); g.append(leaf_at((x-.10*s*cos(a), y-.10*s*sin(a), .17*s), Vector((cos(a), sin(a), 0)), .35, .36*s, .34*s, .18))
    part('CropPumpkinMesh', g, root); return root
def farm_row():                                            # a ridge of earth, 1 m long, lumpy
    root = empty('farm_row'); n, k = 9, 6; vs, fs, uv = [], [], []
    for i in range(n+1):
        for j in range(k+1): t = 2*j/k-1; e = min(1, 6*min(i, n-i)/n+.25); vs.append(Vector(v3((i/n-.5, t*.24, max(-.02, (.085+G.uniform(-.014, .014))*(1-t*t)*e+(-.02 if abs(t) == 1 else 0)))))); uv.append((i/n, j/k))
    for i in range(n):
        for j in range(k): b = i*(k+1)+j; fs.append((b, b+k+1, b+k+2, b+1))
    part('FarmRowMesh', [raw('row', vs, fs, uv, SOIL)], root); return root
def bale(x, y, z, a=0):                                    # pressed straw with two cords round it
    g = [bb((0, 0, .22), (.86, .46, .43), STRAW, .05)]+[bb((s*.22, 0, .22), (.025, .475, .445), TOWNP, .006) for s in (1, -1)]
    def where(): f = G.randrange(5); u, w = G.uniform(-.38, .38), G.uniform(-.18, .18); return ((u, w, .43), Vector((0, 0, 1))) if f == 0 else ((u, (-1)**f*.23, .22+w), Vector((0, (-1)**f, 0))) if f < 3 else (((-1)**f*.43, w, .22+w), Vector(((-1)**f, 0, 0)))
    return put(g+straws(60, where, .16), T3(v3((x, y, z))) @ RZ(a))
def straw_bale(): root = empty('straw_bale'); part('StrawBaleMesh', bale(0, 0, 0), root); return root
def farm_shelter():                                        # three board walls, an open front, a mossy roof and a big bed of straw: this is where Wheat sleeps
    root = empty('farm_shelter'); W, D, H, A = 1.35, 1.10, 1.95, radians(38); ridge = H+W*math.tan(A); g = []; n = 9; q = random.Random(5)
    for k in range(n): u = (k-(n-1)/2)*2*W/n; top = ridge-abs(u)*math.tan(A)-.16; g.append(bb((u, D-.03, top/2+.03), (2*W/n-.02, .06, top), PLANK if k % 3 else PLANK2, .015, 'Z'))
    for e in (1, -1):
        for k in range(7): g.append(bb((e*(W-.03), (k-3)*2*D/7, H/2+.03), (.06, 2*D/7-.02, H), PLANK if (k+(e > 0)) % 3 else PLANK2, .015, 'Z'))
        g += [rr((e*W, y*D, H/2+.02), .085, H+.06, RAIL2) for y in (1, -1)]+[rr((e*W, 0, H+.02), .07, 2*D+.5, RAIL2, 'Y')]
    g += [rr((0, -D, H+.02), .07, 2*W+.2, RAIL2, 'X'), rr((0, -D, (H+ridge)/2), .05, ridge-H-.1, RAIL2)]+mossy_roof(q, W*U, (D+.35)*U, ridge*U, A, .25*U, 7, 7)
    # a board over the front with an ear of wheat on it, in the town's colours
    g += [bb((0, -D-.09, H+.10), (1.02, .05, .34), SIGNG, .03, 'X')]+[pipe([(-.34, -D-.13, H+.08), (0, -D-.13, H+.12), (.20, -D-.13, H+.10)], .012, GRAIN, 6)]
    for k in range(7):
        for s in (1, -1): g.append(xform(sphere((0, 0, 0), .036*U, GRAIN, 1, 8), T3(v3((.05+.05*k, -D-.13, H+.115-.008*k+s*.034))) @ R3(-s*.5, 4, 'Y') @ Matrix.Diagonal((1.5, .6, .75, 1))))
    # the bed: a heap with a hollow where somebody heavy lies every night, and a knitted blanket over the edge
    P = [(1e-4, .17), (.35, .18), (.62, .30), (.80, .32), (.98, .18), (1.08, 0)]; g.append(xform(lathe('heap', [(r*U, z*U) for r, z in P[::-1]], STRAW, 26), T3(v3((0, .02, 0))) @ Matrix.Diagonal((1.08, .88, 1, 1))))
    def where(): a = G.uniform(0, 6.28); r = G.uniform(.1, 1.02); z = float(np.interp(r, [p[0] for p in P], [p[1] for p in P])); return (r*cos(a)*1.08, r*sin(a)*.88+.02, z), Vector((cos(a)*(r-.55), sin(a)*(r-.55), .5))
    g += straws(260, where, .34)
    for k in range(5): g.append(xform(bb((0, 0, 0), (.62, .135, .035), (TOWNP, CREAM)[k % 2], .015), T3(v3((.50, -.66-.105*k*.8, .36-.062*k))) @ RZ(.12) @ R3(.45, 4, 'X')))
    g += put(bale(0, 0, 0), T3(v3((-1.95, .55, 0))) @ RZ(pi/2+.08))+put(bale(0, 0, 0), T3(v3((-1.93, .52, .43))) @ RZ(pi/2-.20)); part('FarmShelterMesh', g, root); return root
def farm_gate():                                           # two trunks with a beam across the way in, and a hanging board with a pumpkin on it; the opening is 2 m wide
    root = empty('farm_gate'); g = []; X, H = 1.0, 2.75
    for s in (1, -1): g += [rr((s*X, 0, H/2-.05), .10, H+.1, RAIL2, seg=14), rr((s*X, 0, .10), .15, .20, STONE[0], seg=9), xform(rr((0, 0, 0), .05, .62, RAIL), T3(v3((s*(X-.20), 0, H-.28))) @ R3(-s*.78, 4, 'Y'))]
    g += [rr((0, 0, H), .095, 2.75, RAIL, 'X', 14)]+[rr((s*1.38, 0, H), .078, .02, OAK, 'X', 14) for s in (1, -1)]
    Z = H-.55; g += [bb((0, 0, Z), (.98, .06, .56), SIGNP, .05, 'X'), bb((0, 0, Z), (.86, .075, .44), SIGNC, .02, 'X')]+[pipe([(s*.38, 0, Z+.25), (s*.38, 0, H-.05)], .012, INKY, 6) for s in (1, -1)]
    for y in (1, -1): g += [xform(sphere((0, 0, 0), .115*U, ORANGE, 1, 10), T3(v3((k*.085, y*.036, Z-.03))) @ Matrix.Diagonal((.72, .22, 1.15, 1))) for k in (-1, 1, 0)]+[pipe([(0, y*.045, Z+.09), (.03, y*.045, Z+.16)], .020, LEAFY, 6), pipe([(.03, y*.045, Z+.12), (.14, y*.045, Z+.16), (.22, y*.045, Z+.10)], .010, LEAFY, 6)]
    part('FarmGateMesh', g, root); return root
def scarecrow():                                           # meant to look frightening. It waves
    root = empty('scarecrow'); g = [rr((0, 0, .90), .045, 1.8, RAIL2), rr((0, 0, 1.28), .035, 1.35, RAIL2, 'X')]
    g.append(xform(lathe('shirt', [(.23*U, 0), (.25*U, .03*U), (.20*U, .30*U), (.17*U, .52*U), (.07*U, .62*U), (.04*U, .63*U)], TOWNP, 18), T3(v3((0, 0, .80))) @ Matrix.Diagonal((1, .72, 1, 1)))); g.append(bb((.09, -.155, 1.00), (.14, .02, .14), TOWNG, .01))
    for s in (1, -1): g.append(xform(lathe('sleeve', [(.095*U, 0), (.105*U, .02*U), (.085*U, .25*U), (.095*U, .46*U), (.08*U, .47*U)], TOWNP, 12), T3(v3((s*.10, 0, 1.29))) @ R3(s*pi/2, 4, 'Y')))
    g += [sphere(v3((0, 0, 1.60)), .175*U, SACK, 1.08, 14), rr((0, 0, 1.425), .075, .05, TOWNG)]+[xform(disc(.030*U, -.004*U, .004*U, INKY, .001, 12), T3(v3((s*.062, -.166, 1.64))) @ R3(-.10, 4, 'X')) for s in (1, -1)]+[pipe([(-.085, -.150, 1.56), (0, -.172, 1.53), (.085, -.150, 1.56)], .007, INKY, 5)]
    g += [xform(x_, T3(v3((0, .01, 1.70))) @ R3(.14, 4, 'Y')) for x_ in hat_(.17, .30, .17)]
    for s in (1, -1): g += straws(22, lambda: ((s*.60, 0, 1.28), Vector((s*1.6, 0, 0))), .24)
    g += straws(34, lambda: ((G.uniform(-.2, .2), G.uniform(-.14, .14), .80), Vector((0, 0, -1.6))), .26)+straws(16, lambda: ((G.uniform(-.12, .12), G.uniform(-.1, .1), 1.43), Vector((0, 0, -.6))), .14); part('ScarecrowMesh', g, root); return root
def hat_(r, brim, h, band=None, sag=.18, m=None, n=30):                  # a straw hat in metres, its brim a little lower at the edge; rings of plait
    prof = [(r*.55, 0), (brim, -sag*(brim-r)), (brim+.008, -sag*(brim-r)+.008), (brim, -sag*(brim-r)+.018), (r*1.06, .020), (r*1.0, .035), (r*.94, h*.72), (r*.78, h*.94), (r*.40, h), (1e-4, h*.97)]
    g = [lathe('hat', [(a*U, b*U) for a, b in prof], m or STRAW2, n), lathe('band', [(a*U, b*U) for a, b in ((r*1.0, .026), (r*1.07, .028), (r*1.03, .028+h*.24), (r*.95, .028+h*.24))], band or TOWNG, n)]
    for k in range(3): q = r*1.08+(brim-r*1.08)*(k+1)/3.4; z = .020+(-sag*(brim-r)-.002)*(q-r*1.06)/(brim-r*1.06); g.append(pipe([(q*cos(a), q*sin(a), z+.004) for a in [2*pi*i/n for i in range(n+1)]], .0055*max(1, r/.17), m or STRAW, 4))
    return g
def barrow():                                              # painted green, one red wheel, and a load of pumpkins
    root = empty('farm_barrow'); g = [bb((0, .05, .40), (.56, .74, .05), TOWNG, .015, 'Y'), bb((0, -.34, .52), (.56, .05, .26), TOWNG, .015, 'X')]+[xform(bb((0, 0, 0), (.05, .78, .24), TOWNG, .015, 'Y'), T3(v3((s*.29, .04, .52))) @ R3(s*.16, 4, 'Y')) for s in (1, -1)]
    for s in (1, -1): g += [pipe([(s*.10, -.66, .22), (s*.20, -.30, .35), (s*.25, .45, .40), (s*.27, .98, .52)], .026, RAIL, 8), rr((s*.27, 1.00, .525), .034, .16, TOWNP, 'Y'), pipe([(s*.24, .36, .40), (s*.27, .44, .02)], .024, RAIL2, 8)]
    g += put([disc(.20*U, -.03*U, .03*U, RED, .003, 26), disc(.13*U, -.034*U, .034*U, CREAM, .002, 22), disc(.04*U, -.06*U, .06*U, GOLD, .002, 12)], T3(v3((0, -.66, .205))) @ RZ(pi/2)); g += put(gourd(-.10, -.10, .19, RIND, 1), T3(v3((0, 0, .42))))+put(gourd(.14, .16, .15, RIND2, 2, .2), T3(v3((0, 0, .42))))+put(gourd(-.12, .26, .12, RIND, 3, -.2), T3(v3((0, 0, .42)))); part('FarmBarrowMesh', g, root); return root
def wheat_hat():                                           # Wheat wears this one: it hangs on the yeti's head, in the yeti's own size (no enlarging), 0 = where the head turns
    global U; root = empty('wheat_hat'); old, U = U, 1.0; g = put(hat_(.066, .122, .074, mat('WheatHatBand', (.19, .05, .265), 0, .6), .10, mat('WheatHatStraw', (.84, .64, .27), 0, .85), 20), T3((0, -.012, .176)) @ R3(.10, 4, 'X') @ R3(.13, 4, 'Y')); U = old; part('WheatHatMesh', g, root); return root
def yam_hat():                                             # Yam's: a knitted purple cap with two green leaves on top, like the vegetable
    global U; root = empty('yam_hat'); old, U = U, 1.0; P_, B_, L_ = mat('YamHatWool', (.30, .075, .33), 0, .95), mat('YamHatRim', (.19, .045, .225), 0, .95), mat('YamHatLeaf', (.10, .33, .07), 0, .7)
    g = [lathe('h', [(.078, -.004), (.086, .004), (.086, .020), (.078, .027)], B_, 24, angle=40), lathe('h', [(.080, .020), (.078, .040), (.064, .066), (.038, .084), (1e-4, .091)], P_, 24, angle=60), rod((0, 0, .098), .0075, .030, L_, 'Z', .001, 8)]
    for a, t in ((.5, .75), (.5+pi, .9)): g.append(xform(prism([(0, 0), (.019, .018), (.021, .036), (0, .064), (-.021, .036), (-.019, .018)], -.003, .003, L_, .001), T3((0, 0, .108)) @ RZ(a) @ R3(t, 4, 'X')))
    g = put(g, T3((0, -.008, .172)) @ R3(.14, 4, 'X') @ R3(-.16, 4, 'Y')); U = old; part('YamHatMesh', g, root); return root

# the name sign over the door of the tree stump house (0 = the middle of the board), and the little board that is nailed to its end once Yam lives there
_src = open(BS+'station.py', encoding='utf8').read(); exec(_src[_src.index('def text('):].split('\ndef ')[0]); FULL = False      # (flat letters, painted on)
def letters(s, h, x, z, y, m, tilt=0): return xform(text(s, h*U, m, .03*U, fine=2), T3(v3((x, -y, z))) @ R3(tilt, 4, 'Y'))
def dill_sign():
    root = empty('dill_sign'); g = [bb((0, 0, 0), (1.72, .07, .43), SIGNP, .05, 'X'), bb((0, 0, 0), (1.60, .10, .31), SIGNC, .02, 'X'), letters('Dill & Wheat', .25, 0, 0, .052, SIGNG)]
    g += [rr((s*.79, -.058, 0), .018, .02, INKY, 'Y', 8) for s in (1, -1)]; part('DillSignMesh', g, root); return root
def dill_sign_yam():
    root = empty('dill_sign_yam'); a = .13; B = T3(v3((1.10, -.075, -.05))) @ R3(a, 4, 'Y')
    g = [xform(bb((0, 0, 0), (.72, .05, .30), SIGNG, .04, 'X'), B), xform(bb((0, -.012, 0), (.64, .05, .22), SIGNC, .02, 'X'), B), letters('& Yam', .205, 1.10, -.05, .116, SIGNP, a)]
    g += [xform(rr((s*.315, -.04, .0), .016, .02, INKY, 'Y', 8), B) for s in (1, -1)]; part('DillSignYamMesh', g, root); return root

ROOTS = {f.__name__: f() for f in (crop_wheat, crop_cabbage, crop_carrot, crop_pumpkin, farm_row, straw_bale, farm_shelter, farm_gate, scarecrow, wheat_hat, yam_hat, dill_sign, dill_sign_yam)}; ROOTS['farm_barrow'] = barrow()
for n, r in ROOTS.items():
    k_ = 1 if n in ('wheat_hat', 'yam_hat') else K*UP
    for o in r.children_recursive:
        o.location *= k_
        if o.type == 'MESH': o.data.transform(Matrix.Scale(k_, 4))
bpy.context.view_layer.update(); ALL = [o for r in ROOTS.values() for o in [r]+list(r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for n, r in ROOTS.items(): P = [o.matrix_world @ v.co for o in r.children_recursive for v in o.data.vertices]; print('SIZE', n, [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in r.children_recursive for p in o.data.polygons))
for i in {q.image for o in ALL if o.data for m in o.data.materials for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'}:
    if i.size[0] > 256 and not any(w in i.name for w in ('wheat', 'broad')): i.scale(256, 256); i.pack()
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\farm_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO'); print('GLB', os.path.getsize(f_)//1024, 'KB')
if 'NC_OUT' not in os.environ: print('ALLDONE'); sys.exit()
# ---- a picture of all pieces, and the hat on the yeti
at = {'farm_shelter': (-1.4, 2.5), 'farm_gate': (3.2, 1.2), 'scarecrow': (1.3, 1.0), 'farm_barrow': (.6, -1.2), 'straw_bale': (-3.9, 0), 'crop_pumpkin': (2.2, -1.4), 'crop_cabbage': (3.5, -1.4), 'crop_carrot': (4.3, -1.4), 'farm_row': (-2.4, -1.5), 'crop_wheat': (-1.0, -1.3), 'dill_sign': (-3.2, -3.2), 'dill_sign_yam': (-3.2, -3.2)}
for n, (x, y) in at.items(): ROOTS[n].location = (x, y, .5*n.startswith('dill'))
for k in range(24): c = bpy.data.objects.new('w', ROOTS['crop_wheat'].children[0].data); c.location = (5.0+.42*(k % 6)+G.uniform(-.1, .1), 1+.45*(k//6)+G.uniform(-.1, .1), 0); c.rotation_euler.z = G.random()*6; S.collection.objects.link(c)
old = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\plush_yeti.glb'); new = [o for o in S.objects if o not in old]; bpy.context.view_layer.update(); hd = next(o for o in new if o.name.startswith('YetiHead')); h_ = ROOTS[os.environ.get('HAT', 'wheat_hat')]; h_.parent = hd; h_.rotation_mode = 'XYZ'
for o in new:
    if o.parent is None: o.location = (-2.7, -2.0, 0); o.scale = (2,)*3
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.50, .58, .72, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.4; l.angle = .06; aim(bpy.data.objects.new('Sun', l), (-9, -13, 12), (0, 0, 0)); bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('floor', (.16, .19, .08), 0, .9))
c = bpy.data.cameras.new('c'); c.lens = 32; S.camera = aim(bpy.data.objects.new('c', c), (1.2, -9.5, 4.0), (1.2, 0, .9)); S.render.engine = 'CYCLES'; S.cycles.samples = 32; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 1500, 850; S.view_settings.view_transform = 'AgX'
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); S.cycles.device = 'GPU'
S.render.filepath = os.environ['NC_OUT']+r'\farm_kit.png'; bpy.ops.render.render(write_still=True); print('ALLDONE')
