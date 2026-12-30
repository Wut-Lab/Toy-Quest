# The inside of Pine Block Station: ticket office, waiting corner with a stove, luggage, and two doors (all in game metres).
# blender -b --factory-startup --python station_inside.py -- kit          -> assets\models\station_inside.glb and test pictures inside_*.png
# Front door (from the square) in the -Y wall, platform door in the +Y wall. Each wall is a part of its own, so that the games can hide the one the camera is behind.
# The room's size, the solid boxes, the benches, the little firs and the lamps' light are in layout.py ("the station's waiting room")
import sys, os
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(r'C:\BlenderAndAI\tools\build_scripts\station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
W, D, H = 5.5, 3.5, 4.0; BX, BY = -3.3, -.7               # half width, half depth, height; the ticket office fills the corner x < BX, y > BY
PLASTER = mat('Plaster', (.80, .69, .50), 0, .9); DUSK = mat('WindowDusk', (.80, .36, .17), 0, .5, .42, 1); PAPER = mat('Paper', (.86, .80, .66), 0, .9); INK = mat('Ink', (.035, .04, .05), 0, .8); SKY = mat('PosterSky', (.30, .52, .66), 0, .8); HILL = mat('PosterHill', (.10, .30, .16), 0, .8); EMBER = mat('Ember', (1, .30, .05), 0, .5, 1.6, 1)
WALL = {'Back': T3((0, D, 0)), 'Front': T3((0, -D, 0)) @ RZ(pi), 'Right': T3((W, 0, 0)) @ RZ(-pi/2), 'Left': T3((-W, 0, 0)) @ RZ(pi/2)}      # each is built facing -Y
G = {k: [] for k in WALL}
def on(wall, x, z, os_, y=0): G[wall] += put(os_, WALL[wall] @ T3((x, y, z)))

# ------------------------------------------------ walls: green boards below, plaster above, dark rails between
def wall(name, w, gap=0):
    g = [bx((0, .08, H/2), (w+.32, .16, H), PLASTER)]
    for a, b in ((-w/2, -gap), (gap, w/2)):
        n = round((b-a)/.36); g += [bx(((a+b)/2, -.006, .62), (b-a, .012, 1.0), PINEG)]+[bx((a+(b-a)*(k+.5)/n, -.015, .62), ((b-a)/n-.02, .05, 1.0), GREEN) for k in range(n)]
    for z, h, t, m in ((.08, .16, .10, WALNUT), (1.14, .08, .12, WALNUT), (3.30, .07, .08, WALNUT), (H-.06, .12, .14, WALNUT)):
        for s in ((1, -1) if gap and z < 2 else (0,)): l = w/2-gap if s else w; g.append(bx((s*(gap+l/2), -t/2, z), (l, t, h), m))
    on(name, 0, 0, g)
wall('Back', 2*W, .80); wall('Front', 2*W, .80); wall('Right', 2*D); wall('Left', 2*D)

def window_(w=1.0, h=1.75):                               # arched, evening light behind it
    return [arch(w+.26, h+.13, -.07, .02, WALNUT, 0, 9), xform(arch(w, h, -.085, 0, DUSK, 0, 9), T3((0, 0, 0))), bx((0, -.095, h/2), (.05, .03, h-.02), CREAM), bx((0, -.095, h*.40), (w, .03, .05), CREAM), bx((0, -.095, h-w/2), (w, .03, .05), CREAM), bx((0, -.13, -.05), (w+.40, .24, .08), WALNUT)]
for x in (2.3, 4.1): on('Back', x, 1.22, window_())
for x in (-2.3, -4.1, 2.3): on('Front', x, 1.22, window_())

# ------------------------------------------------ doors: frame on the wall, the door a part of its own on its hinge
def doorway(name, where, col, light, words, like='plain'):  # like = how that door looks from outside: the houses' plain one or the one with a fan window (world.py), or one of the station's own (station.py)
    on(where, 0, 0, [arch(1.62, 2.62, -.07, .02, WALNUT, 0, 9), xform(arch(1.18, 2.36, -.08, .0, HOLE, 0, 9), T3((0, 0, .0))), bx((0, -.16, .012), (1.5, .34, .024), WALNUT)])
    on(where, 0, 2.90, board(words, 1.3, .42, .27))
    r = empty(name+'Way'); k_ = 1.14/.266; d = put(station_leaf(like, 2.33, col, light, DUSK), T3((0, -.085, .02))) if like in ('front', 'platform') else put(leaf(.27, .543, 0, 0, col, like == 'fan', DUSK), T3((0, .056, .02)) @ Matrix.Scale(k_, 4))
    part(name+'Door', d, r, (-.57, -.12, 0)); r.matrix_world = WALL[where]; return r
def board(words, w, h, size, m=RED):                       # a name board with brass edges
    return [bx((0, -.05, 0), (w, .07, h), m), bx((0, -.06, h/2), (w+.06, .10, .045), BRASS), bx((0, -.06, -h/2), (w+.06, .10, .045), BRASS), xform(text(words, size, IVORY, .02), T3((0, -.095, -.01)))]
WAYS = [doorway('Front', 'Front', GREEN, PINEG2, 'Exit', 'front'), doorway('Back', 'Back', GREEN, PINEG2, 'Exit', 'platform')]

# ------------------------------------------------ the big clock over the platform door
def clock(r):
    g = [cyl((0, -.05, 0), r+.07, .10, BRASS, 'Y', 28), cyl((0, -.09, 0), r, .05, PAPER, 'Y', 28), bx(None, (.035, .015, r*.72), INK, 0, 0, T3((0, -.13, 0)) @ R3(radians(30), 4, 'Y') @ T3((0, 0, r*.32))), bx(None, (.05, .015, r*.5), INK, 0, 0, T3((0, -.13, 0)) @ R3(radians(-70), 4, 'Y') @ T3((0, 0, r*.2))), cyl((0, -.13, 0), .035, .03, BRASS, 'Y', 8)]
    return g+[bx(None, (.03, .012, .07), INK, 0, 0, R3(2*pi*k/12, 4, 'Y') @ T3((0, -.12, r*.85))) for k in range(12)]
on('Back', 0, 3.58, clock(.36), -.02)

# ------------------------------------------------ departures: every train is due "any minute" (Sorrel says so too)
b = [bx((0, -.04, 0), (2.02, .08, 1.62), WALNUT), bx((0, -.085, 0), (1.86, .02, 1.46), INK), xform(text('Departures', .24, GILT, .01), T3((0, -.10, .55)))]
for k, (a, c) in enumerate((('Morning Train', 'any minute'), ('Mail Train', 'any minute'), ('Night Train', 'any minute'))):
    z = .18-.32*k; b += [xform(text(a, .125, PAPER, .01, 'georgia.ttf'), T3((-.42, -.10, z))), xform(text(c, .125, GILT, .01, 'georgiai.ttf'), T3((.52, -.10, z))), bx((0, -.097, z-.15), (1.7, .01, .012), WALNUT)]
on('Back', -2.02, 2.02, b)

# ------------------------------------------------ travel posters
def poster(words, art): return [bx((0, -.03, 0), (1.06, .06, 1.46), OAK), bx((0, -.065, 0), (.94, .02, 1.34), PAPER), bx((0, -.075, .17), (.82, .02, .86), SKY)]+art+[xform(text(q, .125, INK, .01), T3((0, -.08, -.40-.15*i))) for i, q in enumerate(words)]
def flat(pts, m, y): return prism(pts, y-.008, y, m, 0)
def hill(x0, x1, z, h, m, y, n=8): return flat([(x0, z), (x1, z)]+[(x1+(x0-x1)*k/n, z+h*sin(pi*(.12+.76*k/n))) for k in range(n+1)], m, y)
def loco(y):                                               # seen from the side, puffing along
    g = [bx((.02, y, .00), (.40, .012, .13), RED), bx((-.22, y, .05), (.16, .012, .24), RED), bx((-.22, y-.004, .10), (.09, .012, .09), PAPER), bx((.14, y, .11), (.05, .012, .12), INK), bx((-.02, y, -.075), (.56, .012, .03), INK), bx((-.22, y, .18), (.22, .012, .025), INK)]
    return g+[cyl((x, y-.006, -.11), r, .012, INK, 'Y', 10) for x, r in ((-.22, .065), (-.05, .055), (.10, .055), (.21, .04))]+[cyl((x, y, z), r, .012, PAPER, 'Y', 10) for x, z, r in ((.10, .24, .045), (.01, .30, .06), (-.12, .34, .08))]
def firtree(x, z, h, y): return [flat([(x-h*.3*q, z+h*a), (x+h*.3*q, z+h*a), (x, z+h*b_)], HILL, y) for a, b_, q in ((.12, .55, 1), (.36, .78, .8), (.6, 1, .6))]+[bx((x, y, z+h*.06), (h*.08, .008, h*.12), UMBER)]
on('Right', 2.15, 2.18, poster(('Pine Block', 'Rail Road'), [hill(-.41, .41, -.26, .34, HILL, -.090), bx((0, -.094, -.17), (.82, .012, .03), INK)]+put(loco(-.105), T3((.02, 0, .0)))))
on('Right', -2.15, 2.18, poster(('Come Home', 'for Winter'), [hill(-.41, .41, -.26, .26, PAPER, -.090)]+firtree(-.25, -.10, .44, -.100)+firtree(.27, -.13, .54, -.100)+[bx((0, -.100, -.02), (.26, .012, .20), YEL), flat([(-.18, .08), (.18, .08), (0, .27)], RED, -.106), bx((0, -.108, -.06), (.07, .012, .12), WALNUT)]))

# ------------------------------------------------ the stove, on a stone slab against the right wall
s = [bx((0, -.62, .04), (1.5, 1.24, .08), STONE, 0, 2.6), turned([(1e-4, .30), (.24, .30), (.33, .40), (.37, .62), (.33, .86), (.24, .98), (.27, 1.02), (.27, 1.06), (.10, 1.12), (1e-4, 1.13)], IRON, (0, -.62, 0), 'Z', 28)]
s += [bx(None, (.05, .05, .30), IRON, 0, 0, T3((x, -.62+y, .22))) for x, y in ((.17, .17), (-.17, .17), (.17, -.17), (-.17, -.17))]+[turned([(.375, .60), (.39, .62), (.375, .64)], BRASS, (0, -.62, 0), 'Z', 28)]
s += [bx((0, -.985, .66), (.30, .06, .26), IRON), bx((0, -1.02, .66), (.20, .012, .16), EMBER)]+[bx((x, -1.03, .66), (.015, .015, .18), IRON) for x in (-.05, 0, .05)]+[sphere((.12, -1.04, .66), .025, BRASS, 1, 6)]
s += [cyl((.55, -.62+.10*i, .16+.13*(i % 2)), .07, .42, BARK, 'Y', 8) for i in (-1, 1)]+[cyl((.42+.15*k, -.55, .15), .07, .5, BARK, 'Y', 8) for k in (0, 1)]+[cyl((.42+.15*k, -.803, .15), .058, .01, PINE, 'Y', 8) for k in (0, 1)]
s += [turned([(1e-4, 1.13), (.12, 1.13), (.15, 1.18), (.14, 1.27), (.07, 1.33), (1e-4, 1.34)], BLUE, (0, -.68, 0), 'Z', 14), pipe([(.13, -.68, 1.22), (.21, -.68, 1.27), (.24, -.68, 1.32)], .018, BLUE, 6), sphere((0, -.68, 1.355), .025, GOLD, 1, 6)]
BIG = 1.4; s = put(s, Matrix.Scale(BIG, 4))
s += [cyl((0, -.56, (1.45+H)/2), .175, H-1.45, IRON, 'Z', 28)]+[cyl((0, -.56, z), .205, .07, BRASS, 'Z', 28) for z in (1.80, 2.75)]+[cyl((0, -.56, H-.05), .31, .10, IRON, 'Z', 28), cyl((0, -.56, H-.115), .25, .04, BRASS, 'Z', 28)]
on('Right', -.35, 0, s)

# ------------------------------------------------ the ticket office
def front(w, n, mid, words):                               # panelled counter with brass bars above, facing -Y; mid = the bay with the open hatch
    b = w/n; g = [bx((0, .05, .55), (w, .10, 1.10), OAK), bx((0, -.02, .07), (w+.02, .06, .14), WALNUT), bx((0, -.09, 1.12), (w+.06, .44, .07), WALNUT), bx((0, .04, 2.42), (w+.02, .20, .56), OAK), bx((0, 0, 2.74), (w+.14, .30, .09), WALNUT), bx((0, -.05, 2.17), (w+.04, .10, .06), WALNUT)]
    for k in range(n): x = -w/2+b*(k+.5); g += [bx((x, -.015, .60), (b-.26, .03, .66), GREEN), bx((x, -.035, .60), (b-.46, .02, .46), PINEG2)]
    for k in range(n+1): g.append(bx((max(-w/2+.05, min(w/2-.05, -w/2+b*k)), .02, 1.36), (.10, .16, 2.70), WALNUT))
    for k in range(n):
        x = -w/2+b*(k+.5); q = 5 if k != mid else 0
        g += [cyl((x-b/2+b*(i+1)/(q+1), .03, 1.65), .014, 1.02, BRASS, 'Z', 6) for i in range(q)]
        if q: g.append(cyl((x, .03, 1.66), .012, b-.1, BRASS, 'X', 6))
        else: g += [bx((x-t*(b/2-.09), .03, 1.65), (.08, .06, 1.0), BRASS) for t in (1, -1)]+[pipe([(x-(b/2-.12)*cos(pi*i/8), .03, 1.90+.20*sin(pi*i/8)) for i in range(9)], .022, BRASS, 6)]
    if words: g += [xform(o, T3((0, -.05, 2.43))) for o in board(words, 1.9, .40, .27)]
    return g
def bell(x, y, z): return [cyl((x, y, z+.015), .085, .03, WALNUT, 'Z', 12), turned([(.075, 0), (.066, .035), (.035, .062), (1e-4, .068)], BRASS, (x, y, z+.035), 'Z', 12), sphere((x, y, z+.112), .014, BRASS, 1, 6)]
L1 = D-BY; o1 = front(L1, 3, 1, 'Tickets')+bell(.42, -.16, 1.155)+[bx(None, (.42, .03, .20), PAPER, 0, 0, T3((-.40, -.14, 1.25)) @ R3(radians(-12), 4, 'X')), xform(text('Please Ask', .072, INK, .01), T3((-.40, -.165, 1.255)) @ R3(radians(-12), 4, 'X'))]
o1 += [bx(None, (.16, .10, .012), RED, 0, 0, T3((.16+.03*k, -.20, 1.165+.012*k)) @ RZ(.2*k)) for k in range(3)]
F = [xform(o, T3((BX, (D+BY)/2, 0)) @ RZ(pi/2)) for o in o1]+[xform(o, T3(((BX-W)/2, BY, 0))) for o in front(W+BX, 2, -1, None)]
F += [bx(((BX-W)/2, (D+BY)/2, 2.80), (W+BX+.1, L1+.1, .05), WALNUT)]                      # its lid
# behind the bars: pigeonholes full of tickets, a stool and a desk lamp
P_ = [bx((0, -.02, 1.55), (3.0, .04, 1.5), UMBER)]+[bx((-1.5+.375*k, -.13, 1.55), (.03, .24, 1.5), OAK) for k in range(9)]+[bx((0, -.13, .80+.30*k), (3.03, .24, .03), OAK) for k in range(6)]
rnd_ = random.Random(4)
for k in range(8):
    for j in range(5):
        if rnd_.random() < .75: h = rnd_.uniform(.08, .20); P_.append(bx((-1.31+.375*k+rnd_.uniform(-.03, .03), -.13, .82+.30*j+h/2), (rnd_.uniform(.14, .26), .16, h), rnd_.choice((RED, BLUE, YEL, PAPER, CREAM, PINEG2))))
on('Left', (D+BY)/2, 0, P_)
F += [cyl((-4.75, .25, .70), .21, .06, RED, 'Z', 14)]+[cyl((-4.75+.13*cos(a), .25+.13*sin(a), .34), .022, .68, OAK, 'Z', 6) for a in (.8, 2.9, 5.0)]
F += [cyl((-3.62, 2.55, 1.18), .09, .03, BRASS, 'Z', 12), cyl((-3.62, 2.55, 1.32), .014, .28, BRASS, 'Z', 6), turned([(.13, 0), (.10, .10), (.05, .13), (1e-4, .135)], GREEN, (-3.62, 2.55, 1.44), 'Z', 14), sphere((-3.62, 2.55, 1.45), .05, GLOW, 1, 8)]

# ------------------------------------------------ a luggage cart in the corner by the front door
C = []; M = T3((-4.45, -2.35, 0)) @ RZ(.10)
def case(x, y, z, w, d, h, m, a=0, band=GOLD): Q = M @ T3((x, y, z+h/2)) @ RZ(a); return [bx(None, (w, d, h), m, .015, 0, Q)]+[bx(None, (.05, d+.02, h+.02), band, 0, 0, Q @ T3((s*w*.30, 0, 0))) for s in (1, -1)]+[bx(None, (.16, .03, .04), BRASS, 0, 0, Q @ T3((0, -d/2-.015, h*.18)))]
C += put([bx((0, 0, .30), (1.5, .84, .07), OAK), bx((0, 0, .245), (1.4, .10, .06), WALNUT)]+[cyl((x, y, .14), .14, .06, RED, 'Y', 14) for x in (-.52, .52) for y in (-.36, .36)]+[cyl((x, y, .14), .05, .075, BRASS, 'Y', 8) for x in (-.52, .52) for y in (-.36, .36)], M)
C += put([pipe([(x, -.36, .30), (x, -.36, 1.25), (x*.99, -.25, 1.45), (x*.99, .25, 1.45), (x, .36, 1.25), (x, .36, .30)], .026, BRASS, 6) for x in (-.70, .70)]+[pipe([(-.70, 0, 1.46), (.70, 0, 1.46)], .026, BRASS, 6)], M)
C += case(-.22, -.02, .335, .86, .56, .40, WALNUT)+case(-.18, 0, .735, .66, .46, .28, BLUE, .12, CREAM)+case(.45, 0, .335, .36, .50, .52, RED, 0, CREAM)+case(-.2, 0, 1.015, .42, .34, .18, YEL, -.2, RED)
C += put([turned([(1e-4, 0), (.17, 0), (.17, .20), (1e-4, .20)], PINK, (.45, .02, .855), 'Z', 14), turned([(.175, .13), (.185, .14), (.185, .20), (.10, .225), (1e-4, .23)], CREAM, (.45, .02, .855), 'Z', 14)], M)      # a hat box

# ------------------------------------------------ floor: oak boards, a red runner from door to door, a round rug by the stove; pots for the two real little firs
f = []; n = 18; rf = random.Random(9)
for k in range(n):
    y = -D+2*D*(k+.5)/n; c = rf.uniform(-2.5, 2.5)
    for x0, x1, m in ((-W, c, rf.choice((OAK, PINE, OAK))), (c, W, rf.choice((OAK, PINE, OAK)))): f.append(bx(((x0+x1)/2, y, -.03), (x1-x0-.015, 2*D/n-.012, .06), m))
f.append(bx((0, 0, -.08), (2*W+.32, 2*D+.32, .06), UMBER))
CR, CD, CG, CC, CB, CN = [mat('Cloth'+k_, c_, 0, .95) for k_, c_ in (('Red', (.46, .018, .022)), ('Deep', (.24, .010, .018)), ('Gold', (.80, .47, .11)), ('Cream', (.80, .70, .50)), ('Blue', (.035, .12, .34)), ('Green', (.030, .16, .075)))]
def poly(pts, m, z):                                       # a flat patch of cloth
    bm = bmesh.new(); q = bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts]); q.normal_update()
    if q.normal.z < 0: q.normal_flip()
    return suv(obj('cloth', bm, m, 40), 1.4)
def rect(x, y, w, l, m, z): return poly([(x-w/2, y-l/2), (x+w/2, y-l/2), (x+w/2, y+l/2), (x-w/2, y+l/2)], m, z)
def dia(x, y, a, b, m, z): return poly([(x-a, y), (x, y-b), (x+a, y), (x, y+b)], m, z)
def star_(x, y, r, q, n, m, z): return poly([(x+(r if k % 2 == 0 else r*q)*cos(pi*k/n), y+(r if k % 2 == 0 else r*q)*sin(pi*k/n)) for k in range(2*n)], m, z)
def fringe(x, y, w, l, n): return [bx((x-w/2+w*(k+.5)/n, y+s*(l/2+.045), .006), (w/n*.55, .10, .010), CC) for k in range(n) for s in (1, -1)]
# the runner: a gold-edged border of little diamonds round a dark field with six big star flowers
RW, RL = 1.56, 6.0; f += [bx((0, 0, .007), (RW, RL, .014), CG), rect(0, 0, RW-.08, RL-.08, CR, .018), rect(0, 0, RW-.46, RL-.46, CG, .022), rect(0, 0, RW-.52, RL-.52, CD, .026)]+fringe(0, 0, RW, RL, 26)
for k in range(26):
    y = (RL-.27)*((k+.5)/26-.5); f += [dia(s*(RW/2-.135), y, .055, .085, CC if k % 2 else CG, .023) for s in (1, -1)]
for k in range(5): f += [dia((k-2)*.235, s*(RL/2-.135), .085, .055, CG if k % 2 else CC, .023) for s in (1, -1)]
for k in range(6):
    y = (k-2.5)*.90; f += [star_(0, y, .41, .70, 8, CG, .030), star_(0, y, .36, .72, 8, CR, .034), star_(0, y, .27, .45, 8, CC, .038), star_(0, y, .17, .62, 8, CN, .042), star_(0, y, .085, .6, 6, CG, .046)]
    if k < 5: f += [dia(0, y+.45, .085, .13, CG, .030), dia(0, y+.45, .045, .075, CB, .034)]+[poly([(s*(RW/2-.265), y+.45-.20), (s*(RW/2-.265), y+.45+.20), (s*(RW/2-.265-.19), y+.45)], CG, .030) for s in (1, -1)]+[poly([(s*(RW/2-.265), y+.45-.13), (s*(RW/2-.265), y+.45+.13), (s*(RW/2-.265-.12), y+.45)], CN, .034) for s in (1, -1)]
# the blue and red rug in the waiting corner, and the coffee table on it
QX, QY, QW, QL = 2.30, .10, 2.40, 3.10
f += [bx((QX, QY, .007), (QW, QL, .014), CC), rect(QX, QY, QW-.10, QL-.10, CB, .018), rect(QX, QY, QW-.62, QL-.62, CC, .022), rect(QX, QY, QW-.70, QL-.70, CR, .026)]+fringe(QX, QY, QW, QL, 34)
for k in range(9): f += [dia(QX+s*(QW/2-.18), QY+(QL-.75)*(k/8-.5), .07, .11, CG if k % 2 else CC, .023) for s in (1, -1)]
for k in range(7): f += [dia(QX+(QW-.75)*(k/6-.5), QY+s*(QL/2-.18), .11, .07, CC if k % 2 else CG, .023) for s in (1, -1)]
for a in (1, -1):
    for b_ in (1, -1): x, y = QX+a*(QW-.70)/2, QY+b_*(QL-.70)/2; f += [poly([(x, y), (x-a*.42, y), (x, y-b_*.42)], CB, .030), poly([(x, y), (x-a*.24, y), (x, y-b_*.24)], CG, .034)]
f += [star_(QX, QY, .78, .74, 8, CB, .030), star_(QX, QY, .70, .76, 8, CC, .034), star_(QX, QY, .60, .70, 8, CR, .038)]
t_ = [bx((0, 0, .465), (.78, 1.40, .05), OAK, .012), bx((0, 0, .425), (.66, 1.26, .05), WALNUT), bx((0, 0, .17), (.56, 1.14, .03), OAK)]+[turned([(.032, 0), (.042, .04), (.030, .08), (.030, .15), (.044, .19), (.030, .24), (.038, .40)], WALNUT, (x, y, 0), 'Z', 14) for x in (-.30, .30) for y in (-.58, .58)]+[sphere((x, y, .025), .045, GOLD, .7, 6) for x in (-.30, .30) for y in (-.58, .58)]
t_ += [bx(None, (.34, .46, .012), PAPER, 0, 0, T3((-.06, -.36, .497)) @ RZ(.25)), bx(None, (.26, .05, .004), INK, 0, 0, T3((-.06, -.36, .497)) @ RZ(.25) @ T3((0, .17, .008)))]+[bx(None, (w_, .014, .004), INK, 0, 0, T3((-.06, -.36, .497)) @ RZ(.25) @ T3((-(.26-w_)/2, .10-.045*k, .008))) for k, w_ in enumerate((.26, .24, .26, .17, .25))]
for x, y, m in ((.20, .10, RED), (-.18, .30, BLUE)): t_ += [turned([(1e-4, .012), (.052, .012), (.055, 0), (.060, .11), (.050, .11), (.046, .085), (1e-4, .085)], m, (x, y, .49), 'Z', 16), pipe([(x+.055, y, .575), (x+.10, y, .565), (x+.10, y, .53), (x+.055, y, .515)], .010, m, 6)]
t_ += [turned([(1e-4, 0), (.13, 0), (.17, .025), (.16, .03), (.12, .012), (1e-4, .012)], CREAM, (.02, .48, .49), 'Z', 20)]+[cyl((.02+.07*cos(a), .48+.07*sin(a), .515), .042, .018, BARK, 'Z', 10) for a in (0, 1.3, 2.6, 3.9, 5.1)]+[cyl((.02, .48, .53), .042, .018, BARK, 'Z', 10)]      # a plate of ginger biscuits
TABLE = put(t_, T3((QX, QY, .012)))
for x, y in ((4.95, 2.95), (4.95, -2.95)): f += [turned([(1e-4, 0), (.20, 0), (.27, .34), (.30, .35), (.30, .42), (.25, .42), (.24, .36), (1e-4, .36)], RED, (x, y, 0), 'Z', 18), turned([(.245, .17), (.255, .19), (.262, .23)], CREAM, (x, y, 0), 'Z', 18)]
# ------------------------------------------------ ceiling: beams and two hanging lamps
c = [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), PLASTER)]+[bx((x, 0, H-.11), (.20, 2*D, .22), WALNUT) for x in (-3.6, -1.2, 1.2, 3.6)]
for x, y in ((0, .2), (QX, QY)): c += [cyl((x, y, H-.38), .016, .76, BRASS, 'Z', 6), cyl((x, y, H-.02), .10, .05, BRASS, 'Z', 12), turned([(.36, 0), (.33, .05), (.14, .17), (.05, .23), (1e-4, .24)], GREEN, (x, y, 3.05), 'Z', 20), turned([(.362, -.012), (.375, 0), (.362, .012)], BRASS, (x, y, 3.05), 'Z', 20), sphere((x, y, 3.06), .13, GLOW, 1, 8)]

root = empty('station_inside')
for k, g in G.items(): part('Wall'+k, g, root)
part('Ceiling', c, root); part('Floor', f, root); part('TicketOffice', F, root); part('Luggage', C, root); part('CoffeeTable', TABLE, root)
for r in WAYS: r.parent = root
bpy.context.view_layer.update()
ALL = [root]+list(root.children_recursive)
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
used = {q.image for o in ALL if o.data for m in o.data.materials for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'}
for i in used: i.scale(256, 256); i.pack()
print('INSIDE tris', {o.name: (sum(len(p.vertices)-2 for p in o.data.polygons), len(o.data.materials)) for o in ALL if o.data}, 'images', len(used))
if 'look' not in sys.argv:
    for o in S.objects: o.select_set(True)
    f_ = OUT+r'\assets\models\station_inside.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=62); print('GLB', os.path.getsize(f_)//1024, 'KB')
# ------------------------------------------------ test pictures
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (1, .86, .70, 1); b_[1].default_value = .55
for x, y in ((0, .2), (QX, QY)): l = bpy.data.lights.new('L', 'POINT'); l.energy = 160; l.color = (1, .78, .52); l.shadow_soft_size = .3; q = bpy.data.objects.new('L', l); q.location = (x, y, 2.75); S.collection.objects.link(q)
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1100, 620; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for n, loc, tgt, lens, hide in (('door', (.9, -7.2, 2.6), (-.1, 1, 1.5), 24, ('WallFront', 'FrontWay')), ('over', (4.6, -8.6, 6.8), (-.2, .3, .9), 26, ('WallFront', 'FrontWay', 'Ceiling')), ('stove', (-.9, -2.6, 2.5), (3.6, .8, .9), 22, ()), ('back', (.6, 2.9, 2.2), (-1.8, -3.5, 1.4), 20, ())):
    for o in ALL: o.hide_render = o.name in hide or (o.parent is not None and o.parent.name in hide)
    c_ = bpy.data.cameras.new(n); c_.lens = lens; q = bpy.data.objects.new(n, c_); q.location = loc; q.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(q)
    S.camera = q; S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'inside_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
