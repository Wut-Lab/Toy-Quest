# Inside the tree stump house in Lantern Village, where Dill the farmer lives (homes.py runs this for:  dill). One plain room: a bed, a table, a stove, seeds,
# and the tools leaning by the door, where he can grab them on his way out. In winter the yetis sleep in the straw at the back.
# It fills the same lists as the homes do. Solid boxes and lights: room 'DillHome' in layout.py
VIO, GRN, IRON = mat('DillPurple', (.13, .045, .27), 0, .6), mat('DillGreen', (.045, .17, .065), 0, .6), mat('ToolIron', (.46, .48, .50), .6, .4)
STRAW_, STRAW2, ORANGE, LEAFG, FUR = [mat('Dill'+n, c_, 0, .9) for n, c_ in (('Straw', (.80, .58, .22)), ('StrawDark', (.58, .38, .12)), ('Orange', (.78, .25, .03)), ('Leaf', (.10, .30, .06)), ('Fur', (.84, .88, .92)))]
rn = random.Random(12)
def wall_(name, w, gap=0):                                 # rough upright boards, as if the stump had been hollowed out; a green rail halfway up
    q = [bx((0, .08, H/2), (w+.32, .16, H), UMBER)]
    for a, b in ((-w/2, -gap), (gap, w/2)):
        n = max(1, round((b-a)/.36)); q += [bx((a+(b-a)*(k+.5)/n, -.012-.014*rn.random(), H/2), ((b-a)/n-.014, .05, H), (WALNUT, OAK, BARK, OAK)[rn.randrange(4)]) for k in range(n)]
        q += [bx(((a+b)/2, -.05, .09), (b-a, .09, .18), UMBER), bx(((a+b)/2, -.055, 1.16), (b-a, .09, .09), GRN)]
    on(name, 0, 0, q+[bx((0, -.06, H-.09), (w, .12, .18), UMBER)])
wall_('Back', 2*W); wall_('Front', 2*W, .80); wall_('Right', 2*D); wall_('Left', 2*D); WAYS = [front_door(GRN, VIO)]
for w_, x in (('Front', 2.62), ('Left', 0), ('Right', -.95)): on(w_, x, 1.42, window_(.92, 1.25))

# ---- by the door, on the right as you leave: rake, hoe, spade and fork, each leaning a little differently against the wall, over a pair of boots and a watering can
def tool(x, lean, side, l, head): return put([cyl((0, 0, l/2), .024, l, PINE, 'Z', 8)]+head, T3((x, -.11-l*math.sin(lean), .01)) @ R3(side, 4, 'Y') @ R3(-lean, 4, 'X'))
rake = [bx((0, 0, 1.56), (.46, .035, .045), IRON, .006)]+[cyl((-.20+.0667*k, -.045, 1.545), .008, .10, IRON, 'Y', 5) for k in range(7)]
hoe = [bar((0, 0, 1.46), (0, -.06, 1.60), .025, .025, IRON), bx(None, (.19, .016, .15), IRON, .004, 0, T3((0, -.11, 1.55)) @ R3(.35, 4, 'X'))]
spade = [prism([(-.11, .30), (.11, .30), (.115, .10), (.06, .02), (0, -.005), (-.06, .02), (-.115, .10)], -.012, .012, IRON, .003), cyl((0, 0, .36), .030, .14, IRON, 'Z', 8), cyl((0, 0, 1.24), .020, .17, GRN, 'X', 8)]
fork = [cyl((0, 0, 1.44), .028, .10, IRON, 'Z', 8), bx((0, 0, 1.50), (.25, .028, .030), IRON, .005)]+[cyl((-.11+.0733*k, 0, 1.65), .0095, .30, IRON, 'Z', 6) for k in range(4)]
on('Front', -1.95, 0, tool(-.58, .17, .05, 1.52, rake)+tool(-.16, .19, -.04, 1.48, hoe)+tool(.24, .22, .03, 1.22, spade)+tool(.60, .16, -.06, 1.44, fork))
B_ = []
for x, a in ((-.12, .1), (.12, -.15)): B_ += put([turned([(.070, .05), (.074, .24), (.082, .34), (.070, .34), (.060, .26)], GRN, (0, .03, 0), 'Z', 12), bx((0, -.05, .055), (.135, .27, .10), GRN, .03), bx((0, -.05, .012), (.145, .285, .024), UMBER)], T3((-.36+x, -.52, 0)) @ RZ(a))
can = [turned([(1e-4, .01), (.135, .01), (.135, .24), (.120, .26), (.105, .26), (.105, .23), (1e-4, .23)], VIO, (0, 0, 0), 'Z', 16), pipe([(.12, 0, .07), (.24, 0, .16), (.31, 0, .30)], .020, VIO, 7), cyl((.325, 0, .325), .050, .025, BRASS, 'X', 10), pipe([(-.11, 0, .24), (-.17, 0, .36), (0, 0, .42), (.10, 0, .26)], .012, BRASS, 6)]
on('Front', -1.95, 0, B_+put(can, T3((.36, -.50, 0)) @ RZ(.5)))
on('Front', 1.18, 1.95, hooks(0, 0, 2, .42)+scarf(-.16, -.08, VIO, STRAW_)+put([turned([(.19, .000), (.20, .008), (.105, .030), (.100, .095), (.075, .115), (1e-4, .118)], STRAW_, (0, 0, 0), 'Z', 18), turned([(.109, .030), (.109, .058), (.102, .058)], VIO, (0, 0, 0), 'Z', 18)], T3((.17, -.17, -.14)) @ R3(1.35, 4, 'X')))

# ---- his bed in the corner, and the yetis' corner across the room
F += bed(T3((-2.95, 2.02, 0)), GRN, [rect((i-2)*.205, -.24+(j-3.5)*.19, .185, .17, (VIO, STRAW_, GRN, CREAM)[(i+j*2) % 4], .5245) for i in range(5) for j in range(8)], OAK, UMBER)
SX, SY = -3.02, -2.05; F += [turned([(1e-4, .30), (.42, .28), (.66, .36), (.78, .30), (.84, .10), (.86, 0)], STRAW_, (SX, SY, 0), 'Z', 18)]
for k in range(150):
    a, q = rn.uniform(0, 2*pi), rn.uniform(.25, 1)**.5*.84; z = .31 if q < .45 else .36 if q < .72 else .36-(q-.72)*2.6; b = rn.uniform(0, 2*pi); l = rn.uniform(.08, .15); x, y = max(-W+.16, SX+q*cos(a)), max(-D+.16, SY+q*sin(a))
    F.append(bar((x-l*cos(b), y-l*sin(b), max(.01, z-.02)), (x+l*cos(b), y+l*sin(b), max(.03, z+rn.uniform(0, .07))), .012, .012, STRAW_ if k % 3 else STRAW2))
on('Left', -2.05, 1.60, sign_('Yetis only', 1.05, .28, .155, VIO))

# ---- the table in the middle: one plate, one mug, and the rolled-up plan of something he never got round to building
TX, TY = 1.55, .35; F += bench_top(T3((TX, TY, 0)), 1.24, .84, .76, OAK, WALNUT)+chair(.62, TY, pi/2, VIO)
on_t = put([turned([(1e-4, 0), (.10, 0), (.15, .022), (.145, .028), (.09, .010), (1e-4, .010)], CREAM, (0, 0, 0), 'Z', 18)], T3((-.33, 0, .76)))+mug(-.36, .27, .76, GRN)
def carrot(M, l=.20): return put([turned([(1e-4, -l), (.012, -l*.8), (.027, -l*.2), (.026, 0), (1e-4, .008)], ORANGE, (0, 0, 0), 'Z', 10)]+[bar((0, 0, 0), (.03*cos(a), .03*sin(a), .09), .008, .008, LEAFG) for a in (0, 1.3, 2.6, 3.9, 5.2)], M)
on_t += carrot(T3((-.25, .02, .80)) @ RZ(.4) @ R3(pi/2, 4, 'X'))+carrot(T3((-.33, .08, .80)) @ RZ(.1) @ R3(pi/2, 4, 'X'), .17)
on_t += [bx(None, (.56, .40, .006), BLUEP, 0, 0, T3((.26, -.10, .764)) @ RZ(.16))]+put([cyl((0, .21, .785), .024, .56, BLUEP, 'X', 10), cyl((0, -.21, .780), .018, .56, BLUEP, 'X', 10)]+[rect(-.20+.08*k, 0, .003, .34, CHALK, .7685) for k in range(6)]+[rect(0, -.15+.075*k, .48, .003, CHALK, .7685) for k in range(5)], T3((.26, -.10, 0)) @ RZ(.16))
F += put(on_t, T3((TX, TY, 0)))

# ---- a small iron stove under the pipe you see on the roof, with a pot of soup
VX, VY = 2.52, 2.62; F += [cyl((VX, VY, .42), .34, .62, IRON, 'Z', 20), cyl((VX, VY, .75), .39, .05, INK, 'Z', 20), cyl((VX, VY, .10), .38, .05, INK, 'Z', 20), cyl((VX, VY+.12, (H+.77)/2), .085, H-.77, INK, 'Z', 12), cyl((VX, VY+.12, 1.55), .100, .05, BRASS, 'Z', 12)]+[cyl((VX+.26*a, VY+.26*b, .04), .035, .09, INK, 'Z', 8) for a in (1, -1) for b in (1, -1)]
F += [bx((VX, VY-.335, .42), (.34, .04, .30), INK, .01), bx((VX, VY-.358, .42), (.24, .012, .19), EMBER)]+[bx((VX-.08+.08*k, VY-.368, .42), (.016, .012, .20), INK) for k in range(3)]+[bx((VX, VY, .012), (1.16, .98, .024), STONE)]
F += [turned([(1e-4, 0), (.15, 0), (.19, .06), (.185, .17), (.20, .18), (.165, .18), (.16, .14), (1e-4, .14)], GRN, (VX-.02, VY-.06, .775), 'Z', 18), cyl((VX-.02, VY-.06, .920), .16, .012, ORANGE, 'Z', 16), bar((VX+.03, VY-.10, .90), (VX+.17, VY-.20, 1.14), .018, .018, OAK)]+firewood(1.52, 2.86)

# ---- a chest of little drawers on the right, one for each kind of seed; pumpkins on it
q = [bx((0, -.26, .50), (1.36, .50, .96), WALNUT, .01), bx((0, -.27, 1.00), (1.46, .56, .06), OAK, .01)]
for i in range(4):
    for j in range(3): x, z = -.495+.33*i, .22+.28*j; q += [bx((x, -.515, z), (.30, .03, .25), OAK, .006), sphere((x, -.545, z-.05), .018, BRASS, 1, 8), bx((x, -.533, z+.055), (.15, .008, .07), CREAM), sphere((x, -.538, z+.055), .020, (ORANGE, GRN, VIO, STRAW_, RED)[(i+j*3) % 5], .5, 8)]
def pumpkin(x, y, z, r_, m=ORANGE): return [sphere((x+r_*.34*cos(2*pi*k/7), y+r_*.34*sin(2*pi*k/7), z+r_*.72), r_*.72, m, 1, 8) for k in range(7)]+[bar((x, y, z+r_*1.35), (x+r_*.15, y, z+r_*1.85), .022, .022, LEAFG)]
q += pumpkin(-.42, -.28, 1.03, .17)+pumpkin(-.06, -.24, 1.03, .11)+lantern(.45, -.26, 1.03, 1.05, VIO); on('Right', .95, 0, q)
# ---- a shelf on the back wall with jars of what the summer left, and the picture over it: Dill and Wheat, drawn by one of the two
q = [bx((s*.58, -.20, .95), (.06, .40, 1.9), WALNUT, .008) for s in (1, -1)]+[bx((0, -.20, z), (1.20, .42, .05), OAK) for z in (.10, .72, 1.34, 1.88)]+[bx((0, -.02, .95), (1.16, .03, 1.86), UMBER)]
for j, z in enumerate((.745, 1.365)):
    for k in range(4): x = -.42+.28*k; m = (ORANGE, GRN, VIO, STRAW_, RED)[(k+j*2) % 5]; q += [cyl((x, -.22, z+.13), .095, .26, m, 'Z', 14), cyl((x, -.22, z+.275), .100, .035, CREAM if k % 2 else BRASS, 'Z', 14)]
q += [turned([(1e-4, .125), (.22, .125), (.30, .36), (.32, .38), (.29, .40), (.19, .17), (1e-4, .17)], OAK, (0, -.24, 0), 'Z', 16)]+[p for k in range(5) for p in pumpkin(.16*cos(k*1.256), -.24+.13*sin(k*1.256), .26, .085, ORANGE if k % 2 else STRAW_)]
on('Back', -.35, 0, q)
w_, h_ = .98, .74; q = [bx((0, -.03, 0), (w_+.12, .06, h_+.12), GRN, .012), bx((0, -.062, 0), (w_, .012, h_), CREAM), bx((0, -.070, -.27), (w_, .006, .20), LEAFG)]
q += [cyl((.20, -.074, z), r_, .008, FUR, 'Y', 22) for z, r_ in ((-.06, .19), (.17, .135))]+[cyl((.20, -.080, .155), .085, .008, BLUE, 'Y', 18)]+[cyl((.20+e*.035, -.086, .175), .012, .008, INK, 'Y', 8) for e in (1, -1)]+[bx((.20, -.080, .290), (.36, .008, .030), STRAW_), bx((.20, -.080, .330), (.20, .008, .07), STRAW_)]
q += [bx((-.20, -.074, -.10), (.15, .008, .22), BLUE), cyl((-.20, -.078, .075), .075, .008, PINE, 'Y', 18), bx((-.20, -.082, .145), (.25, .008, .025), STRAW_), bx((-.20, -.082, .180), (.14, .008, .06), STRAW_), bx((0, -.078, -.03), (.26, .008, .035), FUR)]+[cyl((-.20+e*.027, -.084, .085), .009, .008, INK, 'Y', 8) for e in (1, -1)]
on('Back', .98, 2.02, q)

f += boards_floor((OAK, WALNUT, OAK, BARK), 15)+mat_(GRN, -2.66)+[round_(1.05, VIO, .010), round_(.95, STRAW_, .014), round_(.86, GRN, .018), round_(.34, STRAW_, .022)]
c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), OAK)]+[cyl((x, 0, H-.08), .11, 2*D, UMBER, 'Y', 12) for x in (-2.5, -.8, .9, 2.7)]
for x, y, z, m in ((1.55, .35, 2.30, GRN), (-1.6, -.6, 2.45, VIO)): c += lantern(x, y, z, 1.25, m)+[cyl((x, y, (H+z+.50)/2), .008, H-z-.50, BRASS, 'Z', 5)]
# carrots and herbs, hung up to dry
c += [cyl((-.9, .9, 2.62), .018, 2.1, OAK, 'X', 7)]+[cyl((x, .9, (H+2.62)/2), .007, H-2.62, CREAM, 'Z', 4) for x in (-1.85, .05)]
for k in range(8): x = -1.75+.24*k; c += carrot(T3((x, .9, 2.48)), .26) if k % 2 else [bar((x, .9, 2.60), (x+.05*cos(a), .9+.05*sin(a), 2.24), .014, .014, LEAFG) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]
LIGHTS = ((1.55, .35, 2.15), (-1.6, -.6, 2.3), (VX, VY-.7, 1.0)); CAMS = (('desk', (-1.2, -2.3, 2.0), (1.9, 2.0, .9)), ('door', (-.6, 2.2, 2.0), (1.6, -3.0, .7)), ('straw', (1.0, .8, 2.0), (-3.2, -1.4, .6)))
