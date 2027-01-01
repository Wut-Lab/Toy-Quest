# The rat soldiers' hideout, in a hollow past the roadblock on the Mountain Pass: an old toy airship that came down here, patched up with quilts. Its cabin broke off and is their house now.
# Run by mountain_pass.py (same helpers, same kit). Where everything stands: mountain_shape.py (HULL, HUT, BOWL) and layout.py. The airship lies along Y with its nose towards -Y; the tear is on its -X side.
CLOTH = [mat('ShipCream', (.78, .66, .44), 0, .62), mat('ShipTeal', (.045, .22, .24), 0, .55)]; LINING = mat('ShipLining', (.16, .095, .050), 0, .95); RIB = wood('ShipRib', (.50, .29, .13), .5, .5, .15); ROPE = mat('ShipRope', (.46, .33, .18), 0, .95); SACK = mat('ShipSack', (.42, .31, .19), 0, .95)
QUILT = [mat('Quilt%d' % i, c, 0, .9) for i, c in enumerate(((.48, .050, .040), (.80, .52, .14), (.12, .24, .42), (.34, .42, .15), (.72, .62, .50), (.50, .20, .26)))]; PLANS = mat('ShipPlans', (.055, .15, .36), 0, .8)
HL_, HR = 8.3, 2.75                                        # half its length, and how thick it is
def girth(y): s = y/HL_; return HR*(max(0, 1-abs(s)**2.4)**.5 if s < 0 else max(0, 1-s**1.75)**.85)
def skin(y, a, e=0): r = girth(y)+e; return Vector((r*cos(a), y, r*math.sin(a)))
TEAR = (radians(141), radians(226), -3.9, 1.0)              # where its side is torn open: from angle to angle (180 = -X, 270 = below), and along it
def torn(y, a): return TEAR[0] < a < TEAR[1] and TEAR[2]+.55*math.sin(a*9) < y < TEAR[3]+.50*math.sin(a*11+2)
def shell(e, mats, hole=True, flip=False, na=48, ny=44):
    bm = bmesh.new(); ys = [-HL_+2*HL_*(.5-.5*cos(pi*j/ny)) for j in range(ny+1)]; g = [[bm.verts.new(skin(y, 2*pi*i/na, e if 0 < j < ny else 0)) for i in range(na)] for j, y in enumerate(ys)]
    for j in range(ny):
        for i in range(na):
            if hole and torn((ys[j]+ys[j+1])/2, 2*pi*(i+.5)/na): continue
            try: f = bm.faces.new((g[j][i], g[j+1][i], g[j+1][(i+1) % na], g[j][(i+1) % na])[::-1 if flip else 1])
            except ValueError: continue
            f.smooth = True; f.material_index = (i//3) % 2 if len(mats) > 1 else 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); o = obj('shell', bm, mats[0], 60); [o.data.materials.append(m) for m in mats[1:]]
    out = sum(p.normal.dot(Vector((p.center.x, 0, p.center.z))) for p in o.data.polygons); (out < 0) != flip and o.data.flip_normals(); return o
def lay(y, a, w_, h_, m, e=.035, tilt=0, n=4, hang=None):    # a piece of cloth on the hull: its middle, how long and how high; hang = lets it fall straight down below this angle
    bm = bmesh.new(); r = max(.5, girth(y)); g = []
    for j in range(n+1):
        row = []
        for i in range(n+1): u, v = (i/n-.5)*w_, (j/n-.5)*h_; u, v = u*cos(tilt)-v*math.sin(tilt), u*math.sin(tilt)+v*cos(tilt); row.append(bm.verts.new(skin(y+u, a+v/r, e+.012*math.sin(u*9+v*7))))
        g.append(row)
    for j in range(n):
        for i in range(n): bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i])).smooth = True
    o = obj('patch', bm, m, 60); c = skin(y, a); d = Vector((c.x, 0, c.z)); sum(p.normal.dot(d) for p in o.data.polygons) < 0 and o.data.flip_normals(); return uv(o, 'Y')
def patch(y, a, w_, h_, k, tilt=0):                        # a patch with big stitches round its edge
    out = [lay(y, a, w_, h_, QUILT[k % 6], .035, tilt)]; r = girth(y)
    for s in (1, -1):
        for q in range(4):
            for u, v, du, dv in (((q-1.5)/4*w_, s*h_/2, 0, .07), (s*w_/2, (q-1.5)/4*h_, .07, 0)):
                e = [skin(y+(u+t*du)*cos(tilt)-(v+t*dv)*math.sin(tilt), a+((u+t*du)*math.sin(tilt)+(v+t*dv)*cos(tilt))/r, .052) for t in (1, -1)]; out.append(bar(*e, .026, .018, IVORY))
    return out
def hoop(y, m, rr, e=0, a0=0, a1=2*pi, n=40): return tube([tuple(skin(y, a0+(a1-a0)*k/n, e)) for k in range(n+1)], lambda t: rr, m, 7)
def lantern(x, y, z): return [bx((x, y, z-.13), (.20, .20, .05), IRON, .006), cyl((x, y, z), .078, .20, GLOW, 'Z', 12), bx((x, y, z+.12), (.22, .22, .045), IRON, .006), cyl((x, y, z+.17), .045, .07, IRON, 'Z', 10)]+[bx((x+a*.082, y+b*.082, z), (.018, .018, .21), IRON) for a in (1, -1) for b in (1, -1)]
def heap(x, y, a, b, h): return suv(xform(sphere((0, 0, 0), 1, SNOW, 1, 18), T3((x, y, -.12)) @ Matrix.Diagonal((a, b, h, 1))), 2.2)
def hull():
    root = empty('airship'); r = random.Random(7); g = [shell(0, CLOTH), shell(-.07, [LINING], True, True)]
    g += [hoop(y, BRASS, .050, .01) for y in (-7.1, -5.3, 2.2, 4.3, 6.3)]+[hoop(y, RIB, .070, -.09, TEAR[0]-.15, TEAR[1]+.15, 16) for y in (-3.1, -1.9, -.7, .45)]       # brass bands, and bare ribs where it is torn
    for k in range(5): a = TEAR[0]+(TEAR[1]-TEAR[0])*(k+.5)/5; k != 2 and g.append(tube([tuple(skin(TEAR[2]-.6+(TEAR[3]-TEAR[2]+1.2)*t/8, a, -.13)) for t in range(9)], lambda t: .045, RIB, 6))
    for k in range(6): y = TEAR[2]+.5+k*.78; g.append(lay(y, TEAR[0]+.02+.05*(k % 2), .46, .55, CLOTH[k % 2], .07+.03*(k % 3), r.uniform(-.5, .5), 3))      # rags along the edge
    # inside: a floor, a hammock, crates, a stool with a lantern and a big pile of cheese
    g += [bx((-.05, -3.9+.50*k, -1.62), (3.9, .47, .07), (PLANK, PLANK2)[k % 2], .008) for k in range(11)]
    for k, m in enumerate((QUILT[0], QUILT[1], QUILT[2], QUILT[3])):                                    # the hammock, a strip of every colour
        bm = bmesh.new(); q = [[bm.verts.new((.30+.24*k+.24*i, -3.3+2.7*t/10, -.15-.62*(1-(t/5-1)**2)-.10*math.sin(pi*(k+i)/4))) for t in range(11)] for i in (0, 1)]
        for t in range(10): bm.faces.new((q[0][t], q[0][t+1], q[1][t+1], q[1][t])).smooth = True
        o = obj('hm', bm, m, 60); o2 = o.copy(); o2.data = o.data.copy(); o2.data.flip_normals(); S.collection.objects.link(o2); g += [o, o2]
    for y, s in ((-3.3, -1), (-.6, 1)): g += [bar((.30+.96*t, y, -.15), (.78, y+s*.55, .55), .025, .025, ROPE) for t in (0, .5, 1)]
    def crate(x, y, z, s, t=0): M = T3((x, y, z)) @ RZ(t); return [bx(None, (s, s, s), PLANK, .012, 0, M @ T3((0, 0, s/2)))]+[bx(None, (s+.03, .07, .03+s), PLANK2, .006, 0, M @ T3((0, q*s*.42, s/2))) for q in (1, -1)]+[bx(None, (.07, s+.03, .03+s), PLANK2, .006, 0, M @ T3((q*s*.42, 0, s/2))) for q in (1, -1)]
    g += crate(.9, .75, -1.58, .72, .2)+crate(.2, .95, -1.58, .55, -.3)+crate(.85, .78, -.86, .45, .6)+crate(-1.05, -3.35, -1.58, .55, .1)+[x for x in lantern(-1.05, -3.35, -.88)]+lantern(.15, .9, -.88)
    for k, (x, y, z, s) in enumerate(((-.55, -.15, -1.56, .42), (-.25, .25, -1.56, .36), (-.48, .0, -1.28, .34))): c_ = prism([(0, 0), (s, .10*s), (s, .62*s), (0, .62*s)], -s*.38, s*.38, QUILT[1], .02); g.append(xform(c_, T3((x-.1, y, z)) @ RZ(k*1.3+.4)))      # cheese
    # patches, and a quilt pulled over the top of the tear
    for y, a, w_, h_, k, t in ((-5.0, 150, 1.25, 1.05, 0, .2), (-5.9, 185, .85, .95, 2, -.3), (1.9, 205, 1.05, 1.15, 3, .15), (6.6, 150, .62, .60, 5, .3), (3.3, 118, 1.3, 1.0, 1, -.15), (-1.8, 62, 1.3, 1.3, 2, .2), (5.3, 205, .9, .8, 0, -.25), (-6.6, 120, .8, .8, 4, .4)): g += patch(y, radians(a), w_, h_, k, t)
    for i in range(5):
        for j in range(4): g.append(lay(-3.75+.56*i, TEAR[0]-.16+.235*j-.03*(i % 2), .57, .56, QUILT[(i*2+j*3) % 6], .10+.02*(j % 2), 0, 3))
    # its name
    for o in [text('BIG  CHEESE', .66, QUILT[0], .010)]:
        for v in o.data.vertices: x, z = (o.matrix_basis @ v.co).x, (o.matrix_basis @ v.co).z; v.co = skin(4.05-x*.80, radians(166)-z/2.3, .045)
        o.matrix_basis = Matrix(); o.data.update(); sum(p.normal.x for p in o.data.polygons) > 0 and o.data.flip_normals(); g.append(o)
    # the tail: three fins that held and one that didn't, and a propeller with a bent blade
    fin = [(5.0, 1.45), (7.9, .25), (9.0, .75), (8.9, 2.65), (7.5, 2.75)]
    def fin_(M, m): a = xform(pr(fin, -.055, .055, m, .02), M); return [a]+[xform(bar((0, p[0], p[1]), (0, q[0], q[1]), .13, .10, BRASS), M) for p, q in zip(fin[2:], fin[3:]+[fin[0]])]
    for a, m in ((0, CLOTH[1]), (pi/2, QUILT[0]), (-pi/2, CLOTH[1])): g += fin_(R3(a, 4, 'Y'), m)
    g += [xform(cyl((0, 8.25, 0), .26, .55, BRASS, 'Y', 20), Matrix()), xform(sphere((0, 8.72, 0), .24, QUILT[0], 1, 14), Matrix())]
    for k in range(3): M = R3(2*pi*k/3+.5, 4, 'Y') @ T3((0, 8.55, .22)) @ (R3(.75, 4, 'X') if k == 1 else Matrix()) @ RZ(.45); g.append(xform(prism([(-.10, 0), (.10, 0), (.24, .75), (.20, 1.35), (0, 1.55), (-.20, 1.35), (-.24, .75)], -.03, .03, PLANK, .01), M))
    # the key that winds it up, on its back
    K = T3((0, 2.9, girth(2.9)-.05)) @ R3(.16, 4, 'X'); g += put([cyl((0, 0, .06), .36, .14, BRASS, 'Z', 24), cyl((0, 0, .55), .10, 1.0, BRASS, 'Z', 14)]+[xform(tube([(s*(.48+.40*cos(t)), 0, 1.28+.36*math.sin(t)) for t in [2*pi*q/20 for q in range(21)]], lambda t: .095, BRASS, 9), Matrix()) for s in (1, -1)]+[bx((0, 0, 1.22), (.30, .16, .42), BRASS, .02)], K)
    # snow on its back
    bm = bmesh.new(); q = []; n = 46
    for j in range(n+1):
        y = -7.4+13.4*j/n; l, h = 1.95+.28*math.sin(y*1.9)+.14*math.sin(y*4.3), 1.02+.16*math.sin(y*1.3+1)+.07*math.sin(y*5.1); f = min(1, (7.4-abs(y+.7))/1.0) if abs(y+.7) < 7.4 else 0; m_ = (l+h)/2
        q.append([bm.verts.new(skin(y, m_+(a-.5)*(l-h)*max(.05, f**.5), .20*math.sqrt(max(0, 1-(2*a-1)**2))*f*(1+.2*math.sin(y*3+a*5))-.01)) for a in [i/10 for i in range(11)]])
    for a, b in zip(q, q[1:]):
        for i in range(10): bm.faces.new((a[i], a[i+1], b[i+1], b[i])).smooth = True
    o = obj('snow', bm, SNOW, 180); sum(p.normal.z for p in o.data.polygons) < 0 and o.data.flip_normals(); g.append(suv(o, 2.2))
    M = T3((0, 0, 2.28)) @ R3(.085, 4, 'X') @ R3(.05, 4, 'Y')                                            # nose down, tail up, leaning over a little
    g = [xform(o, M) for o in g]; part('ShipHull', g, root)
    # on the ground: the snow it pushed up, the fin that came off, a ladder, and ropes that hold it
    G = [heap(*q) for q in ((-1.7, -6.6, 1.5, 1.3, 1.5), (.4, -7.9, 2.4, 1.2, 2.0), (-2.2, -5.0, .9, 1.0, .75), (-2.0, 2.3, .7, 1.1, .50), (-1.5, 4.0, 1.0, 1.3, .55), (1.6, 3.0, 1.2, 2.4, .9), (.3, 5.8, 1.1, 1.2, .5))]
    G += fin_(T3((-2.35, 10.9, .12)) @ RZ(.35) @ R3(-pi/2+.13, 4, 'Y') @ T3((0, -7.4, -1.5)), CLOTH[1])
    for y, e in ((3.1, 4.0), (-5.6, -5.9)): a = M @ skin(y, 2.2, .05); b = Vector((-3.45, e, .10)); G += [tube([tuple(a.lerp(b, t)-Vector((0, 0, .25*math.sin(pi*t)))) for t in (0, .2, .4, .6, .8, 1)], lambda t: .028, ROPE, 6)]+log(b-Vector((-.05, 0, .25)), b+Vector((-.08, 0, .22)), .05, LOGD, 7)
    A, B = Vector((-3.35, 1.85, -.02)), M @ skin(1.75, 2.25, .10)
    for s in (.24, -.24): G.append(bar(A+Vector((0, s, 0)), B+Vector((0, s, .25)), .07, .07, PLANK))
    for k in range(9): p = A.lerp(B, (k+.7)/9.5); G.append(cyl(tuple(p), .028, .54, PLANK2, 'Y', 8))
    part('ShipGround', G, root); return root
TIN, RUST = mat('HutTin', (.36, .40, .42), .55, .50), mat('HutRust', (.34, .135, .050), .25, .80); SHINY = mat('HutChimney', (.50, .52, .54), .75, .38); STRAW = mat('HutBoard', (.62, .44, .22), 0, .75)
def hut():                                                 # the cabin that used to hang below it, and what they built on to it since, out of whatever lay about. Fronts face -Y, the door is in the middle of x = 0
    root = empty('ship_hut'); g = []; W, D, H = 2.25, 1.20, 2.30; DW, DH = .56, 1.86; r = random.Random(11)
    odd = [CLOTH[1], PINEG, CLOTH[1], PLANK, PLANK2, STRAW, QUILT[0], CLOTH[0], QUILT[2], PLANK, TIN]
    def nails(M, pts): return [xform(cyl(p, .020, .03, IRON, 'Y', 6), M) for p in pts]
    def boards(M, w_, top, door=False, kinds=odd, low=.05):    # a wall of boards that were never meant for each other; w_ wide, its front at y = 0
        out = []; x = 0; last = None
        while x < w_-.05:
            b = min(r.uniform(.17, .36), w_-x); b = w_-x if w_-x-b < .12 else b; m = r.choice([k for k in kinds if k is not last]); last = m; c = x+b/2; t = top(c) if callable(top) else top
            z0 = DH+.06 if door and abs(c-w_/2) < DW+.10 else low+r.uniform(0, .07); z1 = t-r.uniform(0, .05)
            out.append(bx(None, (b+.012, .07, z1-z0), m, .010, 0, M @ T3((c, -r.uniform(0, .035), (z0+z1)/2)) @ R3(r.uniform(-.014, .014), 4, 'Y'))); x += b
        return out
    def scrap(M, w_, h_, m, tilt=0, e=.055): N = M @ R3(tilt, 4, 'Y'); return [bx(None, (w_, .035, h_), m, .008, 0, N @ T3((0, -e, 0)))]+nails(N, [(a*(w_/2-.05), -e-.02, b*(h_/2-.05)) for a in (1, -1) for b in (1, -1)])
    def quilt(M, n, m_, s=.20, e=.05, k=0): return [bx(None, (s+.006, .022, s+.006), QUILT[(i*2+j*3+k) % 6], .004, 0, M @ T3(((i-(n-1)/2)*s, -e-.004*((i+j) % 2), (j-(m_-1)/2)*s))) for i in range(n) for j in range(m_)]+[bx(None, (.020, .016, .075), IVORY, 0, 0, M @ T3((a*n*s/2, -e-.016, (j-(m_-1)/2)*s)) @ R3(pi/2, 4, 'Y')) for a in (1, -1) for j in range(m_)]+[bx(None, (.020, .016, .075), IVORY, 0, 0, M @ T3(((i-(n-1)/2)*s, -e-.016, a*m_*s/2))) for a in (1, -1) for i in range(n)]
    def wavy(M, w_, h_, m): n = max(3, round(w_/.11)); return [bx(None, (w_, .02, h_), m, 0, 0, M)]+[xform(cyl((0, 0, 0), .035, h_, m, 'Z', 7), M @ T3(((k+.5)*w_/n-w_/2, -.012, 0))) for k in range(n)]      # a sheet of corrugated tin
    def port(M, R=.33): return put([turned([(R*.80, -.02), (R*1.18, -.02), (R*1.18, .05), (R*1.0, .09), (R*.80, .05), (R*.80, -.02)], BRASS, (0, 0, 0), 'Y', 24), cyl((0, -.02, 0), R*.86, .02, GLOW, 'Y', 24), bx((0, -.045, 0), (2*R*.84, .03, .035), BRASS), bx((0, -.045, 0), (.035, .03, 2*R*.84), BRASS)]+[cyl((R*1.09*cos(a), -.07, R*1.09*math.sin(a)), .022, .05, IRON, 'Y', 7) for a in [2*pi*k/8 for k in range(8)]], M)
    def pane(M, w_, h_, m): return put([bx((0, -.02, 0), (w_, .02, h_), GLOW)]+[bx((a*w_/2, -.045, 0), (.09, .09, h_+.12), m, .01) for a in (1, -1)]+[bx((0, -.050, a*h_/2), (w_+.14, .10, .09), m, .01) for a in (1, -1)]+[bx((0, -.035, 0), (.035, .03, h_), m), bx((0, -.035, .04), (w_, .03, .035), m)], M)
    F = lambda x, y, z=0: T3((x, y, z))
    # ---- the old cabin in the middle
    g += [bx((0, 0, H/2), (2*W-.10, 2*D-.14, H-.1), UMBER2), bx((0, -D+.07, DH/2), (2*DW+.1, .03, DH), HOLE)]
    g += boards(F(-W, -D), 2*W, H, True)+boards(F(W, D) @ RZ(pi), 2*W, H)+boards(F(W, -D) @ RZ(pi/2), 2*D, H)+boards(F(-W, D) @ RZ(-pi/2), 2*D, H)
    g += [bx((a*W, b*D, H/2), (.17, .17, H+.06), (CREAM, PLANK2)[a*b > 0], .015) for a in (1, -1) for b in (1, -1)]+[bx((s*(DW+.05), -D-.05, DH/2), (.13, .20, DH), (CREAM, QUILT[0])[s > 0], .012) for s in (1, -1)]+[bx(None, (2*DW+.42, .20, .13), PLANK, .012, 0, F(.03, -D-.06, DH+.05) @ R3(.035, 4, 'Y'))]
    g += port(F(-1.42, -D-.07, 1.38), .35)+pane(F(1.40, -D-.05, 1.36) @ R3(-.07, 4, 'Y'), .62, .66, STRAW)
    g += scrap(F(-1.55, -D-.02, .55), .95, .22, STRAW, .22)+scrap(F(-1.30, -D-.02, .42), .80, .20, PLANK2, -.16, .085)+wavy(F(1.45, -D-.07, .56) @ R3(.05, 4, 'Y'), .92, .62, TIN)+quilt(F(.98, -D-.03, 2.0) @ R3(.10, 4, 'Y'), 3, 2, .17, k=1)
    # a propeller blade over the door, and an awning made of the airship's skin
    g.append(xform(prism([(-.62, -.02), (-.15, -.12), (.55, -.15), (.72, 0), (.55, .13), (-.15, .10), (-.62, .04)], -.03, .03, PLANK, .01), F(0, -D-.18, DH+.30) @ R3(-.09, 4, 'Y')))
    # ---- the roof: no two pieces alike, over the whole of it
    A = radians(25); RT = H+(D+.10)*math.tan(A); g += [pr([(-D-.02, H-.06), (D+.02, H-.06), (0, RT-.02)], *sorted((s*(W-.06), s*(W+.05))), (PLANK, CLOTH[1])[s > 0], .01) for s in (1, -1)]; L_ = (D+.42)/cos(A)
    for s in (1, -1):
        M = F(0, 0, RT+.02) @ RZ(0 if s > 0 else pi) @ R3(A, 4, 'X'); g.append(bx(None, (2*W+.40, L_, .05), PLANK2, .01, 0, M @ T3((0, -L_/2, 0))))
        for j, y in enumerate((.82, .50, .18)):
            x = -W-.24
            while x < W+.10:
                b = min(r.uniform(.45, .95), W+.26-x); k = r.choice((QUILT[0], QUILT[0], CLOTH[1], TIN, STRAW, PLANK, RUST, CLOTH[0])); N = M @ T3((x+b/2, -L_*y, .05+.022*(2-j)+r.uniform(0, .02))) @ RZ(r.uniform(-.06, .06)) @ R3(-.03, 4, 'X')
                if k in (TIN, RUST): g += wavy(N @ R3(-pi/2, 4, 'X') @ T3((0, 0, 0)), b+.05, L_*.37, k)
                else: g.append(bx(None, (b+.05, L_*.37, .035), k, .008, 0, N))
                x += b-.03
        g += [snowy(M @ T3((-1.15, -L_*.28, .12)), 1.9, L_*.50, .12, 8+s, .22), snowy(M @ T3((1.35, -L_*.36, .12)), 1.1, L_*.42, .11, 10+s, .20)]
    Q = F(.35, 0, RT+.02) @ R3(A, 4, 'X') @ T3((0, -L_*.60, .145)) @ R3(-pi/2, 4, 'X') @ R3(.12, 4, 'Y'); g += quilt(Q, 4, 3, .22, 0, 2)      # a quilt over the worst hole
    for x, l, t in ((-1.75, .75, .22), (1.95, .95, -.12)): g += log((x, .25, RT-.15), (x+t*l, .20, RT+l), .060, RIB, 8)+[bar((x+t*l*.9, .20, RT+l*.9), (x+t*l+.30, .12, RT+l*.35), .024, .024, ROPE)]
    # two stovepipes, one of them too long
    for X, Y, l, k in ((1.05, .55, 1.0, .5), (-.55, .60, .55, -.35)): z = H+.25; g += [cyl((X, Y, z+l/2), .13, l+.3, (IRON, RUST)[k < 0], 'Z', 14), cyl((X, Y, z+l*.55), .165, .07, BRASS, 'Z', 14), xform(cyl((0, 0, .18), .13, .40, IRON, 'Z', 14), F(X, Y, z+l+.10) @ R3(k, 4, 'Y')), xform(turned([(1e-4, .18), (.25, 0), (.23, -.01), (1e-4, .14)], IRON, (0, 0, 0), 'Z', 14), F(X+k*.44, Y, z+l+.52) @ R3(k, 4, 'Y'))]
    # the big chimney: tin, and bent wherever it met something in its way
    P = [Vector(p) for p in ((3.05, .35, 1.75), (3.05, .35, 2.75), (3.52, .30, 3.20), (3.42, .30, 3.85), (2.98, .32, 4.22), (3.04, .32, 4.78))]
    for a, b in zip(P, P[1:]): c = b-a; g.append(xform(cyl((0, 0, 0), .185, c.length+.06, SHINY, 'Z', 16), T3((a+b)/2) @ c.to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    for p in P[1:-1]: g.append(sphere(tuple(p), .205, SHINY, 1, 12))
    for p, q, t, m in ((P[0], P[1], .35, RUST), (P[0], P[1], .78, SHINY), (P[2], P[3], .5, RUST), (P[4], P[5], .45, SHINY)): c = q-p; g.append(xform(cyl((0, 0, 0), .215, .075, m, 'Z', 16), T3(p.lerp(q, t)) @ c.to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    T = T3(P[-1]) @ R3(.16, 4, 'Y'); g += [xform(bar((0, .15*a, .0), (0, .15*a, .26), .03, .03, IRON), T) for a in (1, -1)]+[xform(turned([(1e-4, .48), (.36, .22), (.34, .20), (1e-4, .42)], SHINY, (0, 0, 0), 'Z', 16), T)]+[bar(tuple(P[2]+Vector((-.1, 0, .2))), (2.2, .30, RT-.15), .035, .035, IRON)]      # its hat, and a stay to the roof
    # ---- on the left as you look at it: a lean-to of crates and tin under a piece of the airship's skin
    LX, LD, h1, h0 = -3.55, 1.05, 2.12, 1.72; top = lambda c: h0+(h1-h0)*c/(-W-LX)
    g += [pr([(-LD+.08, .05), (.95, .05), (.95, h0-.06), (-LD+.08, h0-.06)], LX+.06, -W, UMBER2)]+boards(F(LX, -LD), -W-LX, top, kinds=[PLANK, PLANK2, STRAW, PLANK, QUILT[0]])+boards(F(LX, 1.0) @ RZ(-pi/2), 2.05, h0, kinds=[STRAW, PLANK2, CLOTH[1], PLANK])
    g += port(F(-2.90, -LD-.06, 1.22), .25)+wavy(F(LX-.04, -.10, .62) @ RZ(-pi/2) @ R3(.06, 4, 'Y'), 1.05, .95, RUST)+scrap(F(-2.88, -LD-.02, .42), 1.15, .24, CLOTH[1], -.06)+[bx((LX, b, h0/2), (.13, .13, h0), LOGD, .012) for b in (-LD, 1.0)]
    N = F((LX-W)/2-.02, -.06, (h0+h1)/2+.05) @ R3(-math.atan2(h1-h0, -W-LX), 4, 'Y'); n = 7
    g += [bx(None, ((-W-LX)+.42, 2.62/n+.01, .05), CLOTH[k % 2], .008, 0, N @ T3((-.10, -1.31+2.62*(k+.5)/n, .02*((k*3) % 2)))) for k in range(n)]+[snowy(N @ T3((-.15, .45, .05)), 1.15, 1.3, .12, 21, .2)]+log(N @ Vector((-.45, -1.15, .09)), N @ Vector((-.30, 1.1, .09)), .05, LOGD, 7)
    # ---- on the right: a bigger one, half shed, half tent, with a quilt for a wall and a fin for a roof
    RX, RD, k1, k0 = 4.15, 1.15, 2.22, 1.60; top = lambda c: k1-(k1-k0)*c/(RX-W)
    g += [pr([(-RD+.08, .05), (1.05, .05), (1.05, k0-.06), (-RD+.08, k0-.06)], W, RX-.06, UMBER2)]+boards(F(W, -RD), RX-W, top, kinds=[TIN, STRAW, PINEG, PLANK, QUILT[2], PLANK2])+boards(F(RX, -RD) @ RZ(pi/2), 2.25, k0, kinds=[PLANK, CLOTH[0], PLANK2, RUST])
    g += quilt(F(3.62, -RD-.03, .78) @ R3(-.05, 4, 'Y'), 4, 5, .215, .05, 3)+pane(F(2.78, -RD-.05, 1.22) @ R3(.06, 4, 'Y'), .44, .50, QUILT[0])+scrap(F(2.80, -RD-.02, .50), .82, .26, TIN, .13)+[bx((RX, b, k0/2), (.13, .13, k0), LOGD, .012) for b in (-RD, 1.08)]
    N = F((RX+W)/2, -.04, (k0+k1)/2+.06) @ R3(math.atan2(k1-k0, RX-W), 4, 'Y'); g += wavy(N @ T3((-.42, 0, 0)) @ RZ(pi/2) @ R3(-pi/2, 4, 'X'), 2.75, 1.15, RUST)+[bx(None, (1.25, 1.42, .045), STRAW, .01, 0, N @ T3((.42, .62, .05)) @ RZ(.05)), bx(None, (1.20, 1.35, .045), CLOTH[1], .01, 0, N @ T3((.45, -.72, .075)) @ RZ(-.06))]+[bar(N @ Vector((a, b, .09)), N @ Vector((c, d, .09)), .11, .05, BRASS) for a, b, c, d in ((-.14, -1.36, 1.0, -1.44), (1.0, -1.44, 1.08, -.12))]
    g += [snowy(N @ T3((.30, .70, .07)), 1.1, 1.2, .12, 22, .2)]+[xform(sphere((0, 0, 0), 1, ROCK, 1, 9), N @ T3((a, b, .16)) @ Matrix.Diagonal((.16, .13, .10, 1))) for a, b in ((-.55, -1.05), (.35, -.95), (-.50, .10))]      # stones, so that it stays on
    g += log((RX+.55, -.55, -.05), (RX+.03, -.55, k0-.15), .06, LOGD, 8)                                       # and something to hold it up
    # sacks of sand against the cold, a step, a lantern, and a crate for a bench
    for a, n in ((-DW-.45, 8), (DW+.45, 3)):
        for k in range(n):
            x = a+(-1 if a < 0 else 1)*.36*k; y = (-D if abs(x) < W else -LD)-.22-.03*(k % 2); g.append(xform(sphere((0, 0, 0), 1, SACK, 1, 12), F(x, y, .13) @ RZ(r.uniform(-.2, .2)) @ Matrix.Diagonal((.24, .17, .15, 1))))
            if k in (1, 2, 5): g.append(xform(sphere((0, 0, 0), 1, SACK, 1, 12), F(x+.18, y+.02, .36) @ Matrix.Diagonal((.24, .16, .14, 1))))
    g += [bx(None, (1.25, .52, .14), STRAW, .02, 0, F(0, -D-.36, .07) @ RZ(.04))]+lantern(-DW-.33, -D-.26, 1.72)+[bar((-DW-.33, -D, 1.98), (-DW-.33, -D-.30, 1.95), .03, .03, IRON)]
    part('HutBody', g, root)
    DARK, PALE = mat('DoorDark', (.020, .055, .17), 0, .55), mat('DoorPale', (.24, .46, .68), 0, .60); q_ = random.Random(4); d = [bx((DW, 0, DH/2), (2*DW-.02, .08, DH-.03), DARK, .012)]      # the door: two blues, as far as either pot of paint went
    for k in range(5):
        z = .04
        while z < DH-.06: h_ = min(q_.uniform(.28, .62), DH-.05-z); h_ = DH-.05-z if DH-.05-z-h_ < .16 else h_; d.append(bx((.115+.222*k, -.045-q_.uniform(0, .008), z+h_/2), (.205, .02, h_-.008), (DARK, PALE)[(len(d)+k) % 2], .006)); z += h_
    d += scrap(T3((.34, -.005, 1.52)) @ R3(.10, 4, 'Y'), .46, .32, PALE)+scrap(T3((.80, -.005, 1.28)) @ R3(-.13, 4, 'Y'), .40, .36, DARK)+scrap(T3((.74, -.005, .34)) @ R3(.07, 4, 'Y'), .52, .28, PALE)+scrap(T3((.27, -.005, .28)) @ R3(-.09, 4, 'Y'), .36, .24, DARK)+scrap(T3((DW, -.012, .74)) @ R3(.06, 4, 'Y'), .88, .24, DARK)
    d += [bx((.03, -.06, z), (.10, .05, .16), IRON, .006) for z in (.34, 1.52)]+[sphere((2*DW-.12, -.115, .98), .045, BRASS, 1, 10)]
    d += [xform(text('GO AWAY', .15, IVORY, .008), T3((DW, -.092, .74)) @ R3(.06, 4, 'Y'))]
    for o in d: o.data.transform(o.matrix_basis); o.matrix_basis = Matrix()
    q = part('HutDoor', d, root); q.location = (-DW, -D-.045, 0); return root
def yard_sign():                                           # painted by somebody who had never painted a sign
    root = empty('hide_sign'); g = log((0, .07, -.1), (.05, .07, 1.60), .065, LOGD, 8); B = T3((0, 0, 1.18)) @ R3(-.09, 4, 'Y'); g += put([bx((0, 0, .17), (1.55, .06, .32), PLANK, .012), bx((.04, 0, -.17), (1.48, .06, .32), PLANK2, .012), snowy(T3((0, 0, .335)), 1.55, .11, .05, 4, .02)], B)
    for z, line in ((.17, 'NOBODY'), (-.17, 'LIVES HERE')):
        r = random.Random(len(line)); n = len(line); st = .205 if n < 8 else .140
        for k, c in enumerate(line): c != ' ' and g.append(xform(text(c, .24 if n < 8 else .20, IVORY, .008), B @ T3(((k-(n-1)/2)*st, -.036, z+r.uniform(-.02, .02))) @ R3(r.uniform(-.13, .13), 4, 'Y')))
    part('HideBoard', g, root); return root
def washing():                                             # 4 m of it, from x = -2 to x = 2
    root = empty('wash_line'); g = [x for s in (1, -1) for x in log((s*2, 0, -.15), (s*2.06, 0, 1.95), .065, LOGD, 8)+[bar((s*2.06-.25, 0, 1.86), (s*2.06+.25, 0, 1.86), .05, .05, LOG)]]; z = lambda x: 1.88-.20*(1-(x/2.05)**2)
    g.append(tube([(x, 0, z(x)) for x in [-2.05+4.1*k/12 for k in range(13)]], lambda t: .014, ROPE, 5))
    def cloth(pts, x, m, t=.03): return [xform(prism(pts, -t/2, t/2, m, .008), T3((x, 0, z(x))) @ R3(.05*math.sin(x*5), 4, 'X'))]+[bx((x+q, 0, z(x)+.02), (.025, .05, .11), PLANK) for q in (pts[0][0]*.7, pts[1][0]*.7)]
    trousers = [(-.20, 0), (.20, 0), (.25, -.62), (.06, -.62), (0, -.22), (-.06, -.62), (-.25, -.62)]; shirt = [(-.20, 0), (.20, 0), (.42, -.16), (.36, -.30), (.21, -.21), (.21, -.60), (-.21, -.60), (-.21, -.21), (-.36, -.30), (-.42, -.16)]; sock = [(-.055, 0), (.055, 0), (.055, -.22), (.19, -.28), (.19, -.36), (-.055, -.36)]
    g += cloth(shirt, -1.35, QUILT[0])+cloth(trousers, -.62, QUILT[2])+cloth(sock, -.12, QUILT[1])+cloth(sock, .22, QUILT[4])+cloth(sock, .54, QUILT[1])+cloth([(-.34, 0), (.34, 0), (.34, -.66), (-.34, -.66)], 1.22, CLOTH[0])
    g += [bx((1.22+.17*(i-1.5), -.022, z(1.22)-.10-.155*j), (.155, .012, .14), QUILT[(i+j*2) % 6]) for i in range(4) for j in range(4)]+[bx((-.50, -.022, z(-.62)-.42), (.12, .012, .11), QUILT[1])]+[bx((-1.35, -.020, z(-1.35)-.14-.13*k), (.41, .012, .045), IVORY) for k in range(4)]
    part('WashCloth', g, root); return root
def model_ship(M, k=0):                                    # one of the little airships they try things out with
    prof = [(1e-4, -.52), (.10, -.48), (.19, -.34), (.235, -.10), (.215, .12), (.14, .34), (.05, .50), (1e-4, .53)]; g = [xform(turned(prof, (QUILT[1], QUILT[0], CLOTH[0])[k % 3], (0, 0, 0), 'Y', 16), Matrix())]+[turned([(.242, y), (.252, y), (.252, y+.03), (.242, y+.03), (.242, y)], BRASS, (0, 0, 0), 'Y', 16) for y in (-.16, .06)]
    g += [xform(prism([(0, .08), (.27, .16), (.27, .30), (0, .28)], -.012, .012, CLOTH[1], 0), R3(2*pi*q/4, 4, 'Y') @ T3((0, .40, 0)) @ R3(0, 4, 'X')) for q in range(4) if (q+k) % 5]
    g += [bx((0, -.02, -.33), (.14, .30, .10), PLANK, .02)]+[bar((a*.05, y, -.20), (a*.05, y, -.30), .015, .015, RIB) for a in (1, -1) for y in (-.12, .08)]; return put(g, M)
def crashed(): root = empty('test_model'); part('TestShip', model_ship(T3((0, 0, .30)) @ R3(.95, 4, 'X') @ R3(.4, 4, 'Y'), 1)+[heap(0, -.28, .42, .36, .26)], root); return root
def bench_():                                              # where they work: a door on two barrels, plans of a much smaller airship, and one that is nearly done
    root = empty('hide_bench'); g = []
    for s in (1, -1): g += [turned([(1e-4, 0), (.27, 0), (.33, .22), (.34, .38), (.33, .54), (.27, .76), (1e-4, .76)], PLANK2, (s*.80, 0, 0), 'Z', 18)]+[turned([(.322, z), (.345, z), (.345, z+.05), (.322, z+.05), (.322, z)], IRON, (s*.80, 0, 0), 'Z', 18) for z in (.17, .53)]
    g += [bx((0, .36-.24*k, .80), (2.5, .225, .07), (PLANK, PLANK2)[k % 2], .01) for k in range(4)]; M = T3((-.55, -.02, .838)) @ RZ(.12)
    g += put([bx((0, 0, .004), (.95, .62, .008), PLANS)]+[bx((x, y, .010), (a, b, .004), IVORY) for x, y, a, b in ((0, .27, .86, .008), (0, -.27, .86, .008), (.42, 0, .008, .54), (-.42, 0, .008, .54), (.20, -.20, .36, .006), (.20, -.16, .30, .006))]+[xform(tube([(.28*cos(t), .11*math.sin(t)+.04, .011) for t in [2*pi*q/20 for q in range(21)]], lambda t: .005, IVORY, 4), Matrix()), bx((0, -.10, .010), (.13, .05, .004), IVORY)], M)
    g += [bx((.62, .02, .86), (.30, .24, .05), RIB, .01)]
    for x, y, m in ((1.08, -.28, QUILT[0]), (1.12, -.06, CLOTH[1])): g += [cyl((x, y, .90), .075, .13, STEEL, 'Z', 14), cyl((x, y, .962), .066, .01, m, 'Z', 14)]
    g += [bar((1.08, -.28, .96), (1.16, -.34, 1.13), .016, .016, PLANK), bx(None, (.05, .05, .11), IRON, .006, 0, T3((-.02, -.30, .875)) @ R3(pi/2, 4, 'Y') @ RZ(.3)), bar((-.02, -.30, .875), (.26, -.36, .86), .028, .028, PLANK)]+lantern(-1.12, .24, .98)
    part('HideBench', g, root); return root
def stack():                                               # crates and a barrel, one of them full of cheese
    root = empty('hide_crates'); g = []
    for x, y, z, s, t in ((-.45, .10, 0, .78, .12), (.45, .15, 0, .66, -.2), (-.35, .12, .78, .56, .45)): M = T3((x, y, z)) @ RZ(t); g += [bx(None, (s, s, s), PLANK, .012, 0, M @ T3((0, 0, s/2)))]+[bx(None, (s+.03, .08, .03+s), PLANK2, .006, 0, M @ T3((0, q*s*.42, s/2))) for q in (1, -1)]+[bx(None, (.08, s+.03, .03+s), PLANK2, .006, 0, M @ T3((q*s*.42, 0, s/2))) for q in (1, -1)]
    g += [snowy(T3((-.35, .12, 1.35)) @ RZ(.45), .56, .56, .08, 3, .04), snowy(T3((.45, .15, .67)) @ RZ(-.2), .66, .66, .08, 5, .05), xform(text('CHEESE', .15, QUILT[0], .008), T3((-.45, .10, .39)) @ RZ(.12) @ T3((0, -.41, 0)))]
    part('HideCrates', g, root); return root
def bench_ship(): root = empty('bench_ship'); part('BenchShip', model_ship(T3((0, 0, 0)), 2), root); return root      # the one that is nearly done: it lies on the bench until you finish it (hideout.gd); its middle is at 0, 0, 0
HYEL = mat('HutYellow', (.86, .56, .05), 0, .7)
def arrow_(w, h, t, m): return prism([(-w/2, h*.22), (w*.12, h*.22), (w*.12, h*.5), (w/2, 0), (w*.12, -h*.5), (w*.12, -h*.22), (-w/2, -h*.22)], -t/2, t/2, m, .01)
def ratpaint(words, size, m, st=.74, seed=1): q = random.Random(seed+len(words)); n = len(words); return [xform(text(c, size, m, .008), T3(((k-(n-1)/2)*size*st, 0, q.uniform(-.018, .018))) @ R3(q.uniform(-.10, .10), 4, 'Y')) for k, c in enumerate(words) if c != ' ']
def hide_arrow():                                          # hangs in the air over what you need next, and bobs
    root = empty('hide_arrow'); part('HideArrow', [xform(arrow_(.95, .62, .07, HYEL), R3(pi/2, 4, 'Y')), xform(arrow_(.80, .48, .085, QUILT[0]), R3(pi/2, 4, 'Y'))], root); return root
def way_sign(name, lines, col, right=True):                # a board sawn into an arrow; points to its own right as you read it
    root = empty(name); g = log((0, .06, -.1), (.03, .06, 1.72), .06, LOGD, 8); s = 1 if right else -1; B = T3((0, 0, 1.28)) @ R3(-.05*s, 4, 'Y'); w = 1.95
    g += put([prism([(s*x, z) for x, z in ((-w/2, .30), (w*.30, .30), (w*.30, .44), (w/2+.05, 0), (w*.30, -.44), (w*.30, -.30), (-w/2, -.30))][::s], -.03, .03, col, .012), snowy(T3((-.18*s, 0, .29)), 1.45, .11, .05, 6, .02)], B)
    for i, l in enumerate(lines): g += put(ratpaint(l, .185, (HYEL if col is not STRAW else QUILT[0]), .72, i+2), B @ T3((-.10*s, -.036, .14-.28*i)))+put(ratpaint(l, .185, (HYEL if col is not STRAW else QUILT[0]), .72, i+5), B @ T3((-.10*s, .036, .14-.28*i)) @ RZ(pi))      # both sides
    part(name.title().replace('_', ''), g, root); return root
def rat_prints():                                          # 3 m of yellow footprints, from y = 0 on towards -Y: somebody stepped into the pot
    root = empty('rat_prints'); g = []
    for k in range(9):
        M = T3(((.10, -.10)[k % 2], -.36*k, 0)); blob = lambda x, y, a, b: xform(obj('b', disc_(a, b), HYEL, 180), M @ T3((x, y, .03)))
        g += [blob(0, 0, .075, .100)]+[blob(x, y, .030, .042) for x, y in ((-.082, -.125), (0, -.155), (.082, -.125))]
    part('RatPrints', g, root); return root
def disc_(a, b, n=12): bm = bmesh.new(); bm.faces.new([bm.verts.new((a*cos(2*pi*k/n), b*math.sin(2*pi*k/n), 0)) for k in range(n)]); return bm
def hut_stage():                                           # the battle screen for fights inside the cabin: its floor and its back wall. The fight is round 0, 0; the cameras stand at -Y
    root = empty('hut_stage'); r = random.Random(6); g = []; wall = []
    for k in range(22):
        y = -5.6+.40*k; m = r.uniform(-4, 4)
        for a, b in ((-11, m), (m, 11)): g.append(bx(((a+b)/2, y, -.04), (b-a-.02, .385, .08), r.choice((PLANK, PLANK2, PLANK, LOG, STRAW) if r.random() < .25 else (PLANK, PLANK2, LOG))))
    x = -11; last = None; Y = 3.3
    while x < 11: b = r.uniform(.24, .46); m = r.choice([q for q in ((PLANK, PLANK2, STRAW, CLOTH[1], QUILT[0], CLOTH[0], TIN, QUILT[2], LOG) if r.random() < .4 else (PLANK, PLANK2, STRAW, LOG)) if q is not last]); last = m; wall.append(bx(None, (b-.012, .07, 4.4), m, .008, 0, T3((x+b/2, Y-r.uniform(0, .03), 2.2)) @ R3(r.uniform(-.01, .01), 4, 'Y'))); x += b
    wall += [bx((0, Y+.10, 2.2), (22, .08, 4.4), UMBER2)]+[bx((0, Y-.06, z), (22, .10, .16), PLANK2) for z in (.10, 2.9)]
    for x, k in ((-4.6, 0), (1.1, 2), (5.6, 1)): wall += [bx((x, Y-.07, 1.75), (1.7, .02, 1.05), PLANS)]+[xform(tube([(x+.5*cos(t), Y-.09, 1.80+(.20 if k != 2 else .32)*math.sin(t)) for t in [2*pi*q/20 for q in range(21)]], lambda t: .010, IVORY, 4), Matrix()), bx((x, Y-.09, 1.42), (.9, .01, .02), IVORY)]
    def crate(x, y, z, s, t=0): M = T3((x, y, z)) @ RZ(t); return [bx(None, (s, s, s), PLANK, .012, 0, M @ T3((0, 0, s/2)))]+[bx(None, (s+.03, .08, .03+s), PLANK2, .006, 0, M @ T3((0, q*s*.42, s/2))) for q in (1, -1)]+[bx(None, (.08, s+.03, .03+s), PLANK2, .006, 0, M @ T3((q*s*.42, 0, s/2))) for q in (1, -1)]
    wall += crate(-2.2, 2.75, 0, .8, .1)+crate(-2.1, 2.75, .8, .5, .4)+crate(3.4, 2.75, 0, .7, -.2)+crate(7.2, 2.4, 0, .9, .3)+crate(-7.4, 2.6, 0, .8, -.2)+model_ship(T3((3.4, 2.7, 1.25)) @ RZ(1.2), 1)+lantern(-2.1, 2.72, 1.42)+lantern(7.2, 2.4, 1.05)+lantern(-7.4, 2.6, .95)
    part('HutStageFloor', g, root); part('HutStageWall', wall, root); return root
HIDEOUT = [hull(), hut(), yard_sign(), washing(), crashed(), bench_(), stack(), bench_ship(), hide_arrow(), way_sign('works_sign', ('SECRET', 'WORKBENCH'), PLANK, False), way_sign('over_sign', ('NEXT TOWN', '(MIND SNOW)'), STRAW), rat_prints(), hut_stage()]
