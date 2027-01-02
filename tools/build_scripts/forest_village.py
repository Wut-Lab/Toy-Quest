# Pieces for the forest village beyond the mountain: three small cottages in its colours, green and purple (boards under a steep mossy roof, whole logs, an old tree stump), two trees (birch and poplar), and a plain brown rail fence.
# blender -b --factory-startup --python forest_village.py -- kit          -> assets\models\forest_village_kit.glb (house_forest, house_log, house_stump, house_nightshop, house_mendshop, tree_birch, tree_poplar, fence_rail, fence_rail_post) and the pictures forest_village_*.png
# Built at toy size with the helpers of world.py (fronts face -Y), then enlarged like everything there; the trees' textures come from plant_textures.py (birch, poplar).
import sys, os
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(r'C:\BlenderAndAI\tools\build_scripts\world.py', encoding='utf8').read().split('\nONLY_KIT = {}')[0])
MOSS = wood('MossShingle', (.15, .27, .08), .40, .6, .1); MOSS2 = wood('MossShingleLight', (.25, .36, .11), .38, .6, .1); PLANK = wood('ForestPlank', (.50, .31, .16), .45, .55, .1); PLANK2 = wood('ForestPlankDark', (.42, .25, .125), .45, .55, .1)
RAIL = wood('FenceRail', (.37, .245, .135), .40, .6, .05); RAIL2 = wood('FencePost', (.27, .175, .095), .40, .6, .05)
TOWNP = wood('TownPurple', (.34, .12, .42), .34, .6, .1); TOWNG = wood('TownGreen', (.09, .33, .13), .34, .6, .1)      # the village's own colours
STONE = [mat(f'FieldStone{k}', c, 0, .9) for k, c in enumerate(((.33, .31, .27), (.42, .39, .33), (.25, .24, .215)))]
BARK_B = natural('Bark_Birch', 'bark_birch.jpg', None, .7); TW_BIRCH = natural('Leaves_Birch', 'twig_birch.png', .4, .5); BARK_P = natural('Bark_Poplar', 'bark_poplar.jpg', None, .85); TW_POPLAR = natural('Leaves_Poplar', 'twig_poplar.png', .4, .40)

def stones(c, s, n, seed):                                 # a wall of rounded field stones: c = centre, s = size, n = stones along x, y and up
    q = random.Random(seed); g = [box(c, (s[0]-.02, s[1]-.02, s[2]-.004), STONE[2], .004)]
    for k in range(n[2]):
        z = c[2]-s[2]/2+(k+.5)*s[2]/n[2]; sh = .5*(k % 2)
        for i, ax in ((0, 1), (1, 0)):
            w = s[i]/n[i]
            for e in (1, -1):
                for j in range(n[i]+(k % 2)):
                    p = [0, 0, z]; p[i] = max(-s[i]/2+.3*w, min(s[i]/2-.3*w, (j+.5-sh)*w-s[i]/2))+c[i]; p[ax] = c[ax]+e*(s[ax]/2-.012); d = [0, 0, s[2]/n[2]*q.uniform(.86, .97)]; d[i] = w*q.uniform(.84, .96); d[ax] = .034+q.uniform(0, .014); g.append(box(p, d, q.choice(STONE), .010))
    return g
def ivy(P, r, n, size, face):                              # real leaves climbing along P and lying against a wall that looks towards "face"
    L = []; f = Vector(face); side = Vector((0, 0, 1)).cross(f)
    for _ in range(n):
        t = random.random()**1.25*(len(P)-1); i = min(int(t), len(P)-2); p = Vector(P[i]).lerp(Vector(P[i+1]), t-i); w = r*(1-.6*t/(len(P)-1)); p = p+side*random.uniform(-w, w)+f*random.uniform(.004, .022)+Vector((0, 0, random.uniform(-w, w)*.5))
        L.append((p, (Vector((0, 0, 1))+side*random.uniform(-1, 1)+f*random.uniform(0, .35)).normalized(), (f+rvec()*.25).normalized(), size*random.uniform(.75, 1.15), f))
    return cards(L, TW_BERRY)

def mossy_roof(q, W, y1, ridge, A, over=.17, rows=9, cols=9):      # a steep roof that comes down low, its ridge along Y
    g = []; L = (W+over)/cos(A)                            # shingles going green with moss towards the bottom
    for s in (1, -1):
        d = Vector((s*cos(A), 0, -sin(A))); nn = Vector((s*sin(A), 0, cos(A))); M = T3((0, 0, ridge+.016)) @ Matrix((nn.cross(-d), nn, -d)).transposed().to_4x4(); add = lambda o: g.append(xform(o, M)); coarse(False)
        add(box((0, .012, -L/2), (2*y1, .024, L), UMBER, .005, 'X')); [add(box((e*(y1+.002), .006, -L/2), (.030, .066, L+.01), UMBER2, .008, 'Z')) for e in (1, -1)]; coarse(True)
        for r in range(rows):
            z = -L+.010+r*(L-.08)/(rows-1); cnt = cols-r % 2; w = (2*y1-.03)/cols
            for c in range(cnt):
                hw = w/2-.003; tp = min(.150, -z-.045); lo = q.uniform(-.010, .006); m = q.choice((MOSS, MOSS, MOSS2, WALNUT) if r < 3 else (MOSS, MOSS2, WALNUT, WALNUT, UMBER2) if r < 6 else (WALNUT, WALNUT, UMBER2, UMBER2, MOSS))
                add(xform(prism([(-hw, lo), (-hw*.5, lo-.010), (hw*.5, lo-.010), (hw, lo), (hw, tp), (-hw, tp)], 0, .018, m, .004, 'Z'), T3(((c-(cnt-1)/2)*w, .030, z)) @ R3(.085+q.uniform(-.012, .012), 4, 'X')))
    coarse(False); g.append(rod((0, 0, ridge+.046), .032, 2*y1+.03, UMBER, 'Y', .006, 18))
    for e in (1, -1):                                      # the roof's end boards cross at the top, as on old forest houses
        for s in (1, -1): g.append(xform(box((0, 0, .045), (.040, .024, .15), UMBER2, .006, 'Z'), T3((s*.030, e*(y1+.004+.012*s), ridge+.052)) @ R3(s*(pi/2-A), 4, 'Y')))
    return g

def cottage_forest(N='Forest', TOWNP=TOWNP, DOOR_=MOSS, e_=1):      # N = what its parts are called, then the paint round the windows and on the door, and the side its chimney is on
    W, D, Z0, H, A = .50, .44, .11, .46, radians(50); ridge = Z0+H+W*math.tan(A); root = empty('house_'+N.lower()); random.seed(12); q = random.Random(4); coarse(False)
    g = stones((0, 0, Z0/2), (2*W+.09, 2*D+.09, Z0), (9, 8, 2), 3)
    g.append(box((0, 0, Z0+H/2), (2*W-.02, 2*D-.02, H), PLANK2, .004)); n = 11      # upright boards all round
    for k in range(n):
        u = (k-(n-1)/2)*2*W/n; top = ridge-abs(u)*math.tan(A)-W/n*math.tan(A)-.006; g += [box((u, e*(D-.004), (Z0+top)/2), (2*W/n-.004, .028, top-Z0), PLANK if (k+(e > 0)) % 3 else PLANK2, .006, 'Z') for e in (1, -1)]
    for k in range(9): g += [box((e*(W-.004), (k-4)*2*D/9, Z0+H/2), (.028, 2*D/9-.004, H), PLANK if (k+(e > 0)) % 3 else PLANK2, .006, 'Z') for e in (1, -1)]
    g.append(prism([(-W+.005, Z0+H), (W-.005, Z0+H), (0, ridge-.005)], -D+.006, D-.006, PLANK2, 0))
    for x in (1, -1):                                      # round timbers at the corners and under the roof, like trimmed trunks
        g += [rod((x*W, y*D, Z0+(H+.02)/2), .036, H+.02, UMBER, seg=18) for y in (1, -1)]+[rod((x*W, 0, Z0+H-.005), .030, 2*D+.20, UMBER, 'Y', .005, 16)]
    for e in (1, -1): g.append(rod((0, e*(D+.006), Z0+H-.005), .026, 2*W, UMBER, 'X', .005, 16))
    g += mossy_roof(q, W, D+.13, ridge, A)
    g += stones((e_*(.5*W+.01), .17, ridge-.13), (.17, .17, .48), (2, 2, 7), 8)+[box((e_*(.5*W+.01), .17, ridge+.115), (.205, .205, .030), STONE[0], .008), rod((e_*(.5*W+.01), .17, ridge+.128), .050, .012, HOLE, seg=16)]      # field stone chimney
    DF = -D-.018; g += door(N+'Door', root, .25, .49, Z0, DF, DOOR_); g += [box((0, DF-.100, .035), (.34, .17, .070), STONE[1], .014), box((0, DF-.215, .016), (.38, .11, .032), STONE[0], .012)]
    for s in (1, -1): g += put(window(.15, .17, TOWNP, WALNUT if s > 0 else None), T3((s*.315, DF, .375)) @ Matrix.Diagonal((.80, 1, 1, 1)))
    g += put(porthole(.066), T3((0, DF, .850)))
    for s in (1, -1): g += put(window(.19, .19, TOWNP), T3((s*(W+.014), -.02, .36)) @ RZ(s*pi/2))
    g += put(window(.19, .19, TOWNP), T3((-.12, -DF, .36)) @ RZ(pi))
    hood = T3((0, DF-.004, .735)) @ R3(.50, 4, 'X')       # a little roof over the door on two crooked arms
    g += [xform(box((0, -.085, 0), (.42, .17, .020), UMBER, .005, 'X'), hood)]+[xform(box(((c-2)*.083, -.088, .016), (.079, .19, .014), (MOSS, WALNUT, MOSS2, WALNUT, MOSS)[c], .004, 'Y'), hood) for c in range(5)]+[tube([(s*.178, DF, .585), (s*.178, DF-.05, .605), (s*.178, DF-.115, .675)], lambda t: .011, UMBER2, 8) for s in (1, -1)]
    for r in range(4):                                     # firewood under the eaves
        for k in range(6-r): c = (W+.075, .165+(k+r*.5)*.050, .028+r*.044); g += [rod(c, .0245, .115+q.uniform(-.01, .01), UMBER2, 'X', .003, 9), rod((c[0]+.060, *c[1:]), .0195, .008, PINE, 'X', .001, 9)]
    part(N+'Body', g, root)
    part(N+'Ivy', [ivy([(-W-.02, DF-.012, .02), (-W-.005, DF-.012, .25), (-W+.02, DF-.012, .46), (-W+.09, DF-.012, .58)], .070, 34, .085, (0, -1, 0)), ivy([(-W-.022, -D+.02, .02), (-W-.022, -D+.08, .26), (-W-.022, -D+.16, .44)], .085, 30, .085, (-1, 0, 0))], root); return root

def toadstool(x, y, z, h, tip=0):                          # a brown-capped forest mushroom
    return [xform(o, T3((x, y, z)) @ R3(tip, 4, 'Y')) for o in (rod((0, 0, h*.4), h*.16, h*.8, CREAM, 'Z', .002, 9), sphere((0, 0, h*.80), h*.44, WALNUT, .55), )]
def house_lamp(x, y, z):                                   # a little lantern that hangs from a hook
    return [rod((x, y, z-.022), .0035, .044, UMBER, 'Z', 0, 6), rod((x, y, z-.050), .034, .014, TOWNG, 'Z', .003, 8), rod((x, y, z-.085), .024, .056, GLOW, 'Z', 0, 8), rod((x, y, z-.118), .032, .012, TOWNG, 'Z', .003, 8)]+[rod((x+.027*cos(k*pi/2), y+.027*sin(k*pi/2), z-.085), .004, .056, UMBER, 'Z', 0, 5) for k in range(4)]

def cottage_log(N_='Log', TOWNP=TOWNP, TOWNG=TOWNG, e_=-1):                                         # whole round logs, a low mossy roof across, and a porch on two trunks; purple door, green shutters
    W, D, Z0, N, P_ = .56, .41, .09, 8, .062; H = N*P_; A = radians(42); top = Z0+H; ridge = top+D*math.tan(A); root = empty('house_'+N_.lower()); random.seed(31); q = random.Random(9); coarse(False); TURN = RZ(pi/2)
    g = stones((0, 0, Z0/2), (2*W+.11, 2*D+.11, Z0), (10, 7, 2), 5)+[box((0, 0, Z0+H/2), (2*W-.03, 2*D-.03, H), UMBER2, 0)]
    def trunk(c, l, to, rr=.0345): return [rod(c, rr, l, q.choice((PLANK, PLANK, PLANK2)), to, .004, 14)]+[x for e in (1, -1) for x in [rod(tuple(v+(e*(l/2+.001) if k == 'XYZ'.index(to) else 0) for k, v in enumerate(c)), rr*.78, .004, PINE, to, .001, 12)]]
    for k in range(N):                                     # laid crosswise, their ends stand out at the corners
        for e in (1, -1): g += trunk((0, e*D, Z0+P_*(k+.5)), 2*W+.17+q.uniform(-.02, .02), 'X')+trunk((e*W, 0, Z0+P_*(k+1)), 2*D+(.17+q.uniform(-.02, .02) if k < N-1 else -.02), 'Y')      # (the topmost would come out through the roof)
    rf = [prism([(-D+.005, top), (D-.005, top), (0, ridge-.005)], -W+.006, W-.006, PLANK2, 0)]; n = 9      # the gables, upright boards; built like the first cottage and then turned
    for k in range(n):
        u = (k-(n-1)/2)*2*D/n; up_ = ridge-abs(u)*math.tan(A)-D/n*math.tan(A)-.006
        if up_ > top+.02: rf += [box((u, e*(W-.004), (top+up_)/2), (2*D/n-.004, .030, up_-top), PLANK if k % 3 else PLANK2, .006, 'Z') for e in (1, -1)]
    rf += mossy_roof(q, D, W+.13, ridge, A, .13, 8, 11)+[x for e in (1, -1) for x in put(porthole(.055), T3((0, e*(W+.014), top+.13)) @ RZ(0 if e < 0 else pi))]; g += put(rf, TURN)
    PW, PD, PZ = .235, .25, top+.045; PA = radians(46); pr_ = PZ+PW*math.tan(PA); yc = -D-PD/2+.10      # the porch: a small roof of its own that runs into the big one
    g += put(mossy_roof(q, PW, PD/2+.15, pr_, PA, .07, 5, 4), T3((0, yc, 0)))+[xform(prism([(-PW+.01, PZ), (PW-.01, PZ), (0, pr_-.01)], -.012, .012, TOWNG, .003), T3((0, yc-PD/2-.10, 0)))]
    for s in (1, -1): g += [rod((s*(PW-.02), -D-.235, PZ/2), .030, PZ, UMBER, seg=14), rod((s*(PW-.02), -D-.10, PZ-.01), .024, .34, UMBER, 'Y', .004, 12), box((s*(PW-.02), -D-.235, .030), (.10, .10, .060), STONE[1], .012)]+[tube([(s*(PW-.02), -D-.235, PZ-.15), (s*(PW-.07), -D-.235, PZ-.06), (s*(PW-.13), -D-.235, PZ-.015)], lambda t: .011, UMBER2, 8)]
    g += [rod((0, -D-.235, PZ-.005), .024, 2*PW+.10, UMBER, 'X', .004, 12)]+house_lamp(.0, -D-.235, PZ-.028)
    DF = -D-.036; g += [box((0, -D-.15, .030), (.50, .30, .060), STONE[1], .014), box((0, -D-.345, .014), (.40, .11, .028), STONE[0], .012)]+door(N_+'Door', root, .25, .465, Z0-.02, DF, TOWNP)
    for s in (1, -1): g += put(window(.16, .17, TOWNG, TOWNP if s < 0 else WALNUT), T3((s*.415, DF, .355)) @ Matrix.Diagonal((.82, 1, 1, 1)))
    for s in (1, -1): g += put(window(.19, .18, TOWNG), T3((s*(W+.036), 0, .36)) @ RZ(s*pi/2))
    g += put(window(.19, .18, TOWNG), T3((.12, -DF, .36)) @ RZ(pi))
    g += stones((e_*(W+.09), .12, .40), (.17, .24, .80), (2, 3, 11), 11)+stones((e_*(W+.09), .12, 1.02), (.14, .15, .46), (2, 2, 7), 12)+[box((e_*(W+.09), .12, 1.262), (.175, .185, .028), STONE[0], .008), rod((e_*(W+.09), .12, 1.274), .042, .012, HOLE, seg=14)]      # the chimney stands outside, against the wall
    g += [rod((W-.05+.0, -D-.14, .050), .070, .10, UMBER2, 'Z', .006, 14), rod((W-.05, -D-.14, .101), .060, .004, PINE, 'Z', .001, 14), box((W-.02, -D-.14, .150), (.014, .10, .05), HOLE, .004), rod((W-.02, -D-.05, .165), .008, .20, OAK, 'Y', .002, 8)]      # a chopping block
    for x, y, h in ((-.50, -.52, .060), (-.455, -.545, .042), (.66, -.40, .050)): g += toadstool(x, y, 0, h, .08)
    part(N_+'Body', g, root); DI = D+.045
    part(N_+'Ivy', [ivy([(-e_*(W+.045), .30, .02), (-e_*(W+.045), .24, .24), (-e_*(W+.045), .15, .46)], .080, 30, .085, (-e_, 0, 0)), ivy([(W-.02, -DI, .05), (W-.02, -DI, .26), (W-.06, -DI, .48)], .055, 20, .080, (0, -1, 0))], root); return root

BARK_O = natural('Bark_Stump', 'bark_fir.jpg', None, .9)
def cottage_stump():                                       # an old hollow trunk somebody moved into: real bark and roots, a pointed mossy roof, a green door, purple round the windows
    root = empty('house_stump'); random.seed(44); q = random.Random(23); coarse(False); R, H = .50, .78; g = []
    lobes = [(2*pi*k/7+.45*(k % 2)-.05, q.uniform(.75, 1.15)) for k in range(7)]
    def radius(a, z):                                      # wider at the foot, where it runs out into roots; flat enough where the door is
        front = max(0, cos(a+pi/2))**6; foot = math.exp(-z*7.5); ridge_ = sum(w*max(0, cos(a-b))**14 for b, w in lobes)
        return R*(1+.10*foot+.42*foot*ridge_*(1-front)+(.022*sin(a*9+z*4)+.016*sin(a*17-z*6)+.05*ridge_)*(1-.9*front)-.05*z)
    nA, nZ = 72, 16; vs, fs, uvs = [], [], []
    for i in range(nZ+1):
        z = -.02+(H+.02)*(i/nZ)**1.35
        for k in range(nA+1): a = 2*pi*k/nA; rr = radius(a if k < nA else 0, max(0, z)); vs.append((rr*cos(a), rr*sin(a), z)); uvs.append((z/.62, k/nA*6))
    for i in range(nZ):
        for k in range(nA): j = i*(nA+1)+k; fs.append((j, j+1, j+nA+2, j+nA+1))
    g.append(raw('trunk', vs, fs, uvs, BARK_O))
    for b, w in lobes:                                     # the roots go on along the ground
        if cos(b+pi/2) > .80: continue
        u = Vector((cos(b), sin(b), 0)); sd = Vector((-u.y, u.x, 0))*q.uniform(-.12, .12); g.append(limb([u*.52+Vector((0, 0, .075)), u*.68+sd*.4+Vector((0, 0, .030)), u*(.80+.08*w)+sd+Vector((0, 0, -.012)), u*(.90+.1*w)+sd*1.6+Vector((0, 0, -.045))], lambda t: .062*(1-.72*t), BARK_O, 12, 1, .6))
    E, Z1, ZT = .69, .70, 1.36; prof = lambda t: (E*(1-t)**1.12*(1-.10*sin(pi*t)), Z1+(ZT-Z1)*t); lean = lambda z: .10*max(0, (z-Z1)/(ZT-Z1))**2.2      # a pointed roof like an old hat, its tip a little bent
    n = 28; rows = 10; vs, fs = [], []; lay = [prof(i/12) for i in range(13)]
    for rr, z in [(R-.02, Z1+.02)]+lay: vs += [(max(rr, .004)*cos(2*pi*k/n)+lean(z), max(rr, .004)*sin(2*pi*k/n), z) for k in range(n)]
    for i in range(len(lay)): fs += [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for k in range(n)]
    g.append(raw('under', vs, fs, [(0, 0)]*len(vs), UMBER2))
    for i in range(rows):
        t0, t1 = i/rows*.94, min(.985, (i+1.5)/rows*.94); (r0, z0), (r1, z1) = prof(t0), prof(t1); c_ = max(6, round(2*pi*r0/.118))
        for k in range(c_):
            a = 2*pi*(k+.5*(i % 2))/c_+q.uniform(-.02, .02); w0, w1 = 2*pi*r0/c_*.95, 2*pi*r1/c_*.97; dr, dz = r0-r1, z1-z0; l = math.hypot(dr, dz); up_ = .012+q.uniform(0, .006); m = q.choice((MOSS, MOSS, MOSS2, WALNUT) if i < 4 else (MOSS, WALNUT, WALNUT, UMBER2)); lo = q.uniform(-.012, .004)
            o = prism([(-w0/2, lo), (-w0*.25, lo-.012), (w0*.25, lo-.012), (w0/2, lo), (w1/2, l), (-w1/2, l)], 0, .018, m, .003, 'Z'); rad_ = Vector((cos(a), sin(a), 0)); al = (Vector((0, 0, dz))-rad_*dr).normalized(); x_ = Vector((-sin(a), cos(a), 0)); nn = al.cross(x_); nn = -nn if nn.dot(rad_) < 0 else nn
            # the shingle's own y runs away from its face: laid so that the face looks outwards
            M = Matrix((-x_, -nn, al)).transposed().to_4x4(); g.append(xform(o, T3(rad_*r0+Vector((lean((z0+z1)/2), 0, z0))+nn*(up_+.018)) @ M))
    tip = (lean(ZT), 0, ZT); g += [tube([(lean(ZT-.14), 0, ZT-.14), (lean(ZT)-.005, 0, ZT-.02), (lean(ZT)+.045, 0, ZT+.055)], lambda t: .032*(1-.6*t), UMBER, 10), sphere((tip[0]+.050, 0, ZT+.066), .022, GOLD)]
    DF = -R-.052; g += [xform(arch(.40, .580, -.020, .14, UMBER2, .010), T3((0, DF+.012, 0)))]+door('StumpDoor', root, .25, .47, .075, DF-.006, TOWNG)+[box((0, DF-.085, .035), (.36, .19, .070), STONE[1], .014), box((0, DF-.215, .016), (.42, .12, .032), STONE[0], .012)]
    for a, z, k in ((-pi/2+.86, .38, 1), (-pi/2-.86, .38, 1), (.42, .42, 0), (pi-.42, .42, 0), (pi/2, .40, 0)):      # windows all round, each in a thick wooden frame
        M = T3((cos(a)*(R+.030), sin(a)*(R+.030), z)) @ RZ(a+pi/2); g += put(window(.15, .17, TOWNP, WALNUT if k else None), M @ Matrix.Diagonal((.86, 1, 1, 1)))+[xform(box((0, .045, -.005), (.205, .10, .235), UMBER2, .008), M)]
    a = -pi/2; zz = Z1+.235; M = T3((lean(zz)*.5, -.455, zz)); g += [xform(prism([(-.105, -.13), (.105, -.13), (.105, .05), (0, .155), (-.105, .05)], 0, .30, PLANK, .005), M)]+put(porthole(.056), M @ T3((0, -.004, -.012)))      # a little gable with a round window above the door
    for s in (1, -1):
        for c in range(4): g.append(xform(box((0, 0, 0), (.165, .088, .016), (MOSS, WALNUT, MOSS2, UMBER2)[c], .004), M @ T3((s*.072, -.035+c*.085, .108)) @ R3(s*.775, 4, 'Y')))
    b = 2.45; u = Vector((cos(b), sin(b), 0)); g.append(limb([u*.40+Vector((0, 0, .50)), u*.62+Vector((0, 0, .60)), u*.80+Vector((.02, -.05, .72)), u*.92+Vector((.02, -.10, .92))], lambda t: .052*(1-.7*t), BARK_O, 12, 1, .6))      # one branch is still green
    p0 = u*.84+Vector((.02, -.07, .80)); g.append(cards([(u*(.70+.24*k/17)+Vector((q.uniform(-.05, .05), -.07+q.uniform(-.05, .05), .66+.30*k/17)), (Vector((0, 0, .8))+rvec()*.8+u*.5).normalized(), (rvec()*.6+Vector((0, 0, 1))).normalized(), q.uniform(.13, .19), (u+rvec()*.3).normalized()) for k in range(26)], TW_BIRCH))
    lx, ly = .40, DF+.02; g += [tube([(.335, -.36, .62), (.40, -.50, .665), (.415, -.60, .645)], lambda t: .012, UMBER, 8)]+house_lamp(.415, -.60, .640)      # a lantern by the door
    for x, y, h in ((-.36, -.60, .085), (-.42, -.55, .055), (-.31, -.64, .045), (.60, -.30, .060)): g += toadstool(x, y, 0, h, .10)
    for k, (z, e) in enumerate(((.16, .050), (.215, .040), (.265, .030))): a = -pi/2-1.25-.07*k; o = sphere((0, 0, 0), e, PINE, .42); g.append(xform(o, T3((cos(a)*(radius(a, z)+.004), sin(a)*(radius(a, z)+.004), z))))      # shelves of bracket fungus
    sx, sy = -.20, .24; g += [rod((sx, sy, 1.10), .034, .34, STONE[2], 'Z', .004, 12), rod((sx, sy, 1.275), .050, .018, STONE[1], 'Z', .004, 12), rod((sx, sy, 1.335), .056, .012, STONE[2], 'Z', .004, 12)]+[rod((sx+.034*cos(k*pi/2), sy+.034*sin(k*pi/2), 1.306), .004, .06, STONE[2], 'Z', 0, 5) for k in range(4)]      # a stove pipe with a little hat
    part('StumpBody', g, root); rr = R+.075
    part('StumpIvy', [ivy([(rr*cos(a_), rr*sin(a_), z) for a_, z in ((-2.55, .03), (-2.62, .22), (-2.75, .42), (-2.8, .60))], .080, 34, .085, (cos(-2.65), sin(-2.65), 0))], root); return root

import ast
_s = open(r'C:\BlenderAndAI\tools\build_scripts\station.py', encoding='utf8').read(); FULL = False; exec(next(ast.get_source_segment(_s, n) for n in ast.parse(_s).body if isinstance(n, ast.FunctionDef) and n.name == 'text'))
def night_shop():                                          # The Night Light: boards on field stones, two big windows under a striped awning hung with lanterns, and a lantern on the roof you can see from afar
    W, D, Z0, H = .58, .42, .10, .54; A = radians(43); top = Z0+H; ridge = top+D*math.tan(A); root = empty('house_nightshop'); random.seed(52); q = random.Random(16); coarse(False)
    g = stones((0, 0, Z0/2), (2*W+.09, 2*D+.09, Z0), (10, 7, 2), 7)+[box((0, 0, Z0+H/2), (2*W-.03, 2*D-.03, H), PLANK2, 0)]; n = 9
    for k in range(n):                                     # boards lying down, each over the next
        z = Z0+H*(k+.5)/n; m = PLANK if k % 3 else PLANK2; g += [xform(box((0, 0, 0), (2*W-.01, .024, H/n+.010), m, .005, 'X'), T3((0, e*(D-.006), z)) @ R3(-.10*e, 4, 'X')) for e in (1, -1)]+[xform(box((0, 0, 0), (.024, 2*D-.01, H/n+.010), m, .005, 'Y'), T3((e*(W-.006), 0, z)) @ R3(.10*e, 4, 'Y')) for e in (1, -1)]
    for x in (1, -1): g += [rod((x*W, y*D, Z0+(H+.02)/2), .036, H+.02, UMBER, seg=16) for y in (1, -1)]
    rf = [prism([(-D+.005, top), (D-.005, top), (0, ridge-.005)], -W+.006, W-.006, PLANK2, 0)]; n = 9
    for k in range(n):
        u = (k-(n-1)/2)*2*D/n; up_ = ridge-abs(u)*math.tan(A)-D/n*math.tan(A)-.006
        if up_ > top+.02: rf += [box((u, e*(W-.004), (top+up_)/2), (2*D/n-.004, .030, up_-top), PLANK if k % 3 else PLANK2, .006, 'Z') for e in (1, -1)]
    rf += mossy_roof(q, D, W+.13, ridge, A, .10, 8, 11)+[x for e in (1, -1) for x in put(porthole(.055), T3((0, e*(W+.014), top+.13)) @ RZ(0 if e < 0 else pi))]; g += put(rf, RZ(pi/2))
    # the lantern on the roof: six panes of light between posts, under a little pointed hat
    LX, LZ = 0, ridge+.02; g += [box((LX, 0, LZ+.015), (.26, .24, .09), UMBER, .010), rod((LX, 0, LZ+.075), .115, .030, TOWNG, 'Z', .005, 12), rod((LX, 0, LZ+.180), .082, .190, GLOW, 'Z', 0, 12), rod((LX, 0, LZ+.285), .120, .026, TOWNG, 'Z', .005, 12)]
    g += [rod((LX+.092*cos(k*pi/3), .092*sin(k*pi/3), LZ+.180), .009, .19, UMBER, 'Z', .001, 7) for k in range(6)]+[xform(uv(lathe('hat', [(.135, 0), (.125, .010), (.070, .055), (.030, .105), (.014, .150), (1e-4, .155)], TOWNP, 24, angle=40), 'Z', True), T3((LX, 0, LZ+.297))), sphere((LX, 0, LZ+.462), .018, GOLD)]
    # the sign in a small gable over the door
    PW = .30; PA = radians(40); PZ = top+.075; pr_ = PZ+PW*math.tan(PA); yc = -D-.02; g += put(mossy_roof(q, PW, .16, pr_, PA, .06, 4, 3), T3((0, yc+.06, 0)))+[xform(prism([(-PW+.01, PZ), (PW-.01, PZ), (0, pr_-.01)], -.012, .012, TOWNG, .003), T3((0, yc-.055, 0)))]
    MN = [(.058*cos(a), .058*sin(a)) for a in [radians(60+240*i/14) for i in range(15)]]+[(.036+.048*cos(a), .004+.048*sin(a)) for a in [radians(276-192*i/10) for i in range(11)]]      # a crescent moon
    g += [xform(prism(MN, -.010, .010, GLOW, 0), T3((-.01, yc-.072, PZ+.095)))]+[box((0, yc-.055, PZ-.040), (.66, .034, .135), UMBER, .010), box((0, yc-.066, PZ-.040), (.62, .026, .100), TOWNP, .004)]+[xform(text('The Night Light', .074, CREAM, .010), T3((0, yc-.084, PZ-.040)) @ Matrix())]
    # the awning: purple, cream, green, cream, with a rounded edge
    DF = -D-.030; AZ, AO, AL = top-.020, .060, .225; cw = 2*W/14; SL = math.atan2(AO, AL); fl = math.hypot(AO, AL)
    for k in range(14):
        m = (TOWNP, CREAM, TOWNG, CREAM)[k % 4]; x = -W+cw*(k+.5); g += [xform(box((0, -fl/2, 0), (cw+.0005, fl, .010), m, 0), T3((x, DF+.01, AZ)) @ R3(SL, 4, 'X')), xform(prism([(cw/2, .012), (-cw/2, .012), (-cw/2, -.010)]+[(-cw/2*cos(pi*j/8), -.010-.036*sin(pi*j/8)) for j in range(1, 8)]+[(cw/2, -.010)], -.005, .005, m, 0), T3((x, DF+.012-AL, AZ-AO)))]
    for s in (1, -1): g += [tube([(s*(W-.03), DF, AZ-.14), (s*(W-.03), DF-AL+.03, AZ-AO-.012)], lambda t: .008, UMBER, 7)]
    for x in (-.50, -.24, .24, .50): g += house_lamp(x, DF-AL+.035, AZ-AO-.004)
    g += door('NightDoor', root, .25, .45, Z0-.03, DF, TOWNP, True)+[box((0, -.56, .020), (.42, .28, .040), STONE[1], .012)]
    for s in (1, -1): g += put(window(.27, .21, None, (TOWNP, TOWNG)[s > 0]), T3((s*.365, DF, .340)))
    for s in (1, -1): g += put(window(.19, .19, TOWNG), T3((s*(W+.014), .0, .37)) @ RZ(s*pi/2))
    g += put(window(.19, .19, TOWNG), T3((.12, -DF, .37)) @ RZ(pi))
    bx_ = lambda x, y, a, s: put([box((0, 0, .050), (.15, .11, .10), PLANK2, .004)]+[box((0, e*.056, .026+.048*j), (.158, .008, .040), PLANK, .002) for e in (1, -1) for j in (0, 1)], T3((x, y, 0)) @ RZ(a) @ Matrix.Scale(s, 4))      # goods in front of the shop
    g += bx_(.47, -.53, .15, 1)+bx_(-.48, -.52, -.1, .9)+[xform(o, T3((.47, -.53, .222))) for o in house_lamp(0, 0, 0)]+[rod((-.515+.028*(k % 3), -.535+.030*(k//3), .112), .010, .07+.015*(k % 2), (CREAM, TOWNP, CREAM, TOWNG, CREAM)[k % 5], 'Z', .002, 7) for k in range(6)]
    for x, y, h in ((.64, -.42, .055), (.67, -.46, .038)): g += toadstool(x, y, 0, h, .08)
    part('NightBody', g, root); part('NightIvy', [ivy([(-W-.03, .10, .02), (-W-.03, .18, .26), (-W-.03, .26, .50)], .090, 34, .085, (-1, 0, 0))], root); return root

def mend_shop():                                           # the village's toy repair shop: whitewashed boards and dark timbers under a mossy roof, the shop's sign big in the gable and again on a bracket, and the red glass door all repair shops have. The house has been mended, too: a bandaged chimney, a board across a crack, a crutch under the porch
    space = dict(globals()); exec(open(r'C:\BlenderAndAI\tools\build_scripts\repair_kit.py', encoding='utf8').read(), space); symbol_on, glass_leaf = space['symbol_on'], space['glass_leaf']
    W, D, Z0, H, A = .56, .43, .10, .48, radians(46); ridge = Z0+H+W*math.tan(A); root = empty('house_mendshop'); random.seed(61); q = random.Random(23); coarse(False); DF = -D-.018
    LIME, LIME2, INKY, PLAST, PLAST2 = wood('LimeBoard', (.80, .77, .68), .30, .6, .1), wood('LimeBoardDark', (.70, .66, .56), .30, .6, .1), mat('LampBlack', (.02, .022, .028), 0, .4), mat('Plaster', (.86, .62, .42), 0, .8), mat('PlasterPad', (.92, .84, .70), 0, .9)
    g = stones((0, 0, Z0/2), (2*W+.09, 2*D+.09, Z0), (10, 8, 2), 5)+[box((0, 0, Z0+H/2), (2*W-.02, 2*D-.02, H), LIME2, .004)]; n = 11
    for k in range(n):
        u = (k-(n-1)/2)*2*W/n; top = ridge-abs(u)*math.tan(A)-W/n*math.tan(A)-.006; g += [box((u, e*(D-.004), (Z0+top)/2), (2*W/n-.004, .028, top-Z0), LIME if (k+(e > 0)) % 3 else LIME2, .006, 'Z') for e in (1, -1)]
    for k in range(9): g += [box((e*(W-.004), (k-4)*2*D/9, Z0+H/2), (.028, 2*D/9-.004, H), LIME if (k+(e > 0)) % 3 else LIME2, .006, 'Z') for e in (1, -1)]
    g.append(prism([(-W+.005, Z0+H), (W-.005, Z0+H), (0, ridge-.005)], -D+.006, D-.006, LIME2, 0))
    for x in (1, -1): g += [rod((x*W, y*D, Z0+(H+.02)/2), .036, H+.02, UMBER, seg=18) for y in (1, -1)]+[rod((x*W, 0, Z0+H-.005), .030, 2*D+.20, UMBER, 'Y', .005, 16)]
    for e in (1, -1): g.append(rod((0, e*(D+.006), Z0+H-.005), .026, 2*W, UMBER, 'X', .005, 16))
    g += mossy_roof(q, W, D+.14, ridge, A, .15)
    open_ = lambda o: (lambda b: (b.from_mesh(o.data), bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4], context='FACES'), b.to_mesh(o.data), b.free()))(bmesh.new()) and o
    def board(r): return [disc(r, -.016, .016, TOWNG, .005, 60), disc(r*.885, -.021, .021, CREAM, .002, 60), open_(ring(r*.885, .0045, -.021, GOLD, 60))]+symbol_on(r*.83, -.021, {'ink': INKY, 'white': CREAM, 'red': RED}, .003)
    SZ = ridge-.318; g += put(board(.175), T3((0, DF-.016, SZ)))      # the sign in the gable
    HX, HY, HZ = -.335, DF-.195, .600                       # and the one on the bracket, to be seen from the great lantern: the same on both sides
    for a in (pi/2, -pi/2): g += put(board(.110), T3((HX, HY, HZ)) @ RZ(a))
    g += [tube([(HX, DF, HZ+.150), (HX, DF-.16, HZ+.158), (HX, DF-.315, HZ+.150)], lambda t: .009, UMBER2, 8), tube([(HX, DF, HZ+.055), (HX, DF-.045, HZ+.120), (HX, DF-.11, HZ+.155)], lambda t: .007, UMBER2, 8)]+[rod((HX, HY+s*.055, HZ+.125), .0035, .055, GOLD, seg=6) for s in (1, -1)]
    DW, DH = .27, .45; g += [box((s*(DW/2+.020), DF-.012, Z0+DH/2), (.040, .070, DH+.01), UMBER, .006, 'Z') for s in (1, -1)]+[box((0, DF-.014, Z0+DH+.020), (DW+.10, .078, .040), UMBER, .007, 'X'), box((0, DF-.016, Z0+DH/2), (DW, .033, DH), HOLE, 0)]
    part('MendDoor', glass_leaf(DW, DH, Z0, DF, RED, GLOW), root, (-DW/2, DF-.045, Z0)); g += [box((0, -.57, .020), (.46, .27, .040), STONE[1], .012), box((0, DF-.10, .055), (.36, .16, .070), STONE[0], .012)]
    # the porch: shingles on a slant, one straight post and one crutch
    hood = T3((0, DF-.004, .665)) @ R3(.34, 4, 'X'); g += [xform(box((0, -.12, 0), (.50, .25, .018), UMBER, .005, 'X'), hood)]+[xform(box(((c-2.5)*.083, -.125, .015), (.079, .27, .014), (MOSS, WALNUT, MOSS2, WALNUT, MOSS, MOSS2)[c], .004, 'Y'), hood) for c in range(6)]
    PY_, PT = DF-.215, .585; g += [rod((-.215, PY_, (.02+PT)/2), .017, PT-.02, UMBER, seg=14)]
    CX = .215; g += [rod((CX, PY_, .17), .012, .30, OAK, seg=12), rod((CX, PY_, .028), .017, .035, INKY, seg=12)]+[tube([(CX+s*.004, PY_, .28), (CX+s*.030, PY_, .36), (CX+s*.034, PY_, PT-.03)], lambda t: .009, OAK, 8) for s in (1, -1)]+[rod((CX, PY_, .43), .010, .066, OAK, 'X', .002, 10), rod((CX, PY_, PT-.016), .021, .10, RED, 'X', .010, 14)]
    g += house_lamp(.0, DF-.20, .600)
    for s in (1, -1): g += put(window(.20, .21, (TOWNP, TOWNG)[s > 0]), T3((s*.375, DF, .345)) @ Matrix.Diagonal((.86, 1, 1, 1)))
    for s in (1, -1): g += put(window(.19, .19, TOWNG), T3((s*(W+.014), .02, .34)) @ RZ(s*pi/2))
    g += put(window(.19, .19, TOWNP), T3((-.16, -DF, .34)) @ RZ(pi))
    for a in (.16, -.10): g.append(xform(box((0, 0, 0), (.30, .018, .050), PLANK, .005, 'X'), T3((.30, -DF+.012, .42+a*.4)) @ R3(a, 4, 'Y')))      # boards nailed over a crack at the back
    g += [rod((.30+x, -DF+.023, .42+z), .006, .006, GOLD, 'Y', .001, 8) for x, z in ((-.12, .083), (.12, .045), (-.12, -.052), (.12, -.028))]
    # the chimney has hurt itself: a bandage wound round it, and a plaster on each side that shows
    X, Y, CT = .30, .14, ridge+.18; g += stones((X, Y, CT-.26), (.19, .19, .52), (2, 2, 7), 9)+[box((X, Y, CT+.012), (.225, .225, .030), STONE[0], .008), rod((X, Y, CT+.026), .055, .012, HOLE, seg=16)]
    g += [xform(box((0, 0, 0), (.232, .232, .030), PLAST2 if k % 2 else CREAM, .008), T3((X, Y, CT-.105+.024*k)) @ R3(.07*(-1)**k, 4, 'Y') @ R3(.05*(-1)**k, 4, 'X')) for k in range(3)]
    g += [xform(box((0, 0, 0), (.15, .010, .046), PLAST, .004), T3((X, Y-.123, CT-.185)) @ R3(s*.75, 4, 'Y')) for s in (1, -1)]+[box((X, Y-.129, CT-.185), (.046, .006, .046), PLAST2, .002)]
    # what waits to be mended: a toy block with a plaster and a spare wheel leaning against the wall
    g += [box((.47, -.55, .055), (.11, .11, .11), TOWNP, .010), xform(box((0, 0, 0), (.085, .006, .028), PLAST, .003), T3((.47, -.607, .060)) @ R3(.5, 4, 'Y'))]+put([disc(.075, -.012, .012, RED, .005, 30), disc(.050, -.015, .015, CREAM, .003, 30), disc(.014, -.021, .021, GOLD, .003, 16)], T3((.335, -.515, .075)) @ R3(-.28, 4, 'X'))
    for x, y, h in ((-.63, -.42, .060), (-.66, -.37, .042)): g += toadstool(x, y, 0, h, .08)
    part('MendBody', g, root); part('MendIvy', [ivy([(W+.022, D-.03, .02), (W+.022, D-.09, .26), (W+.022, D-.18, .46)], .085, 32, .085, (1, 0, 0))], root); return root

def birch():                                               # slim white trunks that lean a little apart, airy light leaves, and twigs that hang
    root = empty('tree_birch'); random.seed(27); g, L = [], []; down = Vector((0, 0, -1))
    for (x, y), lean, H, r in (((0, 0), (.10, .05), 5.3, .105), ((.20, .10), (.62, .30), 4.3, .078)):
        T = curve([Vector(p) for p in ((x, y, 0), (x+lean[0]*.25, y+lean[1]*.2, H*.30), (x+lean[0]*.75, y+lean[1]*.8, H*.66), (x+lean[0], y+lean[1], H))], 16); g.append(limb(T, lambda t: r*(1-.88*t)+.006, BARK_B, 14, 1, 1.0, .35)); az = random.random()*6
        for k in range(15 if H > 5 else 11):               # branches climb first, then bend over and hang
            f = k/(14 if H > 5 else 10); s = .34+.62*f; i = min(15, int(s*16)); p = T[i].lerp(T[i+1], s*16-i); az += 2.4; h = Vector((cos(az), sin(az), 0)); R = (1.30*(1-f)**.7+.28)*random.uniform(.85, 1.1)*(1 if H > 5 else .85)
            pt = lambda t: p+h*R*t+Vector((0, 0, R*(1.15*t-1.00*t*t))); g.append(limb([pt(j/4) for j in range(5)], lambda t: (.010+.014*R)*(1-.8*t), BARK_B if R > 1 else BARK_A, 6, 1, .7)); m = max(2, round(R/.17))
            for j in range(m+1):
                t = .30+.70*j/m; o = (h*.7+Vector((0, 0, .5))).normalized()
                for e in (1, -1, 0): sd = h.cross(Vector((0, 0, 1)))*e; z = (h*random.uniform(.2, .6)+sd*random.uniform(.5, .9)+down*random.uniform(.25, .95)*(.5+t*.6)).normalized(); L.append((pt(t)-z*.03+rvec()*.05, z, (h*.6+rvec()*.5+Vector((0, 0, .5))).normalized(), random.uniform(.40, .54), (o+sd*.4).normalized()))
        for k in range(6): a = k*2.4; h = Vector((cos(a), sin(a), 0)); L.append((T[-1]-Vector((0, 0, .10+.05*k)), (Vector((0, 0, 1))+h*.7).normalized(), (h+Vector((0, 0, .3))).normalized(), .42, (h+Vector((0, 0, .6))).normalized()))
    g.append(cards(L, TW_BIRCH, .16, .09, .68)); part('BirchMesh', put(g, qt), root); return root

def poplar():                                              # the tallest of the forest: one straight trunk, and branches that all reach upwards in a narrow crown
    root = empty('tree_poplar'); random.seed(41); g, L = [], []; up = Vector((0, 0, 1)); H = 7.0
    T = curve([Vector(p) for p in ((0, 0, 0), (.05, -.02, H*.3), (-.04, .03, H*.65), (.03, 0, H))], 20); g.append(limb(T, lambda t: .165*(1-t)**.8+.008, BARK_P, 16, 2, 1.0, .50)); az = 0; n = 27
    for k in range(n):
        f = k/(n-1); s = .20+.70*f; i = min(19, int(s*20)); p = T[i].lerp(T[i+1], s*20-i); az += 2.4; h = Vector((cos(az), sin(az), 0)); R = (.52+1.05*sin(pi*min(1, .18+.80*f))**.8)*random.uniform(.84, 1.12)*(1-.35*f)
        pt = lambda t: p+h*R*(.80*t-.18*t*t)+up*R*(.50*t+.62*t*t); g.append(limb([pt(j/4) for j in range(5)], lambda t: (.010+.020*R)*(1-.8*t), BARK_P, 6, 1, .8)); m = max(2, round(R/.27)); sd = h.cross(up)
        for j in range(m+1):
            t = .32+.68*j/m; o = (h*.85+up*.35).normalized()
            for e in (1, -1, 0): z = (h*random.uniform(.25, .7)+sd*e*random.uniform(.5, .95)+up*random.uniform(.15, .95)).normalized(); L.append((pt(t)-z*.04+rvec()*.06, z, (h*.8+rvec()*.5+up*.3).normalized(), random.uniform(.46, .62), (o+sd*e*.45).normalized()))
    for k in range(9): a = k*2.4; h = Vector((cos(a), sin(a), 0)); L.append((T[-1]-up*(.26+.07*k), (up+h*(.18+.06*k)).normalized(), (h+up*.2).normalized(), .40, (h+up*.5).normalized()))
    L = [c for c in L if c[0].z < H-1.6 or (c[1].z > .55 and c[0].xy.length < .55)]      # near the top only twigs that stand up close to the trunk: a flat one would hang in the sky by itself
    g.append(cards(L, TW_POPLAR, .14, .10, .66)); part('PoplarMesh', put(g, qt), root); return root

def rail_post(x): return [xform(rod((0, 0, .115), .0235, .25, RAIL2, 'Z', .004, 12), T3((x, 0, 0)) @ R3(.03, 4, 'Y')), xform(rod((0, 0, .2405), .0185, .004, OAK, 'Z', .001, 12), T3((x, 0, 0)) @ R3(.03, 4, 'Y'))]
def fence_rail():                                          # 2 m section from x=0 to x=2 like the painted fence: a post and two split rails
    root = empty('fence_rail'); g = rail_post(0)
    for z, dz, y in ((.095, .008, -.014), (.185, -.007, -.015)): g.append(xform(prism([(-.018, -.010), (.017, -.013), (.014, .012), (-.012, .015)], 0, .56, RAIL, .004, 'Y'), T3((-.03, y, z)) @ R3(-dz/.5, 4, 'Y') @ RZ(-pi/2)))
    part('RailMesh', g, root); return root
def fence_rail_post(): root = empty('fence_rail_post'); part('RailPostMesh', rail_post(0), root); return root

ROOTS = {'house_forest': cottage_forest(), 'house_log': cottage_log(), 'house_log2': cottage_log('Log2', TOWNG, TOWNP, 1), 'house_forest2': cottage_forest('Forest2', TOWNG, TOWNP, -1), 'house_stump': cottage_stump(), 'house_nightshop': night_shop(), 'house_mendshop': mend_shop(), 'tree_birch': birch(), 'tree_poplar': poplar(), 'fence_rail': fence_rail(), 'fence_rail_post': fence_rail_post()}
for n, r in ROOTS.items():
    k_ = K if n.startswith('fence') else K*UP
    for o in r.children_recursive:
        o.location *= k_
        if o.type == 'MESH': o.data.transform(Matrix.Scale(k_, 4))
bpy.context.view_layer.update(); ALL = [o for r in ROOTS.values() for o in [r]+list(r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for n, r in ROOTS.items(): P = [o.matrix_world @ v.co for o in r.children_recursive for v in o.data.vertices]; print('SIZE', n, [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in r.children_recursive for p in o.data.polygons))
for i in {q.image for o in ALL if o.data for m in o.data.materials for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'}:
    if i.size[0] > 256 and not any(w in i.name for w in ('twig', 'bark_birch', 'bark_poplar')): i.scale(256, 256); i.pack()
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\forest_village_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO'); print('GLB', os.path.getsize(f_)//1024, 'KB')

# ---- pictures: the cottage in a small clearing, with a nutcracker for scale
def copy(n, x, y, a=0, s=1):
    for o in ROOTS[n].children_recursive: c = bpy.data.objects.new(o.name, o.data); c.matrix_world = T3((x, y, 0)) @ RZ(a) @ Matrix.Scale(s, 4) @ T3(o.location); S.collection.objects.link(c)
ROOTS['tree_birch'].location = (5.6, -1.2, 0); copy('tree_birch', -5.3, 1.8, 2.1, 1.08); copy('tree_birch', 3.6, 5.5, 4, 1.15); copy('tree_birch', -2.0, 6.5, 1, 1.2); copy('tree_birch', 9.5, 3.5, 3, 1.1); copy('tree_birch', -9.5, 5, 5, 1)
ROOTS['fence_rail'].location = (-7.5, -5.0, 0); ROOTS['fence_rail_post'].location = (-1.5, -5.0, 0); ROOTS['house_log'].location = (30, 0, 0); ROOTS['house_stump'].location = (40, 0, 0); ROOTS['house_nightshop'].location = (50, -30, 0); ROOTS['house_mendshop'].location = (50, -60, 0); ROOTS['house_log2'].location = (30, -40, 0); ROOTS['house_forest2'].location = (40, -40, 0)
# a row of the taiga's four trees, and a stretch of that forest; fir and dead tree come from the kits the games use already
ROOTS['tree_poplar'].location = (62.4, 0, 0); copy('tree_birch', 57.4, 0)
def borrow(f, n):
    old = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+rf'\assets\models\{f}.glb'); new = [o for o in S.objects if o not in old]; bpy.context.view_layer.update(); r = next(o for o in new if o.name.split('.')[0] == n); kids = [o for o in r.children_recursive if o.type == 'MESH']; e = empty(n+'_copy'); inv = r.matrix_world.inverted()
    for o in kids: m_ = inv @ o.matrix_world; o.data.transform(m_); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix()
    for o in new:
        if o not in kids: bpy.data.objects.remove(o)
    return e
ROOTS['tree_fir'] = borrow('village_kit', 'tree_fir'); ROOTS['tree_dead'] = borrow('forest_kit', 'tree_dead'); ROOTS['tree_fir'].location = (52.8, 0, 0); ROOTS['tree_dead'].location = (66.8, 0, 0)
q = random.Random(14); spots = []
for _ in range(4000):
    x, y = q.uniform(-22, 22), q.uniform(-6, 34)
    if abs(x-1.5*sin(y*.25)) < 2.6 or any((x-a)**2+(y-b)**2 < 7.5 for a, b in spots): continue
    spots.append((x, y)); copy(q.choices(('tree_fir', 'tree_birch', 'tree_poplar', 'tree_dead'), (4, 4, 4, 1) if abs(x-1.5*sin(y*.25)) < 6 else (9, 4, 5, 0))[0], x-100, y, q.random()*6.28, q.uniform(.85, 1.15))
for x in (-5.5, -3.5, 1.5, 3.5, 5.5): copy('fence_rail', x, -5.0)
copy('fence_rail_post', 7.5, -5.0)
old = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\nutcracker_mini_green.glb'); new = [o for o in S.objects if o not in old]; bpy.context.view_layer.update(); ref = empty('Scale')
P = [o.matrix_world @ v.co for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere') for v in o.data.vertices]; h = max(p.z for p in P)-min(p.z for p in P)
for o in new:
    if o.name.startswith('Icosphere'): o.hide_render = True
    if o.parent is None: o.parent = ref
ref.scale = (1.8/h,)*3; ref.location = (.3, -4.6, 0); ref2 = [(59.9, -1.2), (-100.4, -2)]
for x, y in ref2:
    for o in new:
        if o.type == 'MESH' and not o.hide_render: bpy.context.view_layer.update(); c = bpy.data.objects.new(o.name, o.data); c.matrix_world = T3((x-.3, y+4.6, 0)) @ o.matrix_world; S.collection.objects.link(c)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.50, .58, .72, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.4; l.angle = .06; l.color = (1, .88, .70); aim(bpy.data.objects.new('Sun', l), (-9, -13, 12), (0, 0, 0)); bpy.ops.mesh.primitive_plane_add(size=400); lawn = natural('Lawn', 'grass_ground.jpg', None, .9); bpy.context.object.data.materials.append(lawn)
for u in bpy.context.object.data.uv_layers.active.data: u.uv *= 166
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.resolution_x, S.render.resolution_y = 1200, 800; S.cycles.samples = 40; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 48
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
SHOTS = (('all', (-5, -19, 4.6), (.3, 0, 2.7), 40), ('cottage', (4.6, -10.5, 3.4), (0, -.5, 2.4), 36), ('birch', (10.5, -11, 2.6), (5.9, -1.0, 3.3), 36), ('fence', (-4.0, -9.6, 1.7), (-3.9, -5, .5), 38), ('trees', (59.9, -21, 3.2), (59.9, 0, 4.1), 40), ('poplar', (57.5, -11, 2.2), (62.3, 0, 4.4), 34), ('taiga', (-100.2, -12, 2.6), (-99.6, 6, 3.4), 30))
if 'trees' in sys.argv: SHOTS = SHOTS[4:]
if 'nightshop' in sys.argv: SHOTS = (('shop', (54.4, -41.5, 3.2), (50, -30.5, 2.7), 34), ('shop_front', (50, -42, 2.2), (50, -30, 3.0), 34), ('shop_side', (43.5, -37.5, 5.4), (50, -30, 2.9), 34))
if 'mendshop' in sys.argv: SHOTS = (('mend', (54.6, -72.5, 3.0), (50, -60.5, 2.8), 34), ('mend_front', (50, -73, 2.2), (50, -60, 3.0), 34), ('mend_side', (42.5, -68.5, 3.0), (50, -60.8, 2.8), 34), ('mend_back', (56.5, -50, 4.4), (50, -60, 2.9), 34))
if 'homes2' in sys.argv: SHOTS = (('second', (35, -55, 4.2), (35, -40, 2.4), 32),)
elif 'homes' in sys.argv: SHOTS = (('log', (34.6, -10.5, 3.4), (30, -.5, 2.4), 36), ('log_side', (24, -8.5, 4.4), (30, 0, 2.6), 34), ('stump', (44.0, -10.5, 3.2), (40, -.2, 3.0), 34), ('stump_side', (33.8, -7.5, 4.6), (40, 0, 3.0), 34), ('cottage', (4.6, -10.5, 3.4), (0, -.5, 2.4), 36))
for n, loc, tgt, lens in SHOTS:
    c_ = bpy.data.cameras.new(n); c_.lens = lens; S.camera = aim(bpy.data.objects.new(n, c_), loc, tgt); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'forest_village_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
