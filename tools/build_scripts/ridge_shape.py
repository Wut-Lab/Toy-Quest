# Ridge Line Road, the short path behind Clock Repair, and the ridge between and beyond them, as functions in metres in the game's own coordinates.
# layout.py lays the paths and raises the trees with them, ridge.py builds and paints the ridge.
import numpy as np
from math import sin, cos, pi, hypot
R0, R1 = 49.0, 1.0; W0, W1, WZ_ = 40.2, 13.5, 80.2                                     # where each path begins and ends (the road: where its cobbles end), and the middle of the short one
def lane3(x): u = (R0-x)/(R0-R1); return 69.3-4.2*(.5-.5*cos(pi*min(1, max(0, u*4))))-4.0*sin(u*2*pi*1.6)*min(1, max(0, u*5))
lane4 = lambda x: WZ_+1.6*sin((W0-x)/(W0-W1)*2*pi)
trail3 = [(R0+(R1-R0)*i/120, lane3(R0+(R1-R0)*i/120)) for i in range(121)]; trail4 = [(W0+(W1-W0)*i/60, lane4(W0+(W1-W0)*i/60)) for i in range(61)]
RX0, RX1, RZ1, RH = -30.0, 42.5, 104.0, 9.0                                             # how far the ridge reaches; its height where it is a cliff
_way = np.array([(p[0], p[1], 3.15) for p in trail3]+[(R1, lane3(R1), 4.6)]+[(R1-.5*i, lane3(R1), 3.15) for i in range(1, 80)])      # the road goes on west one day
_yard = np.array([(p[0], p[1], 3.3) for p in trail4]+[(W1, lane4(W1), 4.7)]+[(W1-i, lane4(W1), 4.0) for i in (1, 2, 3, 4)]); _q = np.random.default_rng(23); _wv = [(_q.uniform(-1, 1, 2)*f, _q.uniform(0, 6.28), a) for f, a, n in ((.25, .55, 5), (.8, .3, 6), (2.0, .12, 7)) for _ in range(n)]
def smoothstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def waves(x, z): return sum(a*np.sin(k[0]*x+k[1]*z+p) for k, p, a in _wv)
def foot(x): x = np.asarray(x, float)[..., None]; d = _way[:, 2]**2-(x-_way[:, 0])**2; return np.where(d > 0, _way[:, 1]+np.sqrt(np.maximum(d, 0)), -1e9).max(-1)      # where the rock begins, on the south side of the road
def grown(x): return smoothstep((40.5-np.asarray(x, float))/27)                          # 0 = flat, by the town ... 1 = a cliff
LX0, LX1, LZ, LH = 7.0, 17.0, 70.4, 3.4                                                  # the ledge in the cliff above the road: from x to x, its back wall, its height
TX_, TZ_, UX, HOL = 11.4, WZ_, 12.0, 3.5                                                 # (TX_, TZ_) = where the short path goes into the dark forest, (UX, LZ) = where it comes out on the ledge; that wood stands in a hollow, HOL metres deep
def ledge(x): x = np.asarray(x, float); return smoothstep((x-LX0+1.2)/1.2)*smoothstep((LX1+1.2-x)/1.2)
def wall(x): return LZ+HOL*smoothstep((4.9-np.abs(np.asarray(x, float)-UX))/1.3)          # the rock at the back of the ledge
def ramp(x): return (8.5-7.3*smoothstep((40.5-np.asarray(x, float))/19))*(1-ledge(x))+.6*ledge(x)                   # how many metres it takes to climb: a slope at first, then nearly upright
def ridge(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); g = grown(x); d = z-foot(x); t = np.clip(d/ramp(x), 0, 1); up = smoothstep(t)*(1-g)+(1-(1-t)**2.2)*g
    dy = np.sqrt(((x[..., None]-_yard[:, 0])**2+(z[..., None]-_yard[:, 1])**2)).__sub__(_yard[:, 2]).min(-1)                     # how far from the short path
    climb = RH*g*smoothstep(dy/(6.5-3.0*ledge(x)))*1.1
    top = RH*g*(1+.10*waves(x*.55, z*.55))+.7*g*waves(x, z)*smoothstep(d/5); h = np.minimum(up*top, climb); l_ = ledge(x)
    step_ = LH*(1-(1-t)**2.2); h = h*(1-l_)+l_*np.minimum(np.where(z < wall(x), step_, LH+np.maximum(0, top-LH)*(1-(1-np.clip((z-wall(x))/1.1, 0, 1))**2.2)), climb)
    return np.maximum(0, h)*smoothstep((RZ1-z)/14)*smoothstep((x-RX0)/12)
