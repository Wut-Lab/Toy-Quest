# The rooms of the buildings in town_houses.py. homes.py runs this for:  post  shop  clockshop  tower1 (hall)  tower2 (library)  tower3 (lookout)
# It fills the same lists as the homes do: G (on the walls), F (furniture), f (floor), c (ceiling), and sets WAYS, LIGHTS and CAMS.
KRAFTP = mat('KraftPaper', (.50, .30, .13), 0, .7); PAPERS = (PAPER, CREAM, PINK, PAPER, CC)
def dress(name, w, low, high, rail, gap=0, plaster=PLASTER, edge=GOLD):      # boards below, plaster above, a rail with a thin gold line, and a beam under the ceiling
    q = [bx((0, .08, H/2), (w+.32, .16, H), plaster)]
    for a, b in ((-w/2, -gap), (gap, w/2)):
        n = max(1, round((b-a)/.32)); q += [bx((a+(b-a)*(k+.5)/n, -.015, .62), ((b-a)/n-.018, .05, 1.0), low if k % 2 else high) for k in range(n)]+[bx(((a+b)/2, -.05, z), (b-a, t, h), m) for z, h, t, m in ((.08, .16, .10, rail), (1.16, .09, .12, rail), (1.215, .025, .13, edge))]
    on(name, 0, 0, q+[bx((0, -.05, H-.08), (w, .10, .16), rail), bx((0, -.055, H-.175), (w, .11, .03), edge)])
def all_walls(*a, front=.80, back=0, **k): dress('Back', 2*W, *a, gap=back, **k); dress('Front', 2*W, *a, gap=front, **k); dress('Right', 2*D, *a, **k); dress('Left', 2*D, *a, **k)
def pack(x, y, z, w, d, h, m, tie=CREAM, a=0): return put([bx((0, 0, h/2), (w, d, h), m, .01), bx((0, 0, h/2), (.035, d+.012, h+.012), tie), bx((0, 0, h/2), (w+.012, .035, h+.012), tie)]+[sphere((s*.05, 0, h+.02), .045, tie, .5, 6) for s in (1, -1)], T3((x, y, z)) @ RZ(a))
def letter(M, w=.24, h=.15, m=PAPER, seal=RED): return put([bx((0, 0, .004), (w, h, .008), m), prism([(-w*.46, h*.44), (w*.46, h*.44), (0, -h*.06)], -.012, -.008, CREAM, 0) and cyl((0, -h*.02, .010), h*.13, .008, seal, 'Z', 10)], M)      # lying flat
def books(x0, x1, y, z, r, tall=.30):                      # a row of books, now and then one that leans
    q = []; x = x0
    while x < x1-.05:
        w = r.uniform(.045, .085); h = tall*r.uniform(.70, 1); m = r.choice((RED, BLUE, GREEN, YEL, WALNUT, CREAM, MAROON, PINEG2)); q.append(bx((x+w/2, y, z+h/2), (w-.006, .20, h), m)); x += w
        if r.random() < .5: q.append(bx((x-w/2, y-.101, z+h*.75), (w-.004, .004, .025), GOLD))
    return q
def shelf_(M, w, rows, h, r, m=WALNUT, inner=OAK, d=.34, fill=True, skip=()):      # a bookcase, back at y = 0
    q = [bx((0, -.06, h/2), (w, .04, h), inner)]+[bx((s*(w/2-.03), -d/2, h/2), (.06, d, h), m, .008) for s in (1, -1)]+[bx((0, -d/2, .06), (w, d, .12), m), bx((0, -d/2, h-.02), (w+.10, d+.06, .07), m, .01), bx((0, -d/2-.03, h+.025), (w+.12, d+.02, .025), GOLD)]
    for k in range(rows):
        z = .12+(h-.18)*k/rows; q.append(bx((0, -d/2, z+.012), (w-.08, d-.02, .035), m))
        if fill and k not in skip: q += books(-w/2+.08, w/2-.08-r.uniform(0, .25), -d/2-.02, z+.03, r, (h-.18)/rows-.09)
    return put(q, M)
def paper_dove(M, s=1): return put([prism([(-.20, .02), (-.10, .09), (.06, .04), (.22, .11), (.18, .0), (.0, -.07), (-.10, -.02)], -.016, .016, CREAM, 0)]+[put([prism([(-.09, 0), (.07, 0), (.15, .25), (.02, .20)], -.006, .006, PAPER, 0)], T3((0, e*.012, .02)) @ R3(-e*.75, 4, 'X'))[0] for e in (1, -1)]+[sphere((-.115, e*.015, .045), .010, INK, 1, 6) for e in (1, -1)], M @ Matrix.Scale(s, 4))

# ------------------------------------------------ stairs: 13 steps, up along a wall (built facing -Y, climbing towards +X); down = the same stairs seen from the floor above
RISE, RUN, BROAD = .272, .29, 1.05
def stairs(M, m=RED, side=WALNUT, n=13):
    L = n*RUN; q = [bx((RUN*(k+.5), -BROAD/2, RISE*(k+1)-.03), (RUN+.05, BROAD+.04, .06), OAK) for k in range(n)]+[bx((RUN*(k+.5), -BROAD/2, RISE*(k+1)-.022), (RUN+.055, .56, .062), m) for k in range(n)]+[bx((RUN*k+.012, -BROAD/2, RISE*(k+.5)-.03), (.024, BROAD-.02, RISE-.05), CREAM) for k in range(n)]
    q += [bx((RUN*(k+.5), -BROAD+.025, (RISE*(k+1)-.06)/2), (RUN-.012, .05, RISE*(k+1)-.06), side) for k in range(n)]+[bx((L-.03, -BROAD/2, RISE*n/2-.05), (.05, BROAD, RISE*n-.1), side)]
    for a, b in ((1.25, .30), (2.05, .88), (2.85, 1.45)): q.append(bx((a+.25, -BROAD-.012, .16+b/2), (.62, .03, b), OAK, .008))      # panels
    q += [cyl((RUN*(k+.5), -BROAD+.06, RISE*(k+1)+.40), .020, .80, CREAM, 'Z', 7) for k in range(1, n)]+[pipe([(RUN*.5, -BROAD+.06, RISE+.80), (RUN*(n-.5), -BROAD+.06, RISE*n+.80)], .038, side, 8)]
    q += [cyl((RUN*.5-.05, -BROAD+.06, .62), .065, 1.24, m, 'Z', 14), turned([(.068, .10), (.085, .12), (.068, .14)], GOLD, (RUN*.5-.05, -BROAD+.06, 0), 'Z', 14), sphere((RUN*.5-.05, -BROAD+.06, 1.30), .095, GOLD, 1, 10)]
    return put(q, M)
HOLE_L = 2.34
def hole(M, m=RED, side=WALNUT):                           # x from -HOLE_L to 0 (where you step off), y from -BROAD to 0
    q = [bx((-RUN*(k+.5), -BROAD/2, -RISE*(k+1)-.03), (RUN+.05, BROAD, .06), OAK) for k in range(8)]+[bx((-RUN*(k+.5), -BROAD/2, -RISE*(k+1)-.022), (RUN+.055, .56, .062), m) for k in range(8)]+[bx((-RUN*k-.012, -BROAD/2, -RISE*(k+.5)-.03), (.024, BROAD, RISE-.05), CREAM) for k in range(8)]
    q += [bx((-HOLE_L/2, y, -1.2), (HOLE_L+.1, .05, 2.4), UMBER) for y in (.03, -BROAD-.03)]+[bx((-HOLE_L-.03, -BROAD/2, -1.2), (.05, BROAD, 2.4), UMBER)]+[bx((-HOLE_L/2, -BROAD-.02, .02), (HOLE_L+.10, .10, .06), side), bx((-HOLE_L-.02, -BROAD/2, .02), (.10, BROAD+.10, .06), side)]
    n = 9; q += [cyl((-HOLE_L+HOLE_L*k/n, -BROAD-.02, .46), .020, .84, CREAM, 'Z', 7) for k in range(1, n)]+[cyl((-HOLE_L-.02, -BROAD+BROAD*k/4, .46), .020, .84, CREAM, 'Z', 7) for k in range(1, 4)]
    q += [bx((-HOLE_L/2, -BROAD-.02, .90), (HOLE_L, .08, .06), side), bx((-HOLE_L-.02, -BROAD/2, .90), (.08, BROAD, .06), side)]
    for x, y in ((0, -BROAD-.02), (-HOLE_L-.02, -BROAD-.02), (-HOLE_L-.02, -.06)): q += [cyl((x, y, .52), .060, 1.04, m, 'Z', 14), sphere((x, y, 1.10), .085, GOLD, 1, 10)]
    return put(q, M)
def cut(x0, x1, y0, y1, gap=None):                         # the parts of a rectangle that are left round a hole
    if not gap or gap[0] >= x1 or gap[1] <= x0 or gap[2] >= y1 or gap[3] <= y0: return [(x0, x1, y0, y1)]
    a, b, c_, d = max(gap[0], x0), min(gap[1], x1), max(gap[2], y0), min(gap[3], y1); return [q for q in ((x0, a, y0, y1), (b, x1, y0, y1), (a, b, y0, c_), (a, b, d, y1)) if q[1]-q[0] > .01 and q[3]-q[2] > .01]
def slab_(x0, x1, y0, y1, z, t, m, gap): return [bx(((a+b)/2, (p+q)/2, z), (b-a, q-p, t), m) for a, b, p, q in cut(x0, x1, y0, y1, gap)]
def boards_(ms, n=16, gap=None):                           # boards_floor of homes.py, with room for the stairs
    q = slab_(-W-.16, W+.16, -D-.16, D+.16, -.08, .06, UMBER, gap)
    for k in range(n): y = -D+2*D*(k+.5)/n; h = D/n-.006; m = rnd.uniform(-1.5, 1.5); q += [p for a, b in ((-W, m-.007), (m+.007, W)) for p in slab_(a, b, y-h, y+h, -.03, .06, rnd.choice(ms), gap)]
    return q
def lid(m, gap=None, beams=(), bm_=OAK):                   # the ceiling; over the stairs it opens on a bright landing
    q = slab_(-W-.15, W+.15, -D-.15, D+.15, H+.04, .08, m, gap)+[p for x in beams for p in slab_(x-.09, x+.09, -D, D, H-.10, .20, bm_, gap)]
    if gap: x0, x1, y0, y1 = gap; q += [bx(((x0+x1)/2, y, H+.35), (x1-x0+.1, .06, .74), CREAM) for y in (y0-.03, y1+.03)]+[bx((x, (y0+y1)/2, H+.35), (.06, y1-y0, .74), CREAM) for x in (x0-.03, x1+.03)]+[bx(((x0+x1)/2, (y0+y1)/2, H+.74), (x1-x0+.1, y1-y0+.1, .05), DUSK)]
    return q
def rug_star(x, y, w, l, m, m2): return [bx((x, y, .007), (w, l, .014), CG), rect(x, y, w-.10, l-.10, m, .018), rect(x, y, w-.46, l-.46, CC, .022), rect(x, y, w-.54, l-.54, m2, .026)]
rr = random.Random(11)

# ================================================ the post office: letters on the left, parcels on the right, Post's counter in between and his doves above
if WHO == 'post':
    all_walls(BLUE, BLUE, CREAM, plaster=PLASTER); WAYS = [front_door(RED, RED2)]
    for w_, x in (('Front', 2.75), ('Front', -2.75), ('Left', 1.35), ('Right', -1.9)): on(w_, x, 1.42, window_(1.0, 1.35))
    # the wall of pigeonholes, a name for every family of the village
    PW, PH = 4.2, 1.92; q = [bx((0, -.02, PH/2), (PW, .04, PH), UMBER)]+[bx((-PW/2+PW*k/9, -.17, PH/2), (.045, .32, PH), OAK) for k in range(10)]+[bx((0, -.17, PH*k/5), (PW+.05, .32, .045), OAK) for k in range(6)]+[bx((0, -.19, PH+.05), (PW+.16, .42, .08), RED, .01), bx((0, -.20, PH+.10), (PW+.20, .44, .025), GOLD)]
    for i in range(9):
        for j in range(5):
            x = -PW/2+PW*(i+.5)/9; z = PH*j/5+.03
            if rr.random() < .80: q += [bx(None, (.012, .22, rr.uniform(.17, .25)), rr.choice(PAPERS), 0, 0, T3((x+(k-1.5)*.055+rr.uniform(-.01, .01), -.17, z+.13)) @ R3(rr.uniform(-.25, .25), 4, 'Y')) for k in range(rr.randint(1, 5))]
            elif rr.random() < .6: q += pack(x, -.18, z, .26, .20, .17, rr.choice((KRAFTP, GREEN, YEL)), RED)
            q.append(bx((x, -.335, PH*j/5), (.17, .012, .038), BRASS))
    on('Back', 0, 1.00, q); on('Back', 0, 0, [bx((0, -.22, .48), (PW+.10, .44, .96), WALNUT, .01), bx((0, -.24, .975), (PW+.18, .52, .06), OAK, .01)]+[p for k in range(6) for p in (bx((-PW/2+PW*(k+.5)/6, -.45, .50), (.60, .03, .72), BLUE, .008), sphere((-PW/2+PW*(k+.5)/6, -.48, .56), .032, BRASS, 1, 8))])
    on('Back', 0, 3.27, [bx((0, -.05, 0), (2.5, .10, .34), RED, .012), bx((0, -.055, .175), (2.58, .12, .035), BRASS), bx((0, -.055, -.175), (2.58, .12, .035), BRASS), xform(text('Every letter gets there', .19, IVORY, .012), T3((0, -.11, -.01)))])
    # the counter: letters, stamps, parcels
    CY_ = .62; CW = 4.0; k_ = [bx((0, 0, .50), (CW, .56, 1.00), RED, .012), bx((0, -.02, 1.03), (CW+.16, .74, .07), OAK, .012), bx((0, -.29, .07), (CW+.04, .06, .14), WALNUT), bx((0, -.30, .93), (CW+.02, .04, .05), GOLD)]
    for s, w_ in ((-1, 'Letters'), (0, 'Stamps'), (1, 'Parcels')): k_ += [bx((s*1.32, -.295, .50), (1.16, .03, .68), CREAM, .01), bx((s*1.32, -.312, .50), (1.06, .02, .58), BLUE, .008), xform(text(w_, .23, GILT, .012), T3((s*1.32, -.328, .50)))]
    k_ += put(bell(0, 0, 0), T3((.42, -.18, 1.065)))+[bx((-1.65, .05, 1.10), (.42, .30, .06), WALNUT)]+[q_ for n_ in range(5) for q_ in letter(T3((-1.65+rr.uniform(-.03, .03), .05+rr.uniform(-.02, .02), 1.13+.009*n_)) @ RZ(rr.uniform(-.3, .3)))]+letter(T3((-1.10, -.14, 1.066)) @ RZ(.35))+letter(T3((-.86, .08, 1.066)) @ RZ(-.5), seal=BLUE)
    # stamp, ink pad, an ink pot with a feather
    k_ += [cyl((-.38, .02, 1.085), .055, .04, INK, 'Z', 12), cyl((-.38, .02, 1.16), .022, .12, WALNUT, 'Z', 8), sphere((-.38, .02, 1.24), .045, RED, 1, 8), bx((-.15, .04, 1.08), (.20, .14, .03), BLUE), cyl((.12, .12, 1.11), .05, .09, INK, 'Z', 12)]+[bx(None, (.012, .06, .34), CREAM, 0, 0, T3((.16, .12, 1.30)) @ R3(.35, 4, 'Y'))]
    # scales with a parcel on them
    k_ += [bx((1.25, .02, 1.10), (.50, .32, .07), IRON, .01), cyl((1.25, .10, 1.30), .025, .36, BRASS, 'Z', 8), cyl((1.25, .08, 1.46), .15, .05, BRASS, 'Y', 20), cyl((1.25, .05, 1.46), .125, .02, PAPER, 'Y', 20), bx(None, (.014, .012, .11), RED, 0, 0, T3((1.25, .036, 1.46)) @ R3(.7, 4, 'Y') @ T3((0, 0, .045))), cyl((1.25, -.04, 1.17), .19, .025, BRASS, 'Z', 20)]+pack(1.25, -.06, 1.183, .24, .20, .15, KRAFTP, RED, .2)+pack(1.72, .0, 1.065, .30, .26, .20, GREEN, YEL, -.2)
    F += put(k_, T3((0, CY_, 0)))
    # behind it: his stool, and sacks with the mail of tomorrow
    def sack(x, y, s=1, a=0, full=True): return put([turned([(1e-4, 0), (.26, .0), (.33, .10), (.34, .30), (.27, .50), (.20, .58), (.25, .68), (.23, .69), (.17, .60), (1e-4, .56)], CC, (0, 0, 0), 'Z', 14), turned([(.205, .565), (.225, .58), (.205, .60)], RED, (0, 0, 0), 'Z', 14), xform(text('Post', .16, INK, .006), T3((0, -.345, .26)))]+([bx(None, (.20, .012, .14), m, 0, 0, T3((x_, y_, .68)) @ RZ(b) @ R3(b*.4, 4, 'Y')) for x_, y_, b, m in ((-.06, 0, .4, PAPER), (.07, .03, -.5, CREAM), (.0, -.08, .1, PINK))] if full else []), T3((x, y, 0)) @ RZ(a) @ Matrix.Scale(s, 4))
    F += stool(-.55, 1.65, BLUE, .56)+sack(2.75, 2.95, 1.05, .1)+sack(3.35, 2.72, .85, -.3)
    # parcels: a shelf up to the ceiling, a hatch to the counter under the awning, a hand cart
    on('Right', .55, 0, shelf_(Matrix(), 2.7, 4, 2.6, rr, WALNUT, PINE, .56, False)+[p for j in range(4) for i in range(4) if (i, j) != (2, 2) for p in pack(-1.0+.66*i+rr.uniform(-.04, .04), -.28, .15+.605*j, rr.uniform(.34, .54), .36, rr.uniform(.22, .42), rr.choice((KRAFTP, KRAFTP, RED, BLUE, GREEN, YEL)), rr.choice((CREAM, RED, GOLD)), rr.uniform(-.08, .08))])
    on('Right', .55, 2.98, sign_('Parcels', 1.2, .34, .23, RED))
    F += put([bx((0, 0, .24), (1.05, .70, .07), OAK), bx((0, 0, .19), (.95, .10, .05), WALNUT)]+[cyl((x, y, .12), .12, .05, RED, 'Y', 14) for x in (-.36, .36) for y in (-.30, .30)]+[pipe([(-.52, y, .27), (-.72, y, .95)], .024, BRASS, 6) for y in (-.26, .26)]+[pipe([(-.72, -.26, .95), (-.72, .26, .95)], .030, RED, 8)]+pack(-.10, .02, .275, .62, .52, .36, KRAFTP, BLUE)+pack(-.05, .0, .635, .40, .34, .24, RED, YEL, .25)+pack(.38, -.05, .275, .24, .30, .20, GREEN, CREAM, -.1), T3((3.55, -2.55, 0)) @ RZ(2.75))
    # letters: little brass doors with numbers, and a desk to write at
    q = [bx((0, -.13, .72), (1.90, .26, 1.44), WALNUT, .01), bx((0, -.14, 1.47), (2.0, .32, .06), RED, .01)]
    for i in range(6):
        for j in range(4): x, z = -.775+.31*i, .20+.32*j; q += [bx((x, -.27, z), (.27, .03, .28), BRASS, .008), bx((x, -.288, z-.045), (.15, .012, .10), PAPER if (i*3+j) % 4 else DUSK), sphere((x+.09, -.295, z-.10), .014, GOLD, 1, 6), xform(text(str(i+1+6*(3-j)), .085, INK, .006), T3((x, -.290, z+.075)))]
    on('Left', -.95, 0, q); on('Left', -.95, 1.98, sign_('Letters', 1.2, .34, .23, RED))
    F += put([bx((0, .0, .80), (1.25, .60, .06), OAK, .01), bx((0, .27, .98), (1.25, .06, .34), WALNUT)]+[bx((x, .10, .98), (.03, .30, .30), WALNUT) for x in (-.60, -.2, .2, .60)]+[bx((x, y, .39), (.08, .08, .77), WALNUT) for x in (-.55, .55) for y in (-.23, .23)]+[bx(None, (.012, .20, rr.uniform(.14, .22)), rr.choice(PAPERS), 0, 0, T3((x, .10, .92)) @ R3(.2, 4, 'Y')) for x in (-.5, -.44, -.36, .30, .36, .46)]
        +[bx(None, (.26, .34, .010), PAPER, 0, 0, T3((-.05, -.08, .836)) @ RZ(.12))]+[bx(None, (w_, .010, .003), INK, 0, 0, T3((-.05, -.08, .843)) @ RZ(.12) @ T3((-(.2-w_)/2, .11-.045*k, 0))) for k, w_ in enumerate((.12, .20, .18, .20, .09))]+[cyl((.28, -.05, .87), .04, .08, BLUE, 'Z', 10), bx(None, (.010, .05, .28), CREAM, 0, 0, T3((.33, -.05, 1.02)) @ R3(.4, 4, 'Y'))], T3((-4.35, 1.35, 0)) @ RZ(pi/2))+stool(-3.65, 1.35, RED, .50)
    # Post's hook by the door: his bag, and the horn he blows when the mail is in
    on('Front', 1.42, 1.95, hooks(0, 0, 3, .90)+[turned([(.20, -.02), (.22, 0), (.20, .02), (.18, 0), (.20, -.02)], BRASS, (-.30, -.10, -.26), 'Y', 20), turned([(.02, 0), (.03, .10), (.11, .24), (.095, .24), (.02, .10)], BRASS, (-.18, -.12, -.44), 'X', 14), bx((.18, -.12, -.52), (.44, .16, .34), WALNUT, .02), bx((.18, -.205, -.44), (.45, .02, .20), OAK, .01), bx((.18, -.22, -.52), (.06, .02, .07), BRASS), pipe([(-.02, -.10, -.38), (.0, -.10, -.04), (.36, -.10, -.04), (.38, -.10, -.38)], .014, WALNUT, 6)])
    # his rounds, one letter a day
    b_ = [bx((0, -.03, 0), (1.24, .06, 1.30), OAK, .01), bx((0, -.065, 0), (1.12, .02, 1.18), PAPER), bx((0, -.080, .06), (1.0, .012, .60), CREAM, .004)]+[bx((x, -.088, z), (w_, .006, h_), RED) for x, z, w_, h_ in ((0, .345, .96, .014), (0, -.225, .96, .014), (.473, .06, .014, .57), (-.473, .06, .014, .57))]
    b_ += [bx((.35, -.089, .24), (.15, .008, .17), BLUE), bx((.35, -.094, .24), (.12, .006, .14), GILT)]+[pipe([(.22+r*cos(2*pi*k/20), -.092, .23+r*sin(2*pi*k/20)) for k in range(21)], .0035, INK, 4) for r in (.075, .048)]      # an envelope with a stamp
    put_ = lambda words, size, z, m=INK, font=None: xform(text(words, size, m, .008, *([font] if font else [])), T3((0, -.089, z)))
    b_ += [put_("Today's Letter", .150, .455, RED), put_('one a day, rain or shine', .075, -.36, INK, 'georgiai.ttf')]
    # who it is for, and how far it has come: a part of its own for each, and the games show the right ones (orders.gd, village_web.py)
    ROUNDS = json.load(open(OUT+r'\assets\village.json', encoding='utf8'))['orders']['rounds']['to']
    for n_, _, _, town, *_ in ROUNDS: EXTRA['Mail_'+n_] = ('Front', -1.50, 2.0, [put_(n_, .190, .045), put_(town, .090, -.135)])
    for n_, words, m in (('waiting', 'waiting at the station', INK), ('carried', 'on its way', BLUE), ('delivered', 'delivered!', PINEG2)): EXTRA['Mail_'+n_] = ('Front', -1.50, 2.0, [put_(words, .095, -.495, m)])
    on('Front', -1.50, 2.0, b_)
    # the doves come in through the roof
    c += lid(PLASTER, None, (-3.2, -1.1, 1.1, 3.2), OAK)+hanging(-2.0, -.9, 2.80, RED)+hanging(2.0, -.9, 2.80, RED)
    F += put([cyl((0, 0, 2.75), .030, 1.9, OAK, 'X', 8)]+[cyl((x, 0, 3.20), .010, .90, BRASS, 'Z', 5) for x in (-.88, .88)]+paper_dove(T3((-.52, 0, 2.86)) @ RZ(.3), 1.2)+paper_dove(T3((.02, 0, 2.86)) @ RZ(2.6), 1.2)+paper_dove(T3((.58, 0, 2.86)) @ RZ(.6), 1.2), T3((-3.35, 2.35, 0)) @ RZ(.35))
    f += boards_((OAK, PINE, OAK), 16)+mat_(CB, -2.95)
    RX, RY = 0, -1.15; f += [bx((RX, RY, .007), (3.0, 2.0, .014), CR), rect(RX, RY, 2.86, 1.86, CG, .018), rect(RX, RY, 2.78, 1.78, CC, .022)]+[poly([(RX-1.39, RY+.89), (RX+1.39, RY+.89), (RX, RY-.22)], CG, .025), poly([(RX-1.30, RY+.86), (RX+1.30, RY+.86), (RX, RY-.17)], CB, .028)]+[poly([(RX+s*1.36, RY-.89), (RX+s*1.28, RY-.89), (RX+s*.16, RY-.10), (RX+s*.20, RY-.06)], CG, .026) for s in (1, -1)]
    f += [poly([(RX+.30*cos(a), RY-.10+.30*sin(a)) for a in [2*pi*k/20 for k in range(20)]], CR, .032), poly([(RX+.19*sin(a)**3, RY-.10+.19*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16) for a in [2*pi*j/24 for j in range(24)]], CG, .036)]      # the rug is a letter too
    LIGHTS = ((-2.0, -.9, 2.5), (2.0, -.9, 2.5), (0, 1.9, 2.9)); CAMS = (('desk', (2.6, -2.7, 2.2), (-2.4, 1.8, 1.0)), ('door', (.2, -.6, 2.3), (4.6, -.2, 1.1)))

# ================================================ the tower
UPX = -1.75                                                # where the stairs begin: hall, along the back wall; library, along the left one
if WHO == 'tower1':                                        # the hall
    all_walls(GREEN, PINEG2, CREAM); WAYS = [front_door(RED, RED2)]; up = (-.75, UPX+13*RUN+.05, D-BROAD-.02, D+.02)
    for w_, x in (('Front', 2.25), ('Front', -2.25), ('Left', .2), ('Right', .3)): on(w_, x, 1.42, window_(.95, 1.35))
    F += stairs(T3((UPX, D, 0)), RED)
    # what the three floors are
    on('Left', 1.95, 1.95, [bx((0, -.03, 0), (.98, .06, 1.10), WALNUT, .01), bx((0, -.065, 0), (.86, .02, .98), BLUE)]+[p for z, n_, w_ in ((.30, '3', 'Lookout'), (0, '2', 'Library'), (-.30, '1', 'Hall')) for p in (cyl((-.29, -.085, z), .095, .03, GOLD, 'Y', 18), xform(text(n_, .13, INK, .008), T3((-.29, -.105, z))), xform(text(w_, .135, IVORY, .01), T3((.10, -.08, z))))])
    # a banner for each of the three who climb it, hung along the stairs
    for x, m, m2 in ((-2.75, CB, CG), ): on('Back', x, 2.75, [cyl((0, -.09, .42), .025, .95, BRASS, 'X', 8), prism([(-.38, .40), (.38, .40), (.38, -.62), (0, -.90), (-.38, -.62)], -.10, -.08, m, 0), prism([((.24 if k % 2 == 0 else .10)*sin(pi*k/8), (.24 if k % 2 == 0 else .10)*cos(pi*k/8)-.12) for k in range(16)], -.115, -.10, m2, 0)]+[sphere((s*.49, -.09, .42), .05, GOLD, 1, 8) for s in (1, -1)])
    for x, z, m in ((-.55, 2.55, CR), (.35, 2.95, CN)): on('Back', x, z, [cyl((0, -.05, .30), .020, .62, BRASS, 'X', 8), prism([(-.25, .28), (.25, .28), (.25, -.30), (0, -.48), (-.25, -.30)], -.06, -.04, m, 0), prism([((.15 if k % 2 == 0 else .06)*sin(pi*k/8), (.15 if k % 2 == 0 else .06)*cos(pi*k/8)-.02) for k in range(16)], -.072, -.06, CG, 0)])
    # a tall clock that is a sentry box, and a guest book on a stand
    CLK = T3((W-.36, -1.85, 0)) @ RZ(-pi/2); F += put([bx((0, 0, .16), (.70, .52, .32), WALNUT, .015), bx((0, .02, 1.05), (.54, .42, 1.50), RED, .01), bx((0, -.20, 1.02), (.34, .03, 1.10), CREAM, .01), bx((0, -.218, 1.02), (.28, .02, 1.02), DUSK), bx((0, 0, 2.05), (.70, .52, .58), WALNUT, .015), prism([(-.42, 2.34), (.42, 2.34), (0, 2.72)], -.28, .26, BLUE, 0), sphere((0, -.02, 2.76), .06, GOLD, 1, 8)]
        +[cyl((0, -.27, 2.05), .23, .03, BRASS, 'Y', 24), cyl((0, -.285, 2.05), .205, .02, PAPER, 'Y', 24), bx((0, -.30, 2.11), (.018, .010, .14), INK), bx((.05, -.30, 2.05), (.11, .010, .020), INK), cyl((0, -.235, .95), .010, .62, BRASS, 'Z', 6), cyl((0, -.240, .68), .085, .02, GOLD, 'Y', 16)]+[bx(None, (.012, .008, .035), INK, 0, 0, T3((0, -.297, 2.05)) @ R3(2*pi*k/12, 4, 'Y') @ T3((0, 0, .175))) for k in range(12)], CLK)
    F += put([cyl((0, 0, .03), .24, .06, WALNUT, 'Z', 18), turned([(.05, .05), (.08, .14), (.04, .25), (.04, .85), (.08, .98)], WALNUT, (0, 0, 0), 'Z', 12), bx(None, (.66, .48, .05), OAK, .01, 0, T3((0, 0, 1.06)) @ R3(.35, 4, 'X'))]+[bx(None, (.27, .36, .035), PAPER, 0, 0, T3((s*.14, 0, 1.105)) @ R3(.35, 4, 'X') @ R3(-s*.06, 4, 'Y')) for s in (1, -1)]+[bx(None, (.19, .010, .004), INK, 0, 0, T3((s*.14, 0, 1.105)) @ R3(.35, 4, 'X') @ T3((0, .11-.05*k, .024))) for s in (1, -1) for k in range(5)], T3((1.55, -1.15, 0)) @ RZ(-.4))
    F += settee(T3((-3.10, -.55, 0)) @ RZ(pi/2), CR)
    # under the stairs: barrels, a crate and a broom; umbrellas by the door
    def barrel(x, y, s=1, m=OAK): return put([turned([(1e-4, 0), (.24, 0), (.30, .22), (.31, .38), (.30, .54), (.24, .76), (1e-4, .76)], m, (0, 0, 0), 'Z', 16)]+[turned([(r, z-.025), (r+.014, z), (r, z+.025)], IRON, (0, 0, 0), 'Z', 16) for r, z in ((.268, .10), (.302, .27), (.302, .49), (.268, .66))], T3((x, y, 0)) @ Matrix.Scale(s, 4))
    F += barrel(2.62, 2.95)+barrel(3.15, 2.70, .85, WALNUT)+pack(2.72, 2.20, 0, .52, .46, .42, OAK, WALNUT, .15)
    F += put([turned([(.16, 0), (.17, .02), (.20, .52), (.185, .52), (.15, .03), (1e-4, .02)], BLUE, (0, 0, 0), 'Z', 16), turned([(.185, .26), (.205, .28), (.195, .30)], GOLD, (0, 0, 0), 'Z', 16)]+[xform(p, T3((.05*k-.05, .03*(k % 2), .06)) @ R3((k-1)*.16, 4, 'Y')) for k, m in enumerate((RED, GREEN, YEL)) for p in (turned([(1e-4, .02), (.05, .30), (.035, .66), (1e-4, .70)], m, (0, 0, 0), 'Z', 8), cyl((0, 0, .76), .014, .16, WALNUT, 'Z', 6), sphere((0, 0, .86), .03, GOLD, 1, 6))], T3((1.35, -3.0, 0)))
    on('Front', -1.18, 1.95, hooks(0, 0, 3, .62)+scarf(-.24, -.08, BLUE)); on('Right', -.80, 1.95, sign_('Please ring', .9, .28, .15, BLUE)); on('Right', -.80, 1.52, [cyl((0, -.14, .20), .012, .28, BRASS, 'Y', 6), turned([(.13, 0), (.11, .05), (.07, .16), (1e-4, .19)], BRASS, (0, -.22, 0), 'Z', 14), sphere((0, -.22, -.01), .03, GOLD, 1, 6)])
    f += boards_((OAK, OAK, WALNUT), 16)+mat_(CR, -2.80); RX, RY = 0, -.55      # a compass on the floor
    f += [poly([(RX+r*cos(2*pi*k/40), RY+r*sin(2*pi*k/40)) for k in range(40)], m, z) for r, m, z in ((1.50, CG, .016), (1.44, CB, .020), (1.18, CG, .024), (1.14, CC, .028))]+[star_(RX, RY, 1.06, .42, 8, CG, .032), star_(RX, RY, 1.00, .30, 4, CR, .036), star_(RX, RY, .34, .5, 8, CB, .040), star_(RX, RY, .20, .5, 8, CG, .044)]
    c += lid(CREAM, up, (-2.4, -.9, .9, 2.4))+hanging(0, -.55, 2.66, GREEN); LIGHTS = ((0, -.55, 2.4), (1.4, 2.7, 3.9), (-2.4, 1.2, 2.2)); CAMS = (('desk', (2.4, -2.5, 2.1), (-1.0, 2.6, 1.3)), ('door', (-1.4, 1.0, 2.2), (2.6, -2.2, 1.0)))
if WHO == 'tower2':                                        # the library
    all_walls(WALNUT, WALNUT, OAK, front=0, plaster=CREAM); WAYS = []; HX_ = 1.85; gap = (HX_-HOLE_L, HX_, D-BROAD, D); f += hole(T3((HX_, D, 0)), RED); up = (-W-.02, -W+BROAD+.02, -.75, UPX+13*RUN+.05)
    F += stairs(WALL['Left'] @ T3((UPX, 0, 0)), GREEN)
    for w_, x in (('Front', 1.35), ('Front', -1.35), ('Right', -2.35), ('Back', .55)): on(w_, x, 1.42, window_(.95, 1.35))
    # books, books, books
    on('Right', 1.75, 0, shelf_(Matrix(), 1.9, 5, 2.55, rr)); on('Right', -.75, 0, shelf_(Matrix(), 1.9, 5, 2.55, rr)); on('Front', 0, 0, shelf_(Matrix(), 1.45, 5, 2.55, rr)); on('Back', -1.75, 0, shelf_(Matrix(), 1.60, 5, 2.55, rr))
    # the ladder: its sides rest against the gold edge on top of the bookcase, and two brass hooks reach over it
    LEAN = .22; EDGE = Vector((W-.38, .75, 2.5875)); foot = EDGE.x-.026/cos(LEAN)-EDGE.z*sin(LEAN)/cos(LEAN)
    F += put([xform(p, R3(-LEAN, 4, 'X')) for p in [cyl((s*.20, 0, 1.40), .026, 2.78, PINE, 'Z', 8) for s in (1, -1)]+[cyl((0, 0, .25+.27*k), .020, .40, OAK, 'X', 6) for k in range(10)]]
        +[pipe([(s*.20, EDGE.x-foot-.03, EDGE.z+.022), (s*.20, EDGE.x-foot+.10, EDGE.z+.022), (s*.20, EDGE.x-foot+.10, EDGE.z+.004)], .014, BRASS, 8) for s in (1, -1)], T3((foot, EDGE.y, .006)) @ RZ(-pi/2))
    # the reading table: an open book, a map, a globe
    TX, TY = .35, -.55; t_ = [bx((0, 0, .76), (1.80, 1.0, .07), OAK, .015), bx((0, 0, .69), (1.60, .82, .08), WALNUT)]+[turned([(.05, 0), (.075, .08), (.045, .18), (.045, .45), (.08, .56), (.07, .66)], WALNUT, (s*.74, q*.36, 0), 'Z', 12) for s in (1, -1) for q in (1, -1)]
    t_ += [bx(None, (.24, .34, .03), PAPER, 0, 0, T3((-.45+s*.12, -.12, .825)) @ R3(-s*.10, 4, 'Y')) for s in (1, -1)]+[bx((-.45, -.12, .805), (.54, .38, .018), RED)]+[bx(None, (.17, .010, .004), INK, 0, 0, T3((-.45+s*.12, -.0-.05*k, .846)) @ R3(-s*.10, 4, 'Y')) for s in (1, -1) for k in range(5)]
    t_ += [bx(None, (.70, .46, .008), CC, 0, 0, T3((.38, -.16, .80)) @ RZ(-.12)), bx(None, (.58, .05, .004), CB, 0, 0, T3((.38, -.16, .806)) @ RZ(.35)), bx(None, (.05, .40, .004), KRAFTP, 0, 0, T3((.42, -.16, .807)) @ RZ(-.3)), cyl((.24, -.06, .82), .03, .02, RED, 'Z', 8), cyl((.56, -.25, .82), .03, .02, GREEN, 'Z', 8)]
    t_ += [cyl((.52, .28, .815), .13, .04, WALNUT, 'Z', 16), cyl((.52, .28, .88), .02, .12, BRASS, 'Z', 8), sphere((.52, .28, 1.12), .19, BLUE, 1, 14), xform(turned([(.205, -.012), (.222, 0), (.205, .012), (.205, -.012)], BRASS, (0, 0, 0), 'Y', 24), T3((.52, .28, 1.12)))]+[xform(sphere((0, 0, 0), .07, m, .5, 8), T3((.52, .28, 1.12)) @ R3(a, 4, 'Z') @ R3(e, 4, 'Y') @ T3((0, 0, .165))) for a, e, m in ((-1.5, 1.2, GREEN), (-2.3, .8, YEL), (-.6, 1.4, PINEG2), (.6, .9, GREEN), (2.2, 1.3, YEL))]+candle(-.05, .30, .795)+books(-.75, -.40, .30, .795, rr, .26)
    F += put(t_, T3((TX, TY, 0)))+chair(TX-.45, TY-.85, 0, RED)+chair(TX+.45, TY-.85, 0, BLUE)
    F += [bx((-1.16+.02*k, -2.93, .05+.075*k), (.36-.02*k, .28, .07), m) for k, m in enumerate((RED, BLUE, YEL, GREEN))]+books(-.92, -.78, -2.97, 0, rr)      # some never made it back: against the wall by the bookcase, out of the way
    on('Back', .55, 3.02, sign_('Quiet, please', 1.35, .28, .18, GREEN))
    f += boards_((WALNUT, OAK, WALNUT), 16, gap)+rug_star(TX, TY-.1, 3.0, 2.4, CN, CR)+[dia(TX+x, TY-.1+s*1.09, .10, .07, CG, .024) for x in (-1.2, -.8, -.4, 0, .4, .8, 1.2) for s in (1, -1)]+[star_(TX+x, TY-1.05, .15, .5, 8, CG, .030) for x in (-1.0, 0, 1.0)]
    c += lid(CREAM, up, (-1.9, 0, 1.9), WALNUT)+hanging(TX, TY, 2.60, GREEN); LIGHTS = ((TX, TY, 2.3), (-2.8, 1.3, 3.8), (1.0, 1.9, 2.4)); CAMS = (('desk', (2.3, -2.3, 2.3), (-1.9, 2.0, .9)), ('door', (-1.6, .2, 2.3), (2.6, -.4, 1.1)))
if WHO == 'tower3':                                        # the lookout, with a door out to the walk
    all_walls(BLUE, BLUE, CREAM, plaster=CREAM); WAYS = [front_door(RED, RED2)]; YT = 1.75; gap = (-W, -W+BROAD, YT-HOLE_L, YT); f += hole(WALL['Left'] @ T3((YT, 0, 0)), GREEN)
    def wide(w, h, n): return [bx((0, -.02, h/2), (w+.24, .10, h+.24), WALNUT, .01), bx((0, -.075, h/2), (w, .02, h), DUSK)]+[bx((-w/2+w*k/n, -.095, h/2), (.05, .04, h), CREAM) for k in range(1, n)]+[bx((0, -.095, h*.62), (w, .04, .05), CREAM), bx((0, -.14, -.06), (w+.40, .28, .08), WALNUT, .01)]
    on('Back', 0, 1.42, wide(3.6, 1.45, 5)); on('Right', 0, 1.42, wide(3.4, 1.45, 5)); on('Left', -1.85, 1.42, window_(.85, 1.35)); on('Left', .60, 1.42, wide(2.0, 1.45, 3))
    for x in (2.05, -2.05): on('Front', x, 1.42, window_(.95, 1.35))
    # the bell in the roof, and its rope
    BX_, BY_ = 0, .35; c += lid(CREAM, None, (-2.1, 2.1), WALNUT)+[bx((0, BY_, H-.10), (4.2, .22, .20), WALNUT), bx((0, BY_, H-.26), (.60, .16, .14), OAK), cyl((0, BY_, H-.36), .05, .10, IRON, 'Z', 10)]
    F += [turned([(1e-4, .86), (.12, .86), (.23, .78), (.28, .60), (.31, .30), (.40, .08), (.46, 0), (.43, .0), (.36, .08), (.27, .30), (1e-4, .70)], BRASS, (BX_, BY_, H-1.26), 'Z', 26), turned([(.312, .26), (.330, .29), (.306, .32)], GOLD, (BX_, BY_, H-1.26), 'Z', 26), sphere((BX_, BY_, H-1.24), .085, IRON, 1, 10), cyl((BX_, BY_, H-1.42), .018, .30, CC, 'Z', 6), turned([(1e-4, 0), (.04, .02), (.05, .16), (.025, .24), (1e-4, .25)], RED, (BX_, BY_, H-1.80), 'Z', 10)]
    # a big telescope on three legs
    q = [xform(cyl((0, 0, -.62), .030, 1.30, WALNUT, 'Z', 8), RZ(a) @ R3(.34, 4, 'Y')) for a in (.3, .3+2.094, .3+4.189)]+[sphere((0, 0, .02), .085, BRASS, 1, 10), cyl((0, 0, -.55), .16, .025, BRASS, 'Z', 14)]+[xform(p, T3((0, 0, .14)) @ R3(-.22, 4, 'X')) for p in (cyl((0, .15, 0), .115, .80, RED, 'Y', 20), cyl((0, .62, 0), .145, .30, BLUE, 'Y', 20), cyl((0, -.42, 0), .080, .40, BRASS, 'Y', 16), cyl((0, -.64, 0), .050, .12, INK, 'Y', 12), cyl((0, .775, 0), .125, .012, DUSK, 'Y', 20))+tuple(turned([(r, -.03), (r+.02, 0), (r, .03)], GOLD, (0, y, 0), 'Y', 20) for y, r in ((-.24, .115), (.47, .145), (.75, .145), (-.58, .080)))]
    F += put(q, T3((1.10, 1.35, 1.22)) @ RZ(-.62))      # clear of the seat under the window
    # the watch keeper's corner: a seat under the window, a chart table, signal flags
    on('Right', -1.75, 0, [bx((0, -.30, .16), (1.75, .60, .32), WALNUT, .012), bx((0, -.31, .385), (1.70, .58, .13), CR, .04)]+[bx(None, (.42, .13, .38), m, .04, 0, T3((x, -.13, .63)) @ R3(-.2, 4, 'X')) for x, m in ((-.55, CG), (.55, CB))])
    F += put([bx((0, 0, .82), (1.30, .72, .06), OAK, .012)]+[bx((x, y, .40), (.08, .08, .78), WALNUT) for x in (-.56, .56) for y in (-.28, .28)]+[bx((0, 0, .853), (1.0, .56, .008), CB)]+[star_(x, y, r, .45, 5, CG, .860) for x, y, r in ((-.36, .12, .045), (-.20, .17, .035), (-.06, .08, .045), (.05, -.04, .035), (.22, -.02, .045), (.26, -.17, .035), (.08, -.18, .035), (.36, .16, .06))]+[xform(bx((0, 0, 0), (l, .008, .004), CC), T3((x, y, .859)) @ RZ(a)) for x, y, l, a in ((-.28, .145, .15, .3), (-.13, .125, .15, -.55), (-.005, .02, .15, -.85), (.135, -.03, .16, .1), (.24, -.095, .14, -1.3), (.17, -.175, .17, .05), (.065, -.11, .13, 1.4))]+candle(-.54, -.24, .85)+[cyl((.56, .24, .90), .035, .24, BRASS, 'Y', 10)], T3((-.55, 2.55, 0)))+stool(-.55, 1.85, RED, .52)
    on('Front', -1.18, 1.95, hooks(0, 0, 3, .62)+scarf(-.24, -.08, RED)); F += lantern(-1.0, 2.68, .85, 1.3, BRASS, 1)
    def flag(x, y, m, m2, a): return put([cyl((0, 0, .60), .018, 1.2, OAK, 'Z', 6), bx((.22, 0, .98), (.40, .014, .36), m), bx((.22, 0, .98), (.40, .018, .12), m2)], T3((x, y, .1)) @ RZ(a) @ R3(.10, 4, 'Y'))
    F += [turned([(.17, 0), (.20, .42), (.185, .42), (.15, .03), (1e-4, .02)], OAK, (1.35, -2.72, 0), 'Z', 14)]+flag(1.30, -2.72, CR, CC, .4)+flag(1.40, -2.66, CB, CG, 1.3)+flag(1.36, -2.80, CN, CC, -.5)
    f += boards_((OAK, PINE, OAK), 16, gap)+mat_(CB, -2.45)+[poly([(BX_+r*cos(2*pi*k/40), BY_-.55+r*sin(2*pi*k/40)) for k in range(40)], m, z) for r, m, z in ((1.30, CG, .016), (1.24, CB, .020))]+[star_(BX_, BY_-.55, 1.0, .72, 12, CG, .026), star_(BX_, BY_-.55, .70, .6, 8, CC, .030), star_(BX_, BY_-.55, .42, .5, 8, CR, .034)]
    LIGHTS = ((-.9, -.9, 2.7), (1.6, .3, 2.7), (-2.4, 1.2, 1.9)); CAMS = (('desk', (-2.0, -2.2, 2.2), (1.7, 1.8, 1.4)), ('door', (2.4, 1.8, 2.3), (-2.2, -.9, .9)))

# ================================================ the shop: the five keepsakes lie on the counter, each on a cushion of its own; hats on the right, presents on the left
if WHO == 'shop':
    all_walls(GREEN, GREEN, CREAM, plaster=PLASTER); WAYS = [front_door(RED, RED2, 'fan')]
    for w_, x in (('Front', 2.5), ('Front', -2.5), ('Left', -1.9), ('Right', -1.9)): on(w_, x, 1.42, window_(1.0, 1.35))
    before = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\keepsakes.glb'); KP = {o.name.split('.')[0]: o for o in S.objects if o not in before and o.data}; print('keepsakes', list(KP))
    def keep(n, M, size, turn=0):                          # one of the real ones, made as big as it should be, standing at M
        o = KP[n].copy(); o.data = KP[n].data.copy(); S.collection.objects.link(o); o.parent = None; o.data.transform(KP[n].matrix_world); o.matrix_world = Matrix(); q = [v.co for v in o.data.vertices]; lo, hi = [Vector([f_(v[i] for v in q) for i in range(3)]) for f_ in (min, max)]
        return [xform(o, M @ RZ(turn) @ Matrix.Scale(size/max(hi-lo), 4) @ T3((-(lo.x+hi.x)/2, -(lo.y+hi.y)/2, -lo.z)))]
    # the counter: green and gold like the front of the house
    CW = 4.2; k_ = [bx((0, 0, .47), (CW, .62, .94), GREEN, .012), bx((0, -.02, .97), (CW+.16, .80, .07), WALNUT, .012), bx((0, -.32, .07), (CW+.04, .06, .14), WALNUT), bx((0, -.33, .88), (CW+.02, .04, .05), GOLD)]
    k_ += [p_ for k in range(5) for p_ in (bx((-1.64+.82*k, -.325, .48), (.70, .03, .62), CREAM, .01), bx((-1.64+.82*k, -.342, .48), (.62, .02, .54), RED, .008), prism([(.13*(1 if j % 2 == 0 else .45)*sin(pi*j/5)-1.64+.82*k, .48+.13*(1 if j % 2 == 0 else .45)*cos(pi*j/5)) for j in range(10)], -.372, -.350, GOLD, 0))]
    for k, n in enumerate(('KeepRibbon', 'KeepKey', 'KeepButton', 'KeepMusic', 'KeepTag')):
        x = -1.64+.82*k; k_ += [bx((x, -.08, 1.035), (.50, .46, .06), OAK, .012), bx((x, -.08, 1.095), (.42, .38, .09), CR, .035)]+[sphere((x+a*.20, -.08+b*.18, 1.09), .028, GOLD, 1, 8) for a in (1, -1) for b in (1, -1)]
        k_ += keep(next(q_ for q_ in KP if n[4:].lower() in q_.lower().replace(' ', '')), T3((x, -.08, 1.135)), .30, pi if 'Key' in n else 0)
    F += put(k_, T3((0, .55, 0)))
    # behind it: a wall of small drawers under shelves full of toys, and the name in gold
    PW = 5.2; q = [bx((0, -.22, .50), (PW, .44, 1.0), WALNUT, .01), bx((0, -.24, 1.02), (PW+.10, .52, .06), OAK, .01)]+[p_ for i in range(10) for j in range(3) for p_ in (bx((-PW/2+PW*(i+.5)/10, -.45, .20+.30*j), (PW/10-.05, .03, .25), (OAK, PINE)[(i+j) % 2], .006), sphere((-PW/2+PW*(i+.5)/10, -.48, .20+.30*j), .028, BRASS, 1, 8))]
    q += [bx((0, -.02, 1.85), (PW, .04, 1.60), CREAM)]+[bx((x, -.18, 1.85), (.07, .36, 1.60), GREEN, .008) for x in (-PW/2+.03, -PW/6, PW/6, PW/2-.03)]+[bx((0, -.18, z), (PW, .36, .05), OAK) for z in (1.62, 2.16)]+[bx((0, -.20, 2.66), (PW+.12, .42, .08), GREEN, .01), bx((0, -.21, 2.72), (PW+.16, .44, .03), GOLD)]
    def drum_(x, y, z, r_, h, m, m2): return [cyl((x, y, z+h/2), r_, h, m, 'Z', 18), cyl((x, y, z+.02), r_+.012, .035, GOLD, 'Z', 18), cyl((x, y, z+h-.02), r_+.012, .035, GOLD, 'Z', 18)]+[bx(None, (.012, .012, h*1.05), m2, 0, 0, T3((x, y, z)) @ RZ(2*pi*k/8) @ T3((0, -r_-.004, h/2)) @ R3(.45 if k % 2 else -.45, 4, 'Y')) for k in range(8)]
    def tophat(x, y, z, m=INK, band=RED, s=1): return put([cyl((0, 0, .012), .20, .024, m, 'Z', 22), turned([(.125, .02), (.120, .12), (.135, .26), (1e-4, .26)], m, (0, 0, 0), 'Z', 22), turned([(.126, .03), (.130, .055), (.123, .08)], band, (0, 0, 0), 'Z', 22)], T3((x, y, z)) @ Matrix.Scale(s, 4))
    def shako(x, y, z, m=RED, s=1): return put([cyl((0, 0, .17), .13, .34, INK, 'Z', 20), cyl((0, 0, .02), .138, .035, GOLD, 'Z', 20), cyl((0, 0, .325), .138, .035, GOLD, 'Z', 20), prism([(.055*(1 if j % 2 == 0 else .45)*sin(pi*j/5), .17+.055*(1 if j % 2 == 0 else .45)*cos(pi*j/5)) for j in range(10)], -.146, -.128, GOLD, 0), turned([(1e-4, .34), (.030, .37), (.035, .43), (1e-4, .52)], m, (0, 0, 0), 'Z', 12)], T3((x, y, z)) @ Matrix.Scale(s, 4))
    def ball_(x, y, z, r_, m, m2): return [sphere((x, y, z+r_), r_, m, 1, 16), turned([(r_*1.005, -.03), (r_*1.02, 0), (r_*1.005, .03)], m2, (x, y, z+r_), 'Z', 22)]
    def top_(x, y, z, m, m2, s=1): return put([turned([(1e-4, 0), (.03, .04), (.14, .15), (.13, .19), (.03, .23), (.022, .32), (1e-4, .32)], m, (0, 0, 0), 'Z', 20), turned([(.138, .145), (.150, .16), (.138, .175)], m2, (0, 0, 0), 'Z', 20)], T3((x, y, z)) @ Matrix.Scale(s, 4))
    y = -.20; Z_ = (1.05, 1.645, 2.185); T_ = PW/3
    q += drum_(-T_-.55, y, Z_[0], .17, .30, RED, CREAM)+ball_(-T_-.08, y, Z_[0], .16, BLUE, GOLD)+pack(-T_+.42, y, Z_[0], .36, .26, .30, YEL, RED)+top_(-T_-.55, y, Z_[1], GREEN, GOLD)+pack(-T_-.10, y, Z_[1], .30, .24, .22, RED, CREAM, .1)+drum_(-T_+.42, y, Z_[1], .15, .26, BLUE, YEL)+pack(-T_-.45, y, Z_[2], .42, .26, .24, GREEN, YEL)+ball_(-T_+.20, y, Z_[2], .14, YEL, RED)+top_(-T_+.58, y, Z_[2], RED, CREAM, .9)
    q += [p_ for i, (m, h) in enumerate(((RED, .30), (GREEN, .38), (YEL, .26), (BLUE, .34))) for p_ in turned([(1e-4, 0), (.09, 0), (.11, .05), (.11, h*.7), (.07, h*.8), (.075, h*.88), (1e-4, h*.88)], m, (-.55+.37*i, y, Z_[0]), 'Z', 16) and [turned([(1e-4, 0), (.09, 0), (.11, .05), (.11, h*.7), (.07, h*.8), (.075, h*.88), (1e-4, h*.88)], m, (-.55+.37*i, y, Z_[0]), 'Z', 16), cyl((-.55+.37*i, y, Z_[0]+h*.92), .055, .05, OAK, 'Z', 12), bx((-.55+.37*i, y-.112, Z_[0]+h*.35), (.12, .012, .09), PAPER)]]      # jars
    q += tophat(-.40, y, Z_[1])+shako(0, y, Z_[1])+tophat(.42, y, Z_[1], BLUE, GOLD)+[bx((0, y-.04, Z_[2]+.22), (1.46, .05, .34), RED, .012), xform(text('Keepsakes', .25, GILT, .014), T3((0, y-.074, Z_[2]+.22)))]
    q += pack(T_-.45, y, Z_[0], .40, .28, .34, BLUE, YEL)+top_(T_, y, Z_[0], RED, YEL, 1.1)+drum_(T_+.48, y, Z_[0], .16, .28, GREEN, CREAM)+ball_(T_-.50, y, Z_[1], .15, RED, CREAM)+pack(T_-.02, y, Z_[1], .34, .24, .28, CREAM, BLUE)+top_(T_+.46, y, Z_[1], BLUE, GOLD)+drum_(T_-.45, y, Z_[2], .14, .22, YEL, RED)+pack(T_+.10, y, Z_[2], .46, .26, .22, RED, GOLD)+ball_(T_+.60, y, Z_[2], .11, GREEN, YEL)
    on('Back', 0, 0, q)
    # the till and a bell to ring, on a small table of their own at the end of the counter
    F += put([bx((0, 0, .47), (.86, .62, .94), WALNUT, .012), bx((0, 0, .97), (.94, .74, .07), OAK, .012), bx((-.06, .02, 1.12), (.50, .42, .22), BRASS, .015), bx(None, (.46, .20, .04), WALNUT, .008, 0, T3((-.06, -.17, 1.19)) @ R3(.5, 4, 'X')), bx((-.06, .12, 1.38), (.44, .16, .32), BRASS, .015), bx((-.06, .035, 1.42), (.34, .02, .14), PAPER), xform(text('20', .11, RED, .008), T3((-.06, .022, 1.42)))]+[sphere((-.21+.10*i, -.20+.07*j, 1.205+.035*j), .022, (CREAM, RED)[(i+j) % 2], .7, 8) for i in range(4) for j in range(2)]+[cyl((.25, .02, 1.18), .016, .22, WALNUT, 'Z', 8), sphere((.25, .02, 1.30), .035, RED, 1, 8)]+put(bell(0, 0, 0), T3((.34, -.24, 1.005))), T3((2.72, .55, 0)))
    # hats on the right, and a mirror to see how they look
    h_ = [bx((0, -.02, 1.55), (1.9, .04, 1.30), CREAM), bx((0, -.045, 2.22), (2.0, .09, .07), GOLD)]+[bx((0, -.17, z), (1.9, .32, .05), OAK) for z in (.95, 1.62)]+[bx((s*.93, -.16, 1.10), (.06, .32, 2.20), GREEN, .008) for s in (1, -1)]+[bx((0, -.16, .45), (1.86, .30, .90), GREEN, .01)]+[p_ for x in (-.6, 0, .6) for p_ in (bx((x, -.32, .45), (.54, .03, .68), CREAM, .008), sphere((x+.20, -.345, .50), .028, BRASS, 1, 8))]
    h_ += tophat(-.60, -.18, .98, RED, GOLD, 1.15)+shako(0, -.18, .98, GREEN, 1.1)+tophat(.60, -.18, .98, INK, CREAM, 1.15)+shako(-.60, -.18, 1.65, RED, 1.05)+tophat(0, -.18, 1.65, GREEN, YEL, 1.1)+shako(.60, -.18, 1.65, BLUE, 1.05)
    on('Right', .85, 0, h_); on('Right', .85, 2.72, sign_('Hats', .95, .34, .24, RED))
    F += put([bx((0, 0, .05), (.70, .44, .10), WALNUT, .012)]+[cyl((s*.36, 0, .85), .035, 1.60, WALNUT, 'Z', 10) for s in (1, -1)]+[sphere((s*.36, 0, 1.68), .055, GOLD, 1, 8) for s in (1, -1)]+put([bx((0, 0, 0), (.62, .06, 1.34), GOLD, .012), bx((0, -.035, 0), (.52, .012, 1.24), GLASS)], T3((0, 0, .92)) @ R3(-.10, 4, 'X')), T3((3.35, -2.05, 0)) @ RZ(-.95))
    # presents on the left, wrapped while you wait
    F += bench_top(T3((-3.55, .95, 0)) @ RZ(pi/2), 2.2, .75, .86)+put(pack(-.70, .05, .86, .42, .36, .30, RED, CREAM, .1)+pack(-.70, .05, 1.16, .28, .26, .20, BLUE, YEL, -.25)+pack(-.15, .08, .86, .36, .32, .42, GREEN, YEL, -.1)+[cyl((.45+.0*k, .16-.11*k, .92), .05, .74, m, 'X', 12) for k, m in enumerate((RED, YEL, BLUE))]+[bx((.35, -.24, .868), (.70, .22, .008), CC), turned([(.05, 0), (.09, .01), (.09, .06), (.05, .07), (.05, 0)], RED, (.92, -.18, .865), 'Z', 14)], T3((-3.55, .95, 0)) @ RZ(pi/2))
    on('Left', -.95, 2.35, sign_('Gifts', .95, .34, .24, RED))
    F += pack(-3.45, 2.55, 0, .62, .56, .52, YEL, RED, .15)+pack(-3.42, 2.55, .52, .44, .40, .34, RED, CREAM, -.2)
    # a round table with the finest of them all, in the way of everybody who comes in
    F += put([turned([(1e-4, .60), (.52, .60), (.55, .62), (.55, .65), (.52, .66), (1e-4, .66)], OAK, (0, 0, 0), 'Z', 28), turned([(.30, 0), (.12, .06), (.07, .20), (.09, .45), (.16, .60)], WALNUT, (0, 0, 0), 'Z', 16)]+pack(-.18, .12, .66, .40, .36, .30, BLUE, GOLD, .2)+pack(.24, .16, .66, .30, .28, .24, GREEN, CREAM, -.3)+top_(.16, -.24, .66, RED, YEL, .9)+pack(-.16, .12, .96, .26, .24, .18, RED, GOLD, -.15), T3((-1.95, -1.45, 0)))
    f += boards_((WALNUT, OAK, WALNUT), 16)+mat_(CR, -2.72)+rug_star(.35, -1.05, 2.6, 1.9, CN, CR)+[star_(.35, -1.05, .62, .5, 8, CG, .030), star_(.35, -1.05, .54, .48, 8, CC, .034)]
    c += lid(CREAM, None, (-2.6, -.9, .9, 2.6), OAK)+hanging(-1.5, -.7, 2.75, GREEN)+hanging(1.5, -.7, 2.75, GREEN)
    for o in KP.values(): bpy.data.objects.remove(o)
    LIGHTS = ((-1.5, -.7, 2.45), (1.5, -.7, 2.45), (0, 1.8, 3.0)); CAMS = (('desk', (.4, -1.6, 1.9), (0, 1.2, 1.2)), ('door', (-2.4, 1.6, 2.2), (3.0, -1.4, 1.0)))

# ================================================ the clock repair shop: Tin's counter on the left under a wall of clocks, his workbench on the right, and a way through to the back door
if WHO == 'clockshop':
    all_walls(BLUE, BLUE, WALNUT, back=.80, plaster=PLASTER)
    keep_, board = board, lambda *a: []; WAYS = [front_door(RED, RED2, 'fan'), doorway('Back', 'Back', GREEN, PINEG2, '', 'fan')]; board = keep_
    for w_, x in (('Front', 2.6), ('Front', -2.6), ('Left', -1.45), ('Right', -2.35)): on(w_, x, 1.42, window_(1.0, 1.35))
    # Pieces of clocks. Every one of them says ten past ten, like the tower on the square; facing -Y, middle of the dial at 0, 0
    turn = lambda k: R3(2*pi*k, 4, 'Y')
    def dial(r, y=0, rim=BRASS, seg=24): return [cyl((0, y-.010, 0), r*1.13, .05, rim, 'Y', seg), cyl((0, y-.032, 0), r, .02, PAPER, 'Y', seg)]+[bx(None, (r*.07, .008, r*.18), INK, 0, 0, turn(k/12) @ T3((0, y-.043, r*.80))) for k in range(12)]+[bx(None, (r*.11, .010, r*.55), INK, 0, 0, turn((10+1/6)/12) @ T3((0, y-.048, r*.22))), bx(None, (r*.08, .010, r*.80), RED2, 0, 0, turn(1/6) @ T3((0, y-.056, r*.33))), cyl((0, y-.060, 0), r*.10, .02, BRASS, 'Y', 10)]
    def at(q, *p): return put(q, T3(p))
    def swing(l, y, r=.07): return [cyl((0, y, -l/2), .009, l, BRASS, 'Z', 6), cyl((0, y-.005, -l), r, .02, GOLD, 'Y', 16)]
    def cuckoo(m=GREEN, box_=PINE, bird=YEL): return [bx((0, -.12, 0), (.44, .24, .46), box_, .01), prism([(-.22, .23), (.22, .23), (0, .44)], -.24, 0, box_, 0)]+[bx(None, (.40, .32, .035), m, 0, 0, T3((s*.145, -.13, .355)) @ R3(s*.76, 4, 'Y')) for s in (1, -1)]+at(dial(.15), 0, -.235, -.04)+[bx((0, -.18, -.24), (.50, .34, .03), m), bx((0, -.25, .23), (.11, .02, .12), INK), sphere((0, -.29, .23), .035, bird, 1, 8), sphere((0, -.315, .275), .024, bird, 1, 8)]+at(swing(.40, 0, .05), 0, -.12, -.25)+[cyl((s*.12, -.12, -.40-.05*s), .006, .30+.10*s, BRASS, 'Z', 5) for s in (1, -1)]+[turned([(1e-4, 0), (.04, .02), (.045, .07), (.02, .13), (1e-4, .14)], BARK, (s*.12, -.12, -.66-.10*s), 'Z', 8) for s in (1, -1)]
    def round_clock(r, m): return [cyl((0, -.03, 0), r*1.35, .06, m, 'Y', 28)]+dial(r, -.06)
    def regulator(m, l=.55): return [bx((0, -.08, -.16), (.40, .16, l+.55), m, .015), bx((0, -.165, -.34), (.26, .012, l-.05), DUSK), prism([(-.26, l/2+.12), (.26, l/2+.12), (0, l/2+.34)], -.18, 0, m, .006), sphere((0, -.09, l/2+.38), .04, GOLD, 1, 8)]+at(dial(.14, -.16), 0, 0, .17)+at(swing(.34, -.18, .055), 0, 0, -.10)
    def sunburst(r, m): return [prism([(r*(1.75 if k % 2 == 0 else 1.25)*sin(pi*k/14), r*(1.75 if k % 2 == 0 else 1.25)*cos(pi*k/14)) for k in range(28)], -.04, 0, m, .004)]+dial(r, -.04)
    def tall_case(m, top_, M, s=1): return put([bx((0, 0, .16), (.66, .46, .32), WALNUT, .015), bx((0, .02, 1.02), (.50, .36, 1.46), m, .01), bx((0, -.17, 1.00), (.34, .02, 1.08), CREAM, .008), bx((0, -.183, 1.00), (.27, .012, 1.00), DUSK), bx((0, 0, 2.02), (.66, .46, .56), WALNUT, .015), bx((0, 0, 2.31), (.74, .54, .05), GOLD, .008)]+at(dial(.21, -.235), 0, 0, 2.02)+at(swing(.74, -.20, .08), 0, 0, 1.44)
        +([prism([(-.37, 2.33), (.37, 2.33), (0, 2.66)], -.26, .24, top_, .008), sphere((0, -.01, 2.70), .055, GOLD, 1, 8)] if top_ is not GOLD else [turned([(.28, 2.33), (.26, 2.46), (.14, 2.58), (.04, 2.62), (1e-4, 2.70)], RED, (0, 0, 0), 'Z', 18), sphere((0, 0, 2.72), .05, GOLD, 1, 8)]), M @ Matrix.Scale(s, 4))
    def alarm(m, s=1): return put([cyl((0, 0, .19), .17, .14, m, 'Y', 22)]+at(dial(.135, -.075), 0, 0, .19)+[sphere((q*.09, 0, .375), .055, BRASS, .8, 10) for q in (1, -1)]+[bx((0, 0, .40), (.03, .03, .07), BRASS)]+[cyl((q*.10, 0, .025), .018, .06, BRASS, 'Z', 8) for q in (1, -1)], Matrix.Scale(s, 4))
    def mantel(m, m2=GOLD): return [prism([(-.30, 0), (.30, 0), (.24, .08), (.17, .32), (0, .44), (-.17, .32), (-.24, .08)], -.10, .10, m, .010), bx((0, 0, .02), (.66, .24, .04), m2, .005)]+at(dial(.12, -.10), 0, 0, .23)
    def house_(m, r_): return [bx((0, 0, .20), (.34, .22, .40), m, .01), prism([(-.22, .39), (.22, .39), (0, .60)], -.14, .14, r_, .006)]+at(dial(.115, -.11), 0, 0, .24)
    def tag(x, z, a=.15): return [bx(None, (.075, .006, .11), PAPER, 0, 0, T3((x, 0, z)) @ R3(a, 4, 'Y')), cyl((x-.01, .0, z+.09), .003, .09, RED, 'Z', 4)]      # whose it is, and what ails it
    # the counter: blue and red, with cogs along the front
    CX_, CY_, CW = -2.35, .30, 2.9; k_ = [bx((0, 0, .47), (CW, .62, .94), RED, .012), bx((0, -.02, .97), (CW+.16, .80, .07), WALNUT, .012), bx((0, -.32, .07), (CW+.04, .06, .14), WALNUT), bx((0, -.33, .88), (CW+.02, .04, .05), GOLD)]
    k_ += [p_ for k in range(4) for p_ in [bx((-1.05+.70*k, -.325, .48), (.60, .03, .62), CREAM, .01)]+at(gear(.21 if k % 2 == 0 else .16, (BLUE, YEL, GREEN, BLUE)[k], 12, .04), -1.05+.70*k, -.335, .48)]
    # on it: a patient with its cogs showing, a lamp with a magnifying glass, tools on a cloth, and a bell
    k_ += [bx((-.15, -.05, 1.012), (1.05, .52, .012), CN)]+at([bx((0, .10, .22), (.42, .05, .44), OAK, .01), bx((0, 0, .02), (.50, .30, .04), OAK, .01)]+[bx((s*.20, 0, .22), (.03, .24, .40), OAK, .006) for s in (1, -1)]+at(gear(.13, BRASS, 12, .03), -.05, .04, .26)+at(gear(.08, RED, 9, .03), .10, .03, .15)+at(gear(.055, GOLD, 8, .03), .09, .035, .33), -.32, .04, 1.018)
    k_ += at(dial(.15), .0, 0, 0)[:0]+put(dial(.15), T3((.18, -.04, 1.055)) @ R3(-pi/2, 4, 'X'))+[bx(None, (.030, .20, .022), (RED, BLUE, GREEN)[k], .004, 0, T3((.30+.09*k, -.14, 1.03)) @ RZ(.12*k)) for k in range(3)]+[bx(None, (.012, .14, .012), BRASS, 0, 0, T3((.30+.09*k-.02*k, .02, 1.03)) @ RZ(.12*k)) for k in range(3)]
    k_ += at([cyl((0, 0, .02), .13, .04, INK, 'Z', 18), pipe([(0, 0, .03), (0, .04, .32), (-.02, .02, .52), (-.16, -.10, .58)], .016, BRASS, 7), cyl((-.24, -.15, .54), .12, .025, BRASS, 'Z', 20), cyl((-.24, -.15, .54), .10, .030, GLASS, 'Z', 20)], .62, .12, 1.005)+[turned([(.09, 0), (.095, .012), (.02, .02), (1e-4, .02)], WALNUT, (-1.12, -.12, 1.005), 'Z', 16), turned([(.075, .02), (.070, .06), (.03, .09), (1e-4, .095)], GOLD, (-1.12, -.12, 1.005), 'Z', 16), sphere((-1.12, -.12, 1.11), .014, GOLD, 1, 8)]+at(alarm(GREEN, .85)+put(tag(.20, .10), O_ := T3((0, -.05, 0))), 1.12, .02, 1.005)
    k_ += at([bx((0, 0, .13), (.42, .36, .26), OAK, .01), bx((0, -.185, .13), (.34, .012, .18), PINE)]+[p_ for i in range(3) for p_ in at(gear(.065, (GOLD, RED, BRASS)[i], 9, .025), -.10+.10*i, .02+.03*i, .30)], -.86, .08, 1.005)
    F += put(k_, T3((CX_, CY_, 0)))
    # behind it: little drawers for little parts, clocks on top of them and clocks all over the wall
    PW = 3.0; q = [bx((0, -.22, .50), (PW, .44, 1.0), WALNUT, .01), bx((0, -.24, 1.02), (PW+.10, .52, .06), OAK, .01)]+[p_ for i in range(8) for j in range(4) for p_ in (bx((-PW/2+PW*(i+.5)/8, -.45, .16+.225*j), (PW/8-.05, .03, .185), (OAK, PINE)[(i+j) % 2], .006), sphere((-PW/2+PW*(i+.5)/8, -.48, .16+.225*j), .024, BRASS, 1, 8))]
    q += at(mantel(WALNUT), -1.10, -.24, 1.05)+at(house_(RED, BLUE), -.42, -.24, 1.05)+at(alarm(BLUE, 1.1), .18, -.24, 1.05)+at(mantel(GREEN), .92, -.24, 1.05)
    q += at(cuckoo(), -1.12, 0, 2.62)+at(round_clock(.22, RED), -.50, 0, 2.02)+at(regulator(OAK), .06, 0, 2.55)+at(sunburst(.17, YEL), .68, 0, 2.18)+at(cuckoo(RED, OAK, BLUE), 1.20, 0, 2.86)+at(round_clock(.14, GREEN), -.48, 0, 2.88)+at(round_clock(.12, BLUE), .62, 0, 2.86)+at(tag(0, 0), .92, -.03, 1.86)
    on('Back', -2.45, 0, q)
    F.append(bx((CX_, .95, .24), (1.3, .56, .48), OAK, .01))      # the step Tin stands on
    on('Left', .95, 2.05, [bx((0, -.02, 0), (1.30, .03, .94), BLUEP), bx((0, -.03, .49), (1.38, .05, .05), WALNUT), bx((0, -.03, -.49), (1.38, .05, .05), WALNUT)]+[bx(None, (w_, .006, h_), CHALK, 0, 0, T3((x, -.038, z))) for x, z, w_, h_ in ((-.40, -.08, .012, .56), (-.12, -.08, .012, .56), (-.26, -.36, .29, .012), (-.26, .20, .34, .012), (-.26, .02, .28, .012))]+[bx(None, (.012, .006, .27), CHALK, 0, 0, T3((-.26+s*.085, -.038, .315)) @ R3(-s*.66, 4, 'Y')) for s in (1, -1)]+[cyl((-.26, -.036, .11), .075, .008, CHALK, 'Y', 20)]+at(gear(.17, CHALK, 14, .008, BLUEP), .22, -.034, .16)+at(gear(.10, CHALK, 10, .008, BLUEP), .47, -.034, .02)+[bx((.30, -.038, -.20-.07*k), (.50-.10*k, .006, .012), CHALK) for k in range(3)])      # how the tower's clock works, or ought to
    # a row of tall ones on the other side of the back door
    for x, m, t_, s in ((1.45, RED, BLUE, 1.0), (2.35, GREEN, GOLD, 1.06), (3.25, BLUE, RED, .96)): F += tall_case(m, t_, T3((x, D-.30, 0)), s)
    # The clock this is all about: an old grandfather clock with a crack across its face. The games show it lying across the back door (ClockDown) or, later, standing by the counter (ClockUp)
    def grandfather(M):
        crack_ = lambda pts: pipe([(x, -.312, 2.02+z) for x, z in pts], .0045, INK, 4)
        return tall_case(OAK, WALNUT, M, 1.08)+put([crack_([(-.20, .10), (-.12, .075), (-.09, .02), (-.01, .035), (.05, -.03), (.12, -.05), (.17, -.12)]), crack_([(-.01, .035), (.02, .11), (.075, .18)]), crack_([(-.09, .02), (-.10, -.07), (-.05, -.12), (-.06, -.20)]), crack_([(.05, -.03), (.04, -.11), (.08, -.18)])]
            +[bx((s*.30, -.225, 2.02), (.05, .02, .50), BRASS, .004) for s in (1, -1)]+[xform(text('Old Tock', .095, GOLD, .006), T3((0, -.242, .16)))], M @ Matrix.Scale(1.08, 4))
    LOOSE = {'ClockUp': grandfather(T3((-.50, .32, 0))), 'ClockDown': grandfather(T3((1.36, 2.50, .275)) @ RZ(pi/2+.05) @ R3(-pi/2, 4, 'X'))
        +[bx(None, (.05+.03*(k % 3), .035+.02*(k % 2), .006), GLASS, 0, 0, T3((-1.0+.17*k+.05*sin(k*5), 1.98-.10*(k % 3), .034)) @ RZ(k*1.9)) for k in range(7)]}      # and a few bits of its glass
    # the workbench on the right: a vise, a clockwork taken apart, and tools on a board
    WB = T3((W-.46, .15, 0)) @ RZ(-pi/2); F += bench_top(WB, 2.5, .80, .92)+put([bx((-.95, -.30, 1.00), (.20, .16, .16), IRON, .01), bx((-.95, -.44, 1.03), (.20, .05, .14), IRON, .01), cyl((-.95, -.50, 1.00), .016, .22, BRASS, 'Y', 8), cyl((-.95, -.60, 1.00), .010, .20, BRASS, 'X', 6)]
        +put(gear(.24, YEL, 14, .05), T3((-.42, .02, .925)) @ R3(-pi/2, 4, 'X'))+put(gear(.15, RED, 10, .05), T3((-.02, -.14, .925)) @ R3(-pi/2, 4, 'X'))+put(gear(.10, BLUE, 9, .05), T3((.20, .06, .925)) @ R3(-pi/2, 4, 'X'))+put(at(alarm(RED), 0, 0, 0)+tag(.24, .12), T3((.62, .06, .92)) @ RZ(.2))+[turned([(.07, 0), (.075, .16), (.065, .16), (.06, .02), (1e-4, .02)], GREEN, (1.02, .12, .92), 'Z', 14)]+[cyl((1.02+.03*cos(k*2.1), .12+.03*sin(k*2.1), 1.10), .010, .24, (OAK, PINE, BRASS)[k], 'Z', 6) for k in range(3)]+[bx((.98, -.22, .935), (.30, .20, .03), BLUEP)], WB)
    F += stool(W-1.25, .15, RED)
    t_ = [bx((0, -.02, 1.92), (2.2, .04, 1.10), OAK, .008), bx((0, -.03, 2.48), (2.30, .07, .05), WALNUT), bx((0, -.03, 1.36), (2.30, .07, .05), WALNUT)]
    for k, (l, m) in enumerate(((.34, RED), (.28, BLUE), (.38, GREEN), (.24, YEL))): t_ += [bx((-.95+.17*k, -.07, 2.30), (.045, .045, .16), m, .008), bx((-.95+.17*k, -.07, 2.22-l/2), (.018, .018, l), IRON)]
    t_ += [bx((-.12, -.07, 2.08), (.04, .04, .44), OAK, .006), bx((-.12, -.075, 2.32), (.24, .07, .09), IRON, .008)]+at(gear(.20, GREEN, 12, .04), .32, -.045, 2.12)+at(gear(.13, RED, 10, .04), .62, -.045, 2.28)+at(gear(.10, BRASS, 9, .04), .60, -.045, 1.92)+at(round_clock(.12, YEL), .92, -.04, 2.16)+[p_ for x in (-.80, -.42) for p_ in (bx(None, (.03, .03, .34), IRON, 0, 0, T3((x-.03, -.07, 1.62)) @ R3(.16, 4, 'Y')), bx(None, (.03, .03, .34), IRON, 0, 0, T3((x+.03, -.07, 1.62)) @ R3(-.16, 4, 'Y')), cyl((x, -.075, 1.66), .025, .05, BRASS, 'Y', 8))]
    on('Right', -.15, 0, t_)
    # by the front window a spare dial for the tower, as tall as he is, with its hands beside it
    F += put([cyl((0, 0, 0), .86, .09, RED, 'Y', 40), cyl((0, -.05, 0), .78, .03, PAPER, 'Y', 40)]+[bx(None, (.05, .012, .15), BLUE, 0, 0, turn(k/12) @ T3((0, -.068, .64))) for k in range(12)]+[cyl((0, -.06, 0), .06, .04, GOLD, 'Y', 14)], T3((3.25, -2.72, .90)) @ RZ(pi-.45) @ R3(-.20, 4, 'X'))
    F += [bx(None, (.10, .04, 1.30), GOLD, .01, 0, T3((2.18, -D+.16, .66)) @ R3(-.10, 4, 'Y')), bx(None, (.15, .04, .95), GOLD, .01, 0, T3((1.98, -D+.14, .50)) @ R3(.06, 4, 'Y'))]
    # somewhere to sit while you wait, with a bill on the wall and a small table
    F += settee(T3((-W+.50, -1.95, 0)) @ RZ(pi/2), CN)+put([turned([(1e-4, .50), (.30, .50), (.32, .53), (.30, .56), (1e-4, .56)], OAK, (0, 0, 0), 'Z', 22), turned([(.18, 0), (.06, .05), (.045, .25), (.10, .50)], WALNUT, (0, 0, 0), 'Z', 12)]+at(house_(YEL, GREEN), 0, 0, .56), T3((-3.55, -.72, 0)))
    on('Front', -1.55, 1.75, [bx((0, -.02, 0), (.62, .03, .80), PAPER), bx((0, -.03, .415), (.68, .05, .04), WALNUT), bx((0, -.03, -.415), (.68, .05, .04), WALNUT), xform(text('Repairs', .13, RED, .006), T3((0, -.040, .27)))]+at(round_clock(.10, RED), 0, -.03, .02)+[xform(text('while you', .085, INK, .004), T3((0, -.040, -.20))), xform(text('wait and wait', .085, INK, .004), T3((0, -.040, -.31)))])
    # over your head: the works of something very large
    c += lid(CREAM, None, (-2.8, -1.0, 1.0, 2.8), OAK)+[p_ for x, y, r, m, n in ((.10, .55, .62, YEL, 16), (.92, -.12, .40, RED, 12), (-.62, -.10, .36, BLUE, 11), (.42, -.86, .34, GREEN, 10)) for p_ in put(gear(r, m, n, .07), T3((x, y, H-.36)) @ R3(pi/2, 4, 'X'))+[cyl((x, y, H-.17), .035, .34, BRASS, 'Z', 10)]]+hanging(-2.35, -.35, 2.72, RED)+hanging(2.45, -.75, 2.72, RED)
    f += boards_((OAK, WALNUT, OAK), 17)+mat_(CR, -2.80)+mat_(CN, 2.80)+rug_star(.0, .0, 1.5, 3.2, CR, CN)+[star_(0, 0, .52, .5, 12, CG, .030), star_(0, 0, .44, .48, 12, CC, .034)]
    LIGHTS = ((-2.35, -.35, 2.42), (2.45, -.75, 2.42), (0, 1.9, 3.0)); CAMS = (('desk', (-1.2, -2.2, 2.0), (-2.5, 1.6, 1.4)), ('bench', (-1.6, -1.2, 2.2), (3.6, .9, 1.2)), ('door', (-1.6, 2.2, 2.2), (2.4, -3.0, 1.0)))
