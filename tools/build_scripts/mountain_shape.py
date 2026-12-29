# The mountains east of Minute City as a function: height(x, z) in metres, in the game's own coordinates. mountains.py builds and paints them, layout.py puts firs on their slopes.
import numpy as np
X0, X1, MZ, HALFZ = 171.0, 252.0, 69.3, 78.0               # from the foot to the far side; the middle of the pass, and how far they reach on either side of it
PEAKS = ((201, 45, 38, 34), (222, 28, 52, 44), (206, 8, 34, 34), (199, 96, 33, 32), (220, 112, 47, 42), (208, 136, 32, 32), (243, 62, 40, 36), (246, 84, 44, 38), (190, 24, 20, 24), (189, 118, 19, 24))      # x, z, height, how wide
_r = np.random.default_rng(12); _w = [(_r.uniform(-1, 1, 2)*f, _r.uniform(0, 6.28), a) for f, a, n in ((.16, 1.0, 5), (.40, .45, 6), (.95, .20, 7), (2.1, .08, 8)) for _ in range(n)]
def rough(x, z): return sum(a*np.sin(k[0]*x+k[1]*z+p) for k, p, a in _w)
def way(x): return MZ+4.5*np.sin(np.clip((x-X0-4)/46, 0, 1.4)*np.pi)      # the middle of the road up through the pass
def step(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def height(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); n = rough(x, z); h = 0
    for px, pz, H, r in PEAKS: d = np.hypot(x-px, z-pz)/r; a = np.arctan2(z-pz, x-px); h = np.maximum(h, H*np.clip(1-d*(1+.14*np.sin(3*a+px)+.08*np.sin(7*a+pz)), 0, None)**1.12)
    h = h+n*np.clip(h/9, 0, 1)*1.15; floor = .15*np.clip(x-X0-9, 0, None)*step((x-X0-6)/22)
    s = step((np.abs(z-way(x))-3.4)/15); return (floor+(np.maximum(h, floor)-floor)*s)*step((x-X0)/10)
