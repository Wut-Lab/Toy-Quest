# The mountains east of Minute City as functions in the game's own coordinates: where the road up the pass runs, where you can walk, and the height of everything.
# mountain_pass.py builds and paints them, layout.py puts the road, the firs, the boulders and Brass's place on them.
import numpy as np
X0, X1, MZ, HALFZ = 171.0, 252.0, 69.3, 78.0               # from the foot to the far side; the middle of the pass, and how far they reach on either side of it
PEAKS = ((201, 45, 38, 34), (222, 28, 52, 44), (206, 8, 34, 34), (199, 96, 33, 32), (220, 112, 47, 42), (208, 136, 32, 32), (243, 62, 40, 36), (246, 84, 44, 38), (190, 24, 20, 24), (189, 118, 19, 24))      # x, z, height, how wide
CLIMB = (160.0, 180.0, 2.4)                                # the road climbs from x to x, by so many metres, and is level from there on. The ground you walk on depends on x alone
PASS_END = 198.0                                           # so far you can go for now: snow and boulders block the road
YARD_ = (176.5, PASS_END, 41.0, 64.0)                      # Brass's place on its north side [x0, x1, z0, z1]: it overlaps the road's own strip
_r = np.random.default_rng(12); _w = [(_r.uniform(-1, 1, 2)*f, _r.uniform(0, 6.28), a) for f, a, n in ((.16, 1.0, 5), (.40, .45, 6), (.95, .20, 7), (2.1, .08, 8)) for _ in range(n)]
def rough(x, z): return sum(a*np.sin(k[0]*x+k[1]*z+p) for k, p, a in _w)
def step(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def way(x): x = np.asarray(x, float); return MZ+3.6*np.sin(np.clip((x-160)/38, 0, 1.5)*2*np.pi)*step((x-157)/8)      # the middle of the road: straight to the towers, then in bends up through the pass
def climb(x): a, b, h = CLIMB; return h*step((np.asarray(x, float)-a)/(b-a))
def outside(x, z):                                          # how far from the ground you can walk on
    x, z = np.asarray(x, float), np.asarray(z, float); box = lambda x0, x1, z0, z1: np.hypot(np.maximum(0, np.maximum(x0-x, x-x1)), np.maximum(0, np.maximum(z0-z, z-z1)))
    return np.minimum(np.minimum(box(140, PASS_END+1, MZ-8.4, MZ+8.4), box(YARD_[0]-.4, PASS_END+1, YARD_[2]-.4, YARD_[3])), np.where(x > PASS_END, np.maximum(0, np.abs(z-way(x))-3.4), 99))
def height(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); n = rough(x, z); h = 0
    for px, pz, H, r in PEAKS: d = np.hypot(x-px, z-pz)/r; a = np.arctan2(z-pz, x-px); h = np.maximum(h, H*np.clip(1-d*(1+.14*np.sin(3*a+px)+.08*np.sin(7*a+pz)), 0, None)**1.12)
    h = (h+n*np.clip(h/9, 0, 1)*1.15)*step((x-X0)/10); floor = climb(x)+.15*np.clip(x-200, 0, None)*step((x-197)/22); s = step(outside(x, z)/11)
    return floor*(1-s)+np.maximum(h, .15*np.clip(x-X0-9, 0, None)*step((x-X0-6)/22))*s
# ---- the way to Brass, the retired clock mender: a path that leaves the road, a fence with a gap in the middle, his cabin with a roof beside it over a fire pit
SPUR = [(179.4, 69.2), (180.6, 66.2), (182.6, 63.4), (185.2, 60.6), (186.4, 57.6), (186.5, 54.6), (186.2, 51.4)]      # on from the gap to the fire
BGAP, RAILS = (186.5, 2.7), (177.15, 195.85, 56.6, 44.6)    # the gap: its middle and how wide; the fence: x to x along its front at this z, and how far back its sides go
CABIN, FIRE = (190.6, 47.0), (185.6, 47.7)                 # the middle of the cabin, whose front looks towards the road; the fire pit
SIGN_AT = (182.6, 66.4, 300)                               # his sign, where the path leaves the road
SEAT_LOGS = [(185.6, 45.75, 0), (183.75, 47.7, 90)]        # logs to sit on, and which way you look from there
def near_way(x, z, pts):                                   # how far from a line through these points
    x, z = np.asarray(x, float), np.asarray(z, float); best = np.full(np.broadcast(x, z).shape, 1e9)
    for (ax, az), (bx_, bz) in zip(pts, pts[1:]): ux, uz = bx_-ax, bz-az; t = np.clip(((x-ax)*ux+(z-az)*uz)/(ux*ux+uz*uz), 0, 1); best = np.minimum(best, np.hypot(x-ax-t*ux, z-az-t*uz))
    return best
