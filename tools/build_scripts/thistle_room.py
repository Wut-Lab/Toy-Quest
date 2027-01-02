# Inside the green and purple board cottage in Lantern Village, where Thistle lives, who sweeps the paths and likes things quiet (homes.py runs this for:  thistle).
# The walls are quilted, all the furniture wears socks, the clock has a pillow tied to it, and there is a broom for every kind of whisper.
# It fills the same lists as the homes do. Solid boxes and lights: room 'QuietHome' in layout.py. heather_room.py comes first: the armchair, the clock and the violets are from there
SAGE_, SAGE2, TWIG = mat('QuietGreen', (.30, .42, .26), 0, .95), mat('QuietGreenDark', (.16, .27, .15), 0, .95), mat('BroomTwig', (.42, .25, .10), 0, .95); rn = random.Random(9)
def sock(x, y, m, m2, h=.20, r=.062): return [cyl((x, y, h/2+.01), r, h, m, 'Z', 10), cyl((x, y-.045, .045), r*.92, .09, m, 'Y', 10), sphere((x, y-.085, .045), r*.90, m2, .9, 8)]+[cyl((x, y, z), r+.004, .030, m2, 'Z', 10) for z in (.10, .165)]+[cyl((x, y, h), r+.012, .035, m2, 'Z', 10)]
def socks(x, y, w, d, k=0): P_ = ((VIO, CC), (RED, CC), (SAGE2, YEL), (CB, CC)); return [q for i, (s, t) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))) for q in sock(x+s*w, y+t*d, *P_[(i+k) % 4])]
def quilted(name, w, gap=0):                               # pale boards below, soft cushions above, a button where they meet
    q = [bx((0, .08, H/2), (w+.32, .16, H), SAGE_)]
    for a, b in ((-w/2, -gap), (gap, w/2)):
        n = max(1, round((b-a)/.34)); q += [bx((a+(b-a)*(k+.5)/n, -.015, .48), ((b-a)/n-.016, .05, .86), OAK if k % 2 else PINE) for k in range(n)]+[bx(((a+b)/2, -.05, z), (b-a, t, h), SAGE2) for z, h, t in ((.07, .14, .10), (.94, .09, .12))]
    n, r_ = round(w/.62), 4; dx, dz = w/n, (H-1.18)/r_
    for i in range(n):
        for j in range(r_):
            x, z = -w/2+dx*(i+.5), .99+dz*(j+.5)
            if abs(x) < gap+.12 and z < 2.75: continue
            q.append(bx((x, -.020, z), (dx-.010, .11, dz-.010), SAGE_ if (i+j) % 2 else LILAC, .045))
            if i and j and not (abs(x-dx/2) < gap+.3 and z < 3.2): q.append(sphere((x-dx/2, -.055, z-dz/2), .024, VIO, .7, 6))
    on(name, 0, 0, q+[bx((0, -.05, H-.08), (w, .12, .16), SAGE2)])
quilted('Back', 2*W); quilted('Front', 2*W, .80); quilted('Right', 2*D); quilted('Left', 2*D); WAYS = [front_door(VIO, GRN)]
def curtain(w, h, m, m2): return [cyl((0, -.17, h+.14), .020, w+.56, WALNUT, 'X', 8)]+[sphere((s*(w/2+.30), -.17, h+.14), .050, CC, 1, 8) for s in (1, -1)]+[bx((s*(w/2+.12-.055*k), -.16-.02*(k % 2), h*.5+.05), (.06, .05, h+.14), m if k % 2 else m2, .012) for s in (1, -1) for k in range(5)]
for w_, x in (('Front', 1.95), ('Front', -1.95), ('Right', 0), ('Left', 0)): on(w_, x, 1.32, window_(.90, 1.25)+curtain(.90, 1.25, VIO, LILAC), -.055)

# ---- the fire, which has been asked not to crackle; the kettle on the mantel has a cork in its spout
Q = hearth(-2.0); F += firewood(-.86, 2.78)
kettle = [turned([(1e-4, 0), (.10, 0), (.13, .05), (.12, .14), (.06, .19), (1e-4, .20)], BRASS, (0, 0, 0), 'Z', 14), pipe([(.11, 0, .09), (.18, 0, .14), (.21, 0, .19)], .018, BRASS, 6), cyl((.222, 0, .215), .024, .05, PINE, 'Z', 8), pipe([(-.10, 0, .15), (-.08, 0, .27), (.07, 0, .27), (.10, 0, .15)], .010, WALNUT, 5)]
G['Back'] += put(put(kettle, T3((-.52, -.56, 0)))+candle(.66, -.56, 0)+candle(.82, -.58, 0, .10)+put(paper_dove(Matrix(), .85), T3((.22, -.56, .09))), Q)+put(sign_('Please crackle softly', 1.50, .32, .135, VIO), T3((-2.0, D-.49, 2.12)))
F += easy_chair(T3((-1.55, .52, 0)) @ RZ(pi+.35), VIO, LILAC)+put([bx(None, (.44, .15, .42), CC, .06, 0, T3((-.10, .12, .66)) @ R3(-.3, 4, 'X') @ R3(.3, 4, 'Y')), bx(None, (.40, .14, .38), SAGE2, .06, 0, T3((.16, .06, .64)) @ R3(-.35, 4, 'X') @ R3(-.25, 4, 'Y'))], T3((-1.55, .52, 0)) @ RZ(pi+.35))
F += put(socks(0, -.01, .34, .31), T3((-1.55, .52, 0)) @ RZ(pi+.35))

# ---- the tall clock: a pillow tied over its tick
cl = [bx((0, -.20, .10), (.62, .38, .20), WALNUT, .012), bx((0, -.19, .95), (.46, .30, 1.56), WALNUT, .010), bx((0, -.20, 1.95), (.62, .38, .56), WALNUT, .015), bx((0, -.20, 2.26), (.70, .44, .07), UMBER, .012)]+put(ten_past(.215), T3((0, -.39, 1.95)))
cl += [bx((0, -.42, 1.08), (.44, .20, .62), CC, .085)]+[bx((0, -.20, z), (.49, .345, .05), VIO) for z in (.92, 1.24)]+[cyl((0, -.525, z), .045, .03, VIO, 'Y', 10) for z in (.92, 1.24)]+[bar((0, -.53, z), (s*.11, -.535, z-.10), .03, .012, VIO) for z in (.92, 1.24) for s in (1, -1)]+[bar((0, -.53, z), (s*.10, -.54, z+.05), .035, .014, VIO) for z in (.92, 1.24) for s in (1, -1)]
G['Left'] += put(cl+sock(.22, -.34, RED, CC, .16)+sock(-.22, -.34, VIO, CC, .16), WALL['Left'] @ T3((1.35, -.02, 0)))

# ---- where the brooms are made: a bench with twigs and twine, and one broom half done
BX, BY = 1.75, 2.66; F += bench_top(T3((BX, BY, 0)), 1.90, .66, .82, OAK, WALNUT)+stool(1.55, 1.92, VIO, .50)+socks(BX, BY, .86, .24, 1)
twigs = lambda l, r, n, sp, m=TWIG: [bar((r*.35*cos(a), r*.35*sin(a), 0), (r*sp*cos(a), r*sp*sin(a), -l), .014, .014, m if k % 3 else UMBER) for k in range(n) for a in (2*pi*k/n*2.4,)]
def broom(l=1.30, head=.42, r=.085, n=26, band=VIO, sp=1.5, soft=None):      # standing on its handle's end, twigs up = turn it round yourself; here twigs at the bottom, z 0
    if soft: q = [turned([(1e-4, 0), (r*1.25, .03), (r*1.55, head*.35), (r*1.1, head*.75), (r*.55, head), (1e-4, head)], soft, (0, 0, 0), 'Z', 14)]
    else: q = put(twigs(head, r, n, sp), T3((0, 0, head)))+[cyl((0, 0, head*.80), r*.80, head*.34, TWIG, 'Z', 10)]
    return q+[cyl((0, 0, head*.90), r*.86, .05, band, 'Z', 12), cyl((0, 0, head*.72), r*.98, .03, band, 'Z', 12), cyl((0, 0, head+l/2-.06), .020, l, PINE, 'Z', 8), sphere((0, 0, head+l-.05), .034, band, 1, 8)]
F += put(broom(.85, .36, .08, 20, RED), T3((1.02, 2.70, .90)) @ RZ(.12) @ R3(pi/2, 4, 'Y'))
F += put([bar((.04*(k % 4)-.06, -.20, .02+.022*(k//4)), (.04*(k % 4)-.05+.02*(k % 3), .20, .02+.022*(k//4)), .014, .014, TWIG if k % 3 else UMBER) for k in range(14)]+[bx((0, 0, .035), (.20, .03, .10), RED, .01)], T3((2.28, 2.62, .82)) @ RZ(.5))
F += [turned([(.05, 0), (.085, .01), (.085, .025), (.05, .035), (.05, .115), (.085, .125), (.085, .14), (1e-4, .14)], PINE, (1.72, 2.86, .82), 'Z', 14), cyl((1.72, 2.86, .895), .070, .085, VIO, 'Z', 14)]+lantern(2.55, 2.84, .82, .95, VIO)+mug(1.35, 2.48, .82, SAGE2)
on('Back', 1.55, 2.24, sign_('Shhh!', 1.05, .44, .27, GRN), -.055)
on('Back', -.28, 1.32, window_(.72, 1.15)+curtain(.72, 1.15, VIO, LILAC)[:0], -.055)

# ---- six brooms along the right wall, from soft to softest
q = [bx((0, -.05, 1.34), (1.62, .07, .10), WALNUT, .01)]
for k, (l, h_, r_, soft) in enumerate(((1.14, .44, .085, None), (1.06, .40, .078, None), (1.16, .36, .090, None), (1.02, .34, .070, SAGE2), (.96, .30, .075, LILAC), (.84, .28, .085, CC))):
    x = -.66+.264*k; q += put(broom(l, h_, r_, 22, (RED, YEL, CB, VIO, GRN, VIO)[k], 1.45, soft), T3((x, -.15, .02)))+[cyl((x+s*.045, -.11, 1.34), .010, .12, BRASS, 'Y', 6) for s in (1, -1)]
q += put(sign_('Soft, softer, softest', 1.50, .30, .135, VIO), T3((0, 0, 1.80))); on('Right', 1.95, 0, q, -.055)
# ---- the big bed by the front wall: you could drop a drum on it
F += bed(T3((-3.02, -1.90, 0)) @ RZ(pi), SAGE_, [rect((i-2)*.205, -.24+(j-3.5)*.19, .185, .17, (VIO, LILAC, SAGE2, CC)[(i*2+j) % 4], .5245) for i in range(5) for j in range(8)], WALNUT, UMBER)
F += put([bx(None, (.70, .40, .15), m, .065, 0, T3((x, y, z)) @ RZ(a)) for x, y, z, a, m in ((.02, .70, .66, .06, VIO), (-.03, .68, .79, -.08, LILAC), (.03, .70, .91, .12, CC))], T3((-3.02, -1.90, 0)) @ RZ(pi))+put([p for s in (1, -1) for t in (1, -1) for p in sock(s*.52, t*1.04, (VIO, RED)[s > 0], CC, .24, .070)], T3((-3.02, -1.90, 0)))
# ---- a table that lands softly: a felt mat under everything, and a bell in a mitten
TX, TY = 1.50, -.45; F += bench_top(T3((TX, TY, 0)), 1.16, .80, .74, OAK, WALNUT)+socks(TX, TY, .49, .31, 2)+chair(TX-.88, TY, pi/2, VIO)+put(socks(0, 0, .17, .17, 1), T3((TX-.88, TY, 0)) @ RZ(pi/2))
F += [round_(.20, VIO, .745), round_(.18, LILAC, .748)]; F[-2:] = put(F[-2:], T3((TX-.30, TY-.04, 0)))
F += put([turned([(1e-4, 0), (.10, 0), (.15, .022), (.145, .028), (.09, .010), (1e-4, .010)], CREAM, (0, 0, 0), 'Z', 18), sphere((0, 0, .045), .060, PINE, .6, 10), cyl((0, 0, .062), .060, .010, LILAC, 'Z', 12)], T3((TX-.30, TY-.04, .75)))+mug(TX-.26, TY+.26, .74, VIO)
F += put([bx((0, 0, .10), (.17, .11, .20), RED, .05), bx(None, (.07, .09, .13), RED, .035, 0, T3((.10, 0, .10)) @ R3(.6, 4, 'Y')), cyl((0, 0, .015), .088, .045, CC, 'Z', 14), cyl((0, 0, .215), .014, .05, BRASS, 'Z', 8), sphere((0, 0, .245), .022, BRASS, 1, 8)], T3((TX+.28, TY+.08, .74)) @ RZ(-.3))
# ---- slippers by the door, for whoever comes in
q = [bx((0, -.19, z), (1.10, .34, .035), OAK, .006) for z in (.10, .40, .70)]+[bx((s*.53, -.19, .37), (.05, .36, .74), WALNUT, .008) for s in (1, -1)]
for j, z in enumerate((.118, .418, .718)):
    for k in range(3):
        m, m2 = ((VIO, CC), (RED, CC), (SAGE2, LILAC), (CB, CC))[(k+j*2) % 4]; x = -.34+.34*k
        if (j, k) == (2, 1): continue                      # somebody has these on
        q += [p for s in (1, -1) for p in (bx((x+s*.060, -.20, z+.014), (.095, .26, .028), m2, .012), sphere((x+s*.060, -.265, z+.045), .052, m, .75, 8), sphere((x+s*.060, -.325, z+.052), .020, CC, 1, 6))]
on('Front', -1.95, 0, q, -.055); on('Front', -1.95, .985, sign_('Slippers, please', .98, .20, .098, GRN), -.055)
on('Front', 1.07, 1.92, hooks(0, 0, 2, .38)+scarf(-.10, -.08, RED, CC), -.055)

# ---- rugs on rugs on rugs
f += boards_floor((PINE, OAK, PINE), 15)
RUGS = [(-1.5, 1.35, 1.35, VIO, LILAC), (1.5, -.45, 1.45, SAGE2, CC), (1.7, 1.75, 1.15, RED, CC), (-2.0, -1.5, 1.25, CB, LILAC), (0, -2.05, .95, VIO, CC), (.05, .55, .95, SAGE_, VIO), (2.75, -1.95, .85, LILAC, VIO), (-.15, -.75, .80, YEL, SAGE2)]
for k, (x, y, r, m, m2) in enumerate(RUGS): f += put([turned([(1e-4, 0), (r, 0), (r, .010+.004*k), (1e-4, .010+.004*k)], m, (0, 0, 0), 'Z', 36)]+[round_(r*q, (m2, m)[i % 2], .012+.004*k+.0008*i, 36) for i, q in enumerate((.90, .78, .52, .40))], T3((x, y, 0)))
c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), SAGE_)]+[cyl((x, 0, H-.10), .13, 2*D, LILAC, 'Y', 14) for x in (-2.5, -.8, .9, 2.7)]+[cyl((x, y, H-.10), .140, .05, VIO, 'Y', 14) for x in (-2.5, -.8, .9, 2.7) for y in (-2.4, -1.2, 0, 1.2, 2.4)]+hanging(1.5, -.45, 2.50, VIO)+hanging(-1.3, .3, 2.66, GRN)
LIGHTS = ((1.5, -.45, 2.2), (-1.3, .3, 2.35), (-2.0, 1.9, .8)); CAMS = (('fire', (1.0, -1.2, 1.9), (-2.3, 2.6, 1.2)), ('door', (.3, 2.1, 2.1), (-.8, -3.0, .8)), ('bench', (-.9, -.9, 1.9), (2.0, 2.6, 1.1)), ('brooms', (-1.2, .4, 1.8), (3.7, -1.9, .9)))
