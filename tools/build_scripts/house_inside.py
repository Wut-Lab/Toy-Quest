# The inside of the log house on the station's square: a railroad worker's home (all in game metres).
# blender -b --factory-startup --python house_inside.py -- kit          -> assets\models\house_inside.glb and test pictures house_*.png
# The door (from the square) is in the -Y wall. Walls are parts of their own, as in station_inside.py, whose helpers this borrows.
# The room's size, the solid boxes, the seats, the little fir and the lamps' light are in layout.py ("the log house")
exec(open(r'C:\BlenderAndAI\tools\build_scripts\station_inside.py', encoding='utf8').read().split("\nroot = empty('station_inside')")[0])
for r in WAYS:                                             # the station's own doors stay out of it
    for o in list(r.children)+[r]: bpy.data.objects.remove(o)
W, D, H = 4.3, 3.2, 3.5
WALL = {'Back': T3((0, D, 0)), 'Front': T3((0, -D, 0)) @ RZ(pi), 'Right': T3((W, 0, 0)) @ RZ(-pi/2), 'Left': T3((-W, 0, 0)) @ RZ(pi/2)}; G = {k: [] for k in WALL}; F = []
LOG = -.13                                                 # how far the logs stand out from the wall

# ------------------------------------------------ walls: round logs below, plaster above
def logs(name, w, gap=0):
    g = [bx((0, .08, H/2), (w+.32, .16, H), PLASTER)]
    for a, b in ((-w/2, -gap), (gap, w/2)):
        g += [cyl(((a+b)/2, .03, .16+.30*k), .16, b-a, OAK if k % 2 else PINE, 'X', 14) for k in range(4)]+[bx(((a+b)/2, -.08, 1.24), (b-a, .16, .07), WALNUT)]
    for z, h, t in ((2.98, .07, .08), (H-.06, .12, .14)): g.append(bx((0, -t/2, z), (w, t, h), WALNUT))
    on(name, 0, 0, g)
logs('Back', 2*W); logs('Front', 2*W, .80); logs('Right', 2*D); logs('Left', 2*D)
for wall_, x in (('Front', 2.75), ('Front', -2.3), ('Left', 1.85), ('Right', -.75)): on(wall_, x, 1.38, window_(1.0, 1.45))
_board = board; board = lambda *a: []; WAYS = [doorway('Front', 'Front', RED, RED2, '')]; board = _board
on('Front', 0, 2.80, [cyl((0, -.05, 0), .17, .05, BRASS, 'Y', 24), cyl((0, -.075, 0), .14, .02, RED, 'Y', 24), xform(text('24', .17, GILT, .012), T3((0, -.092, 0)))])      # an old engine's number plate

# ------------------------------------------------ the railroad schedule, over the desk
PW, PH = 2.44, 1.58; b = [bx((0, -.03, 0), (PW+.14, .06, PH+.14), WALNUT, .01), bx((0, -.065, 0), (PW, .02, PH), PAPER), bx((0, -.078, .60), (PW-.10, .012, .28), RED)]
b += [xform(text('Train Schedule', .23, IVORY, .01), T3((0, -.092, .60))), xform(text('Pine Block Rail Road', .115, INK, .008, 'georgia.ttf'), T3((0, -.080, .37)))]
COLS = (-.66, .28, .85)
for x, q in zip(COLS, ('Train', 'Comes In', 'Goes Out')): b.append(xform(text(q, .115, RED, .008), T3((x, -.080, .17))))
b.append(bx((0, -.078, .08), (PW-.16, .010, .014), INK))
for k, row in enumerate((('Morning Train', '8:00', '8:10'), ('Mail Train', '12:00', '12:15'), ('Night Train', '9:00', '9:20'))):      # the same three as on the station's board
    z = -.06-.21*k; b += [xform(text(q, .145, INK, .008, 'georgia.ttf'), T3((x, -.080, z))) for x, q in zip(COLS, row)]+[bx((0, -.078, z-.105), (PW-.16, .008, .007), WALNUT)]
b.append(xform(text('All times are best guesses.', .10, INK, .008, 'georgiai.ttf'), T3((0, -.080, -.69))))
on('Back', -1.75, 2.13, b)

# ------------------------------------------------ the fireplace, under the chimney you see on the roof
f_ = [bx((0, -.55, .04), (1.9, 1.10, .08), STONE, 0, 2.6)]+[bx((s*.62, -.35, .60), (.46, .70, 1.20), STONE, 0, 2.6) for s in (1, -1)]+[bx((0, -.35, 1.05), (.80, .70, .30), STONE, 0, 2.6), bx((0, -.24, (1.2+H)/2), (1.36, .48, H-1.2), STONE, 0, 2.6)]
f_ += [bx((0, -.02, .5), (.82, .03, .9), COAL), bx((0, -.40, 1.24), (1.96, .84, .09), WALNUT, .012)]+[bx((s*.78, -.66, 1.13), (.12, .14, .16), OAK) for s in (1, -1)]
f_ += [bx(None, (.62, .10, .10), BARK, 0, 0, T3((0, -.36+.1*i, .17+.07*(i % 2))) @ RZ(.35*i)) for i in (-1, 0, 1)]+[turned([(1e-4, 0), (r*.75, .05*h), (r, .28*h), (r*.55, .62*h), (1e-4, h)], m, (x, y, .20), 'Z', 10) for x, y, r, h, m in ((-.13, -.34, .10, .34, EMBER), (.12, -.32, .11, .40, EMBER), (0, -.42, .10, .30, GLOW), (.0, -.26, .12, .48, EMBER))]
f_ += [cyl((x, -.78, .20), .016, .30, BRASS, 'Z', 6) for x in (-.34, .34)]+[sphere((x, -.78, .37), .04, BRASS, 1, 6) for x in (-.34, .34)]+[cyl((0, -.78, .24), .012, .68, BRASS, 'X', 6)]
Z = 1.285                                                  # along the mantel: a toy engine, a clock, two candles
f_ += [cyl((-.42, -.60, Z+.115), .062, .26, GREEN, 'X', 12), cyl((-.56, -.60, Z+.115), .045, .03, BRASS, 'X', 10), bx((-.24, -.60, Z+.14), (.13, .15, .20), RED), bx((-.24, -.60, Z+.25), (.17, .19, .02), INK), bx((-.38, -.60, Z+.045), (.42, .12, .025), RED), turned([(.018, 0), (.018, .05), (.034, .08), (1e-4, .08)], INK, (-.51, -.60, Z+.165), 'Z', 8), sphere((-.40, -.60, Z+.18), .026, BRASS, 1, 6)]+[cyl((x, -.60+s*.075, Z+.035), .035, .02, INK, 'Y', 10) for x in (-.50, -.40, -.26) for s in (1, -1)]
f_ += [bx((.16, -.58, Z+.16), (.34, .16, .32), WALNUT, .02), bx((.16, -.58, Z+.015), (.42, .20, .03), OAK)]+put([cyl((0, 0, 0), .125, .02, BRASS, 'Y', 18), cyl((0, -.012, 0), .105, .02, PAPER, 'Y', 18), bx((0, -.026, .035), (.014, .008, .08), INK), bx((.022, -.026, 0), (.055, .008, .014), INK)], T3((.16, -.665, Z+.18)))
for x in (-.80, .74): f_ += [turned([(.06, 0), (.06, .02), (.02, .035), (.018, .10), (.045, .115), (.045, .13), (1e-4, .13)], BRASS, (x, -.60, Z), 'Z', 10), cyl((x, -.60, Z+.21), .024, .16, CREAM, 'Z', 8), sphere((x, -.60, Z+.315), .020, GLOW, 1.6, 6)]
f_ += [xform(o, T3((0, -.48, 2.25)) @ Matrix.Scale(.80, 4)) for o in poster(('Pine Block', 'Rail Road'), [hill(-.41, .41, -.26, .34, HILL, -.090), bx((0, -.094, -.17), (.82, .012, .03), INK)]+put(loco(-.105), T3((.02, 0, .0))))]
on('Back', 1.7, 0, f_)

# ------------------------------------------------ a dresser full of plates (left wall) and a bookcase (right wall)
def plate(x, z, r, m): return [xform(o, T3((x, -.20, z)) @ R3(radians(-10), 4, 'X')) for o in (cyl((0, 0, 0), r, .02, CREAM, 'Y', 18), cyl((0, -.012, 0), r*.80, .012, m, 'Y', 18), cyl((0, -.020, 0), r*.60, .012, CREAM, 'Y', 14))]
def mug(x, y, z, m): return [turned([(1e-4, .012), (.052, .012), (.055, 0), (.060, .11), (.050, .11), (.046, .085), (1e-4, .085)], m, (x, y, z), 'Z', 12), pipe([(x+.055, y, z+.085), (x+.10, y, z+.075), (x+.10, y, z+.04), (x+.055, y, z+.025)], .010, m, 6)]
h_ = [bx((0, -.25, .50), (1.50, .46, .88), GREEN), bx((0, -.25, .04), (1.44, .40, .08), WALNUT), bx((0, -.26, .96), (1.60, .52, .05), OAK, .01)]
for s in (1, -1): h_ += [bx((s*.37, -.49, .42), (.62, .03, .60), PINEG2), bx((s*.37, -.505, .42), (.44, .02, .42), GREEN), bx((s*.37, -.49, .84), (.62, .03, .16), PINEG2), sphere((s*.12, -.53, .44), .028, BRASS, 1, 6), sphere((s*.37, -.52, .84), .028, BRASS, 1, 6)]
h_ += [bx((0, -.03, 1.62), (1.46, .04, 1.28), PINEG2)]+[bx((s*.73, -.15, 1.62), (.05, .28, 1.28), GREEN) for s in (1, -1)]+[bx((0, -.15, z), (1.46, .28, .04), OAK) for z in (1.42, 1.84)]+[bx((0, -.17, 2.28), (1.62, .36, .07), OAK, .01)]
for k, x in enumerate((-.50, -.17, .17, .50)): h_ += plate(x, 1.59, .14, (BLUE, RED)[k % 2])+plate(x, 2.03, .15, (RED, BLUE)[k % 2])
for k, x in enumerate((-.52, -.32, .38, .56)): h_ += mug(x, -.20, .985, (YEL, RED, BLUE, CREAM)[k])
h_ += [turned([(1e-4, 0), (.11, 0), (.15, .07), (.13, .17), (.07, .22), (.09, .29), (.075, .29), (1e-4, .20)], BLUE, (.03, -.26, .985), 'Z', 16), pipe([(.10, -.26, 1.23), (.21, -.26, 1.22), (.21, -.26, 1.10), (.14, -.26, 1.06)], .014, BLUE, 6)]
on('Left', -1.45, 0, put(h_, T3((0, LOG+.0, 0))))
r_ = random.Random(11); s_ = [bx((0, -.02, 1.06), (1.30, .04, 2.12), UMBER)]+[bx((s*.65, -.17, 1.06), (.05, .34, 2.12), WALNUT) for s in (1, -1)]+[bx((0, -.17, z), (1.30, .34, .045), WALNUT) for z in (.10, .60, 1.10, 1.60)]+[bx((0, -.18, 2.13), (1.42, .40, .06), WALNUT, .01)]
for j, z in enumerate((.1225, .6225, 1.1225, 1.6225)):
    x = -.60; stop = (.60, .22, .60, .02)[j]
    while x < stop: w_ = r_.uniform(.045, .085); hh = r_.uniform(.27, .39); c_ = r_.choice((RED, BLUE, GREEN, YEL, CREAM, WALNUT, PINEG2)); s_ += [bx((x+w_/2, -.17, z+hh/2), (w_-.006, .24, hh), c_), bx((x+w_/2, -.292, z+hh*.78), (w_-.004, .008, .025), GOLD if c_ is not YEL else RED)]; x += w_
s_ += [bx((.41, -.17, .72), (.32, .24, .20), OAK), bx((.41, -.17, .83), (.34, .26, .03), RED), bx((.41, -.295, .72), (.06, .012, .06), BRASS)]                      # a box of keys
s_ += [turned([(.09, 0), (.09, .03), (.03, .05), (.03, .09), (1e-4, .09)], BRASS, (.34, -.17, 1.6225), 'Z', 12), sphere((.34, -.17, 1.83), .125, BLUE, 1, 14), pipe([(.34+.145*cos(a), -.17, 1.83+.145*sin(a)) for a in [radians(-70+20*k) for k in range(11)]], .010, BRASS, 6)]+[sphere((.34+.06*a, -.27, 1.83+.05*c), .045, PINEG2, 1, 6) for a, c in ((.6, .5), (-.5, -.3))]      # a globe
on('Right', 2.0, 0, put(s_, T3((0, LOG, 0))))

# ------------------------------------------------ hooks beside the door: a conductor's cap, a scarf and a signal lantern
k_ = [bx((0, -.03, 0), (1.10, .06, .13), WALNUT, .01)]+[pipe([(x, -.05, -.02), (x, -.13, -.03), (x, -.15, .03)], .013, BRASS, 6) for x in (-.40, 0, .40)]
k_ += [xform(o, T3((-.40, -.15, -.10)) @ R3(radians(68), 4, 'X')) for o in (turned([(1e-4, 0), (.13, 0), (.13, .07), (.155, .13), (.14, .15), (1e-4, .155)], BLUE, (0, 0, 0), 'Z', 18), turned([(.134, .008), (.138, .03), (.134, .052)], GOLD, (0, 0, 0), 'Z', 18), cyl((0, -.08, .004), .115, .014, INK, 'Z', 16))]
k_ += [bx((-.045, -.13, -.32), (.10, .03, .62), RED), bx((.05, -.12, -.24), (.10, .03, .46), RED)]+[bx((-.045, -.133, z), (.104, .032, .04), CREAM) for z in (-.50, -.57)]+[bx((.05, -.123, z), (.104, .032, .04), CREAM) for z in (-.34, -.41)]
k_ += [cyl((.40, -.15, -.42), .085, .04, INK, 'Z', 12), cyl((.40, -.15, -.30), .062, .20, GLOW, 'Z', 12), turned([(.09, 0), (.05, .06), (.03, .09), (1e-4, .09)], INK, (.40, -.15, -.20), 'Z', 12), pipe([(.40+.075*cos(pi*i/8), -.15, -.16+.15*sin(pi*i/8)) for i in range(9)], .009, BRASS, 5)]+[cyl((.40+.075*cos(a), -.15+.075*sin(a), -.31), .007, .22, BRASS, 'Z', 5) for a in (.8, 2.4, 3.9, 5.5)]
on('Front', 1.52, 2.05, k_)

# ------------------------------------------------ furniture that stands on the floor (one part, casts shadows)
def leg(x, y, h, r=.035, m=WALNUT): return turned([(r*.8, 0), (r*1.2, h*.10), (r*.8, h*.22), (r*.8, h*.5), (r*1.2, h*.62), (r*.8, h*.75), (r, h)], m, (x, y, 0), 'Z', 10)
def chair(x, y, a, m):                                     # looks towards -Y, seat .45 m up
    c = [leg(s*.17, t*.17, .43, .026) for s in (1, -1) for t in (1, -1)]+[bx((0, 0, .445), (.44, .44, .04), OAK, .012), bx((0, 0, .475), (.38, .38, .035), m, .015)]
    c += [cyl((s*.185, .195, .72), .022, .56, WALNUT, 'Z', 8) for s in (1, -1)]+[sphere((s*.185, .195, 1.02), .034, GOLD, 1, 6) for s in (1, -1)]+[bx((0, .195, z), (.35, .025, .08), OAK, .008) for z in (.66, .80, .93)]
    return put(c, T3((x, y, 0)) @ RZ(a))
def paper(x, y, z, a, w=.21, l=.29, lines=5, m=PAPER): Q = T3((x, y, z)) @ RZ(a); return [bx(None, (w, l, .006), m, 0, 0, Q)]+[bx(None, (w*q, .012, .003), INK, 0, 0, Q @ T3((-(1-q)*w*.4, l*(.32-.15*k), .004))) for k, q in enumerate((.8, .7, .8, .5, .75)[:lines])]
# the desk under the schedule: lamp, papers, ink and a telegraph key
d_ = [bx((0, 0, .76), (1.70, .66, .05), OAK, .012), bx((0, 0, .69), (1.60, .56, .09), WALNUT)]+[bx((s*.62, 0, .37), (.36, .54, .72), WALNUT) for s in (1, -1)]+[bx((s*.62, -.275, z), (.31, .02, .19), OAK) for s in (1, -1) for z in (.16, .38, .60)]+[sphere((s*.62, -.295, z), .022, BRASS, 1, 6) for s in (1, -1) for z in (.16, .38, .60)]
d_ += paper(-.10, -.08, .789, .10)+paper(.08, -.02, .796, -.18)+paper(-.36, .10, .789, .5, .16, .22, 3)+[bx((-.36, .10, .797), (.05, .05, .012), RED)]
d_ += [bx((.42, -.12, .80), (.26, .16, .03), WALNUT), bx((.42, -.12, .835), (.18, .025, .015), BRASS), cyl((.35, -.12, .85), .028, .02, INK, 'Z', 10), cyl((.47, -.09, .84), .022, .06, BRASS, 'Z', 8), cyl((.47, -.15, .84), .022, .06, BRASS, 'Z', 8)]
d_ += [cyl((.66, .14, .80), .09, .03, BRASS, 'Z', 14), cyl((.66, .14, .95), .014, .30, BRASS, 'Z', 6), turned([(.15, 0), (.12, .11), (.06, .15), (1e-4, .155)], GREEN, (.66, .14, 1.07), 'Z', 16), sphere((.66, .14, 1.08), .055, GLOW, 1, 8)]
d_ += [turned([(1e-4, 0), (.045, 0), (.05, .05), (.02, .065), (.02, .08), (1e-4, .08)], BLUE, (-.62, .16, .785), 'Z', 10), bx(None, (.012, .012, .24), CREAM, 0, 0, T3((-.60, .16, .94)) @ R3(.35, 4, 'Y'))]
F += put(d_, T3((-1.75, 2.68, 0)))+chair(-1.75, 2.12, pi, RED)
# the bed, with a patchwork quilt
BX_, BY_ = -3.56, 1.82; q_ = [bx((0, 0, .27), (1.04, 2.08, .20), WALNUT, .01), bx((0, 0, .42), (.98, 2.00, .16), CREAM, .03), bx((0, -.24, .435), (1.05, 1.54, .175), CB, .03)]
for s in (1, -1): q_ += [cyl((s*.52, 1.04, .56), .045, 1.12, UMBER, 'Z', 12), sphere((s*.52, 1.04, 1.16), .065, GOLD, 1, 8), cyl((s*.52, -1.04, .38), .045, .76, UMBER, 'Z', 12), sphere((s*.52, -1.04, .80), .065, GOLD, 1, 8)]
q_ += [bx((0, 1.04, .70), (1.0, .05, .50), OAK, .01), bx((0, 1.04, .98), (1.0, .07, .06), WALNUT, .01), bx((0, -1.04, .46), (1.0, .05, .26), OAK, .01), bx((0, -1.04, .61), (1.0, .07, .05), WALNUT, .01), bx((0, .72, .545), (.74, .40, .13), CREAM, .05)]
for i in range(5):
    for j in range(8): x, y = (i-2)*.205, -.24+(j-3.5)*.19; q_ += [rect(x, y, .185, .17, (CR, CC, CN, CC)[(i+j) % 4], .5245)]+([dia(x, y, .055, .05, CG, .5265)] if (i+j) % 4 == 0 else [])
F += put(q_, T3((BX_, BY_, 0)))
F += put([bx((0, 0, .20), (.92, .46, .36), BLUE, .012), bx((0, 0, .43), (.96, .50, .10), BLUE, .03)]+[bx((x, 0, .25), (.07, .485, .47), OAK) for x in (-.30, .30)]+[bx((0, -.25, .39), (.10, .02, .12), BRASS)]+[bx((s*.485, 0, .26), (.02, .16, .04), BRASS) for s in (1, -1)], T3((BX_, .42, 0)))      # a travelling trunk
# a round table for two
TX, TY = 2.2, -1.75; F += put([turned([(1e-4, .70), (.52, .70), (.55, .72), (.55, .745), (.52, .76), (1e-4, .76)], OAK, (0, 0, 0), 'Z', 28), turned([(.05, .0), (.09, .10), (.05, .20), (.05, .45), (.10, .60), (.14, .70)], WALNUT, (0, 0, 0), 'Z', 14)]+[bx(None, (.34, .07, .07), WALNUT, .01, 0, RZ(a) @ T3((.17, 0, .05))) for a in (.8, .8+pi/2, .8+pi, .8-pi/2)]+[poly([(.36*cos(2*pi*k/20), .36*sin(2*pi*k/20)) for k in range(20)], CR, .764), poly([(.30*cos(2*pi*k/20), .30*sin(2*pi*k/20)) for k in range(20)], CC, .767)]
    +mug(-.30, .12, .765, RED)+mug(.24, -.16, .765, BLUE)+[turned([(1e-4, 0), (.09, 0), (.12, .06), (.10, .14), (.045, .17), (1e-4, .18)], YEL, (0, .02, .768), 'Z', 14), sphere((0, .02, .965), .022, RED, 1, 6), pipe([(.10, .02, .84), (.17, .02, .87), (.20, .02, .93)], .016, YEL, 6), pipe([(-.09, .02, .91), (-.17, .02, .90), (-.17, .02, .83), (-.11, .02, .81)], .012, YEL, 6)], T3((TX, TY, 0)))
F += chair(TX-.78, TY, pi/2, GREEN)+chair(TX+.78, TY, -pi/2, GREEN)
# a settee for two, by the fire: its seat is as high as a bench's, so that the same sitting down works
s_ = [bx((0, 0, .22), (1.78, .56, .22), WALNUT, .015)]+[bx((s*.43, -.03, .385), (.84, .56, .13), CR, .045) for s in (1, -1)]+[bx((s*.43, .235, .74), (.84, .13, .60), CR, .05) for s in (1, -1)]+[bx((0, .30, .68), (1.84, .07, .82), WALNUT, .015), bx((0, .29, 1.10), (1.90, .11, .06), OAK, .015)]
for s in (1, -1): s_ += [bx((s*.90, .0, .44), (.10, .56, .50), WALNUT, .015), cyl((s*.90, -.02, .70), .075, .60, CR, 'Y', 12), sphere((s*.90, -.32, .70), .05, GOLD, .6, 6)]+[turned([(.03, 0), (.045, .05), (.035, .12)], UMBER, (s*.80, y, 0), 'Z', 8) for y in (-.20, .22)]
F += put(s_, T3((3.80, .75, 0)) @ RZ(-pi/2))
# firewood beside the hearth
F += [cyl((.42+.15*i-.075*j*0+.075*(j % 2), 2.78, .08+.13*j), .072, .44, BARK, 'Y', 9) for j in range(3) for i in range(3-j)]+[cyl((.42+.15*i+.075*(j % 2), 2.555, .08+.13*j), .058, .012, PINE, 'Y', 9) for j in range(3) for i in range(3-j)]

# ------------------------------------------------ floor: boards, a rug before the fire, a mat at the door; the pot for a real little fir
f = [bx((0, 0, -.08), (2*W+.32, 2*D+.32, .06), UMBER)]; rf = random.Random(5); n = 16
for k in range(n):
    y = -D+2*D*(k+.5)/n; c = rf.uniform(-2, 2); f += [bx(((x0+x1)/2, y, -.03), (x1-x0-.015, 2*D/n-.012, .06), rf.choice((OAK, PINE, OAK, WALNUT))) for x0, x1 in ((-W, c), (c, W))]
RX, RY, RW_, RL_ = 1.80, .85, 2.50, 1.90; f += [bx((RX, RY, .007), (RW_, RL_, .014), CC), rect(RX, RY, RW_-.10, RL_-.10, CN, .018), rect(RX, RY, RW_-.52, RL_-.52, CG, .022), rect(RX, RY, RW_-.60, RL_-.60, CR, .026)]+[bx((RX+s*(RW_/2+.045), RY+(k+.5)*RL_/24-RL_/2, .006), (.10, RL_/24*.55, .010), CC) for k in range(24) for s in (1, -1)]
for k in range(8): f += [dia(RX+(RW_-.55)*(k/7-.5), RY+s*(RL_/2-.155), .09, .065, CC if k % 2 else CG, .023) for s in (1, -1)]
for k in range(5): f += [dia(RX+s*(RW_/2-.155), RY+(RL_-.70)*(k/4-.5), .065, .09, CC if k % 2 else CG, .023) for s in (1, -1)]
for x in (-.58, .58): f += [star_(RX+x, RY, .40, .74, 8, CG, .030), star_(RX+x, RY, .35, .74, 8, CN, .034), star_(RX+x, RY, .24, .5, 8, CC, .038), star_(RX+x, RY, .10, .6, 8, CR, .042)]
f += [bx((0, -2.62, .007), (1.20, .66, .014), CB), rect(0, -2.62, 1.08, .54, CC, .018), rect(0, -2.62, 1.00, .46, CB, .022)]+[dia(x, -2.62, .10, .13, CC, .026) for x in (-.32, 0, .32)]
for x, y in ((-3.72, -2.70),): f += [turned([(1e-4, 0), (.20, 0), (.27, .34), (.30, .35), (.30, .42), (.25, .42), (.24, .36), (1e-4, .36)], RED, (x, y, 0), 'Z', 18), turned([(.245, .17), (.255, .19), (.262, .23)], CREAM, (x, y, 0), 'Z', 18)]
# ------------------------------------------------ ceiling: beams and one hanging lamp
LX, LY = 0, .1; c = [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), PINE)]+[cyl((x, 0, H-.08), .12, 2*D, WALNUT, 'Y', 12) for x in (-2.9, -1.0, 1.0, 2.9)]+[cyl((LX, LY, H-.30), .016, .60, BRASS, 'Z', 6), cyl((LX, LY, H-.02), .10, .05, BRASS, 'Z', 12), turned([(.36, 0), (.33, .05), (.14, .17), (.05, .23), (1e-4, .24)], RED, (LX, LY, 2.70), 'Z', 20), turned([(.362, -.012), (.375, 0), (.362, .012)], BRASS, (LX, LY, 2.70), 'Z', 20), sphere((LX, LY, 2.71), .13, GLOW, 1, 8)]

root = empty('house_inside')
for k, g in G.items(): part('Wall'+k, g, root)
part('Ceiling', c, root); part('Floor', f, root); part('Furniture', F, root)
for r in WAYS: r.parent = root
bpy.context.view_layer.update()
ALL = [root]+list(root.children_recursive)
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
used = {q.image for o in ALL if o.data for m in o.data.materials for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'}
for i in used: i.scale(256, 256); i.pack()
print('INSIDE tris', {o.name: (sum(len(p.vertices)-2 for p in o.data.polygons), len(o.data.materials)) for o in ALL if o.data}, 'images', len(used))
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\house_inside.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=62); print('GLB', os.path.getsize(f_)//1024, 'KB')
# ------------------------------------------------ test pictures
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (1, .86, .70, 1); b_[1].default_value = .55
for x, y, z in ((LX, LY, 2.45), (1.7, 2.2, .8)): l = bpy.data.lights.new('L', 'POINT'); l.energy = 130; l.color = (1, .78, .52); l.shadow_soft_size = .3; q = bpy.data.objects.new('L', l); q.location = (x, y, z); S.collection.objects.link(q)
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1100, 620; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for n, loc, tgt, lens, hide in (('over', (3.4, -7.6, 6.4), (-.1, .2, .7), 27, ('WallFront', 'FrontWay', 'Ceiling')), ('in', (0, -6.4, 2.4), (0, 1, 1.4), 24, ('WallFront', 'FrontWay')), ('front', (.4, 2.9, 2.4), (-.4, -3, 1.0), 18, ('WallBack',)), ('desk', (-.4, -.3, 1.9), (-1.9, 3, 1.5), 22, ())):
    for o in ALL: o.hide_render = o.name in hide or (o.parent is not None and o.parent.name in hide)
    c_ = bpy.data.cameras.new(n); c_.lens = lens; q = bpy.data.objects.new(n, c_); q.location = loc; q.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(q)
    S.camera = q; S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'house_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)