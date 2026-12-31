# The pond north of Pine Block Village, in metres in the game's own coordinates: used by layout.py and pond_kit.py; the games get the same numbers with the map ("pond").
from math import sin, cos, pi, hypot, atan2
POND_AT, POND_R, POND_WAVE = (0.0, -41.0), (11.0, 7.5), ((.06, 3, .8), (.035, 5, 2.1))      # its middle, half its width and depth, and how the shore wanders in and out
def shore(a): return 1+sum(h*sin(n*a+p) for h, n, p in POND_WAVE)
def wet(x, z): u, v = (x-POND_AT[0])/POND_R[0], (z-POND_AT[1])/POND_R[1]; return hypot(u, v)/shore(atan2(v, u))      # below 1 = in the water
def bank(a, f=1): return POND_AT[0]+POND_R[0]*f*shore(a)*cos(a), POND_AT[1]+POND_R[1]*f*shore(a)*sin(a)
DOCK = (-10.9, -5.2, -39.0, .75, .28)                      # x0, x1, z, half width, height
