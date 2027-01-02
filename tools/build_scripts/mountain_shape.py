# The mountains east of Minute City as functions in the game's own coordinates: where the road up the pass runs, where you can walk, and the height of everything.
# The road leaves a wide landing behind the castle towers, climbs round a first bend (left), crosses a frozen stream on a wooden bridge, turns left again and comes back high above itself to
# Brass's place. Past his fence a trail leads out to a ledge that looks over the town.
# mountain_pass.py builds and paints it all, layout.py puts the firs, the boulders and Brass's place on it and hands the games the height of the ground (GRID) and the line you can't cross (walls_).
import numpy as np
X0, X1, MZ, HALFZ = 171.0, 259.0, 69.3, 78.0               # from the foot to the far side; the middle of the way in, and how far they reach on either side of it
PEAKS = ((214, 40, 38, 34), (228, 24, 52, 44), (206, 8, 34, 34), (206, 110, 33, 30), (226, 108, 47, 40), (208, 136, 32, 32), (243, 62, 40, 36), (246, 84, 44, 38), (190, 20, 20, 24), (189, 124, 19, 24),
         (234, -16, 46, 36), (250, 12, 46, 30), (212, -8, 40, 32), (190, -14, 26, 26), (252, -24, 42, 32), (218, 12, 30, 15), (182, 27, 15, 16))      # x, z, height, how wide
NORTH = -40.0                                              # the mountains reach up to here: the road to the next village runs through them
FOOT, TOP = 160.0, 9.0                                     # behind the towers the ground begins to rise; how high Brass lives
LANDING = (160.0, 171.0, 58.0, 81.0)                       # the wide, level place at the foot [x0, x1, z0, z1]
YARD_ = (176.5, 198.0, 41.0, 60.0)                         # Brass's place, on the north side of the road up there
LEDGE = (178.6, 63.6, 3.0)                                 # the lookout: x, z, how wide
_r = np.random.default_rng(12); _w = [(_r.uniform(-1, 1, 2)*f, _r.uniform(0, 6.28), a) for f, a, n in ((.16, 1.0, 5), (.40, .45, 6), (.95, .20, 7), (2.1, .08, 8)) for _ in range(n)]
def rough(x, z): return sum(a*np.sin(k[0]*x+k[1]*z+p) for k, p, a in _w)
def step(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def _curve(P, d):                                          # a smooth line through these points (x, z, height), a point every d metres
    P = np.array(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); out = []
    for i in range(1, len(Q)-2):
        a, b, c, e = Q[i-1:i+3]; t = np.linspace(0, 1, 24, endpoint=False)[:, None]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
    q = np.vstack([*out, P[-1:]]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]); k = np.linspace(0, s[-1], round(s[-1]/d)+1); return np.stack([np.interp(k, s, q[:, j]) for j in range(3)], 1)
ROAD_ = _curve([(131, MZ, 0), (150, MZ, 0), (160, MZ, 0), (165, 69.6, .06), (170.5, 72, .45), (176, 77, 1.7), (183, 82.3, 3.4), (190, 86, 4.6), (196.5, 86.5, 5.1), (201.8, 83, 5.3), (204.4, 78.5, 5.35), (206, 73.5, 5.4), (207.3, 68, 6.6), (206.2, 62.8, 7.7), (201.5, 60.5, 8.5), (195, 60.4, TOP), (187, 60.6, TOP)], .4)
TRAIL_ = _curve([(187, 60.8, TOP), (183.6, 61.9, TOP), (LEDGE[0], LEDGE[1], TOP)], .4)      # out to the ledge
SHELF = (176.5, 188.0, 56.0, 62.0)                           # the open snow between his fence and the trail: you can cross it anywhere on your way to the ledge
STUB_ = _curve([(206.2, 62.8, 7.7), (209.6, 58.8, 8.3), (214.4, 55.4, 8.9), (220, 53.8, 9.5), (226, 54.4, 10.1), (231.5, 57.4, 10.8), (235.5, 62.5, 11.5)], .4)      # the road on over the pass, to the right of Brass's place: it cuts through the rock and goes out of sight round a bend
_k = int(np.argmin(np.abs(STUB_[:, 0]-226.2))); _d = STUB_[_k+2, :2]-STUB_[_k-2, :2]; _d = _d/np.hypot(*_d); BLOCK = (float(STUB_[_k, 0]), float(STUB_[_k, 1]), float(np.degrees(np.arctan2(-_d[0], -_d[1]))), float(STUB_[_k, 2]))      # for now a roadblock stands across it: x, z, which way it looks, height
# Shortly after the roadblock the road forks: on to the hideout, or north. The north branch forks once more: right into a hollow where only yetis and bears live, left through the mountains and down to the next village
NFORK = (229.6, 56.2, 10.55); FORK2 = (227.0, 33.0, 11.9)
UP_ = _curve([NFORK, (232.2, 51.0, 10.8), (232.6, 45.5, 11.1), (230.4, 39.0, 11.5), FORK2], .4)
DOWN_ = _curve([FORK2, (221.5, 28.0, 12.2), (214.5, 24.6, 12.5), (207.0, 21.0, 11.9), (200.0, 17.2, 10.3), (193.2, 12.6, 8.1), (186.2, 8.6, 5.7), (179.0, 6.0, 2.9), (172.5, 4.6, .65), (167.5, 4.25, .03), (160.0, 4.0, 0)], .4)
DEN, DEN_H = (232.5, 250.5, 3.0, 25.5), 12.4                 # the yetis' hollow [x0, x1, z0, z1] and how high it lies
INTO_ = _curve([FORK2, (231.0, 29.0, 12.1), (235.5, 24.5, 12.3), (239.5, 19.5, DEN_H)], .4)
SLIDE = (232.0, 51.6)                                      # snow and boulders lie across the north branch until the hideout is done with
VGATE = (164.5, 4.15, 90)                                  # the gate in front of Lantern Village, always open. x, z, which way it looks
VILLAGE = (139.0, 4.0, 21.0)                               # the clearing behind it: its middle and how wide
VEDGE = 19.2                                               # how far from its middle you can walk
BROOK = (-36.0, 46.0)                                      # a small stream runs across the way into the village, from this z to that
WILDWOOD = (100.0, 155.5, -36.0, 46.0)                         # the sparse wood around the village, where wild toys live, lies in here [x0, x1, z0, z1]
def wildwood(x, z): a = np.arctan2(z-VILLAGE[1], x-VILLAGE[0]); return np.maximum(np.hypot(x-VILLAGE[0], z-VILLAGE[1])-32.4-1.5*np.sin(3*a+1)-1.0*np.sin(7*a), x-WILDWOOD[1])      # below 0 where you can walk in it (and in the village)
# A path leads north out of that wood, through thicker taiga, and bends towards the railway; for now boulders lie across its end (the last points are behind them)
NPATH = _curve([(139.2, -23.6, 0), (138.6, -30, 0), (134.4, -38, 0), (130.6, -46, 0), (131.6, -54, 0), (129.4, -62, 0), (123.0, -69.5, 0), (116.0, -74.5, 0), (109.0, -78.0, 0)], .5); NEND = (120.2, -71.8)
_np = [tuple(p[:2]) for p in NPATH[::3] if p[0] > NEND[0]-.2 or p[1] > -60]
def northwood(x, z): x, z = np.asarray(x, float), np.asarray(z, float); return near_way(x, z, _np)-5.6-1.2*np.sin(z*.37+.8)*np.cos(x*.21)-.5*np.sin(x*.9+z*.6)      # below 0 where you can walk along it
NORTHEND = -84.0
# A thin strip of mountains stands between Lantern Village and Minute City, from the railway to the big ones
STRIP = (109.0, 181.0, 42.0, 60.0)                         # x from, to, z from, to
def ridgeh(x, z):                                          # its height; below 0 beside it
    x, z = np.asarray(x, float), np.asarray(z, float); d = np.abs(z-50.9-.9*np.sin(x*.13)-.5*np.sin(x*.31+1))/(6.9+.5*np.sin(x*.23+2)); H = 12.0+2.4*np.sin(x*.21+.6)+1.9*np.sin(x*.53)+1.1*np.sin(x*.97+2)
    h = H*np.clip(1-d, 0, None)**1.05; return (h+rough(x, z)*np.clip(h/7, 0, 1)*1.1)*step((x-110)/10)*(1-step((x-168)/12))-.35*step((d-.90)/.1)-.02
def brook(z): u = np.asarray(z, float)-4; return 152.0+.9*(1-np.cos(u*.33))*np.where(u > 0, 1, -.8)      # its middle: x at this z
def brook_w(z): z = np.asarray(z, float); return .85+.10*np.sin(z*.9)+.05*np.sin(z*2.3)      # half as wide as it is
FOOTBRIDGE = (152.0, 4.0, 2.5, 1.15, .50)                  # the wooden bridge over it: x, z, half its length, half the width you can walk on, how high it arches
COTTAGE, LOOKOUT = (158.6, 14.2, 180), (157.4, -5.2, 0)    # on the mountain's side of it: a cottage on the left as you come in, a wooden tower on the right
LOG2, FOREST2, OLDHOME = (146.6, -7.2, 270), (139.0, 23.4, 180), (139.0, -18.0, 0)      # beside the right-hand path another log cottage, at the end of the left one another of boards, and at the end of the right one a brown house like those in Pine Block Village
MENDSHOP = (124.2, 8.5, 180)                               # its toy repair shop, between the log cottage and the fence; a chest is hidden behind it
MEND_CHEST = (125.0, 13.65, 270)
FARM = (121.6, 131.6, -1.9, 2.1, 125.6, -7.9)               # the farm between the tree stump house and the fence: x from, to, z from, to, and the corner at the back that reaches up to this x and this z
NIGHTSHOP = (146.7, 15.6, 270)                             # the village's shop, across the path from the log cottage
LOGHOUSE, STUMP = (130.2, 15.0, 90), (130.6, -7.0, 90)      # two more cottages behind the great lantern, one beside each path: whole logs, and an old tree stump
DEN_CHEST = (246.4, 5.3, 35)                              # the chest at the back of the hollow, behind rocks and firs
FORK_SIGN = (226.6, 28.5, 16)                              # says which way is which at the second fork
STREAM = [(193.5, 74.2), (198.5, 76.4), (203, 77.2), (208, 76.6), (212.6, 77.0)]; ICE, POND = 3.85, (193.5, 74.2, 3.5)      # the frozen stream runs from the foot of a frozen fall, under the bridge, into a pond inside the bend
BOWL = (229.5, 244.2, 62.5, 82.5)                            # the hollow at the end of that road, with the rat soldiers' hideout (hideout.py) [x0, x1, z0, z1]
HIDE = 11.5                                                # how high it lies
HULL = [(241.9, 66.4), (243.6, 80.6)]                      # the crashed airship lies here, from its tail to its nose
HUT = (235.3, 79.8, 190.0)                                 # its cabin, which broke off: x, z, which way the door looks
HIDE_PUT = [('airship', 242.75, 73.5, 6.8, .10), ('ship_hut', *HUT, .03), ('hide_sign', 233.2, 62.9, 200, 0), ('wash_line', 231.6, 69.4, 78, 0), ('hide_bench', 230.5, 73.6, 90, 0), ('hide_crates', 230.9, 76.4, 65, 0), ('test_model', 239.4, 66.6, 30, 0), ('test_model', 231.9, 66.0, 250, 0), ('test_model', 238.4, 75.6, 130, 0), ('works_sign', 236.7, 71.4, 8, 0), ('over_sign', 238.6, 63.6, 141, 0), ('rat_prints', 234.25, 77.0, 216, 0)]      # what stands there: x, z, which way it looks, how deep it sits
HIDE_LAMPS = [(240.9, HIDE+2.3, 74.6), (236.2, HIDE+1.9, 78.1), (230.9, HIDE+1.35, 74.7)]      # the light in the tear, at the cabin's door, on the bench
_side_ = np.array([-_d[1], _d[0]]); HALF_ = [tuple(np.array(BLOCK[:2])+_side_*a) for a in (-3.0, -.05)]; HEAP_ = [tuple(np.array(BLOCK[:2])+_side_*a+_d*2.1) for a in (-3.0, -1.0)]      # what still stands of the roadblock, and the snow behind it; somebody has dug past on the right
def near_way(x, z, pts):                                   # how far from a line through these points
    x, z = np.asarray(x, float), np.asarray(z, float); best = np.full(np.broadcast(x, z).shape, 1e9)
    for (ax, az), (bx_, bz) in zip(pts, pts[1:]): ux, uz = bx_-ax, bz-az; t = np.clip(((x-ax)*ux+(z-az)*uz)/max(ux*ux+uz*uz, 1e-9), 0, 1); best = np.minimum(best, np.hypot(x-ax-t*ux, z-az-t*uz))
    return best
def seen(f, d=.25, box=(150.0, 262.0, -42.0, 102.0)):       # the same function read off a fine table: for pictures with millions of points
    xs, zs = np.arange(box[0], box[1]+d, d), np.arange(box[2], box[3]+d, d); T = f(*np.meshgrid(xs, zs))
    def look(x, z):
        u, v = np.clip((np.asarray(x, float)-box[0])/d, 0, len(xs)-1.001), np.clip((np.asarray(z, float)-box[2])/d, 0, len(zs)-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j
        return (T[j, i]*(1-u)+T[j, i+1]*u)*(1-v)+(T[j+1, i]*(1-u)+T[j+1, i+1]*u)*v
    return look
_l = [tuple(p[:2]) for p in ROAD_[::4]]+[tuple(ROAD_[-1][:2])]
roadd = seen(lambda x, z: near_way(x, z, _l), box=(128.0, 262.0, -42.0, 150.0), d=.5)      # how far from the middle of the road
def way(x): return np.interp(x, [131, 160, 165, 170.5], [MZ, MZ, 69.6, 72])      # the middle of the road at its beginning
_c = np.argmin(np.abs(near_way(ROAD_[:, 0], ROAD_[:, 1], STREAM))); _t = ROAD_[_c+2, :2]-ROAD_[_c-2, :2]; BRIDGE_ = (float(ROAD_[_c, 0]), float(ROAD_[_c, 1]), float(np.degrees(np.arctan2(_t[0], _t[1]))), 2.7, 1.25)      # the wooden bridge: x, z, which way it leads, half its length and half the width you can walk on
def _deck(x, z, more=0):                                   # below 0 on the bridge
    a = np.radians(BRIDGE_[2]); x, z = np.asarray(x, float)-BRIDGE_[0], np.asarray(z, float)-BRIDGE_[1]; return np.maximum(np.abs(x*np.sin(a)+z*np.cos(a))-BRIDGE_[3]-more, np.abs(x*np.cos(a)-z*np.sin(a))-BRIDGE_[4]-more)
def _box(x, z, x0, x1, z0, z1, r=0): u, v = np.maximum(x0+r-x, x-x1+r), np.maximum(z0+r-z, z-z1+r); return np.hypot(np.maximum(u, 0), np.maximum(v, 0))+np.minimum(np.maximum(u, v), 0)-r
def dry(x, z):                                              # below 0 where the mountain leaves you room, as if there were no stream
    x, z = np.asarray(x, float), np.asarray(z, float); g = near_way(x, z, [tuple(p[:2]) for p in ROAD_[70::3]]+[tuple(ROAD_[-1][:2])])-2.9
    for q in (_box(x, z, 138, 161, MZ-8, MZ+8), _box(x, z, *LANDING, 3), _box(x, z, *YARD_, 1), _box(x, z, *SHELF, 1), _box(x, z, *BOWL, 6), near_way(x, z, [tuple(p[:2]) for p in TRAIL_])-1.9, np.hypot(x-LEDGE[0], z-LEDGE[1])-LEDGE[2], near_way(x, z, [tuple(p[:2]) for p in STUB_])-2.9, near_way(x, z, [tuple(p[:2]) for p in UP_[::2]])-2.7, near_way(x, z, [tuple(p[:2]) for p in INTO_[::2]])-2.7, near_way(x, z, [tuple(p[:2]) for p in DOWN_[::3]]+[tuple(DOWN_[-1][:2])])-2.7-1.6*step((172-x)/6), _box(x, z, *DEN, 7)+1.1*np.sin(x*.55+1)*np.cos(z*.48)): g = np.minimum(g, q)
    return g
def _shut(x, z):                                           # above 0 where something stands in the way up there: the rest of the roadblock, the airship and its cabin
    a = np.radians(HUT[2]); u, v = np.asarray(x, float)-HUT[0], np.asarray(z, float)-HUT[1]; c, s = np.cos(a), np.sin(a); hut = np.hypot(np.maximum(np.abs(u*c-v*s-.3)-3.90, 0), np.maximum(np.abs(u*s+v*c)-1.35, 0))-.12
    props = np.maximum(1.0-near_way(x, z, [(230.3, 72.7), (230.3, 74.5)])-.35, np.maximum(.9-np.hypot(x-230.9, z-76.4), .25-near_way(x, z, [(231.2, 67.4), (232.0, 71.4)])))
    return np.maximum(props, np.maximum(np.maximum(.55-near_way(x, z, HALF_), 1.15-near_way(x, z, HEAP_)), np.maximum(2.35-near_way(x, z, HULL), -hut)))
def ground_(x, z): return np.minimum(np.maximum(np.maximum(dry(x, z), _shut(x, z)), 1.9-near_way(x, z, STREAM)), _deck(x, z))      # below 0 where you can walk
rim = seen(dry, .25, (128.0, 262.0, -42.0, 150.0))         # the same, quicker
outside = lambda x, z: np.maximum(0, rim(x, z))            # how far from there
_s = np.array([(x, z, h) for x, z, h in ROAD_[70:]]+[(x, z, h) for x, z, h in TRAIL_]+[(x, z, h) for x, z, h in STUB_]+[(x, z, h) for L_ in (UP_, DOWN_, INTO_) for x, z, h in L_[::2]]+[(x, z, DEN_H) for x in np.arange(234, 250, 1.5) for z in np.arange(5, 25, 1.5)]+[(LEDGE[0]+a, LEDGE[1]+b, TOP) for a in (-2, 0, 2) for b in (-2, 0, 2)]
    +[(x, z, HIDE) for x in np.arange(231, 244.6, 1.5) for z in np.arange(65, 81.6, 1.5)]+[(x, z, TOP) for x in np.arange(177.5, 197.6, 1.25) for z in np.arange(42, 59.6, 1.25)]+[(x, z, .30*max(0, x-162)/9) for x in np.arange(158, 170.6, 1.0) for z in np.arange(59, 80.6, 1.0)]); _s = [(x, z, h, 1.2) for x, z, h in _s]
def _floor(x, z):                                          # the height of the nearest ground you can walk on; a steep bank where two of them are close
    x, z = np.asarray(x, float), np.asarray(z, float); a = b = 0
    for px, pz, h, r in _s: d = np.hypot(x-px, z-pz); w = (np.maximum(d-r, 0)+.30*d+.35)**-8.0; a = a+w*h; b = b+w
    return a/b
floor_ = seen(_floor, .5, (150.0, 262.0, -42.0, 150.0))
def height(x, z, ice=True):                                 # ice = with the bed of the stream and the pond cut into it
    x, z = np.asarray(x, float), np.asarray(z, float); n = rough(x, z); h = 0
    for px, pz, H, r in PEAKS: d = np.hypot(x-px, z-pz)/r; a = np.arctan2(z-pz, x-px); h = np.maximum(h, H*np.clip(1-d*(1+.14*np.sin(3*a+px)+.08*np.sin(7*a+pz)), 0, None)**1.12)
    h = (h+n*np.clip(h/9, 0, 1)*1.15)*step((x-X0)/10)*step((z-NORTH)/12); o = outside(x, z); s = step(o/(11-5*step((x-211)/5))); floor = floor_(x, z)*(1-(1-step((x-165)/8))*step(o/2)); floor = np.where(x < 158, 0, floor)
    out = floor*(1-s)+np.maximum(h, .15*np.clip(x-X0-9, 0, None)*step((x-X0-6)/22))*s
    if not ice: return out
    d = np.minimum(near_way(x, z, STREAM)-1.15, np.hypot(x-POND[0], z-POND[1])-POND[2]); return np.where(x < 214, np.minimum(out, ICE-.35+1.4*np.clip(d+.25, 0, None)), out)
def climb(x, z): return height(x, z, False)                # what you walk on
def walls_():                                              # the edge of the ground you can walk on, as short straight lines [x0, z0, x1, z1] with the ground on the right as you see it on a map
    return _walls(158, 256, -2, 96)+_walls(100, 158, NORTHEND, 46)      # the pass, and Lantern Village with its wood and the path north
def _walls(x0_, x1_, z0_, z1_):
    d = .25; xs, zs = np.arange(x0_, x1_+d/2, d), np.arange(z0_, z1_+d/2, d); X_, Z_ = np.meshgrid(xs, zs); G = np.minimum(ground_(X_, Z_), np.minimum(np.minimum(np.minimum(wildwood(X_, Z_), northwood(X_, Z_)), np.hypot(X_-VILLAGE[0], Z_-VILLAGE[1])-VEDGE), _box(X_, Z_, 152, 164, -4.0, 11.6, 2))); E, at = {}, lambda a, b, p, q: tuple(np.round(np.array(p)+(np.array(q)-np.array(p))*a/(a-b), 4))
    for j in range(len(zs)-1):
        for i in range(len(xs)-1):
            P = [(xs[i], zs[j]), (xs[i+1], zs[j]), (xs[i+1], zs[j+1]), (xs[i], zs[j+1])]; v = [G[j, i], G[j, i+1], G[j+1, i+1], G[j+1, i]]; go = [at(v[k], v[(k+1) % 4], P[k], P[(k+1) % 4]) if (v[k] < 0) != (v[(k+1) % 4] < 0) else None for k in range(4)]
            for k in range(4):
                if go[k] and v[k] < 0:                     # leaves the ground here: the line comes back in at the next crossing on the way back
                    m = next(q % 4 for q in range(k+3, k, -1) if go[q % 4] and v[q % 4] >= 0); E[go[k]] = go[m]
    out = []; left = dict(E); starts = [a for a in E if a not in set(E.values())]
    while left:
        a = starts.pop() if starts else next(iter(left)); L = [a]
        while L[-1] in left: L.append(left.pop(L[-1]))
        def thin(L):
            if len(L) < 3: return L
            (ax, az), (bx_, bz) = L[0], L[-1]; q = [float(near_way(x, z, [(ax, az), (bx_, bz)])) if (ax, az) != (bx_, bz) else float(np.hypot(x-ax, z-az)) for x, z in L[1:-1]]; k = int(np.argmax(q))
            return [L[0], L[-1]] if q[k] < .06 else thin(L[:k+2])[:-1]+thin(L[k+1:])
        L = thin(L); out += [[round(float(v), 2) for v in (*p, *q)] for p, q in zip(L, L[1:]) if max(p[0], q[0]) > 159.7 or max(p[1], q[1]) < 50]
    return out
GRID = (156, -4, 103, 102)                                   # the ground as the games know it: from this x and z on, so many points each way, a metre apart
def ground_table():                                        # heights in centimetres, row after row along x. (The bridge bears you: no stream under it)
    x, z = np.meshgrid(GRID[0]+np.arange(GRID[2]), GRID[1]+np.arange(GRID[3])); h = np.where((_deck(x, z, 1.6) < 0) | (dry(x, z) < 0), climb(x, z), height(x, z)); return [int(v) for v in np.round(np.clip(h, 0, 30)*100).ravel()]
# ---- the way to Brass, the retired clock mender: a path that leaves the road, a fence with a gap in the middle, his cabin with a roof beside it over a fire pit
SPUR = [(189.0, 60.5), (187.2, 59.6), (186.5, 57.6), (186.5, 54.6), (186.2, 51.4)]      # on from the gap to the fire
BGAP, RAILS = (186.5, 2.7), (177.15, 195.85, 56.6, 44.6)    # the gap: its middle and how wide; the fence: x to x along its front at this z, and how far back its sides go
CABIN, FIRE = (190.6, 47.0), (185.6, 47.7)                 # the middle of the cabin, whose front looks towards the road; the fire pit
SIGN_AT = (189.4, 57.8, 0)                                 # his sign, by the gap
SEAT_LOGS = [(185.6, 45.75, 0), (183.75, 47.7, 90), (178.9, 64.9, 270)]        # logs to sit on, and which way you look from there: two at the fire, one on the ledge
CHEST_AT = (177.4, 61.9, 60)                               # the treasure chest on the ledge
