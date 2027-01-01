# The dark forest behind Clock Repair: where everything is. Metres from its middle, x and z as in the game (you come in at z = 17 and walk towards -z). For layout.py (trees, boulders,
# what is solid) and forest.py (mushrooms, fallen trees, the two ways out), so that both always agree.
import random
from math import hypot, sin, cos, pi, atan2
FH = 24.0                                                  # half the size of the place
FWAYS = [[(0, 19), (0, 14), (-.3, 10.5), (0, 7)],                                        # in from Clock Repair, about a house long
         [(0, 7), (-3.2, 7.6), (-6.4, 6.4), (-9.6, 5.6), (-11.8, 5.5)],                    # left: middling, to the larger clearing
         [(0, 7), (3.0, 7.3), (6.2, 8.4), (10.2, 8.6)],                                  # right: short, to a small one
         [(0, 7), (.9, 3.2), (.7, -.6), (-.7, -4.4), (-.4, -8.2), (0, -12.4)],           # ahead: two houses long, to another small one
         [(0, -12.4), (4.2, -13.3), (8.2, -12.8), (11.5, -12.8)]]                        # and from there to the way out on the cliff
FROOMS = [(-14.6, 5.2, 5.3), (10.6, 8.6, 3.9), (0, -12.6, 4.0)]                          # the clearings: x, z, radius
FOUT = 1.95                                                # how far outside them the first trees stand (their branches reach 2 m)
FHW = 1.9                                                  # half the width of a path
FGATES = {'ForestIn': (0, 17, 180), 'ForestOut': (9.8, -12.8, 270)}                      # x, z and which way you face as you come out of it
def _seg(x, z, a, b):
    ux, uz = b[0]-a[0], b[1]-a[1]; t = max(0, min(1, ((x-a[0])*ux+(z-a[1])*uz)/(ux*ux+uz*uz))); return hypot(x-a[0]-t*ux, z-a[1]-t*uz)
def fway(x, z): return min(_seg(x, z, a, b) for w in FWAYS for a, b in zip(w, w[1:]))     # how far from the middle of the nearest path
def fedge(x, z): return min(fway(x, z)-FHW, min(hypot(x-a, z-b)-r for a, b, r in FROOMS))+.22*sin(1.7*x+.6*z)*cos(1.3*z-.4*x)      # below 0: open ground
def fgate(x, z):                                           # seen from the nearest way out: sideways, and how deep into its darkness
    return min(((dx*cos(t)-dz*sin(t), -(dx*sin(t)+dz*cos(t))) for dx, dz, t in ((x-a, z-b, r*pi/180) for a, b, r in FGATES.values())), key=lambda p: hypot(*p))
_r = random.Random(41); _at = lambda x, z, gap, L: all(hypot(x-q[0], z-q[1]) >= gap for q in L)
# boulders: x, z, size, turn, how wide, kind. The first two lie on a path, and you have to go round them
FROCKS = [(1.35, .2, 1.45, 20, 1.0, 'rock_round'), (-6.0, 5.75, 1.3, 200, 1.05, 'rock_round'), (-19.0, 8.6, 1.5, 80, 1.1, 'rock_tall'), (-19.1, 5.9, .7, 10, 1.0, 'rock_round'), (13.0, 10.6, 1.2, 140, 1.0, 'rock_round'), (13.4, 9.1, .5, 60, 1.0, 'rock_tall'),
          (-2.8, -14.5, 1.25, 300, 1.0, 'rock_tall'), (1.45, 11.9, .75, 100, 1.0, 'rock_round'), (-1.95, -6.6, .7, 30, 1.0, 'rock_round'), (5.9, -11.75, .6, 250, 1.0, 'rock_round'), (-11.0, 7.3, .6, 75, 1.0, 'rock_round')]
# fallen trees: x, z of the middle, turn (0 = along x), length, thickness. The second lies across the way ahead, low enough to jump, with room to pass at one end
FLOGS = [(-15.3, .7, 4, 4.6, .30), (-1.75, -3.4, 12, 3.9, .29), (9.4, 11.4, -14, 3.6, .27)]
def _log(x, z):
    for a, b, t, l, w in FLOGS:
        c, s = cos(t*pi/180), sin(t*pi/180); u, v = (x-a)*c-(z-b)*s, (x-a)*s+(z-b)*c
        if abs(u) < l/2+.5 and abs(v) < w+.45: return True
_free = lambda x, z, gap: _at(x, z, gap, FROCKS) and not _log(x, z)
# the trees that close off the paths stand shoulder to shoulder; nobody gets between them
_c = [(x, z) for x, z in ((_r.uniform(-FH, FH), _r.uniform(-FH, FH+1)) for _ in range(120000)) if abs(fedge(x, z)-FOUT) < .05 and not (abs(fgate(x, z)[0]) < 4.2 and -.4 < fgate(x, z)[1] < 6)]
FWALL = [min(_c, key=lambda p: p[1])]
while True:
    d_ = [(min(hypot(x-a, z-b) for a, b in FWALL), x, z) for x, z in _c]; d_ = [q for q in d_ if q[0] >= 1.5]
    if not d_: break
    FWALL.append(min(d_)[1:])
FTREES = []                                                # and the dark wood behind them
for _ in range(9000):
    x, z = _r.uniform(-FH-5, FH+3), _r.uniform(-FH-1, FH+5); g = fgate(x, z)
    if 3.7 < fedge(x, z) < 10.0 and _at(x, z, 2.0, FWALL) and _at(x, z, 2.15, FTREES) and not (abs(g[0]) < 3.6 and -1 < g[1] < 4.6): FTREES.append((x, z))
# glowing mushrooms, x, z, turn, size, colour (0 blue-green, 1 violet): by the ways out, then here and there along the edges
FSHROOMS = [(1.85, 15.7, 40, 1.5, 0), (8.5, -11.0, 90, 1.6, 0), (1.95, 4.75, 0, 1.9, 1)]
for _ in range(20000):
    x, z = _r.uniform(-FH, FH), _r.uniform(-FH, FH)
    if len(FSHROOMS) < 15 and -.35 < fedge(x, z) < .15 and fway(x, z) > 1.45 and _at(x, z, 4.9, FSHROOMS) and _free(x, z, 1.5): FSHROOMS.append((x, z, _r.uniform(0, 360), _r.uniform(1.3, 2.0), int(_r.random() < .3)))
# the larger clearing: a low hill with a pile of boulders on it, and a tree that fell against them. Everything here is mossy
FHILL = (-14.8, 5.3, 3.4, .75)                             # x, z, radius, height
def fhill(x, z): d = hypot(x-FHILL[0], z-FHILL[1])/FHILL[2]; return FHILL[3]*(1 if d < .4 else 0 if d > 1 else .5+.5*cos(pi*(d-.4)/.6))
fmossy = lambda x, z: hypot(x-FROOMS[0][0], z-FROOMS[0][1]) < 6
_h = lambda L: [(FHILL[0]+q[0], FHILL[1]+q[1], *q[2:]) for q in L]
FROCKS += _h([(-.85, -.35, 1.55, 70, 1.05, 'rock_tall'), (-.40, -1.55, 1.25, 15, 1.0, 'rock_round'), (-.60, 1.0, 1.15, 120, 1.0, 'rock_round'), (.55, -2.15, .6, 200, 1.0, 'rock_tall'), (.50, 1.55, .55, 320, 1.0, 'rock_round')])
FLEAN = (*_h([(.15, 4.0)])[0], 255, 6.2, .32)              # the leaning tree: x and z of its foot, which way it leans (0 = along x), length, thickness
FITEM = _h([(.45, -.15)])[0]                               # the open spot between the boulders, facing the path: something will lie here
FSHROOMS += _h([(1.15, -1.45, 10, 1.3, 0), (1.25, .95, 80, 1.1, 0), (-2.05, 1.75, 200, 1.6, 0), (-2.1, -1.7, 130, 1.4, 0), (1.35, 3.35, 300, 1.5, 0), (3.0, -2.7, 50, 1.7, 0)])
# the great clock, a sculpture in the clearing on the right: x, z and which way it faces
FROCKS = [q for q in FROCKS if q[:2] != (13.4, 9.1)]       # (it stands where this little one was; the mushrooms above still keep away from it)
FGREAT = (12.35, 8.5, 270)
# treasure chests: x, z, which way it faces, what it holds (names in CONSUMABLES) and how much gold. One at the foot of the hill, beside the path; one at the foot of the great clock, which fills up again when you wind the clock
PRIZES = ['gold', 'plush', 'glass', 'tin', 'wood', 'paper', 'Patch Kit', 'Spare Spring', 'sheet', 'Snow Globe']      # what can be in the great clock's chest: a different thing every day (Game.draw_prize)
FCHESTS = {'Clearing': (*_h([(2.75, -1.35)])[0], 65, ['Spare Spring', 'Patch Kit'], 0), 'GreatClock': (10.30, 8.5, 270, PRIZES, 0)}
FSHROOMS += [(10.75, 9.75, 20, 1.4, 1), (11.9, 6.3, 80, 1.7, 0)]                    # a violet one next to the gold, and one to light the great clock's other side
# lost clocks: part of the wood, kind (forest_clocks.py), x, z, which way its face looks, size, leaning back, leaning sideways, how deep it is in the ground (above it: it hangs from a branch),
# and what is solid of it: x, z from there, half sizes, height. Each way has a kind of its own, so that you know where you are
FCLOCKS = [('In', 'alarm_red', -1.55, 12.7, 25, 1.0, 24, 18, .27, (0, 0, .40, .26, .75)), ('In', 'alarm_brass', 1.5, 9.5, -30, .9, 34, -28, .22, (0, 0, .36, .26, .65)),
           ('Left', 'cuckoo_dark', -3.3, 5.95, 55, 1.05, 22, 15, .24, (0, 0, .34, .34, .8)), ('Left', 'cuckoo_light', -8.4, 7.75, 115, 1.0, 38, -20, .16, (0, 0, .34, .34, .7)), ('Left', 'cuckoo_hung', -5.0, 9.0, 120, .95, 0, 5, -2.15, None),
           ('Left', 'mantel_red', -18.6, 4.5, 150, 1.1, 20, 18, .07, (0, 0, .52, .36, .7)),
           ('Ahead', 'longcase_red', -1.15, 2.9, 12, .95, 8, 12, .55, (0, 0, .36, .28, 2)), ('Ahead', 'longcase_nut', 1.2, -5.1, 6, .92, 82, 4, -.02, (.1, -1.2, .34, 1.25, .45)), ('Ahead', 'regulator', -1.25, -1.5, 14, 1.1, 0, -4, -1.95, None),
           ('Right', 'station', 4.3, 5.95, 300, 1.0, 16, 8, .60, (0, 0, .28, .64, .85)), ('Right', 'cog', 6.4, 10.0, 235, 1.0, 24, 0, .46, (0, 0, .34, .48, .6)), ('Right', 'school', 8.3, 6.1, 305, 1.1, 34, 18, .34, (0, 0, .40, .42, .7)),
           ('Out', 'carriage', -2.75, -11.2, 35, 1.15, 16, -18, .15, (0, 0, .30, .28, .85)), ('Out', 'mantel_nut', 3.4, -14.7, -10, 1.2, 26, 13, .06, (0, 0, .58, .34, .7))]
# other trees among the firs: 0 fir, 1 oak, 2 dead. Some in the wall along the paths and in the wood behind it, and a few that stand by themselves at the edges of the open ground
_r = random.Random(57); _kind = lambda oak, dead: (lambda v: 1 if v < oak else 2 if v < oak+dead else 0)(_r.random())
FWALLK = [_kind(.20, .13) for _ in FWALL]; FTREESK = [_kind(.12, .05) for _ in FTREES]; FSTAND = []
for _ in range(60000):
    x, z = _r.uniform(-FH, FH), _r.uniform(-FH, FH)
    if len(FSTAND) < 8 and .15 < fedge(x, z) < .9 and fway(x, z) > 1.9 and _at(x, z, 7.0, FSTAND) and _free(x, z, 1.5) and _at(x, z, 1.1, FSHROOMS) and _at(x, z, 1.5, [(q[2], q[3]) for q in FCLOCKS]) and _at(x, z, 2.2, list(FCHESTS.values())) and hypot(x-FGREAT[0], z-FGREAT[1]) > 2.6 and all(hypot(x-q[0], z-q[1]) > 3.4 for q in FGATES.values()): FSTAND.append((x, z, 2 if len(FSTAND) % 3 else 1))
