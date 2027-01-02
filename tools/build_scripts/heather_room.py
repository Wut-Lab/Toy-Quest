# Inside the brown house in Lantern Village, where Heather and Sage live, the old couple who brought it over the mountain board by board (homes.py runs this for:  heather).
# Every board still has its chalk number, and not all of them came back in order. Two armchairs by the fire, violets everywhere, and a clock that says ten past ten.
# It fills the same lists as the homes do. Solid boxes and lights: room 'OldHome' in layout.py. thistle_room.py borrows the first few things
VIO, GRN, LILAC, FELT = mat('OldPurple', (.16, .05, .30), 0, .7), mat('OldGreen', (.05, .19, .08), 0, .7), mat('OldLilac', (.50, .36, .62), 0, .9), mat('OldFelt', (.20, .14, .09), 0, .95)
def violet(x, y, z, s=1.0, a=0):                           # five petals and a yellow eye, facing -Y and a bit up
    return put([cyl((.030*q*cos(b), -.004*k, .030*q*sin(b)), .021*q, .008, VIO if k % 5 else LILAC, 'Y', 8) for k, (b, q) in enumerate(((pi/2+.55, .9), (pi/2-.55, .9), (-.10, 1.0), (pi+.10, 1.0), (-pi/2, 1.15)))]+[cyl((0, -.022, 0), .009, .012, YEL, 'Y', 6)], T3((x, y, z)) @ RZ(a) @ R3(-.5, 4, 'X') @ Matrix.Scale(s, 4))
def violets(x, y, z, s=1.0, m=RED, n=7):                   # a pot of them
    r_ = random.Random(int(abs(x*97+y*31+z*13)*10)); q = [turned([(1e-4, 0), (.07, 0), (.095, .12), (.105, .125), (.105, .15), (.085, .15), (1e-4, .135)], m, (0, 0, 0), 'Z', 14), turned([(.085, .14), (.13, .165), (.10, .205), (1e-4, .215)], GRN, (0, 0, 0), 'Z', 10)]
    for k in range(n): a = 2*pi*k/n+r_.uniform(-.2, .2); d = .055+.045*(k % 2); q += violet(d*cos(a), d*sin(a)-.01, .235+r_.uniform(-.02, .035), 1.15, r_.uniform(-.7, .7)+a+pi/2)
    return put(q, T3((x, y, z)) @ Matrix.Scale(s, 4))
def easy_chair(M, m, m2, wood=WALNUT):                      # a deep armchair, facing -Y
    q = [bx((0, 0, .24), (.86, .80, .20), m, .04), bx((0, -.05, .39), (.60, .66, .15), m2, .05), bx(None, (.84, .20, .78), m, .07, 0, T3((0, .33, .72)) @ R3(-.12, 4, 'X')), bx(None, (.50, .13, .34), m2, .05, 0, T3((0, .22, .66)) @ R3(-.25, 4, 'X'))]
    for s in (1, -1): q += [bx((s*.38, -.02, .44), (.17, .74, .34), m, .05), cyl((s*.38, -.03, .61), .095, .76, m, 'Y', 14), cyl((s*.38, -.415, .61), .060, .02, GOLD, 'Y', 12)]+[turned([(.028, 0), (.045, .06), (.038, .15)], wood, (s*.34, t, 0), 'Z', 8) for t in (-.32, .30)]
    return put(q, M)
def ten_past(r, m=PAPER, rim=BRASS):                       # a clock face, facing -Y. It is always ten past ten
    q = [cyl((0, -.02, 0), r+.03, .04, rim, 'Y', 24), cyl((0, -.045, 0), r, .016, m, 'Y', 24), cyl((0, -.068, 0), r*.09, .03, rim, 'Y', 8)]+[bx(None, (r*.06, .008, r*.16), INK, 0, 0, R3(2*pi*k/12, 4, 'Y') @ T3((0, -.056, r*.83))) for k in range(12)]
    return q+[bx(None, (w_, .008, l), INK, 0, 0, T3((0, -.062, 0)) @ R3(radians(a), 4, 'Y') @ T3((0, 0, l*.42))) for w_, l, a in ((r*.08, r*.78, 60), (r*.12, r*.52, -55))]
def oval(r, t, m, z, x0=0, y0=0, n=36): return poly([(x0+r*cos(2*pi*k/n), y0+t*sin(2*pi*k/n)) for k in range(n)], m, z)

if WHO == 'heather':
    rn = random.Random(4); NO = [0]; OOPS = {7: 'B', 18: '?', 29: 'B', 38: 'B'}
    def numbered(name, w, gap=0):                          # boards below with their numbers, lilac plaster above
        q = [bx((0, .08, H/2), (w+.32, .16, H), LILAC)]
        for a, b in ((-w/2, -gap), (gap, w/2)):
            n = max(1, round((b-a)/.34)); d = (b-a)/n
            for k in range(n):
                NO[0] += 1; i = NO[0]; x = a+d*(k+.5); q.append(bx((x, -.015-.010*rn.random(), .66), (d-.016, .05, 1.16), (OAK, WALNUT, OAK, PINE)[rn.randrange(4)]))
                if i % 2: q.append(xform(text(str(i), .115, CHALK, .004), T3((x, -.052, .98)) @ R3(pi if OOPS.get(i) == 'B' else rn.uniform(-.10, .10), 4, 'Y')))      # some went in upside down
            q += [bx(((a+b)/2, -.05, .07), (b-a, .10, .14), UMBER), bx(((a+b)/2, -.05, 1.28), (b-a, .12, .08), UMBER), bx(((a+b)/2, -.06, 1.335), (b-a, .14, .025), BRASS)]
        on(name, 0, 0, q+[bx((0, -.05, H-.08), (w, .10, .16), UMBER)])
    numbered('Back', 2*W); numbered('Front', 2*W, .80); numbered('Right', 2*D); numbered('Left', 2*D); WAYS = [front_door(RED, RED2)]
    def drapes(w, h, m): return [cyl((0, -.15, h+.14), .018, w+.60, BRASS, 'X', 6)]+[sphere((s*(w/2+.32), -.15, h+.14), .035, BRASS, 1, 6) for s in (1, -1)]+[bx((s*(w/2+.14-.055*k), -.14-.02*(k % 2), h*.5+.05), (.06, .04, h+.14), m, .01) for s in (1, -1) for k in range(4)]
    for w_, x in (('Front', 2.5), ('Front', -2.5), ('Right', 0)): on(w_, x, 1.42, window_(1.0, 1.40)+drapes(1.0, 1.40, GRN)+violets(-.26, -.13, -.01, .85, VIO)+violets(.26, -.13, -.01, .85, GRN))

    # ---- the fire, and what stands on the mantel: the clock, a candle each, and them, a long time ago
    Q = hearth(2.2); F += firewood(.86, 2.92)
    case_ = [turned([(1e-4, 0), (.10, 0), (.085, .03), (1e-4, .03)], WALNUT, (0, 0, 0), 'Z', 12), bx((0, 0, .05), (.52, .22, .06), WALNUT, .01), bx((0, 0, .26), (.42, .18, .40), WALNUT, .02), cyl((0, 0, .46), .21, .18, WALNUT, 'Y', 24)]+put(ten_past(.155), T3((0, -.09, .42)))
    who_ = lambda m, hat, s: [cyl((0, -.030, .06*s+.02), .055*s, .008, PINE, 'Y', 14), prism([(-.085*s, -.15), (.085*s, -.15), (.055*s, .01*s), (-.055*s, .01*s)], -.030, -.022, m, 0)]+([cyl((0, -.026, .085*s+.02), .064*s, .006, FUR_, 'Y', 14)] if hat == 0 else [bx((0, -.036, .105*s+.02), (.17*s, .010, .016), FELT), bx((0, -.036, .135*s+.02), (.10*s, .010, .06), FELT)])
    FUR_ = mat('SilverHair', (.72, .72, .78), 0, .8); pic = [bx((0, 0, .20), (.44, .035, .40), BRASS, .008), bx((0, -.019, .20), (.36, .008, .32), PAPER)]+put(who_(VIO, 0, 1.0), T3((-.075, 0, .19)))+put(who_(GRN, 1, 1.05), T3((.075, 0, .19)))
    G['Back'] += put(put(case_, T3((0, -.52, 0)))+candle(-.82, -.56, 0)+candle(.82, -.56, 0)+put(pic, T3((-.50, -.55, 0)) @ RZ(.18) @ R3(-.14, 4, 'X'))+violets(.50, -.56, 0, .95, VIO), Q)
    # over it, the walk here: the house on their backs, in pieces, across three white mountains
    hl = [(-.86, -.30), (-.62, .10), (-.42, -.06), (-.10, .36), (.20, .02), (.42, .20), (.86, -.30)]; pa = [bx((0, -.03, 0), (1.90, .06, .86), WALNUT, .012), bx((0, -.063, 0), (1.76, .012, .72), LILAC), flat(hl, GRN, -.070)]+[flat([(x-a, z-b), (x+a, z-b), (x, z)], CREAM, -.076) for x, z, a, b in ((-.62, .10, .085, .13), (-.10, .36, .125, .17), (.42, .20, .095, .09))]
    for k in range(13): x = -.70+.115*k; z = float(__import__('numpy').interp(x, [p[0] for p in hl], [p[1] for p in hl]))-.17; pa += [bx(None, (.085, .010, .020), (OAK, WALNUT, PINE)[k % 3], 0, 0, T3((x, -.084, z)) @ R3(.35*(-1)**k, 4, 'Y'))]
    pa += [q_ for x, m in ((.66, VIO), (.74, GRN)) for q_ in (bx((x, -.086, -.255), (.045, .010, .075), m), cyl((x, -.088, -.195), .026, .008, PINE, 'Y', 10))]+[bx((.735, -.090, -.17), (.065, .010, .014), FELT), sphere((.62, -.096, -.235), .022, GOLD, 1, 8)]
    on('Back', 2.2, 2.42, pa, -.47)
    # ---- their two chairs, close enough to hold hands, and the little table with the scissors he only wanted to borrow
    F += easy_chair(T3((1.62, .52, 0)) @ RZ(pi-.16), VIO, LILAC)+easy_chair(T3((2.76, .52, 0)) @ RZ(pi+.16), GRN, CREAM)
    F += put([bx((0, 0, 0), (.50, .50, .05), m, .02) for m in (CC,)]+[bx((0, y, .006), (.505, .07, .05), m, .01) for y, m in ((-.15, VIO), (0, GRN), (.15, VIO))], T3((2.72, .66, .485)) @ RZ(.16))      # a blanket over his seat
    F += [turned([(1e-4, 0), (.20, 0), (.17, .04), (.04, .08), (.035, .50), (.06, .54), (1e-4, .54)], WALNUT, (3.66, .70, 0), 'Z', 16), cyl((3.66, .70, .565), .30, .05, OAK, 'Z', 24)]+mug(3.80, .58, .59, VIO)+mug(3.54, .56, .59, GRN)+violets(3.66, .82, .59, .9, CREAM)
    F += put([q_ for s in (1, -1) for q_ in (bx(None, (.020, .17, .008), STEEL, 0, 0, RZ(s*.22) @ T3((0, .075, 0))), turned([(.030, -.005), (.042, -.005), (.042, .005), (.030, .005), (.030, -.005)], RED, (s*.040, -.075, 0), 'Z', 12))]+[cyl((0, 0, .004), .012, .014, BRASS, 'Z', 8)], T3((3.52, .74, .600)) @ RZ(.9))
    # ---- their big bed in the corner, a quilt of violets and firs
    BX, BY = -3.18, 1.96; q = put(bed(Matrix(), LILAC, [], WALNUT, UMBER), Matrix.Diagonal((1.62, 1, 1, 1)))
    for i in range(8):
        for j in range(8): m = (VIO, CC, GRN, CC)[(i+j) % 4]; q.append(rect((i-3.5)*.205, -.24+(j-3.5)*.19, .185, .17, m, .5245))
    q += [cyl((s*.40, .72, .62), .11, .62, CC, 'X', 12) for s in (1, -1)]; F += put(q, T3((BX, BY, 0)))
    F += [bx((-1.92, 2.84, .30), (.50, .46, .60), WALNUT, .012), bx((-1.92, 2.60, .32), (.40, .02, .34), OAK, .006), sphere((-1.92, 2.58, .34), .022, BRASS, 1, 6)]+candle(-2.02, 2.88, .60)+violets(-1.80, 2.86, .60, .85, VIO)
    on('Back', -3.18, 1.92, sign_('Ten past ten: bedtime', 1.62, .30, .125, VIO))
    # ---- a shelf of stories between the bed and the fire. The good one has been told the most
    F += shelf_(T3((-.55, D-.02, 0)), 1.55, 4, 2.10, rn); F += put([bx((0, 0, .17), (.30, .07, .34), RED, .01), bx((0, -.037, .17), (.24, .006, .26), GOLD), bx((0, -.041, .17), (.215, .006, .235), RED), xform(text('The', .060, GILT, .005), T3((0, -.047, .215))), xform(text('Good One', .052, GILT, .005), T3((0, -.047, .135)))], T3((-.55, 3.10, 2.135)) @ R3(-.10, 4, 'X'))
    F += violets(-1.06, 3.10, 2.13, .95, GRN)+violets(-.06, 3.10, 2.13, .95, CREAM)
    # ---- a table for two, laid for two
    TX, TY = -1.95, -1.10; F += bench_top(T3((TX, TY, 0)), 1.30, .86, .76, OAK, WALNUT)+chair(TX-.95, TY, pi/2, VIO)+chair(TX+.95, TY, -pi/2, GRN)
    F += [rect(TX, TY, .40, .84, CC, .768), rect(TX, TY, .30, .80, LILAC, .771)]+violets(TX, TY+.10, .772, 1.15, RED, 9)
    for s, m in ((-1, VIO), (1, GRN)): F += put([turned([(1e-4, 0), (.10, 0), (.15, .022), (.145, .028), (.09, .010), (1e-4, .010)], CREAM, (0, 0, 0), 'Z', 18), turned([(.095, .012), (.100, .014), (.095, .016)], m, (0, 0, 0), 'Z', 18), sphere((0, 0, .035), .050, PINE, .55, 10)], T3((TX+s*.43, TY-.06, .762)))+mug(TX+s*.40, TY+.25, .762, m)
    # ---- by the door: his felt hat with the sprig of fir, her scarf; the knob, which was heavy; and one board that was left over
    hat = [turned([(.20, .000), (.21, .010), (.115, .030), (.105, .13), (.06, .15), (1e-4, .145)], FELT, (0, 0, 0), 'Z', 18), turned([(.119, .030), (.117, .060), (.108, .060)], GRN, (0, 0, 0), 'Z', 18)]+[bar((.105, 0, .04+.02*k), (.15+.012*k, s*.045, .09+.028*k), .010, .010, GRN) for k in range(5) for s in (1, -1)]
    on('Front', 1.26, 1.98, hooks(0, 0, 2, .56)+put(hat, T3((.19, -.17, -.13)) @ R3(1.35, 4, 'X'))+scarf(-.21, -.08, VIO, LILAC))
    on('Front', -1.34, 1.72, sign_('Mind the knob!', .88, .24, .105, GRN)+[xform(text('(it is heavy)', .095, INK, .005, 'georgiai.ttf'), T3((0, -.012, -.21)))])
    pl = [bx((0, 0, .78), (.20, .045, 1.56), PINE, .004), xform(text('?', .17, CHALK, .005), T3((0, -.026, 1.25)))]; G['Left'] += put(put(pl, T3((-2.72, -.33, 0)) @ R3(-.17, 4, 'X') @ R3(.03, 4, 'Y')), WALL['Left'])
    on('Left', -2.00, 1.72, sign_('Left over', .76, .24, .115, WALNUT))
    # a round window of pressed violets on the left, and the box all of it travelled in
    on('Left', -.45, 2.16, [cyl((0, -.03, 0), .46, .06, WALNUT, 'Y', 28), cyl((0, -.062, 0), .40, .012, PAPER, 'Y', 28)]+[v for k in range(9) for v in violet(.27*cos(2*pi*k/9), -.074, .27*sin(2*pi*k/9), 1.5, 0)]+[xform(text('H + S', .135, VIO, .005, 'georgiai.ttf'), T3((0, -.074, 0)))])
    F += put([bx((0, 0, .25), (1.10, .60, .46), OAK, .012), bx((0, 0, .50), (1.16, .66, .06), WALNUT, .012)]+[bx((x, 0, .26), (.07, .63, .50), BRASS) for x in (-.40, .40)]+[xform(text('House', .17, CHALK, .006), T3((0, -.304, .31))), xform(text('this way up', .075, CHALK, .005), T3((0, -.304, .15)) @ R3(pi, 4, 'Y'))], T3((3.72, -2.30, 0)) @ RZ(-pi/2))+put([bx((0, 0, 0), (.48, .48, .08), m, .03) for m in (VIO,)], T3((3.72, -2.48, .57)))

    f += boards_floor((OAK, WALNUT, OAK), 16)+mat_(GRN, -2.82)+[oval(1.75, 1.10, m, z, 2.2, .75) for m, z in ((VIO, .010),)]+[oval(1.62, .98, CC, .014, 2.2, .75), oval(1.50, .87, GRN, .018, 2.2, .75), oval(1.05, .55, LILAC, .022, 2.2, .75), oval(.92, .44, VIO, .026, 2.2, .75)]+[bx((TX, TY, .007), (2.6, 1.7, .014), LILAC), rect(TX, TY, 2.5, 1.6, CC, .018), rect(TX, TY, 2.38, 1.48, LILAC, .022)]
    c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), CREAM)]+[bx((x, 0, H-.10), (.18, 2*D, .20), UMBER) for x in (-2.9, -1.0, 1.0, 2.9)]+hanging(-1.95, -1.05, 2.45, GRN)+hanging(2.2, .5, 2.68, VIO)
    LIGHTS = ((-1.95, -1.05, 2.15), (2.2, .5, 2.4), (2.2, 2.3, .8)); CAMS = (('fire', (.2, -1.4, 1.9), (2.5, 2.8, 1.2)), ('door', (-.4, 2.2, 2.2), (.1, -3.2, 1.1)), ('bed', (.6, -.9, 2.0), (-3.0, 2.4, 1.0)), ('left', (1.4, .6, 1.9), (-4.0, -1.2, 1.2)))
