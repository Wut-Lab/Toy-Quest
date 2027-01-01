# Inside the rat soldiers' cabin (hideout.py): a hallway with a door on every side, two small rooms with a desk each, and the captain's room. Run by homes.py (huthall, hutclocks, hutrocks, hutboss).
# Boards that were never meant for each other, as outside; yellow paint everywhere, because that is the pot they had most of. Who sits there: hideout.gd, hideout.js
_h = open(BS+'hideout.py', encoding='utf8').read(); exec('\n'.join(_h.split('\n')[2:4])); exec(_h[_h.index('def model_ship('):_h.index('def crashed(')]); exec(_h[_h.index('TIN, RUST = '):_h.index('\ndef hut():')].split('#')[0])
PLANK, PLANK2 = [next(q for q in (globals().get(n), a) if q) for n, a in (('PLANK', WALNUT), ('PLANK2', UMBER))]; HYEL = mat('HutYellow', (.86, .56, .05), 0, .7); HROCK = mat('HutRock', (.30, .285, .27), 0, .95); HROCK2 = mat('HutRockPale', (.44, .42, .39), 0, .95); HDARK = mat('HutDark', (.055, .035, .022), 0, .95)
hr = random.Random({'huthall': 3, 'hutclocks': 5, 'hutrocks': 8, 'hutboss': 13}[WHO]); ODD = [PLANK, PLANK2, STRAW, PLANK, PINE, CLOTH[1], PLANK2, CLOTH[0], STRAW, QUILT[0], QUILT[2], TIN]; FAIR = [PLANK, PLANK2, STRAW, PINE, PLANK, WALNUT, UMBER]
def hboards(name, w, gap=0):                               # a wall of them
    g = [bx((0, .10, H/2), (w+.32, .12, H), HDARK)]; x = -w/2; last = None
    while x < w/2-.02:
        b = min(hr.uniform(.20, .40), w/2-x); b = w/2-x if w/2-x-b < .12 else b; c_ = x+b/2; m = hr.choice([k for k in (ODD if hr.random() < .42 else FAIR) if k is not last]); last = m
        z0 = 2.06 if gap and abs(c_) < gap+b/2-.02 else 0; z1 = H-hr.uniform(0, .05); g.append(bx(None, (b-.012, .06, z1-z0), m, .008, 0, T3((c_, -hr.uniform(0, .030), (z0+z1)/2)) @ R3(hr.uniform(-.008, .008), 4, 'Y'))); x += b
    for z in (.10, H-.10): g += [bx(((a+b)/2, -.05, z), (b-a, .07, .14), PLANK2) for a, b in (((-w/2, -gap), (gap, w/2)) if gap and z < 1 else ((-w/2, w/2),))]
    on(name, 0, 0, g)
OUT_ = .066                                              # the boards reach 6 cm into the room: paper on a wall has to hang at least this far out, or they poke through it
def hdoor(n, blues=False):                                 # a doorway, and a door of whatever was left; its hinge is where all the others have it
    on(n, 0, 0, [bx((0, -.005, 1.03), (1.18, .03, 2.06), HOLE)]+[bx((s*.64, -.05, 1.04), (.12, .16, 2.10), (PLANK2, CLOTH[0])[s > 0], .01) for s in (1, -1)]+[bx(None, (1.50, .18, .13), PLANK2, .01, 0, T3((0, -.06, 2.13)) @ R3(.025, 4, 'Y'))])
    r = empty(n+'Way'); C = [mat('DoorDark', (.020, .055, .17), 0, .55), mat('DoorPale', (.24, .46, .68), 0, .60)] if blues else hr.sample([STRAW, CLOTH[1], PLANK, QUILT[0], CLOTH[0], PINE], 3); d = [bx((0, -.10, 1.02), (1.10, .05, 2.0), C[0], .008)]
    for k in range(5):
        z = .03
        while z < 1.96: h_ = min(hr.uniform(.3, .7), 2.02-z); h_ = 2.02-z if 2.02-z-h_ < .16 else h_; d.append(bx((-.44+.22*k, -.132, z+h_/2), (.205, .02, h_-.008), C[(len(d)+k) % len(C)], .005)); z += h_
    d += [bx(None, (1.0, .025, .13), PLANK2, .006, 0, T3((0, -.150, z)) @ R3(t, 4, 'Y')) for z, t in ((.42, .04), (1.62, -.03))]+[sphere((.42, -.185, 1.0), .045, BRASS, 1, 10)]
    part(n+'Door', d, r, (-.57, -.12, 0)); r.matrix_world = WALL[n]; return r
def rough(words, size, m=HYEL, w=None, step=.72, seed=1):    # letters painted one by one, none of them quite straight
    q = random.Random(seed+len(words)); st = size*step; n = len(words); return [xform(text(c_, size, m, .008), T3(((k-(n-1)/2)*st, 0, q.uniform(-.018, .018))) @ R3(q.uniform(-.10, .10), 4, 'Y')) for k, c_ in enumerate(words) if c_ != ' ']
def plank_sign(lines, w, size, m=PLANK, tilt=0, col=HYEL, step=.72):
    g = []
    for i, l_ in enumerate(lines): z = ((len(lines)-1)/2-i)*(size+.13); g += [bx(None, (w-.06*(i % 2), .05, size+.115), (m, PLANK2)[i % 2], .010, 0, T3((.02*i, -.05, z)))]+put(rough(l_, size, col, step=step, seed=i+3), T3((0, -.080, z)))
    return put(g, R3(tilt, 4, 'Y'))
def arrow(w, h, t=.05, m=HYEL): return prism([(-w/2, h*.22), (w*.12, h*.22), (w*.12, h*.5), (w/2, 0), (w*.12, -h*.5), (w*.12, -h*.22), (-w/2, -h*.22)], -t/2, t/2, m, .01)      # points to +X
def floor_arrow(x, y, a, s=.62): q = [(-.5, .11), (.10, .11), (.10, .26), (.5, 0), (.10, -.26), (.10, -.11), (-.5, -.11)]; return [xform(poly([(u*s, v*s) for u, v in q], HYEL, .016), T3((x, y, 0)) @ RZ(a))]
def plan(M, w=.62, l=.44, k=0, m=PLANS):                   # a sheet of their plans: k = what is drawn on it
    g = [bx((0, 0, .004), (w, l, .008), m)]+[bx((x, y, .010), (a, b, .004), IVORY) for x, y, a, b in ((0, l*.43, w*.9, .007), (0, -l*.43, w*.9, .007), (w*.44, 0, .007, l*.86), (-w*.44, 0, .007, l*.86))]
    ring = lambda a, b, cx=0, cy=0, n=18: xform(tube([(cx+a*cos(t), cy+b*math.sin(t), .011) for t in [2*pi*q/n for q in range(n+1)]], lambda t: .005, IVORY, 4), Matrix())
    if k == 0: g += [ring(w*.32, l*.20, 0, l*.06), bx((0, -l*.20, .010), (w*.16, l*.10, .004), IVORY)]+[bx((w*.30, l*(.06+.16*s), .010), (w*.12, .006, .004), IVORY) for s in (1, -1)]
    if k == 1: g += [q for a, b in ((-.22, .10), (.02, .14), (.24, .05), (-.10, -.20), (.18, -.22)) for q in (ring(l*.13, l*.13, w*a, l*b), bar((w*a, l*b, .011), (w*a-l*.07, l*b+l*.05, .011), .006, .004, IVORY), bar((w*a, l*b, .011), (w*a+l*.08, l*b+l*.05, .011), .006, .004, IVORY))]
    if k == 2: g += [bar((0, 0, .011), (w*.30*cos(a), w*.30*math.sin(a), .011), .03, .004, IVORY) for a in (.5, 2.6, 4.7)]+[ring(.03, .03)]
    return put(g, M)
def stone(x, y, z, a, m=HROCK, s=(1, .8, .7)): q = random.Random(round(x*91+y*37+z*11)); o = sphere((0, 0, 0), a, m, 1, 6); [setattr(v, 'co', v.co*q.uniform(.84, 1.12)) for v in o.data.vertices]; return xform(o, T3((x, y, z+a*s[2]*.92)) @ RZ(q.uniform(0, 6)) @ Matrix.Diagonal((*s, 1)))
def crate(x, y, z, s, t=0, m=PLANK): M = T3((x, y, z)) @ RZ(t); return [bx(None, (s, s, s), m, .012, 0, M @ T3((0, 0, s/2)))]+[bx(None, (s+.03, .07, s+.03), PLANK2, .006, 0, M @ T3((0, q*s*.42, s/2))) for q in (1, -1)]+[bx(None, (.07, s+.03, s+.03), PLANK2, .006, 0, M @ T3((q*s*.42, 0, s/2))) for q in (1, -1)]
def cheese(x, y, z, s, a=0): return [xform(prism([(0, 0), (s, .08*s), (s, .62*s), (0, .62*s)], -s*.38, s*.38, QUILT[1], .02), T3((x, y, z)) @ RZ(a))]
def lamp_(x, y, z): return lantern(x, y, z, 1.15, IRON)
def hang(x, y, z): return [cyl((x, y, (H+z+.45)/2), .010, H-z-.45, LEATHER, 'Z', 5)]+lantern(x, y, z, 1.35, IRON)
def bulb_row(w, n): return [pipe([(-w/2+w*k/12, -.06, .05*cos(pi*k/12*3)) for k in range(13)], .008, LEATHER, 4)]+[sphere((-w/2+w*(k+.5)/n, -.08, -.03+.05*cos(pi*(k+.5)/n*3)), .040, (GLOW, QUILT[1])[k % 2] if 0 else GLOW, 1.2, 8) for k in range(n)]
def paws(x, y, a, n, m=HYEL):                              # cheese-yellow footprints, one foot after the other
    g = []
    for k in range(n):
        M = T3((x+cos(a)*.34*k, y+math.sin(a)*.34*k, 0)) @ RZ(a) @ T3((0, (.09, -.09)[k % 2], 0)); g += [xform(poly([(.055*cos(t), .042*math.sin(t)) for t in [2*pi*q/10 for q in range(10)]], m, .012), M)]+[xform(poly([(.075*cos(b)+.018*cos(t), .060*math.sin(b)+.018*math.sin(t)) for t in [2*pi*q/7 for q in range(7)]], m, .012), M) for b in (-.7, 0, .7)]
    return g
hboards('Back', 2*W, .60 if WHO == 'huthall' else 0); hboards('Front', 2*W, .60); hboards('Right', 2*D, .60 if WHO == 'huthall' else 0); hboards('Left', 2*D, .60 if WHO == 'huthall' else 0)
f += [bx((0, 0, -.08), (2*W+.32, 2*D+.32, .06), HDARK)]; n_ = round(2*D/.34)
for k in range(n_): y = -D+2*D*(k+.5)/n_; m = hr.uniform(-1.6, 1.6); f += [bx(((a+b)/2, y, -.03), (b-a-.015, 2*D/n_-.014, .06), hr.choice((PLANK, PLANK2, WALNUT, STRAW) if hr.random() < .3 else (PLANK, PLANK2, WALNUT))) for a, b in ((-W, m), (m, W))]
c += [bx((0, 0, H+.05), (2*W+.3, 2*D+.3, .08), HDARK)]+[bx((-W+2*W*(k+.5)/9, 0, H-.01), (2*W/9-.02, 2*D, .05), hr.choice((PLANK, PLANK2, CLOTH[0], CLOTH[1], STRAW))) for k in range(9)]+[bx((0, y, H-.10), (2*W, .13, .16), PLANK2) for y in (-D*.5, D*.5)]

if WHO == 'huthall':
    WAYS = [hdoor('Front', True), hdoor('Left'), hdoor('Right'), hdoor('Back')]
    on('Back', 0, 2.40, plank_sign(['THE BOSS'], 1.25, .19, PLANK, -.03)); on('Back', -1.55, 1.42, plank_sign(['NO PAGES', 'NO ENTRY'], 1.25, .155, STRAW, .05, QUILT[0], .70))
    on('Left', 0, 2.38, plank_sign(['PLANS'], .95, .17, STRAW, .05, QUILT[2])); on('Right', 0, 2.38, plank_sign(['REPAIRS'], 1.2, .17, PLANK2, -.05))
    on('Back', 1.62, 1.35, hooks(0, .25, 4, 1.15)+[xform(bx((0, 0, 0), (.20, .05, .46), m, .03), T3((-.46+.307*k, -.15, -.05))) for k, m in enumerate((QUILT[5], QUILT[2], QUILT[0]))])
    on('Left', 1.68, 1.45, [bx(None, (.62, .03, .46), PAPER, 0, 0, R3(.05, 4, 'Y') @ T3((0, -.065, 0)))]+put([xform(text(q, .078, INK, .005), T3((0, -.087, .13-.125*i))) for i, q in enumerate(('RULE 1: Quiet!', 'RULE 2: No drums.', 'RULE 3: SHHH!'))], R3(.05, 4, 'Y')))
    F += crate(-2.45, -2.05, 0, .62, .15)+crate(-2.50, -2.0, .62, .42, -.3)+cheese(-2.62, -1.95, 1.04, .30, .4)+crate(2.42, 2.02, 0, .60, .3, STRAW)+lamp_(2.40, 2.0, .60)
    _p = open(BS+'mountain_pass.py', encoding='utf8').read(); exec(_p[_p.index('def chest('):_p.index('def stage():')].replace('Ledge', 'Hut')); CHEST = chest(); own_ = {o.name: o for o in CHEST.children_recursive}      # the same treasure chest as everywhere, with two Patch Kits
    own_['HutLoot0'].data = own_['HutLoot1'].data.copy(); bpy.data.objects.remove(own_['HutLoot2']); CHEST.matrix_world = T3((-2.25, 1.95, 0)) @ RZ(.35); WAYS_ = [CHEST]
    f += [bx(None, (1.5, .95, .012), QUILT[2], 0, 0, T3((0, -1.35, .006)) @ RZ(.05))]+[bx(None, (.28, .28, .012), QUILT[(i+j*2) % 6], 0, 0, T3((0, -1.35, .014)) @ RZ(.05) @ T3((-.55+.367*i, -.28+.28*j, 0))) for i in range(4) for j in range(3)]
    c += hang(0, .1, 1.98); LIGHTS = ((0, .1, 2.0), (2.3, 1.9, 1.0)); CAMS = (('door', (0, 2.0, 1.9), (0, -2.6, 1.1)),)

def desk(M, w=1.75, d=.72, h=.66):                           # a door on two crates, with a board across the front
    g = [bx((0, (k-1)*d/3, h), (w+.05*(k % 2), d/3-.01, .05), (STRAW, PLANK, CLOTH[1])[k], .008) for k in range(3)]+crate(-w/2+.27, 0, 0, .50, .05)+crate(w/2-.27, 0, 0, .50, -.06)+[bx((s*(w/2-.27), 0, .57), (.5, .4, .14), PLANK2, .01) for s in (1, -1)]
    return put(g+[bx(None, (w-.5, .04, .34), PLANK2, .008, 0, T3((0, -.20, .42)) @ R3(.03, 4, 'Y'))], M)
def seat_(M, h=.46): return put([bx((0, 0, h-.03), (.50, .44, .06), PLANK, .01), bx(None, (.50, .05, .62), STRAW, .012, 0, T3((0, .23, h+.34)) @ R3(-.10, 4, 'X')), bx((0, .215, h+.45), (.56, .05, .10), QUILT[0], .012)]+[bx((s*.20, t*.17, h/2-.03), (.06, .06, h-.06), PLANK2) for s in (1, -1) for t in (1, -1)], M)

if WHO in ('hutclocks', 'hutrocks'):
    WAYS = [hdoor('Front')]; DY = .55; DX = -.75 if WHO == 'hutclocks' else .60; F += desk(T3((DX, DY, 0)))+seat_(T3((DX, DY+.78, 0)))+plan(T3((DX-.52, DY+.02, .687)) @ RZ(.15), k=0)+lamp_(DX+.72, DY+.12, .687)      # (to one side, so that you see who sits there past your own hat)
    LOOSE = {'HutPage': plan(T3((DX+.05, DY-.02, .692)) @ RZ(-.08), .66, .46, 1 if WHO == 'hutclocks' else 2)}; LIGHTS = ((0, .1, 2.0), (DX+.7, DY+.1, 1.0)); CAMS = (('door', (0, -2.0, 1.7), (0, 1.4, .9)),); c += hang(-.9, -.6, 1.98)
    f += paws(-1.4, -1.75, .25, 6)
if WHO == 'hutclocks':
    def dial(r, hh, mm, rim=BRASS, face=CREAM): return [cyl((0, -.03, 0), r, .05, rim, 'Y', 24), cyl((0, -.058, 0), r*.86, .014, face, 'Y', 24)]+[bx(None, (.02, .008, l_), INK, 0, 0, T3((0, -.070, 0)) @ R3(a, 4, 'Y') @ T3((0, 0, l_*.42))) for a, l_ in ((2*pi*(hh/12+mm/720), r*.48), (2*pi*mm/60, r*.72))]+[bx(None, (.014, .008, r*.10), INK, 0, 0, T3((0, -.068, 0)) @ R3(2*pi*q/12, 4, 'Y') @ T3((0, 0, r*.74))) for q in range(12)]
    def alarm(M, m, hh, mm): return put(dial(.15, hh, mm, m)+[cyl((0, .03, 0), .15, .11, m, 'Y', 20)]+[sphere((s*.10, 0, .165), .055, BRASS, .8, 10) for s in (1, -1)]+[bx(None, (.03, .03, .08), BRASS, 0, 0, T3((s*.09, 0, -.15)) @ R3(s*.3, 4, 'Y')) for s in (1, -1)], M @ T3((0, 0, .19)))
    def sketch(x, z, w, t, hh, mm): return put([bx((0, -.045, 0), (w, .008, w*1.2), PAPER)]+[xform(tube([(w*.34*cos(a), -.053, w*.34*math.sin(a)+.02) for a in [2*pi*q/18 for q in range(19)]], lambda q: .008, INK, 4), Matrix())]+[bar((0, -.053, .02), (r_*math.sin(a), -.053, .02+r_*cos(a)), .012, .006, INK) for a, r_ in ((2*pi*(hh/12+mm/720), w*.17), (2*pi*mm/60, w*.26))], T3((x, -.025, z)) @ R3(t, 4, 'Y'))
    for w_, x, z, s, t, a, b in (('Back', -1.95, 1.75, .46, .08, 3, 0), ('Back', -1.30, 1.35, .38, -.10, 6, 30), ('Back', 1.50, 1.85, .50, -.06, 10, 10), ('Back', 2.05, 1.25, .36, .12, 8, 20), ('Left', .9, 1.7, .48, .07, 1, 45), ('Left', -.7, 1.45, .36, -.12, 4, 5), ('Right', -.8, 1.75, .46, -.05, 11, 55), ('Front', 1.75, 1.65, .46, .06, 7, 15), ('Front', -1.8, 1.55, .40, -.08, 9, 40)): on(w_, x, z, sketch(0, 0, s, t, a, b))
    on('Back', 0, 2.02, put(dial(.36, 10, 10, QUILT[0]), T3((0, -.02, 0)))); on('Back', 0, 2.48, plank_sign(['TICK TOCK'], 1.15, .13, PLANK, .03)); on('Left', .1, 1.60, put(dial(.25, 2, 20, CLOTH[1]), T3((0, -.02, 0)))); on('Right', .55, 1.60, put(dial(.30, 5, 35, STRAW), T3((0, -.02, 0))))
    on('Right', .55, .95, [bx((0, -.16, 0), (1.5, .32, .05), PLANK2, .008)]+alarm(T3((-.50, -.17, .03)), QUILT[2], 12, 5)+alarm(T3((-.02, -.18, .03)) @ RZ(.3), QUILT[0], 3, 50)+alarm(T3((.46, -.17, .03)) @ RZ(-.2), CLOTH[1], 7, 30))
    F += alarm(T3((DX-.14, .80, .687)) @ RZ(.35), QUILT[1], 10, 10)+crate(-2.15, 1.80, 0, .60, .2)+alarm(T3((-2.22, 1.75, .60)) @ RZ(.5), QUILT[5], 1, 15)+alarm(T3((-2.0, 1.40, 0)) @ RZ(.9), QUILT[3], 6, 0)
    F += [cyl((1.95, -1.55, .10), .26, .20, PLANK2, 'Z', 16)]+put([cyl((0, 0, 0), .22, .05, BRASS, 'Z', 14)]+[bx(None, (.47, .055, .05), BRASS, 0, 0, RZ(pi*k/5)) for k in range(5)], T3((1.95, -1.55, .24)))+[x_ for k in range(5) for x_ in plan(T3((-1.9+.22*k*(-1)**k, -.55-.25*(k % 3), .002*k)) @ RZ(k*1.3), .34, .26, 1, PAPER if k % 2 else PLANS)]
if WHO == 'hutrocks':
    for j, (z, names) in enumerate(((.55, ('HAMMER', 'HAMMER')), (1.12, ('WRENCH', 'ROCK')), (1.69, ('BIG HAMMER', 'GLUE')))):
        g = [bx((0, -.20, 0), (2.9, .40, .05), (PLANK2, STRAW)[j % 2], .008)]
        for k, n in enumerate(names):
            x = -.72+1.44*k; g += put(rough(n, .095, HYEL, step=.74, seed=j+k), T3((x, -.424, 0)))+[bx((x, -.408, 0), (1.05, .025, .13), PLANK, .005)]; kk = 1 if 'BIG' in n else 3; g += [stone(x+(i-(kk-1)/2)*.34, -.20, .025, .20 if kk == 1 else hr.uniform(.11, .145), (HROCK, HROCK2)[(i+j) % 2]) for i in range(kk)]
        on('Right', 0, z, g)
    on('Right', 0, 2.25, plank_sign(['TOOLS'], 1.1, .18, STRAW, -.04, QUILT[0])); on('Back', 0, 2.15, plank_sign(['IF IT BENDS', 'HIT IT'], 1.75, .15, PLANK, .03)); on('Back', -1.75, 1.35, put(plan(Matrix(), .85, .62, 0), R3(pi/2, 4, 'X') @ T3((0, 0, OUT_))))
    on('Left', .3, 1.5, put(plan(Matrix(), 1.0, .70, 2), R3(pi/2, 4, 'X') @ R3(.06, 4, 'Z') @ T3((0, 0, OUT_)))); on('Front', -1.75, 1.45, put(plan(Matrix(), .7, .5, 2), R3(pi/2, 4, 'X') @ T3((0, 0, OUT_))))
    F += model_ship(T3((-1.72, -.55, .74)) @ RZ(.6) @ R3(.15, 4, 'X'), 1)+crate(-1.72, -.55, 0, .44, .2)+[stone(-1.66, -.60, .88, .15, HROCK2), stone(-1.2, -.95, 0, .13), stone(-2.2, -.2, 0, .17, HROCK2), stone(DX-.40, .62, .687, .10), stone(DX-.24, .75, .687, .07, HROCK2)]
    F += [stone(-2.15+.3*(k % 3)+.1*(k//3), 1.95-.25*(k//3), .0 if k < 5 else .22, hr.uniform(.17, .24), (HROCK, HROCK2)[k % 2]) for k in range(7)]+model_ship(T3((1.35, -1.75, .20)) @ R3(1.2, 4, 'Y') @ RZ(.4), 2)

if WHO == 'hutboss':
    WAYS = [hdoor('Front')]; DY = 1.25                        # the captain's desk: three that were one size too small, pushed together
    F += [bx((0, DY+(k-1.5)*.26, .74), (3.25-.08*(k % 2), .25, .06), (PLANK, STRAW, PLANK2, PLANK)[k], .010) for k in range(4)]+crate(-1.25, DY, 0, .62, .04)+crate(1.28, DY, 0, .62, -.05)+[bx((s*1.26, DY, .67), (.6, .5, .10), PLANK2, .01) for s in (1, -1)]
    F += [bx(None, (1.95, .05, .40), CLOTH[1], .01, 0, T3((0, DY-.28, .46)) @ R3(-.02, 4, 'Y')), bx(None, (.9, .05, .20), QUILT[0], .01, 0, T3((-.3, DY-.31, .28)) @ R3(.05, 4, 'Y'))]+[log_ for log_ in [cyl((.15, DY+.25, .36), .06, .72, UMBER, 'Z', 8)]]
    F += [x_ for k, (x, y, a) in enumerate(((-1.25, .05, .3), (-.85, -.16, -.2), (.62, .10, .15), (1.10, -.12, -.35), (.30, -.26, .08), (-.35, .22, .5))) for x_ in plan(T3((x, DY+y, .772+.004*k)) @ RZ(a), .60, .42, k % 3)]+model_ship(T3((1.20, DY+.12, 1.10)) @ RZ(.9), 2)+[bx((1.20, DY+.12, .80), (.24, .2, .06), RIB, .01)]+lamp_(-1.45, DY+.28, .77)
    LOOSE = {'HutPage': plan(T3((-.05, DY-.05, .806)) @ RZ(.04), .74, .52, 0)}
    F += put([bx((0, 0, .46), (.74, .62, .10), QUILT[0], .03), bx((0, .30, .98), (.82, .09, 1.05), PLANK2, .02), bx((0, .245, 1.00), (.60, .05, .80), QUILT[0], .02)]+[bx((s*.38, 0, .62), (.08, .62, .08), PLANK, .015) for s in (1, -1)]+[bx((s*.33, t*.25, .21), (.09, .09, .42), PLANK2) for s in (1, -1) for t in (1, -1)]+[sphere((s*.40, .30, 1.54), .06, BRASS, 1, 8) for s in (1, -1)], T3((0, DY+1.02, 0)))
    # what it is all about: the big drawing behind the captain
    B_ = [bx((0, -.045, 0), (2.9, .02, 1.45), PLANS)]+put(plan(Matrix(), 2.7, 1.30, 0), R3(pi/2, 4, 'X') @ T3((0, 0, .055)))+[bx(None, (.22, .03, .07), IVORY, 0, 0, T3((x, -.07, z)) @ R3(a, 4, 'Y')) for x, z, a in ((-1.4, .69, .7), (1.4, .69, -.7), (-1.4, -.69, -.7), (1.4, -.69, .7))]; on('Back', -.45, 1.82, put(B_+put(rough('BIG', .17, IVORY, seed=2), T3((-1.05, -.075, .42)))+put(rough('SMALL', .11, IVORY, seed=2), T3((.95, -.075, -.45)))+put(plan(Matrix(), .01, .01, 0), T3((0, -.07, 0))), T3((0, -.032, 0))))
    # the corner everybody is meant to stay away from
    PX, PY_ = 2.95, 2.55; on('Back', PX, 2.18, plank_sign(['SECRET PARTS', 'DO NOT TAKE!'], 1.95, .18, PLANK, .02, HYEL, .74)+put(bulb_row(2.1, 7), T3((0, -.05, .42))))
    for k in range(4): f += floor_arrow(2.15+.16*k, -2.0+.98*k, pi/2-.16)
    f += [xform(poly([(1.02*cos(a)*(1+.03*math.sin(5*a)), .82*math.sin(a)) for a in [2*pi*k/32 for k in range(32)]], HYEL, .012), T3((PX-.05, PY_-.02, 0))), xform(poly([(.92*cos(a), .72*math.sin(a)) for a in [2*pi*k/32 for k in range(32)]], PLANK2, .016), T3((PX-.05, PY_-.02, 0)))]
    F += [bx((PX, PY_+(k-1.5)*.26, .13), (1.42, .22, .04), STRAW, .006) for k in range(4)]+[bx((PX+s*.55, PY_, .055), (.10, 1.0, .11), PLANK2) for s in (1, 0, -1)]
    P = put([prism([(-.06, 0), (.06, 0), (.15, .45), (.12, .78), (0, .90), (-.12, .78), (-.15, .45)], -.02, .02, QUILT[0], .008)], T3((-.38, .18, .62)) @ R3(.5, 4, 'Y'))+put([prism([(-.06, 0), (.06, 0), (.15, .45), (.12, .78), (0, .90), (-.12, .78), (-.15, .45)], -.02, .02, QUILT[0], .008)], T3((-.38, .18, .62)) @ R3(-2.2, 4, 'Y'))+[cyl((-.38, .16, .62), .09, .12, BRASS, 'Y', 14)]
    P += [cyl((.30, .05, .42), .24, .50, BRASS, 'Z', 18), cyl((.30, .05, .70), .10, .12, IRON, 'Z', 12)]+[turned([(.245, z), (.265, z), (.265, z+.04), (.245, z+.04)], IRON, (.30, .05, 0), 'Z', 18) for z in (.24, .56)]+put([cyl((0, 0, 0), .15, .04, BRASS, 'Y', 16)]+[bx(None, (.34, .04, .05), BRASS, 0, 0, R3(pi*k/4, 4, 'Y')) for k in range(4)], T3((.30, -.24, .44)))
    P += [cyl((-.05, -.22-.15*k, .23+.11*(k == 1)), .09, 1.05, m, 'X', 12) for k, m in enumerate((CLOTH[1], CLOTH[0]))]+[cyl((.05, -.30, .385), .085, .95, QUILT[0], 'X', 12)]+[xform(tube([(.16*cos(t), .16*math.sin(t), .02+.012*t) for t in [.5*q for q in range(40)]], lambda t: .022, SACK, 5), T3((-.50, .0, .15)))]
    for o in P: o.data.transform(o.matrix_basis); o.matrix_basis = Matrix()
    LOOSE['HutParts'] = put(P, T3((PX, PY_, 0)))
    LOOSE['HutArrow'] = put([xform(arrow(.95, .62, .07), R3(pi/2, 4, 'Y')), xform(arrow(.80, .48, .085, QUILT[0]), R3(pi/2, 4, 'Y'))], Matrix())      # hangs over them; the games let it bob
    on('Left', .2, 1.75, put([prism([(-.55, .62), (.55, .62), (.55, -.35), (0, -.70), (-.55, -.35)], -.06, -.03, CLOTH[1], .004), xform(prism([(-.30, -.14), (.30, -.05), (.30, .24), (-.30, .24)], -.085, -.060, HYEL, .01), Matrix())]+[cyl((x, -.09, z), .045, .012, CLOTH[1], 'Y', 12) for x, z in ((-.12, .08), (.10, .15), (.16, .02))]+[cyl((0, -.05, .64), .025, 1.3, BRASS, 'X', 8)], T3((0, -.035, 0)))); on('Right', -.4, 1.5, put(plan(Matrix(), 1.3, .9, 2), R3(pi/2, 4, 'X') @ R3(.04, 4, 'Z') @ T3((0, 0, OUT_))))
    F += crate(-3.75, 2.95, 0, .78, .1)+crate(-3.0, 3.05, 0, .62, -.15)+crate(-3.70, 2.95, .78, .56, .4)+cheese(-3.15, 3.0, .62, .44, .4)+crate(3.80, -2.9, 0, .70, .2)+cheese(3.6, -2.95, .70, .34, -.4)+[turned([(1e-4, 0), (.27, 0), (.33, .25), (.34, .42), (.33, .6), (.27, .84), (1e-4, .84)], PLANK2, (-3.75, -2.95, 0), 'Z', 18)]+lamp_(-3.75, -2.95, .84)
    c += hang(-1.6, -.5, 2.2)+hang(1.6, -.5, 2.2); LIGHTS = ((-1.6, -.5, 2.2), (1.6, -.5, 2.2), (2.95, 2.0, 2.2)); CAMS = (('door', (0, -3.2, 1.9), (.5, 1.8, 1.0)), ('parts', (1.6, .2, 1.8), (3.0, 3.0, 1.1)))
