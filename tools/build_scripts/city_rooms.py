# Three more rooms in Minute City. homes.py runs this for:  market  clocktower  hickory (the brown house)
# It fills the same lists as town_rooms.py, whose helpers it borrows: G (on the walls), F (furniture), f (floor), c (ceiling), and sets WAYS, LIGHTS and CAMS.
def at(q, *p): return put(q, T3(p))
flat_ = lambda q, x, y, z, a=0: put(q, T3((x, y, z)) @ RZ(a) @ R3(-pi/2, 4, 'X'))      # something made to face -Y, laid down to face up
turn = lambda k: R3(2*pi*k, 4, 'Y')
def words_(s, size, m=INK, font=None): return [xform(text(s, size, m, .006, *([font] if font else [])), Matrix())]
def slate(w, h, lines): return [bx((0, -.03, 0), (w, .06, h), WALNUT, .01), bx((0, -.062, 0), (w-.12, .012, h-.12), INK)]+[q for s, size, m, z in lines for q in at(words_(s, size, m), 0, -.072, z)]

# ================================================ the market hall: more turnips than anybody needs, and a pyramid of pumpkins that is not for sale
if WHO == 'market':
    all_walls(GREEN, YEL, CREAM, plaster=PLASTER); WAYS = [front_door(GREEN, PINEG2, 'fan')]
    for w_, x in (('Front', 2.75), ('Front', -2.75), ('Left', 1.9)): on(w_, x, 1.42, window_(1.0, 1.35))
    APPLE, LEAFY, ORANGE, EARTH, CRUST, CHEESE, TURNIP, TURN2, WAX = [mat('Mk'+n, c_, 0, r) for n, c_, r in (('Apple', (.55, .035, .025), .35), ('Leaf', (.16, .36, .07), .6), ('Orange', (.80, .27, .02), .5), ('Potato', (.42, .27, .12), .8), ('Crust', (.52, .25, .07), .7), ('Cheese', (.85, .58, .14), .5), ('Turnip', (.86, .80, .72), .5), ('TurnipTop', (.42, .07, .22), .45), ('Wax', (.60, .03, .03), .3))]
    r_ = random.Random(5); jig = lambda a: r_.uniform(-a, a)
    def heap(w, d, r, piece, layers=2): return [q for l in range(layers) for nx, ny in ((max(1, int(w/(2.05*r))-l), max(1, int(d/(1.95*r))-l)),) for i in range(nx) for j in range(ny) for q in piece((i-(nx-1)/2)*2.05*r+jig(r*.12), (j-(ny-1)/2)*1.95*r+jig(r*.12), r*.85+l*r*1.35, r)]
    apple = lambda x, y, z, r: [turned([(1e-4, -.72*r), (.45*r, -.80*r), (.92*r, -.25*r), (r, .15*r), (.75*r, .70*r), (.30*r, .80*r), (1e-4, .55*r)], APPLE, (x, y, z), 'Z', 10), cyl((x, y, z+.80*r), .10*r, .5*r, BARK, 'Z', 5)]
    turnip = lambda x, y, z, r: [turned([(1e-4, -1.15*r), (.10*r, -.90*r), (.70*r, -.45*r), (1.0*r, .05*r)], TURNIP, (x, y, z), 'Z', 12), turned([(1.0*r, .05*r), (.85*r, .50*r), (.35*r, .75*r), (1e-4, .78*r)], TURN2, (x, y, z), 'Z', 12)]+[bx(None, (.16*r, .06*r, 1.1*r), LEAFY, 0, 0, T3((x, y, z+.70*r)) @ RZ(b) @ R3(.45, 4, 'X') @ T3((0, 0, .5*r))) for b in (.4, 2.5, 4.6)]
    spud = lambda x, y, z, r: [put([sphere((0, 0, 0), r, EARTH, .72, 8)], T3((x, y, z)) @ RZ(jig(3)) @ Matrix.Diagonal((1.12, .85, 1, 1)))[0]]
    cabbage = lambda x, y, z, r: [sphere((x, y, z), r*.9, LEAFY, .9, 10)]+[put([turned([(1e-4, -.02), (r*.55, 0), (r*.85, .16*r), (r*.80, .20*r)], LEAFY, (0, 0, 0), 'Z', 10)], T3((x+.42*r*cos(b), y+.42*r*sin(b), z-.1*r)) @ RZ(b) @ R3(1.0, 4, 'Y'))[0] for b in (.3, 1.7, 3.1, 4.6)]
    carrot = lambda x, y, z, r: [put([turned([(1e-4, -.20), (.028, -.10), (.040, .08), (.028, .12), (1e-4, .125)], ORANGE, (0, 0, 0), 'Y', 9)]+[bx(None, (.012, .16, .010), LEAFY, 0, 0, RZ(q) @ T3((0, .19, .01))) for q in (-.3, 0, .3)], T3((x, y, z)) @ RZ(jig(.18)))][0]
    def pumpkin(x, y, z, r): return [put([sphere((0, 0, 0), r*.62, ORANGE, 1.22, 9)], T3((x+r*.45*cos(k*pi/3), y+r*.45*sin(k*pi/3), z+r*.74)))[0] for k in range(6)]+[bar((x, y, z+r*1.35), (x+.10*r, y, z+1.80*r), r*.22, r*.22, LEAFY)]
    def loaf(x, y, z, l, a=0): return put([put([sphere((0, 0, 0), .10, CRUST, .8, 10)], Matrix.Diagonal((l/.20, 1, 1, 1)))[0]]+[bx(None, (.022, .15, .012), CREAM, 0, 0, T3((q, 0, .082-abs(q)*.10)) @ RZ(.5)) for q in (-l*.22, 0, l*.22)], T3((x, y, z+.08)) @ RZ(a))
    def wheel_(x, y, z, r, h=.13, cut_=True, m=WAX): return [cyl((x, y, z+h/2), r, h, m, 'Z', 24)]+([prism([(0, 0), (r*1.01*cos(-1.9), r*1.01*sin(-1.9)), (r*1.01*cos(-1.55), r*1.01*sin(-1.55)), (r*1.01*cos(-1.2), r*1.01*sin(-1.2))], 0, h+.004, CHEESE, 0)] if 0 else [])+([bx(None, (.012, r, h*1.02), CHEESE, 0, 0, T3((x, y, z+h/2)) @ RZ(q) @ T3((0, -r/2, 0))) for q in (-.35, .35)] if cut_ else [])
    def crate(w, d, h, m=OAK): return [bx((0, 0, .02), (w, d, .04), m)]+[bx((0, s*d/2, .06+q*h*.42), (w+.04, .03, h*.36), PINE) for s in (1, -1) for q in (0, 1)]+[bx((s*w/2, 0, .06+q*h*.42), (.03, d, h*.36), PINE) for s in (1, -1) for q in (0, 1)]+[bx((s*(w/2-.03), t*(d/2-.03), h/2), (.05, .05, h), m) for s in (1, -1) for t in (1, -1)]
    def barrel(x, y, m=OAK, s=1): return put([turned([(1e-4, 0), (.24, 0), (.29, .18), (.305, .38), (.29, .58), (.24, .74), (.215, .74), (.21, .66), (1e-4, .66)], m, (0, 0, 0), 'Z', 18)]+[turned([(r-.004, z-.024), (r+.010, z), (r-.004, z+.024)], IRON, (0, 0, 0), 'Z', 18) for r, z in ((.272, .11), (.304, .30), (.304, .46), (.272, .65))], T3((x, y, 0)) @ Matrix.Scale(s, 4))
    def label(s, w=.46, m=RED): return [bx((0, -.008, 0), (w, .016, .17), PAPER, .004)]+at(words_(s, .105, m), 0, -.020, 0)
    # the counter: green and yellow stripes, a pair of scales, a till, a cabbage somebody is thinking about; and the step Barley stands on
    CX_, CY_, CW = -2.05, .30, 3.0; k_ = [bx((0, 0, .47), (CW, .62, .94), GREEN, .012), bx((0, -.02, .97), (CW+.16, .80, .07), OAK, .012), bx((0, -.32, .07), (CW+.04, .06, .14), WALNUT)]+[bx((-CW/2+.15+.30*k, -.318, .52), (.15, .02, .76), YEL) for k in range(10)]
    k_ += [prism([(-CW/2-.08+.226*i, .93), (-CW/2-.08+.226*(i+1), .93), (-CW/2-.08+.226*(i+.5)+.06, .80), (-CW/2-.08+.226*(i+.5)-.06, .80)], -.44, -.42, RED if i % 2 else CREAM, 0) for i in range(14)]
    k_ += at([bx((0, 0, .03), (.34, .22, .06), GREEN, .01), cyl((0, 0, .26), .020, .44, BRASS, 'Z', 8), bx((0, 0, .47), (.62, .03, .03), BRASS), sphere((0, 0, .51), .035, GOLD, 1, 8)]+[q for s in (1, -1) for q in [turned([(1e-4, 0), (.10, .008), (.14, .035), (.135, .040), (1e-4, .012)], BRASS, (s*.30, 0, .16), 'Z', 18)]+[bar((s*.30+.12*cos(a), .12*sin(a), .19), (s*.30, 0, .47), .006, .006, BRASS) for a in (.5, 2.6, 4.7)]]+apple(.27, 0, .235, .06)+apple(.35, .03, .235, .055)+[cyl((-.30, 0, .21), .05, .08, IRON, 'Z', 12), cyl((-.30, 0, .26), .02, .03, IRON, 'Z', 8)], .05, .04, 1.005)
    k_ += at([bx((0, 0, .14), (.40, .34, .28), RED, .02), bx(None, (.34, .03, .22), GOLD, .006, 0, T3((0, -.17, .20)) @ R3(-.35, 4, 'X')), bx((0, .05, .34), (.32, .12, .14), RED, .015), bx((0, -.012, .34), (.24, .012, .09), PAPER)]+at(words_('0', .08), 0, -.022, .34)+[cyl((-.10+.10*i, -.205-.012*j, .15+.055*j), .017, .03, CREAM, 'Y', 8) for i in range(3) for j in range(3)], -1.05, .02, 1.005)
    k_ += at(cabbage(0, 0, .13, .15), .66, .02, 1.005)+at(loaf(0, 0, 0, .44, .4), 1.14, .06, 1.005)+put(bell(0, 0, 0), T3((-.55, -.18, 1.005)))
    F += put(k_, T3((CX_, CY_, 0)))+[bx((CX_, .95, .24), (1.3, .56, .48), OAK, .01)]
    # behind it the big shelves: jars, bread and cheese
    PW = 4.6; q = [bx((0, -.04, 1.25), (PW, .10, 2.5), GREEN)]+[bx((s*PW/2, -.22, 1.25), (.07, .44, 2.5), WALNUT) for s in (1, -1)]+[bx((s*PW/6, -.20, 1.25), (.05, .40, 2.5), WALNUT) for s in (1, -1)]+[bx((0, -.22, z), (PW, .44, .05), OAK) for z in (.10, .72, 1.30, 1.88)]+[bx((0, -.24, 2.52), (PW+.16, .52, .07), RED, .01), bx((0, -.25, 2.57), (PW+.20, .54, .03), GOLD)]
    JARS = (APPLE, ORANGE, LEAFY, TURN2, CHEESE, BLUE, BARK)
    def jar(x, z, m, r=.085, h=.24): return [cyl((x, -.22, z+h/2), r, h, m, 'Z', 14), cyl((x, -.22, z+h+.02), r*.92, .05, r_.choice((RED, GOLD, CREAM)), 'Z', 14), bx((x, -.22-r, z+h*.48), (r*1.1, .012, h*.36), PAPER)]
    for k in range(7): q += jar(-1.40-PW/6*0+(-.72+.24*k)*.92-.13, 1.325, JARS[k])+jar(-1.53+(-.72+.24*k)*.92, 1.905, JARS[(k*3+2) % 7], .08, .20+.08*(k % 3))
    for z in (.745, 1.325): q += [p for k in range(3) for p in loaf(-.50+.50*k, -.24, z, .40, .15*(k-1)+(.3 if z > 1 else 0))]+([p for k in range(2) for p in loaf(-.25+.50*k, -.24, z+.15, .38, .2-.3*k)] if z < 1 else [])
    q += [p for k in range(5) for p in at([turned([(1e-4, 0), (.10, 0), (.125, .06), (.11, .10), (.07, .14), (1e-4, .15)], CRUST, (0, 0, 0), 'Z', 12)], -.60+.30*k, -.23, 1.905)]
    q += wheel_(1.20, -.24, .745, .19)+wheel_(1.20, -.24, .875, .17, .12, False, CHEESE)+wheel_(1.72, -.24, .745, .20, .20, True)+wheel_(1.25, -.24, 1.325, .17, .22, False, CHEESE)+wheel_(1.70, -.24, 1.325, .18, .14)+wheel_(1.48, -.24, 1.905, .20, .16, False)+wheel_(1.95, -.24, 1.905, .15, .24, False, CHEESE)
    q += [p for k in range(4) for p in cabbage(-2.08+.36*k, -.24, .90, .15)]
    for x in (-1.53, 0, 1.53): q += at(crate(1.10, .34, .26), x, -.23, .13)
    q += at(heap(1.0, .30, .085, turnip, 1), -1.53, -.23, .20)+at(heap(1.0, .30, .075, spud, 1), 0, -.23, .20)+at(heap(1.0, .30, .085, turnip, 1), 1.53, -.23, .20)
    on('Back', -.60, 0, q); on('Back', -.60, 3.02, sign_('Fresh Today', 2.0, .42, .27, RED))
    # the pyramid. It took all week
    PX, PY_ = 1.75, .20; F += [cyl((PX, PY_, .05), 1.02, .10, OAK, 'Z', 28), turned([(1.02, .02), (1.05, .05), (1.02, .08)], GOLD, (PX, PY_, 0), 'Z', 28)]
    for n_, R_, z in ((7, .72, .10), (1, 0, .10), (5, .47, .47), (3, .24, .82), (1, 0, 1.16)): F += [p for k in range(n_) for p in pumpkin(PX+R_*cos(2*pi*k/n_+z), PY_+R_*sin(2*pi*k/n_+z), z, .27 if z < 1 else .24)]
    F += put([bx((0, 0, .30), (.05, .04, .60), OAK), bx((0, -.03, .66), (.92, .04, .34), PAPER, .006), bx((0, -.028, .66), (.98, .03, .40), RED, .008)]+at(words_('Do not touch', .125, RED2), 0, -.056, .72)+at(words_('(or sneeze)', .085, INK, 'georgiai.ttf'), 0, -.056, .57), T3((PX, PY_-1.12, .02)))
    # the stands along the left wall: slanting boxes, so that everybody can see
    st = [bx((0, .10, .34), (2.7, .60, .06), OAK)]+[bx((x, y, .32), (.08, .08, .64), WALNUT) for x in (-1.28, 0, 1.28) for y in (-.16, .36)]+[bx((0, .36, .80), (2.7, .06, .40), WALNUT)]
    for k, (pc, r, s_) in enumerate(((apple, .085, 'Apples'), (carrot, .09, 'Carrots'), (cabbage, .15, 'Cabbage'))):
        x = -.90+.90*k; st += put(crate(.80, .56, .20)+heap(.72, .50, r, pc, 2 if pc is not cabbage else 1), T3((x, .02, .50)) @ R3(.30, 4, 'X'))+at(label(s_), x, -.30, .42)
    F += put(st, T3((-W+.46, -.95, 0)) @ RZ(pi/2) @ T3((0, 0, 0)))
    # barrels on the right: walnuts, for those who have the teeth for it
    F += barrel(W-.42, -1.35)+at(heap(.40, .40, .055, lambda x, y, z, r: [sphere((x, y, z), r, BARK, .95, 7)], 3), W-.42, -1.35, .66)+barrel(W-.45, -2.10, WALNUT)+at(heap(.40, .40, .055, lambda x, y, z, r: [sphere((x, y, z), r, LEAFY, .75, 7)], 2), W-.45, -2.10, .66)
    on('Right', 1.72, 1.62, slate(1.70, .82, (('Walnuts', .20, YEL, .20), ('crack them yourself', .125, CREAM, -.02), ('Pickles', .13, YEL, -.23))))
    on('Right', -1.35, 1.95, slate(1.5, 1.35, (('Today', .19, YEL, .42), ('turnips', .16, CREAM, .20), ('Tomorrow', .19, YEL, -.10), ('more turnips', .16, CREAM, -.34))))
    G['Right'] += put(crate(.95, .62, .42)+heap(.86, .54, .10, turnip, 2), T3((W-.40, 1.95, 0)) @ RZ(-pi/2))+put(crate(.95, .62, .42)+heap(.86, .54, .10, turnip, 3), T3((W-.40, .92, 0)) @ RZ(-pi/2))
    # onions and garlic on strings, baskets under the beams, paper lanterns
    def string_(x, y, m, n=6): return [cyl((x, y, H-.42-.05*n), .010, .1*n+.44, CC, 'Z', 5)]+[turned([(1e-4, -.05), (.05, -.035), (.055, .01), (.015, .05), (1e-4, .07)], m, (x+.050*cos(k*2.4), y+.050*sin(k*2.4), H-.48-.095*k), 'Z', 8) for k in range(n)]
    def basket(x, y, s=1): return put([turned([(1e-4, 0), (.16, 0), (.22, .16), (.235, .17), (.225, .19), (.15, .03), (1e-4, .03)], PINE, (0, 0, 0), 'Z', 16)]+[turned([(.185, .05), (.200, .065), (.200, .08)], OAK, (0, 0, 0), 'Z', 16), pipe([(.22*cos(pi*k/10), 0, .17+.24*sin(pi*k/10)) for k in range(11)], .014, OAK, 6)], T3((x, y, H-.92)) @ Matrix.Scale(s, 4))+[cyl((x, y, H-.36), .008, .40, CC, 'Z', 5)]
    c += lid(CREAM, None, (-3.2, -1.1, 1.1, 3.2), OAK)+string_(-3.2, 1.35, CREAM)+string_(-3.2, 1.05, TURN2, 7)+string_(-3.2, .75, CREAM, 5)+basket(-3.2, -1.3)+basket(3.2, .4, .9)+basket(3.2, -.5, 1.1)+hanging(-2.05, -.45, 2.78, GREEN)+hanging(1.75, -.9, 2.85, GREEN)
    n_ = 16; f += [bx((0, 0, -.08), (2*W+.32, 2*D+.32, .06), UMBER)]+[bx((-W+2*W*(i+.5)/n_, -D+2*D*(j+.5)/12, -.03), (2*W/n_-.012, 2*D/12-.012, .06), CREAM if (i+j) % 2 else GREEN) for i in range(n_) for j in range(12)]+mat_(CR, -2.72)
    LIGHTS = ((-2.05, -.45, 2.5), (1.75, -.9, 2.5), (0, 1.6, 2.9)); CAMS = (('desk', (.4, -2.4, 2.1), (-2.2, 2.2, 1.3)), ('door', (-1.0, 1.9, 2.3), (2.6, -2.2, .8)))

# ================================================ the foot of the clock tower: the works of the big clock, and they don't move. Everything in here says ten past ten
if WHO == 'clocktower':
    all_walls(RED, RED, WALNUT, plaster=CREAM); WAYS = [front_door(RED, RED2, 'fan')]
    for w_, x in (('Right', -.1), ('Left', 1.55)): on(w_, x, 1.42, window_(1.0, 1.45))
    # the works: an iron frame with cogs taller than a nutcracker, and a shaft up to the four dials
    BY_ = D-.62; k_ = [bx((s*1.95, 0, 1.95), (.16, .30, 3.9), IRON, .015) for s in (1, -1)]+[bx((0, 0, z), (3.9, .22, .14), IRON, .012) for z in (.12, 3.80)]+[bx((s*1.95, 0, .06), (.44, .62, .12), IRON, .012) for s in (1, -1)]+[sphere((s*1.95, 0, 3.98), .11, GOLD, 1, 12) for s in (1, -1)]
    for x, z, r, m, n_, y in ((-.72, 1.42, 1.02, BRASS, 28, .06), (.72, 2.02, .66, RED, 18, -.04), (-.30, 2.92, .62, BLUE, 17, -.06), (1.30, 1.02, .50, GREEN, 14, .06), (.62, 3.18, .38, YEL, 11, .06), (-1.32, 2.72, .40, YEL, 12, .08), (.42, .72, .34, WALNUT, 10, -.08)):
        spokes = [bx(None, (r*.10, .05, r*1.22), WALNUT if m is BRASS else CREAM, 0, 0, turn(j/8) @ T3((0, -.115, 0))) for j in range(4)] if r > .6 else []
        k_ += at(put(gear(r, m, n_, .10, WALNUT if m is BRASS else BRASS), turn(.013*n_))+spokes+[cyl((0, -.12, 0), r*.14, .12, GOLD, 'Y', 14), cyl((0, .05, 0), .05, .36, IRON, 'Y', 10)], x, y, z)
    k_ += [cyl((1.62, -.02, (1.5+H)/2), .055, H-1.5, BRASS, 'Z', 12), cyl((1.62, -.02, 2.42), .22, .10, BRASS, 'Z', 14), bx((1.80, -.02, 2.02), (.36, .16, .12), IRON, .01)]+[bx((0, .12, z), (3.9, .06, .10), IRON, .006) for z in (.72, 1.42, 2.02, 2.92)]+[turned([(.055, z-.05), (.085, z), (.055, z+.05)], GOLD, (1.62, -.02, 0), 'Z', 12) for z in (3.0, 3.6, 4.2)]
    # three weights on chains, as low as they go; the pendulum, hanging straight down
    for x, m, z in ((-1.72, RED, .46), (-1.42, BLUE, .40), (-1.12, GREEN, .50)): k_ += [cyl((x, -.34, z+.24), .115, .48, m, 'Z', 16)]+[turned([(.113, q-.02), (.127, q), (.113, q+.02)], GOLD, (x, -.34, z+.24), 'Z', 16) for q in (-.17, .17)]+[sphere((x, -.34, z+.53), .05, BRASS, 1, 8), cyl((x, -.34, (z+.5+3.75)/2), .012, 3.2-z, BRASS, 'Z', 6)]
    k_ += [bx((.12, -.36, 2.35), (.055, .03, 2.75), WALNUT, .006), cyl((.12, -.38, .92), .34, .07, GOLD, 'Y', 32), cyl((.12, -.42, .92), .27, .03, BRASS, 'Y', 32), bx((.12, -.18, 3.74), (.18, .40, .10), IRON, .01)]
    k_ += at([star_o for star_o in [prism([((.17 if j % 2 == 0 else .08)*sin(pi*j/8), (.17 if j % 2 == 0 else .08)*cos(pi*j/8)) for j in range(16)], -.012, 0, RED, 0)]], .12, -.436, .92)
    F += put(k_, T3((-.55, BY_, 0)))
    # a red rope keeps you away from it
    RY = 1.62; P_ = (-2.95, -1.35, .25, 1.85); F += [q for x in P_ for q in (cyl((x, RY, .46), .035, .92, BRASS, 'Z', 10), turned([(1e-4, 0), (.15, 0), (.13, .035), (.04, .05)], BRASS, (x, RY, 0), 'Z', 16), sphere((x, RY, .95), .055, GOLD, 1, 10))]
    F += [pipe([(a+(b-a)*k/10, RY, .84-.20*sin(pi*k/10)) for k in range(11)], .030, RED2, 8) for a, b in zip(P_, P_[1:])]
    F += put([bx((0, 0, 0), (.92, .03, .36), PAPER, .006), bx((0, .010, 0), (1.0, .03, .44), WALNUT, .008)]+at(words_('Stuck since', .10), 0, -.020, .085)+at(words_('10 past 10', .15, RED), 0, -.020, -.075), T3((-.55, RY-.03, .50)))
    # the ropes of the bells: one for each quarter, and nobody ever gets to pull them
    for k, m in enumerate((CR, CB, CN)): x, y = 2.55+.30*k, 2.72-.22*k; F += [cyl((x, y, (1.15+H)/2), .024, H-1.15, CC, 'Z', 8)]+[cyl((x, y, 1.45+.09*j), .040, .055, m if j % 2 else CC, 'Z', 10) for j in range(6)]+[turned([(1e-4, 0), (.055, .01), (.04, .10), (.025, .16)], m, (x, y, 1.02), 'Z', 10)]
    on('Right', -2.05, 2.55, sign_('For noon only', 1.35, .34, .19, BLUE))
    # a ladder up to the top floor (tall_rooms.py), oil in every size, rags
    lx = -2.72; G['Left'] += put([bx((s*.24, 0, 2.7), (.07, .06, 5.4), OAK) for s in (1, -1)]+[cyl((0, 0, .32+.33*j), .026, .48, PINE, 'X', 8) for j in range(16)], T3((-W+.24, -2.55, 0)) @ RZ(pi/2) @ R3(-.045, 4, 'X'))
    hatch = (-W+.02, -W+1.02, -3.05, -2.05); c += [bx((-W+.52+(s*.53 if q else 0), -2.55+(0 if q else s*.53), H-.03), (.08, 1.14, .10) if q else (1.14, .08, .10), WALNUT, .008) for q in (0, 1) for s in (1, -1)]
    def can(s, m): return [q for q in put([turned([(1e-4, 0), (.10, 0), (.105, .02), (.10, .12), (.035, .20), (.028, .24), (1e-4, .24)], m, (0, 0, 0), 'Z', 14), pipe([(.02, 0, .20), (.12, 0, .26), (.24, 0, .40)], .010, BRASS, 6), pipe([(-.09, 0, .04), (-.17, 0, .10), (-.10, 0, .17)], .010, BRASS, 6)], Matrix.Scale(s, 4))]
    q = [bx((0, -.16, z), (1.50, .32, .05), OAK) for z in (0, .52)]+[bx((s*.70, -.10, z-.10), (.05, .20, .16), WALNUT) for s in (1, -1) for z in (0, .52)]+at(can(1.5, RED), -.46, -.16, .025)+at(can(1.15, BLUE), .05, -.16, .025)+at(can(.8, GREEN), .45, -.16, .025)+at(can(.55, YEL), .65, -.18, .025)
    q += [cyl((-.45+.25*j, -.16, .545+h/2), .085, h, m, 'Z', 14) for j, (h, m) in enumerate(((.22, BRASS), (.18, RED), (.26, CREAM), (.16, BLUE)))]+[bx(None, (.22, .20, .05+.03*j), (CR, CC, CB)[j], .02, 0, T3((.58, -.16, .575+.055*j)) @ RZ(.15*j)) for j in range(3)]
    on('Right', 1.75, 1.35, q)
    # the lunch table. The lid stays on until noon
    TX_, TY_ = 2.55, -1.55; F += put([turned([(1e-4, .70), (.52, .70), (.55, .72), (.55, .745), (.52, .76), (1e-4, .76)], OAK, (0, 0, 0), 'Z', 26), turned([(.26, 0), (.09, .06), (.06, .25), (.06, .5), (.15, .70)], WALNUT, (0, 0, 0), 'Z', 12), turned([(1e-4, .762), (.22, .762), (.25, .785), (.24, .79), (1e-4, .775)], CREAM, (-.10, .06, 0), 'Z', 20), turned([(.205, .785), (.20, .87), (.14, .96), (.03, 1.0), (1e-4, 1.0)], BRASS, (-.10, .06, 0), 'Z', 20), sphere((-.10, .06, 1.025), .028, GOLD, 1, 8)]
        +mug(.30, .12, .762, BLUE)+[bx(None, (.02, .19, .008), IRON, 0, 0, T3((-.40, .06, .768))), bx(None, (.30, .15, .008), PAPER, 0, 0, T3((.12, -.30, .768)) @ RZ(.12))]+put(words_('Lunch: noon', .058, RED), T3((.12, -.30, .776)) @ RZ(.12) @ R3(-pi/2, 4, 'X')), T3((TX_, TY_, 0)))+stool(TX_-.85, TY_+.25, RED)
    F += settee(T3((-W+.50, -.55, 0)) @ RZ(pi/2), CR)
    on('Left', .30, 1.0, []) ; on('Back', 2.62, 2.2, [])
    # the floor is a clock as well
    FY = -.75; R_ = 2.05; f += boards_((WALNUT, OAK, WALNUT), 17)+[turned([(1e-4, 0), (R_+.16, 0), (R_+.16, .010), (1e-4, .010)], RED, (0, FY, 0), 'Z', 56), turned([(1e-4, .010), (R_+.05, .010), (R_+.05, .014), (1e-4, .014)], CG, (0, FY, 0), 'Z', 56), turned([(1e-4, .014), (R_, .014), (R_, .018), (1e-4, .018)], CC, (0, FY, 0), 'Z', 56)]
    f += [put([bx((0, R_*.96, .021), (.028 if j % 5 else .06, .10, .006), INK)], T3((0, FY, 0)) @ RZ(-2*pi*j/60))[0] for j in range(60)]
    for j, s_ in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = 2*pi*j/12; f += put(words_(s_, .30, INK), T3((R_*.76*sin(a), FY+R_*.76*cos(a), .022)) @ RZ(-a) @ R3(-pi/2, 4, 'X'))
    for k, l, w, m in (((10+1/6)/12, .88, .13, INK), (1/6, 1.22, .10, RED2)): f += put([prism([(-w*.5, -.22), (w*.5, -.22), (w*.62, l*.70), (0, l), (-w*.62, l*.70)], -.004, .004, m, 0)], T3((0, FY, .030 if m is INK else .036)) @ RZ(-2*pi*k) @ R3(-pi/2, 4, 'X'))
    f += [cyl((0, FY, .035), .13, .03, CG, 'Z', 20)]+mat_(CN, -2.98)
    c += lid(CREAM, hatch, (-1.2, 1.2), OAK)+hanging(1.35, -.6, 3.25, RED)+hanging(-1.35, -.6, 3.25, RED)
    LIGHTS = ((1.35, -.6, 2.95), (-1.35, -.6, 2.95), (-.5, 1.7, 3.4)); CAMS = (('desk', (1.6, -2.7, 2.3), (-.8, 2.8, 1.9)), ('door', (-1.2, 1.2, 2.6), (1.9, -2.8, .9)))

# ================================================ Hickory, who knits and quilts: the dark brown house. Wool in every colour, and a scarf that got a little out of hand
if WHO == 'hickory':
    def logs(name, w, gap=0):
        g = [bx((0, .08, H/2), (w+.32, .16, H), PLASTER)]
        for a, b in ((-w/2, -gap), (gap, w/2)): g += [cyl(((a+b)/2, .03, .16+.30*k), .16, b-a, WALNUT if k % 2 else UMBER, 'X', 14) for k in range(4)]+[bx(((a+b)/2, -.08, 1.24), (b-a, .16, .07), OAK)]
        on(name, 0, 0, g+[bx((0, -t/2, z), (w, t, h), UMBER) for z, h, t in ((2.98, .07, .08), (H-.06, .12, .14))])
    logs('Back', 2*W); logs('Front', 2*W, .80); logs('Right', 2*D); logs('Left', 2*D); WAYS = [front_door(OAK, UMBER)]
    for w_, x in (('Front', 2.5), ('Front', -2.5), ('Right', .55)): on(w_, x, 1.38, window_(1.0, 1.45))
    WOOLS = [CR, CB, CG, CN, CC, CD]+[mat('Wool'+n, c_, 0, .95) for n, c_ in (('Rose', (.62, .20, .24)), ('Sky', (.22, .42, .58)), ('Moss', (.26, .33, .10)), ('Plum', (.24, .07, .24)))]; KNIT, KNITW, KNITB = mat('ScarfRed', (.50, .030, .030), 0, .95), mat('ScarfWhite', (.86, .84, .78), 0, .95), mat('ScarfBlue', (.05, .16, .46), 0, .95)
    def ball_(x, y, z, r, m, a=0, wraps=(.3, 1.1, 1.9)): return put([sphere((0, 0, 0), r, m, 1, 7)]+[pipe([(r*1.01*cos(2*pi*k/10), r*1.01*sin(2*pi*k/10)*cos(b), r*1.01*sin(2*pi*k/10)*sin(b)) for k in range(11)], r*.07, m, 3) for b in wraps], T3((x, y, z)) @ RZ(a) @ R3(a*.7, 4, 'X'))
    # a wall of wool, sorted by colour (more or less)
    q = [bx((0, -.02, 1.12), (2.9, .04, 2.24), UMBER)]+[bx((-1.45+2.9*k/6, -.20, 1.12), (.05, .40, 2.24), WALNUT) for k in range(7)]+[bx((0, -.20, .10+.515*j), (2.95, .40, .05), OAK) for j in range(5)]+[bx((0, -.22, 2.27), (3.1, .48, .08), WALNUT, .01)]
    for i in range(6):
        for j in range(4):
            x, z, m = -1.45+2.9*(i+.5)/6, .125+.515*j, WOOLS[(i+j*2) % 10]
            q += [p for u, v, r in ((-.105, 0, .105), (.105, 0, .105), (0, .175, .100)) for p in ball_(x+u, -.22, z+.105+v, r, m, i*1.3+j+u*9, (.8,))] if (i*2+j) % 5 else [bx((x, -.22, z+.04+.075*k), (.38, .30, .068), WOOLS[(i+j+k*3) % 10], .02) for k in range(5)]
    on('Back', -1.75, 0, q); on('Back', -1.75, 2.72, sign_('One more row', 1.75, .38, .24, RED))
    # his fire, with a row of mugs that have little woolly coats
    Q = hearth(2.2); F += firewood(.85, 2.85); G['Back'] += put(candle(-.78, -.56, 0)+candle(.78, -.56, 0)+[p for k in range(4) for p in mug(-.42+.28*k, -.56, 0, CREAM)+[turned([(.064, .02), (.068, .05), (.064, .08)], WOOLS[(k*3+1) % 10], (-.42+.28*k, -.56, 0), 'Z', 12)]], Q)
    def patchwork(w, h, nx, nz, seed=0, y=-.03): return [bx((0, y, 0), (w+.10, .03, h+.10), CR if seed else CB, .008)]+[p for i in range(nx) for j in range(nz) for x, z, u, v in ((-w/2+w*(i+.5)/nx, -h/2+h*(j+.5)/nz, w/nx, h/nz),) for m, m2 in ((WOOLS[(i*3+j*5+seed) % 10], WOOLS[(i*7+j*2+seed+4) % 10]),) for p in [bx((x, y-.018, z), (u-.012, .010, v-.012), m)]+([prism([(x-u*.40, z), (x, z-v*.40), (x+u*.40, z), (x, z+v*.40)], y-.030, y-.022, m2 if m2 is not m else CC, 0)] if (i+j) % 2 else [prism([((.38 if k % 2 == 0 else .18)*u*sin(pi*k/5)+x, (.38 if k % 2 == 0 else .18)*v*cos(pi*k/5)+z) for k in range(10)], y-.030, y-.022, CC if m is not CC else CR, 0)])]
    G['Back'] += put([cyl((0, -.08, .56), .035, 1.25, WALNUT, 'X', 10)]+[sphere((s*.64, -.08, .56), .05, GOLD, 1, 8) for s in (1, -1)]+patchwork(1.0, 1.0, 4, 4, 3, -.08), T3((2.2, D-.47, 2.28)) @ Matrix.Scale(.82, 4))
    # quilts on the left wall, and the one that is not finished yet, in its frame
    on('Left', 1.35, 1.98, [cyl((0, -.06, .84), .032, 2.35, WALNUT, 'X', 10)]+[sphere((s*1.19, -.06, .84), .055, GOLD, 1, 8) for s in (1, -1)]+patchwork(2.05, 1.52, 8, 6, 0, -.05))
    F += put([bx((s*.98, t*.42, .40), (.08, .08, .80), WALNUT, .008) for s in (1, -1) for t in (1, -1)]+[cyl((0, t*.44, .84), .040, 2.16, OAK, 'X', 10) for t in (1, -1)]+[sphere((s*1.10, t*.44, .84), .055, RED, 1, 8) for s in (1, -1) for t in (1, -1)]
        +put(patchwork(1.75, .72, 7, 3, 5, 0), T3((0, 0, .84)) @ R3(-pi/2, 4, 'X'))+[bx(None, (.28, .28, .012), CG, 0, 0, T3((.30, -.10, .885)) @ RZ(.4)), bar((.52, .06, .90), (.58, -.02, 1.02), .006, .006, STEEL)]+put([turned([(.045, 0), (.05, .01), (.028, .02), (.028, .08), (.05, .09), (.045, .10)], OAK, (0, 0, 0), 'Z', 12), cyl((0, 0, .05), .040, .058, CR, 'Z', 12)], T3((-.70, .12, .885))), T3((-2.65, .15, 0)) @ RZ(pi/2))+stool(-1.75, .10, RED)
    # the rocking chair by the fire (its seat .45 up), looking into the room
    RX, RY_ = .55, 1.15; A_ = .55; ch = [bx((0, 0, .425), (.62, .60, .05), OAK, .012), bx((0, 0, .46), (.54, .52, .05), CR, .02)]+[cyl((s*.27, .27, .86), .028, .90, WALNUT, 'Z', 10) for s in (1, -1)]+[sphere((s*.27, .27, 1.34), .045, GOLD, 1, 8) for s in (1, -1)]+[bx((-.18+.09*k, .27, .86), (.035, .02, .72), OAK) for k in range(5)]+[bx((0, .27, 1.24), (.56, .035, .14), WALNUT, .01)]
    ch += [bx((s*.31, -.02, .70), (.06, .58, .04), WALNUT, .01) for s in (1, -1)]+[cyl((s*.30, -.24, .56), .022, .28, OAK, 'Z', 8) for s in (1, -1)]+[cyl((s*.26, t, .26), .026, .32, WALNUT, 'Z', 8) for s in (1, -1) for t in (-.22, .22)]+[pipe([(s*.27, -.52+.104*k, .045+.16*((k-5)/5)**2) for k in range(11)], .030, WALNUT, 8) for s in (1, -1)]
    F += put(ch, T3((RX, RY_, 0)) @ RZ(A_))
    # the scarf: off his lap, across the floor, round everything, and up into a heap in the corner. Red, with a white and a blue stripe
    def smooth_(pts, n=9):
        o = []; P_ = [Vector(p) for p in pts]
        for i in range(len(P_)-1):
            a, b, c2, d = P_[max(0, i-1)], P_[i], P_[i+1], P_[min(len(P_)-1, i+2)]
            o += [.5*((2*b)+(c2-a)*u+(2*a-5*b+4*c2-d)*u*u+(3*b-a-3*c2+d)*u**3) for u in [k/n for k in range(n)]]
        return o+[P_[-1]]
    def ribbon(pts, w=.42):
        pts = smooth_(pts); o = []; N_ = len(pts)
        for m, a, b in ((KNIT, -.5, -.20), (KNITW, -.20, -.06), (KNIT, -.06, .06), (KNITB, .06, .20), (KNIT, .20, .5)):
            me = bpy.data.meshes.new('scarf'); vs, fs = [], []
            for i, p in enumerate(pts):
                t_ = (pts[min(N_-1, i+1)]-pts[max(0, i-1)]); s_ = Vector((t_.y, -t_.x, 0)); s_ = s_.normalized() if s_.length > 1e-5 else Vector((1, 0, 0))
                for u, dz in ((a, .016), (b, .016), (b, 0), (a, 0)): vs.append(p+s_*w*u+Vector((0, 0, dz+.006*(1-4*u*u))))
            for i in range(N_-1):
                for k in range(4): fs.append((4*i+k, 4*i+(k+1) % 4, 4*(i+1)+(k+1) % 4, 4*(i+1)+k))
            me.from_pydata(vs, [], [q[::-1] for q in fs]); me.materials.append(m); ob = bpy.data.objects.new('scarf', me); S.collection.objects.link(ob); o.append(ob)
        return o
    d_ = lambda x, y: (RX+x*cos(A_)-y*sin(A_), RY_+x*sin(A_)+y*cos(A_))
    path = [(*d_(0, -.10), .66), (*d_(0, -.30), .665), (*d_(0, -.40), .50), (*d_(.02, -.47), .14), (*d_(.10, -.72), .030), (1.60, .05, .030), (2.30, .75, .030), (3.05, .55, .030), (3.00, -.45, .034), (1.90, -.70, .034), (.70, -.75, .034), (-.35, -.35, .034), (-.95, -1.10, .034), (-1.95, -1.25, .034), (-2.55, -1.85, .034)]
    F += ribbon(path)
    r_ = random.Random(3); F += [p for k in range(7) for a in (r_.uniform(0, 6.28),) for p in ribbon([(-3.05+(.62-.055*k)*cos(a+u), -2.25+(.42-.035*k)*sin(a+u), .05+.085*k+.02*sin(3*u+k)) for u in (0, .9, 1.8, 2.7, 3.6, 4.5, 5.4)], .40)]
    F += put([bar((-.20, -.12, .70), (.12, -.20, .78), .014, .014, STEEL), bar((.20, -.12, .70), (-.12, -.20, .79), .014, .014, STEEL)], T3((RX, RY_, 0)) @ RZ(A_))+ball_(1.35, 1.35, .13, .13, KNIT, 1)+ball_(1.62, 1.10, .11, .11, KNITW, 2)+ball_(1.42, .95, .10, .10, KNITB, .4)
    # a basket of wool, a spinning wheel by the right window, the bed under the best quilt of all
    F += put([turned([(1e-4, 0), (.26, 0), (.36, .26), (.38, .28), (.355, .30), (.25, .03), (1e-4, .03)], PINE, (0, 0, 0), 'Z', 20)]+[turned([(.300, .10), (.318, .115), (.322, .135)], WALNUT, (0, 0, 0), 'Z', 20)]+[p for k in range(6) for p in ball_(.19*cos(k*1.05), .19*sin(k*1.05), .24+.02*(k % 2), .115, WOOLS[(k*3+2) % 10], k)]+ball_(0, 0, .36, .12, CB, 2), T3((-.75, 1.75, 0)))
    WX_, WY_ = 3.35, -2.35; F += put([cyl((0, 0, .72), .012, .16, BRASS, 'Y', 8), bx(None, (1.05, .20, .06), WALNUT, .01, 0, T3((.10, 0, .42)) @ R3(-.10, 4, 'Y'))]+[cyl((x, y, .20), .022, .42, OAK, 'Z', 8) for x, y in ((-.34, 0), (.52, .09), (.52, -.09))]+[bx((-.22, s*.08, .62), (.05, .03, .42), OAK) for s in (1, -1)]
        +at([turned([(.36, -.022), (.40, -.022), (.40, .022), (.36, .022), (.36, -.022)], RED, (0, 0, 0), 'Y', 28), cyl((0, 0, 0), .06, .07, GOLD, 'Y', 12)]+[bx(None, (.022, .022, .34), CREAM, 0, 0, turn(k/8) @ T3((0, 0, .20))) for k in range(8)], -.22, 0, .82)+[cyl((.50, 0, .60), .020, .32, OAK, 'Z', 8), turned([(1e-4, 0), (.05, .02), (.07, .12), (.03, .26), (1e-4, .30)], CC, (.50, 0, .72), 'Z', 12)], T3((WX_, WY_, 0)) @ RZ(.35))
    F += settee(T3((3.80, -.55, 0)) @ RZ(-pi/2), CN)+bed(T3((-3.62, 2.02-.0, 0)) @ RZ(0), CB, [], WALNUT, UMBER)[:0]
    # hats and socks drying on a line
    G['Front'] += put([pipe([(x, 0, .10*(x/1.1)**2) for x in (-1.1, -.7, -.3, .1, .5, .8, 1.1)], .008, CC, 5)]+[p for k, x in enumerate((-.78, -.42, 0, .36, .74)) for p in ([bx((x, -.01, -.18), (.13, .03, .30), WOOLS[(k*3) % 10], .012), bx((x+.05, -.01, -.33), (.22, .03, .10), WOOLS[(k*3) % 10], .012), bx((x, -.012, -.06), (.135, .034, .05), CC)] if k != 2 else [turned([(.15, -.20), (.16, -.17), (.145, -.10), (.09, -.02), (1e-4, .01)], CB, (x, -.02, 0), 'Z', 14), sphere((x, -.02, .03), .04, CC, 1, 8)])], WALL['Front'] @ T3((2.5, -.25, 3.0)))
    f += boards_((WALNUT, OAK, WALNUT, OAK), 16)+mat_(CR, -2.72)+[put(patchwork(2.2, 1.5, 6, 4, 2, 0), T3((1.35, -.25, .012-.030)) @ R3(-pi/2, 4, 'X'))][0]
    c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), PINE)]+[cyl((x, 0, H-.08), .12, 2*D, UMBER, 'Y', 12) for x in (-2.9, -1.0, 1.0, 2.9)]+hanging(-1.9, .2, 2.62, BLUE)+hanging(.9, -.4, 2.70, BLUE)
    LIGHTS = ((.9, -.4, 2.45), (-1.9, .2, 2.4), (2.2, 2.3, .8)); CAMS = (('desk', (2.6, -2.4, 2.2), (-.8, 2.2, 1.0)), ('door', (-1.2, 2.2, 2.3), (1.6, -2.8, .7)))
