# Inside The Night Light, the shop in Lantern Village (homes.py runs this for:  nightshop). Wick makes candles and lanterns, and sells Patch Kits and two things from Barley's market as well.
# It fills the same lists as city_rooms.py. The bag of birdseed and the pepper sprayer are the market's own (taken from there, paints and all).
import ast as _ast
_c = open(BS+'city_rooms.py', encoding='utf8').read()
for q_ in _ast.walk(_ast.parse(_c)):
    if isinstance(q_, _ast.FunctionDef) and q_.name in ('at', 'words_', 'slate', 'seedbag', 'sprayer') or isinstance(q_, _ast.Assign) and isinstance(q_.targets[0], _ast.Tuple) and q_.targets[0].elts[0].id in ('APPLE', 'SEED'): exec(_ast.get_source_segment(_c, q_))
VIOLET, WGREEN, VIOLET2 = [mat('Night'+n, c_, 0, r) for n, c_, r in (('Purple', (.105, .035, .235), .5), ('Green', (.030, .135, .050), .5), ('Cloth', (.15, .05, .33), .9))]
WAXES = [mat('Wax'+n, c_, 0, .45) for n, c_ in (('Ivory', (.88, .80, .62)), ('Violet', (.34, .14, .46)), ('Moss', (.14, .36, .13)))]
all_walls(VIOLET, WGREEN, WALNUT, plaster=PLASTER); WAYS = [front_door(VIOLET, VIOLET2, 'fan')]; rn = random.Random(6)
for w_, x in (('Front', 2.25), ('Front', -2.25), ('Left', 1.65)): on(w_, x, 1.42, window_(1.0, 1.35))
def taper(x, y, z, h, m, lit=0): return [turned([(.020, 0), (.026, h*.15), (.018, h), (1e-4, h+.008)], m, (x, y, z), 'Z', 9), cyl((x, y, z+h+.018), .003, .028, INK, 'Z', 4)]+([sphere((x, y, z+h+.045), .018, GLOW, 1.7, 6)] if lit else [])
def chain_lantern(x, y, z, s, m): return lantern(x, y, z, s, m)+[cyl((x, y, (H+z+.43*s)/2), .007, H-z-.43*s, BRASS, 'Z', 5)]
# the counter: a row of round logs under one thick board, a small glowing sign on it
CX, CY, CW = .95, .30, 2.6; k_ = [bx((0, .06, .47), (CW-.06, .44, .94), UMBER)]+[cyl((-CW/2+.10+.2*i, -.20, .47), .097, .92, (BARK, WALNUT, BARK)[i % 3], 'Z', 12) for i in range(13)]+[bx((0, -.02, .97), (CW+.18, .80, .07), OAK, .012)]
k_ += put([bx((0, 0, 0), (1.50, .04, .34), WALNUT, .01), bx((0, -.016, 0), (1.42, .03, .27), WGREEN)]+at(words_('The Night Light', .165, CREAM), 0, -.036, -.005), T3((0, -.325, .52)))
k_ += lantern(-1.12, .10, 1.005, .95, VIOLET)+candle(-.84, -.10, 1.005, .13)+put(bell(0, 0, 0), T3((-.42, -.20, 1.005)))
def kit():                                                 # the Patch Kit itself (patch_kit.py)
    had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\patch_kit.glb'); new = [o for o in bpy.data.objects if o not in had]; bpy.context.view_layer.update(); o = next(o for o in new if o.type == 'MESH')
    o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); [bpy.data.objects.remove(q) for q in new if q is not o]; return [o]
for x, y, a in ((-.13, .02, .12), (.22, .14, -.18)): k_ += put(kit(), T3((x, y, 1.005)) @ RZ(a) @ Matrix.Scale(.56, 4))
for x, y, a in ((.52, -.08, .15), (.74, .10, -.2)): k_ += put(sprayer(), T3((x, y, 1.005)) @ RZ(a))
for x, y, a in ((1.14, -.10, .12), (.96, .16, -.25)): k_ += put(seedbag(), T3((x, y, 1.005)) @ RZ(a))
F += put(k_, T3((CX, CY, 0)))+[bx((CX, .95, .24), (1.3, .56, .48), OAK, .01)]
# behind it: shelves full of lanterns and bundles of candles
SW = 4.2; q = [bx((0, -.04, 1.18), (SW, .08, 2.36), VIOLET)]+[bx((s*SW/2, -.20, 1.18), (.08, .40, 2.36), WALNUT, .01) for s in (1, -1)]+[bx((s*SW/6, -.19, 1.18), (.05, .36, 2.3), WALNUT) for s in (1, -1)]+[bx((0, -.20, z), (SW, .40, .05), OAK) for z in (.10, .68, 1.24, 1.80)]+[bx((0, -.22, 2.38), (SW+.16, .48, .07), WALNUT, .01)]
LC = (WGREEN, VIOLET2, INK, BRASS)
for c_, x0 in enumerate((-1.4, 0, 1.4)):
    for r_, z in enumerate((.705, 1.265, 1.825)):
        if (c_+r_) % 2 == 0: q += [p for k in range(3) for p in lantern(x0-.42+.42*k, -.21, z, rn.uniform(.95, 1.12), LC[(k+r_+c_) % 4], lit=(k+c_+r_) % 3 > 0)]
        else:
            for k in range(3):                             # candles, tied up by the dozen
                bx0 = x0-.42+.42*k; m = WAXES[(k+r_) % 3]; q += [p for i in range(7) for p in taper(bx0+.052*cos(i*pi/3)*(i < 6), -.21+.052*sin(i*pi/3)*(i < 6), z, .30, m)]+[cyl((bx0, -.21, z+.14), .082, .035, (GOLD, VIOLET2, WGREEN)[k], 'Z', 14)]
    q += [bx((x0, -.20, .36), (1.14, .32, .44), OAK, .01), bx((x0, -.37, .36), (1.04, .02, .34), (WGREEN, VIOLET2, WGREEN)[c_], .006), sphere((x0, -.395, .36), .030, GOLD, 1, 8)]
on('Back', .55, 0, q); on('Back', .55, 2.76, sign_('Open all evening', 2.1, .36, .21, WGREEN))
# on the left Wick's own corner: a tub of wax over the coals, and candles hanging from a rack to dry after every dip
F += [cyl((-2.75, .95, .10), .46, .20, STONE, 'Z', 18), cyl((-2.75, .95, .21), .34, .05, EMBER, 'Z', 16), turned([(.34, .26), (.40, .34), (.42, .72), (.45, .74), (.45, .78), (.38, .78), (.37, .70), (1e-4, .70)], BRASS, (-2.75, .95, 0), 'Z', 22), cyl((-2.75, .95, .705), .36, .02, WAXES[1], 'Z', 20), bar((-2.60, .90, .66), (-2.30, .70, 1.10), .035, .035, OAK)]
RX0, RX1, RY = -3.35, -1.75, 1.95; F += [p for x in (RX0, RX1) for p in (bar((x, RY-.30, 0), (x, RY, 1.95), .06, .06, WALNUT), bar((x, RY+.30, 0), (x, RY, 1.95), .06, .06, WALNUT))]+[cyl(((RX0+RX1)/2, RY, 1.92), .030, RX1-RX0+.24, OAK, 'X', 8)]
for j, y in enumerate((-.13, .13)):
    F += [cyl(((RX0+RX1)/2, RY+y, 1.50), .022, RX1-RX0+.10, OAK, 'X', 7)]
    for k in range(9): x = RX0+.18+.155*k; h = .34+.05*((k+j) % 3); F += [cyl((x, RY+y, 1.44), .004, .12, CREAM, 'Z', 4), turned([(1e-4, 0), (.020, .01), (.024, h*.25), (.016, h), (1e-4, h+.006)], WAXES[(k+j) % 3], (x, RY+y, 1.38-h), 'Z', 8)]
on('Left', -.45, 1.95, slate(1.45, .95, (('Dip it, dry it,', .145, YEL, .27), ('dip it again.', .145, CREAM, .06), ('Forty times.', .145, YEL, -.15), ('No yawning.', .10, CREAM, -.33))))
# on the right a settee for those who only came in to warm up, and a shelf of jars with one sleepy glow in each
F += settee(T3((W-.60, -1.20, 0)) @ RZ(-pi/2), VIOLET2)
jr = [bx((0, -.15, 0), (1.70, .30, .05), OAK, .008)]+[bx((s*.65, -.12, -.10), (.05, .20, .16), WALNUT) for s in (1, -1)]
for k in range(5): x = -.66+.33*k; jr += [cyl((x, -.16, .125), .085, .20, GLASS, 'Z', 14), cyl((x, -.16, .245), .078, .045, (VIOLET2, WGREEN)[k % 2], 'Z', 14), sphere((x+rn.uniform(-.02, .02), -.248, .09+.02*(k % 3)), .020, GLOW, 1, 8)]
on('Right', 1.20, 1.58, jr); on('Right', -1.20, 1.95, slate(1.5, .80, (('Warm up here.', .165, CREAM, .17), ('Snoring is fine.', .145, YEL, -.10))))
F += bench_top(T3((3.05, 1.35, 0)) @ RZ(-pi/2), 1.0, .60, .78)+lantern(3.05, 1.60, .78, 1.15, WGREEN)+[p for k in range(4) for p in taper(2.94+.07*k, 1.18, .78, .16+.04*(k % 2), WAXES[k % 3], k == 1)]
# beams, and lanterns under them at every height
c += lid(CREAM, None, (-2.6, 0, 2.6), OAK)
for x, y, z, s, m in ((CX, -.55, 2.45, 1.35, WGREEN), (-.55, -.45, 2.62, 1.0, VIOLET2), (-1.25, .55, 2.35, 1.1, BRASS), (-2.55, -.75, 2.50, 1.25, WGREEN), (2.60, .25, 2.55, 1.05, VIOLET2), (-.20, .90, 2.72, .9, BRASS), (1.95, -1.55, 2.65, 1.1, BRASS), (-1.45, -1.75, 2.70, 1.0, VIOLET2)): c += chain_lantern(x, y, z, s, m)
f += boards_((WALNUT, OAK, BARK), 15)+[round_(1.05, VIOLET2, .012), round_(.95, CC, .016), round_(.90, WGREEN, .020), round_(.55, VIOLET2, .024)]+mat_(WGREEN, -2.52)
LIGHTS = ((CX, -.55, 2.3), (-2.0, .30, 2.3), (0, -1.6, 2.6)); CAMS = (('desk', (-.9, -2.3, 2.0), (1.5, 2.0, 1.3)), ('door', (1.0, 1.9, 2.3), (-2.6, -1.2, .9)), ('wax', (.2, -1.6, 1.9), (-3.0, 1.6, 1.1)))
