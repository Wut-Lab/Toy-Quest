# Lantern Village, the town over the mountain: the great lantern in its middle, the small ones on crooked poles along its paths, and the open gate with its name. Run by mountain_pass.py (they go into pass_kit.glb).
# Where they stand: "Lantern Village" in layout.py; its evening: village/dusk.gd, dusk.js. Built in metres, fronts face -Y
LGREEN = mat('LanternGreen', (.020, .070, .045), 0, .42); LPANE = mat('LanternPane', (1, .43, .09), 0, .5, 1.15, 1); CUTOUT = mat('LanternCutout', (.018, .030, .024), 0, .8); LLETTER = mat('LanternLetters', (1, .74, .34), 0, .5, .55, 1); MOSSY = mat('LanternMoss', (.13, .22, .07), 0, .95)
def six(r, z0, z1, m, r1=None, b=.008):                    # a six-sided block that may narrow towards its top
    r1 = r if r1 is None else r1; bm = bmesh.new(); P = [[bm.verts.new((q*cos(pi*k/3), q*math.sin(pi*k/3), z)) for k in range(6)] for q, z in ((r, z0), (r1, z1))]
    bm.faces.new(P[0][::-1]); bm.faces.new(P[1]); [bm.faces.new((P[0][k], P[0][(k+1) % 6], P[1][(k+1) % 6], P[1][k])) for k in range(6)]
    me = bpy.data.meshes.new('six'); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new('six', me); S.collection.objects.link(o); return o
def fir_cut(x, z, h): return [prism([(x-w_*h, z+a*h), (x+w_*h, z+a*h), (x, z+b_*h)], -.010, .010, CUTOUT, 0) for w_, a, b_ in ((.30, .12, .56), (.24, .36, .78), (.17, .60, 1.0))]+[bx((x, 0, z+.07*h), (.07*h, .02, .16*h), CUTOUT)]
def house_cut(x, z, s): return [prism([(x-.30*s, z), (x+.30*s, z), (x+.30*s, z+.34*s), (x+.40*s, z+.32*s), (x, z+.78*s), (x-.40*s, z+.32*s), (x-.30*s, z+.34*s)], -.010, .010, CUTOUT, 0), bx((x+.17*s, 0, z+.62*s), (.09*s, .02, .26*s), CUTOUT), bx((x-.10*s, -.012, z+.17*s), (.13*s, .006, .14*s), LPANE)]
def star_cut(x, z, r): return [prism([((r if k % 2 == 0 else r*.42)*math.sin(pi*k/5)+x, (r if k % 2 == 0 else r*.42)*cos(pi*k/5)+z) for k in range(10)][::-1], -.010, .010, CUTOUT, 0)]
def great_lantern():
    root = empty('great_lantern'); q = random.Random(5); g = []
    for r, z, n, s in ((1.42, .0, 17, .26), (1.10, .24, 13, .24)):                                    # two rings of field stones, a step each, filled with flat ones
        g.append(cyl((0, 0, z+s*.44), r-.10, s*.88, TRIM, 'Z', 24))
        for k in range(n): a = 2*pi*(k+q.uniform(-.12, .12))/n; o = sphere((0, 0, 0), .5, TRIM if k % 4 == 1 else ROCK, 1, 9); g.append(suv(xform(o, T3((r*cos(a), r*math.sin(a), z+s*.48)) @ RZ(a+pi/2) @ Matrix.Diagonal((2*pi*r/n*1.02, .34, s*q.uniform(1.0, 1.15), 1))), 1.2))
    g += [six(.98, .44, .60, LGREEN), six(1.01, .575, .615, BRASS), six(.90, .60, .68, LGREEN)]
    P = .84; ap = P*cos(pi/6)
    for k in range(6):
        a = pi*k/3; g += [xform(bx((0, 0, 1.69), (.13, .13, 2.06), LGREEN, .012), T3((P*cos(a), P*math.sin(a), 0)) @ RZ(a)), xform(sphere((0, 0, 0), .075, BRASS, 1, 10), T3((1.02*cos(a), 1.02*math.sin(a), 2.80)))]
        M = RZ(a+pi/6+pi/2) @ T3((0, -ap, 0)); cut = [fir_cut(-.17, .74, 1.02)+fir_cut(.16, .74, .70)+star_cut(.14, 2.20, .09), house_cut(-.08, .74, .78)+fir_cut(.26, .74, .58)+star_cut(-.18, 2.05, .07)+star_cut(.12, 2.32, .05)][k % 2]
        g += [xform(o, M) for o in [bx((0, .015, 1.69), (.74, .03, 2.04), LPANE), bx((0, -.01, .71), (.76, .05, .10), LGREEN), bx((0, -.01, 2.66), (.76, .05, .10), LGREEN), bx((0, -.014, .775), (.74, .02, .07), CUTOUT)]+put(cut, T3((0, -.014, 0)))]
    g += [six(.93, 2.68, 2.78, LGREEN), six(1.16, 2.78, 2.86, LGREEN), six(1.12, 2.86, 3.42, MOSSY, .34), six(.36, 3.40, 3.62, LGREEN), six(.52, 3.62, 3.68, BRASS), six(.48, 3.68, 3.92, LGREEN, .10)]
    for k in range(6): a = pi*k/3; g.append(tube([(u*cos(a), u*math.sin(a), z) for u, z in ((1.13, 2.87), (.75, 3.145), (.35, 3.43))], lambda t: .028, BRASS, 6))
    g.append(tube([(.17*cos(t), 0, 4.06+.17*math.sin(t)) for t in [2*pi*i/18 for i in range(19)]], lambda t: .030, BRASS, 7))
    part('GreatLantern', [xform(o, Matrix.Scale(1.18, 4)) for o in g], root); return root
def small_lantern(x, y, z, s=1):                           # hangs from z: the same lantern in small
    g = [six(.15, -.56, -.52, LGREEN), six(.120, -.52, -.20, LPANE), six(.165, -.20, -.17, LGREEN), six(.155, -.17, -.07, LGREEN, .045)]+[bx(None, (.022, .022, .34), LGREEN, 0, 0, T3((.125*cos(pi*k/3), .125*math.sin(pi*k/3), -.36))) for k in range(6)]
    return put(g+[tube([(.045*cos(t), 0, -.035+.045*math.sin(t)) for t in [2*pi*i/10 for i in range(11)]], lambda t: .009, BRASS, 5)], T3((x, y, z)) @ Matrix.Scale(s, 4))
def way_lantern():                                         # a pole somebody found in the wood, with a crook to hang the light on
    root = empty('way_lantern'); q = [(0, .04, -.25), (.02, .02, .7), (-.02, .03, 1.6), (.01, .05, 2.45), (0, .01, 2.86), (0, -.16, 3.06), (0, -.40, 3.08), (0, -.60, 2.98)]
    g = [tube(q, lambda t: .075-.040*t, LOGD, 9), *log((.005, .05, 2.28), (0, -.33, 3.00), .026, LOGD, 7), tube([(0, -.56, 3.01), (0, -.56, 2.90)], lambda t: .010, IRON, 5), *small_lantern(0, -.56, 2.90, 1.15)]
    r = random.Random(4)
    for k in range(5): a = 2*pi*k/5+.3; o = sphere((0, 0, 0), .5, ROCK, 1, 8); g.append(suv(xform(o, T3((.15*cos(a), .05+.15*math.sin(a), .03)) @ RZ(a) @ Matrix.Diagonal((.20, .17, r.uniform(.13, .19), 1))), 1.2))
    part('WayLantern', g, root); return root
def wood_sign():                                           # at the gaps in the village's fence
    root = empty('wood_sign'); B = T3((0, -.055, 1.32)) @ Matrix.Rotation(radians(-3), 4, 'Y')
    g = log((0, .03, -.3), (.02, .03, 1.72), .055, LOGD, 9)+put([bx((0, 0, 0), (1.14, .06, .52), LGREEN, .012), bx((0, 0, 0), (1.06, .078, .44), OAK, .009), xform(text('Wild toys', .185, LLETTER, .010), T3((0, -.043, .065))), xform(text('Walk softly', .105, LLETTER, .009), T3((0, -.043, -.125)))], B)
    part('WoodSign', g, root); return root
def lantern_gate():                                        # across the road into the village, and always open. Built along X; -Y = where you come from
    root = empty('lantern_gate'); g = []
    for s in (1, -1):
        g += log((s*2.05, 0, -.3), (s*1.98, 0, 3.55), .135, LOGD, 12)+log((s*1.99, 0, 2.55), (s*1.28, 0, 3.26), .060, LOGD, 8)+small_lantern(s*2.52, 0, 3.20, 1.15)+[tube([(s*2.52, 0, 3.34), (s*2.52, 0, 3.19)], lambda t: .010, IRON, 5)]
        for k in range(5): a = 2*pi*k/5; o = sphere((0, 0, 0), .5, ROCK, 1, 8); g.append(suv(xform(o, T3((s*2.05+.24*cos(a), .24*math.sin(a), .05)) @ RZ(a) @ Matrix.Diagonal((.32, .24, .26, 1))), 1.2))
        g += [tube([(s*.95, 0, 3.36), (s*.95, 0, 3.10)], lambda t: .013, IRON, 5)]
    g += log((-2.85, 0, 3.40), (2.85, 0, 3.40), .105, LOGD, 11)
    B = T3((0, 0, 2.78)); g += put([bx((0, 0, 0), (2.44, .075, .66), LGREEN, .014), bx((0, 0, 0), (2.34, .095, .56), OAK, .010)], B)
    for t, big, small in ((0, 'Lantern Village', 'Please whisper'), (pi, 'Mountain Pass', 'Good night, and mind the yetis')): g += put([xform(text(big, .25, LLETTER, .012), T3((0, -.052, .085))), xform(text(small, .115, LLETTER, .010), T3((0, -.052, -.155)))], B @ RZ(t))
    part('LanternGate', g, root); return root
# ---- the stream across the way in, the arched bridge over it and the wooden tower with its banner (where: BROOK, FOOTBRIDGE, LOOKOUT in mountain_shape.py)
BROOKW = mat('StreamWater', (.012, .040, .050), 0, .10); t_ = BROOKW.node_tree; j_ = t_.nodes.new('ShaderNodeTexImage'); j_.image = bpy.data.images.load(TEX+'pond_n.png'); j_.image.colorspace_settings.name = 'Non-Color'; q_ = t_.nodes.new('ShaderNodeNormalMap'); q_.inputs['Strength'].default_value = .8
t_.links.new(j_.outputs[0], q_.inputs['Color']); t_.links.new(q_.outputs[0], next(x for x in t_.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Normal']); SILT = mat('StreamBank', (.085, .060, .036), 0, .95)
def strip(name, rows, m, root):                        # a flat band from row to row
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in rows]; lay = bm.loops.layers.uv.new('UVMap')
    for i in range(len(V)-1):
        for k in range(len(V[0])-1):
            f = bm.faces.new((V[i][k], V[i][k+1], V[i+1][k+1], V[i+1][k])); f.smooth = True; f.normal_update()
            if f.normal.z < 0: f.normal_flip()
            for l in f.loops: l[lay].uv = (l.vert.co.x/1.5, l.vert.co.y/1.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    if root: o.parent = root
    return o
def village_stream():                                      # the games let its waves run along it (along v: towards -Y, which is south)
    root = empty('village_stream'); r = random.Random(14); zs = np.arange(BROOK[0], BROOK[1]+.01, .5); at = lambda z, e, h: Vector((float(brook(z))+e-FOOTBRIDGE[0], -(z-FOOTBRIDGE[1]), h)); taper = lambda z: min(1, (z-BROOK[0])/3+.15, (BROOK[1]-z)/3+.15)
    o = strip('StreamWater', [[at(z, k*float(brook_w(z))*taper(z), .046) for k in (-1, -.5, 0, .5, 1)] for z in zs], BROOKW, root); lay = o.data.uv_layers[0].data
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; lay[l.index].uv = ((c.x-float(brook(FOOTBRIDGE[1]-c.y))+FOOTBRIDGE[0])/2.2, c.y/2.9)
    g = []
    for s in (1, -1):
        g.append(strip('bank', [[at(z, s*(w_-.10), .030), at(z, s*(w_+.02), .055), at(z, s*(w_+.20+r.uniform(-.04, .10)), .050), at(z, s*(w_+.42+r.uniform(-.08, .16)), .004)] for z, w_ in ((z, float(brook_w(z))*taper(z)) for z in zs)], SILT, None))
        z = BROOK[0]+.6
        while z < BROOK[1]-.6:                             # stones along it, big and small, and here and there one in the water
            k = r.choice((.16, .20, .24, .30, .38)); e = s*(float(brook_w(z))*taper(z)+r.uniform(-.02, .16)) if r.random() < .9 else s*r.uniform(.1, .5)
            o = sphere((0, 0, 0), .5, r.choice((ROCK, ROCK, TRIM)), 1, 8); g.append(suv(xform(o, T3(at(z, e, .03)) @ RZ(r.uniform(0, 3)) @ Matrix.Diagonal((k*1.25, k, k*r.uniform(.6, .85), 1))), 1.2)); z += k*r.uniform(.9, 2.6)
    part('StreamBank', g, root); return root
def foot_bridge():                                         # planks over two bent beams, a rail on each side; it arches along X
    root = empty('foot_bridge'); r = random.Random(3); HL, HW, UP = FOOTBRIDGE[2:]; g = []; top = lambda x: UP*(1-(x/HL)**2); n = 21
    for k in range(n):
        x = -HL+.10+(2*HL-.20)*(k+.5)/n; g.append(bx(None, ((2*HL-.2)/n-.022, 2*HW+.34+r.uniform(-.06, .06), .065), r.choice((PLANK, PLANK, PLANK2)), .008, 0, T3((x, r.uniform(-.02, .02), max(top(x), .035)-.030+r.uniform(-.005, .005))) @ R3(math.atan(2*UP*x/HL**2), 4, 'Y')))
    X = [-HL+.12+(2*HL-.24)*i/14 for i in range(15)]
    for s in (1, -1):
        g.append(tube([(x, s*.85, top(x)-.15) for x in X], lambda t: .085, LOGD, 9)); Y = s*(HW+.10); P = (-HL+.25, -HL*.42, HL*.42, HL-.25)
        for x in P: g += log((x, Y, top(x)-.30), (x, Y, top(x)+.94), .062, LOGD, 9)
        g += [tube([(x, Y, top(x)+h) for x in X], lambda t: q, LOG, 8) for h, q in ((.86, .050), (.46, .038))]
    part('FootBridge', g, root); return root
PURPLE, VGREEN, GOLDEN = mat('BannerPurple', (.330, .045, .360), 0, .8, .10), mat('BannerGreen', (.045, .330, .090), 0, .8, .06), mat('BannerGold', (.80, .50, .10), .2, .5)
def banner(W=1.30, H=2.35):                                # hangs from its top edge (z = 0), in the X-Z plane: half purple, half green, two tails, a gold lantern on both sides
    bend = lambda x, z: .05*math.sin(x*3.2+z*1.9)*min(1, -z/.8)+.03*math.sin(x*6+1-z*.8); out = []; n = 9
    for s, m in ((-1, PURPLE), (1, VGREEN)):
        low = lambda u: -H+.42*(1-abs(2*u-1))              # each half ends in a notch
        for e in (1, -1):
            o = strip('cloth', [[Vector((s*W/2*u, bend(s*W/2*u, v*low(u))+e*.006, v*low(u))) for u in [k/8 for k in range(9)]] for v in [k/n for k in range(n+1)]], m, None)
            o.data.flip_normals() if (o.data.polygons[0].normal.y > 0) != (e > 0) else None; out.append(o)
        out.append(tube([Vector((s*W/2*u, bend(s*W/2*u, low(u)), low(u))) for u in [k/8 for k in range(9)]], lambda t: .020, GOLDEN, 6)); out.append(tube([Vector((s*W/2, bend(s*W/2, z), z)) for z in [-H*k/8 for k in range(9)]], lambda t: .014, GOLDEN, 6))
    for e in (1, -1):
        M = T3((0, e*.055, -.98)) @ RZ(0 if e < 0 else pi)
        out += [xform(o, M) for o in [prism([(-.20, -.30), (.20, -.30), (.24, .22), (-.24, .22)], -.012, .012, GOLDEN, 0), prism([(-.31, .22), (.31, .22), (.07, .46), (-.07, .46)], -.012, .012, GOLDEN, 0), bx((0, 0, -.335), (.50, .024, .07), GOLDEN), tube([(.075*cos(t), 0, .53+.075*math.sin(t)) for t in [2*pi*i/12 for i in range(13)]], lambda t: .018, GOLDEN, 6)]+star_cut(0, -.04, .15)]
    return out
def lookout():                                             # four leaning trunks, a platform under a steep little roof, and a pole that holds the banner out towards the road
    root = empty('lookout'); r = random.Random(8); g = []; B_, T_, F = 1.25, .92, 4.60; leg = lambda a, b, z: (a*(B_+(T_-B_)*z/F), b*(B_+(T_-B_)*z/F), z)
    for a in (1, -1):
        for b in (1, -1):
            g += log(leg(a, b, -.3), leg(a, b, F+.05), .125, LOGD, 11)+log((a*.92, b*.92, F), (a*.92, b*.92, 6.55), .075, LOGD, 9)
            for k in range(4): q = 2*pi*k/4+.4; o = sphere((0, 0, 0), .5, ROCK, 1, 8); p = leg(a, b, 0); g.append(suv(xform(o, T3((p[0]+.20*cos(q), p[1]+.20*math.sin(q), .05)) @ RZ(q) @ Matrix.Diagonal((.30, .24, .26, 1))), 1.2))
    for z0, z1 in ((.55, 2.35), (2.55, 4.25)):             # crossed braces, and a beam round it between them
        for s in (1, -1):
            for e in (1, -1):
                p, q = leg(-e, s, z0), leg(e, s, z1); g += log((p[0], p[1]+s*.05*e, p[2]), (q[0], q[1]+s*.05*e, q[2]), .050, LOG, 7); p, q = leg(s, -e, z0), leg(s, e, z1); g += log((p[0]+s*.05*e, p[1], p[2]), (q[0]+s*.05*e, q[1], q[2]), .050, LOG, 7)
    for z in (2.45, F-.10):
        for s in (1, -1): p = leg(1, 1, z)[0]; g += log((-p-.18, s*p, z), (p+.18, s*p, z), .070, LOGD, 8)+log((s*p, -p-.18, z), (s*p, p+.18, z), .070, LOGD, 8)
    n = 12
    for k in range(n): g.append(bx(None, (2.66/n-.02, 2.66+r.uniform(-.08, .08), .07), r.choice((PLANK, PLANK, PLANK2)), .008, 0, T3((-1.33+2.66*(k+.5)/n, 0, F+.02))))
    for s in (1, -1):                                      # boards round the platform, and a rail on them
        for k in range(9):
            u = -1.16+2.32*k/8; h = .74+r.uniform(-.03, .03); m = r.choice((PLANK, PLANK2)); g.append(bx((u, s*1.20, F+.05+h/2), (.245, .035, h), m, .006)); k in (3, 4, 5) and s > 0 or g.append(bx((s*1.20, u, F+.05+h/2), (.035, .245, h), m, .006))
        g += log((-1.30, s*1.20, F+.86), (1.30, s*1.20, F+.86), .050, LOG, 8)+log((s*1.20, -1.30, F+.86), (s*1.20, 1.30, F+.86), .050, LOG, 8)
    E, Z0, Z1 = 1.52, 6.42, 8.05                           # the roof: four mossy sides of shingles
    g += [log((-1.15, s*.92, 6.50), (1.15, s*.92, 6.50), .06, LOGD, 8)[0] for s in (1, -1)]+[log((s*.92, -1.15, 6.50), (s*.92, 1.15, 6.50), .06, LOGD, 8)[0] for s in (1, -1)]
    g.append(xform(cyl((0, 0, 0), 1, .02, WALNUT_, 'Z', 4), T3((0, 0, Z0+.02)) @ RZ(pi/4) @ Matrix.Diagonal((E*1.38, E*1.38, 1, 1))))
    sl = math.atan2(Z1-Z0, E); L = math.hypot(Z1-Z0, E); rows = 7
    for side in range(4):
        for i in range(rows):
            t0, t1 = i/rows, min(1, (i+1.35)/rows); w0 = E*(1-t0)*2; c_ = max(1, round(w0/.34))
            for k in range(c_):
                u = (k+.5)/c_-.5; w_ = w0/c_; m = r.choice((MOSSY, MOSSY, WALNUT_, PLANK2) if i < 3 else (MOSSY, WALNUT_, WALNUT_)); a0, a1 = u*w0, u*E*(1-t1)*2; z_ = .030+.012*(k % 2)+r.uniform(0, .008)
                q = [(a0-w_/2+.008, t0), (a0+w_/2-.008, t0), (a1+w_*(1-t1)/max(1-t0, .01)/2, t1), (a1-w_*(1-t1)/max(1-t0, .01)/2, t1)]; bm = bmesh.new(); V = [[bm.verts.new((x, -E*(1-t)-d*math.sin(sl), Z0+(Z1-Z0)*t+d*cos(sl))) for x, t in q] for d in (z_-.03, z_+(0))]
                bm.faces.new(V[0][::-1]); bm.faces.new(V[1]); [bm.faces.new((V[0][j], V[0][(j+1) % 4], V[1][(j+1) % 4], V[1][j])) for j in range(4)]; me = bpy.data.meshes.new('shingle'); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new('shingle', me); S.collection.objects.link(o); g.append(suv(xform(o, RZ(side*pi/2)), 1.0))
    g += log((0, 0, Z1-.25), (0, 0, Z1+.42), .05, LOGD, 8)+[sphere((0, 0, Z1+.47), .10, BRASS, 1, 10)]
    g += [tube([(0, 0, Z0+.05), (0, 0, Z0-.10)], lambda t: .012, IRON, 5), *small_lantern(0, 0, Z0-.10, 1.5)]      # a light up there
    for s in (1, -1): g += log((-.28*s, 1.62, -.1), (-.24*s, 1.18, F+.55), .045, LOGD, 8)                            # the ladder at the back
    for k in range(13): u = (k+.7)/13.6; g += log((-.27, 1.62-.44*u*F/(F+.55), F*u), (.27, 1.62-.44*u*F/(F+.55), F*u), .028, LOG, 6)
    g += log((0, -.70, F-.16), (0, -3.15, F-.02), .060, LOGD, 9)+[sphere((0, -3.20, F-.02), .095, BRASS, 1, 10)]+log((0, -1.10, F-1.05), (0, -2.05, F-.14), .042, LOG, 7)      # the pole: out to the front, with a strut under it
    for y in (-1.72, -2.22, -2.72): g.append(tube([(.085*cos(t), y, F-.10+.085*math.sin(t)+.0) for t in [2*pi*i/10 for i in range(11)]], lambda t: .014, BRASS, 5))
    g += put(banner(), T3((0, -2.22, F-.18)) @ RZ(pi/2)); part('Lookout', g, root); return root
WALNUT_ = wood('LookoutShingle', (.24, .13, .065), .5, .5, .12)
VILLAGE_KIT = [lantern_gate(), wood_sign(), great_lantern(), way_lantern(), village_stream(), foot_bridge(), lookout()]
