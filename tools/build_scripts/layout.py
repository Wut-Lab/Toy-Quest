# The village map, shared by both games -> assets\village.json   (run with Blender's python -X utf8)
# Game axes: x right, z toward the viewer. rot = turn about the vertical in degrees; a piece's front faces (sin rot, cos rot).
# "put" = pieces to place [x, z, rot, scale, stretch along its own x, height above the ground if not 0]; "boxes" = solid things [x, z, half x, half z, top]
import json, math, random
from math import sin, cos, pi, radians, degrees, hypot
random.seed(24); OUT = r'C:\BlenderAndAI\assets\village.json'
ROAD, LINE, END, HALF = 1.6, 2.0, 22.6, 31.0            # half road width, fence line, end of the road, edge of the world
FRONT = 4.7                                             # house fronts stand this far from the middle of the road
SIZE = {'house_cottage': (3.3, 3.08, 2.75), 'house_lodge': (4.0, 4.53, 3.1), 'house_round': (2.95, 3.72, 2.9), 'house_player': (3.4, 3.08, 2.75), 'house_howard': (3.4, 3.08, 2.75)}     # half width, middle to front step, middle to back (solid part)
put, boxes, npcs, paths, runs, houses = {}, [], [], [], [], []
def add(k, x, z, rot=0, s=1, sx=1, y=0): put.setdefault(k, []).append([round(x, 3), round(z, 3), round(rot % 360, 2), round(s, 3), round(sx, 3)]+([y] if y else []))
def box(x, z, hx, hz, top, base=0): boxes.append([round(x, 3), round(z, 3), round(hx, 3), round(hz, 3), round(base+top, 2) if base else top]+([round(base, 2)] if base else []))      # top = how high it is, base = the height of the ground there
ARMS = {'N': (0, -1), 'E': (1, 0), 'S': (0, 1), 'W': (-1, 0)}
class Arm:                                              # d = distance out along the road, o = distance to its right (looking outward)
    def __init__(s, n): s.n = n; s.a = ARMS[n]; s.r = (-s.a[1], s.a[0])
    def at(s, d, o): return s.a[0]*d+s.r[0]*o, s.a[1]*d+s.r[1]*o
    def face(s, side): return degrees(math.atan2(-s.r[0]*side, -s.r[1]*side))          # look at the road from this side
    def box(s, d, o, hd, ho, top): x, z = s.at(d, o); box(x, z, *((hd, ho) if s.a[0] else (ho, hd)), top)
A = {n: Arm(n) for n in ARMS}
# one of each house on every arm (north has two brown lodges and no blue house, by request): right side near the crossing, right side far, left side far
PLAN = {'N': ('house_lodge', 'house_cottage', 'house_lodge'), 'E': ('house_round', 'house_lodge', 'house_cottage'), 'S': ('house_cottage', 'house_round', 'house_lodge'), 'W': ('house_round', 'house_player', 'house_lodge')}      # house_player: where the three nutcrackers you play as live, across from the way out (player_house.py)
SPOTS = ((8.2, 1), (17.7, 1), (17.7, -1))
YARDS = {('W', 0): 1.3}                                 # no house here, by request: worn earth with a small round of grass (this radius) in the middle
lawns, ghosts = [], []

# fence along both sides of a road; "gaps" are openings [from, to]
def fence(arm, side, gaps, start=LINE, end=END):
    p = start
    for g0, g1 in sorted(gaps)+[(end, end)]:
        if g0-p > .5:
            n = max(1, round((g0-p)/2)); L = (g0-p)/n; f = arm.face(side); th = radians(f); u = (cos(th), -sin(th))      # sections run along their own x
            flip = u[0]*arm.a[0]+u[1]*arm.a[1] < 0
            for i in range(n): d = p+L*(i+1 if flip else i); add('fence', *arm.at(d, side*LINE), f, 1, L/2)
            add('fence_post', *arm.at(p if flip else g0, side*LINE), f); arm.box((p+g0)/2, side*LINE, (g0-p)/2+.10, .11, 1.3); runs.append([arm.n, side, p, g0])
        p = g1

names = iter(['Hazel', 'Tock', 'Bramble', 'Pip', 'Maple', 'Figgy', 'Lark', 'Barnaby', 'Juniper', 'Rusk', 'Wren', 'Alder'])
lines = iter(["Welcome to the village!", "Mind the rats past the pines.", "I sweep this path every day.", "The lamps never go out here.", "Need parts? Beat a wild toy, then pick Workbench in the menu.", "My roof is real pine, you know.",
    "My paper bird came loose once. I chased it all the way to the apple trees. Best morning ever!", "The market stall has something new every day.", "The bushes took me all summer.", "Geese! Always with the geese.", "Robin from Minute City has the same hat. And the same scarf. We each say the other one copied.", "Have you seen my toy train?"])
walks = {'N': (0, 2), 'E': (1,), 'S': (0, 1), 'W': (2,)}; k = 0; GAP = 1.15
for n, arm in A.items():
    gaps = {1: [], -1: []}
    for i, ((d, side), h) in enumerate(zip(SPOTS, PLAN[n])):
        hw, fr, bk = SIZE[h]; o = side*(FRONT+fr); f = arm.face(side); yard = (n, i) in YARDS; yard or add(h, *arm.at(d, o), f); gaps[side].append((d-GAP, d+GAP)); front = fr-(1.45 if h == 'house_lodge' else .62)
        arm.box(d, side*(FRONT+fr+(bk-front)/2), hw, (front+bk)/2, 6); yard and (ghosts.append(boxes[-1]), lawns.append([*map(lambda v: round(v, 3), arm.at(d, side*(FRONT+fr))), YARDS[n, i]])); houses.append([n, d, side, h]); step = FRONT-.1; paths.append([*map(lambda v: round(v, 3), arm.at((d), side*(ROAD+step)/2)), f, round(step-ROAD, 2)])
        if h == 'house_lodge':                          # porch: posts and rails are solid, the way to the door is open
            for q in (-1, 1): arm.box(d+q*1.7, side*(FRONT+.72), .75, .55, 1.4)
        # ---- who lives here
        col = ('green', 'red', 'blue')[k % 3]; size = (1.0, .92, 1.06, .96)[k % 4]
        if i in walks[n]:
            j = (-1)**k; route = [arm.at(d, side*(FRONT-.55)), arm.at(d, side*1.05), arm.at(d+j*4.2, side*1.05)] if k % 2 else [arm.at(d-3.6, side*1.0), arm.at(d+3.6, side*1.0)]
        else: route = [arm.at(d+(1.55 if k % 2 else -1.55), side*(FRONT-.75 if h != 'house_lodge' else FRONT-1.05))]
        npcs.append({'name': next(names), 'color': col, 'size': size, 'face': round(f, 1), 'route': [[round(a, 2), round(b, 2)] for a, b in route], 'line': next(lines), 'home': 'yard' if yard else h}); k += 1
    # ---- places where something else stands on the fence line
    if n == 'S': gaps[-1].append((4.2, 8.0))             # market stall
    if n == 'E': gaps[-1].append((4.6, 8.4))             # the big toy train on show
    if n == 'W': gaps[1].append((11.6, 14.6))            # living hedge instead of pickets
    if n == 'N': gaps[-1].append((10.4, 12.6))           # a way out to the meadow
    for side in (1, -1): fence(arm, side, gaps[side], LINE)
# Wren strolls along the west road: the house she used to stand at is the players' now
next(n for n in npcs if n['name'] == 'Lark').update(color='scarf_purple')      # two of the villagers wear scarves and paper birds (scarf_ladies.py)
next(n for n in npcs if n['name'] == 'Wren').update(color='scarf_red', home='', route=[[-14.6, -1.05], [-4.6, -1.05]])
# a lamp on each corner of the crossing, tucked just inside the fence corner
for x in (1, -1):
    for z in (1, -1): add('streetlight', x*2.62, z*2.62, degrees(math.atan2(-x, -z))); box(x*2.62, z*2.62, .3, .3, 5)
lamps = [[p[0], 3.64, p[1]] for p in put['streetlight']]

# ---------------- ornamental bushes at four houses
def bush(k, arm, d, o, s, solid=True):
    add(k, *arm.at(d, o), random.uniform(0, 360), s)
    if solid: arm.box(d, o, .85*s, .72*s, 1.4)
def house(n, i): (d, side), h = SPOTS[i], PLAN[n][i]; return A[n], d, side, h
a, d, s, h = house('N', 0)                              # 1: roses flanking the gate, spilling over the fence, and a pair by the steps
for q in (-1, 1): bush('bush_flower', a, d+q*2.0, s*2.42, .62); bush('bush_flower', a, d+q*3.7, s*(FRONT+.2), .50)
a, d, s, h = house('E', 1)                              # 2: a clipped-looking row all along the inside of the fence, berries and roses in turn
for j, q in enumerate((-3.7, -2.75, -1.85, 1.85, 2.75, 3.7)): bush('bush_flower' if j % 2 else 'bush_berry', a, d+q, s*2.50, .44)
a, d, s, h = house('S', 1)                              # 3: a ring hugging the round house, with gate-post berries
for q in (-68, -46, 46, 68): bush('bush_berry' if abs(q) > 60 else 'bush_flower', a, d+3.75*sin(radians(q)), s*(FRONT+3.72-3.75*cos(radians(q))), .46)
for q in (-1, 1): bush('bush_berry', a, d+q*1.75, s*2.40, .42)
a, d, s, h = house('W', 0)                              # 4: living hedge filling a stretch of the fence line, and corner roses
for j in range(4): bush('bush_berry', a, 11.98+j*.76, s*2.0, .52)
for q in (-1, 1): bush('bush_flower', a, d+q*1.95, s*2.45, .55)

# ---------------- market stall, step crate, train
stall = A['S'].at(6.1, -2.55); add('stall', *stall, A['S'].face(-1)); A['S'].box(6.1, -2.55, 1.2, .5, .8)
crate = A['S'].at(7.65, -2.45); add('crate', *crate, 12); A['S'].box(7.65, -2.45, .32, .32, .42)
picks = [[round(v, 3) for v in A['S'].at(6.1+q, -2.55)] for q in (-.8, 0, .8)]
orbs = [[round(v, 3) for v in A['S'].at(6.1+q, -2.55-.32)] for q in (-1, -.5, 0, .5, 1)]      # the stall's whole stock of XP orbs, in a row at the back
train = [round(v, 3) for v in A['E'].at(6.5+.68, -2.75)]

# ---------------- trees: firs in dense stands, apples in small orchards
def free(x, z, gap):
    if max(abs(x), abs(z)) > HALF+7: return False
    if any(abs(x-b[0]) < b[2]+gap and abs(z-b[1]) < b[3]+gap for b in boxes): return False
    return not (min(abs(x), abs(z)) < 3.6 and max(abs(x), abs(z)) < END+4)
def stand(cx, cz, r, n, gap=1.75, k='tree_fir'):
    got = []; t = 0
    while len(got) < n and t < 4000:
        t += 1; q = random.random()**.62*r; a = random.random()*2*pi; x, z = cx+q*cos(a), cz+q*sin(a); e = q/r; s = random.uniform(.92, 1.42)*(1-.45*e*random.random()) if k == 'tree_fir' else random.uniform(.88, 1.14)
        if not free(x, z, 1.5) or any(hypot(x-u, z-v) < gap*(.62+.38*s) for u, v in got): continue
        got.append((x, z)); add(k, x, z, random.uniform(0, 360), s); box(x, z, .17, .17, 5)
for cx, cz, r, n in ((21, -25.5, 6.8, 13), (-25.5, -23, 6.8, 13), (25, 24, 6.6, 12), (-24, 25.5, 6.8, 13), (31.5, -11, 4.4, 6), (-31.5, 11, 4.4, 6), (10.5, 31.5, 4.6, 6), (-10.5, -31.5, 4.6, 6), (32, 11, 4, 5), (-32, -9.5, 4, 5), (10.5, -32, 4, 5), (-10.5, 32, 4, 5)): stand(cx, cz, r, n)
for cx, cz, r, n in ((15.4, 15.2, 3.4, 4), (-15.2, 15.2, 3.4, 4), (-15.0, -15.0, 3.2, 3), (15.4, -15.2, 3.4, 4)): stand(cx, cz, r, n, 3.0, 'tree_apple')

# ---------------- worn earth, and grass that grows where feet don't go
dirt = []
def patch(x, z, w, l, rot): dirt.append([round(v, 2) for v in (x, z, w, l, rot)])
for x, z, f, L in paths: patch(x, z, 2.0, L*1.42, f)
for n, arm in A.items():
    patch(*arm.at(END+1.2, 0), 5.2, 5.5, random.uniform(0, 360)); patch(*arm.at(END+4, random.uniform(-1, 1)), 3.6, 4.2, random.uniform(0, 360))
patch(*A['N'].at(11.5, -3.3), 2.6, 5, 90); patch(*stall, 4.6, 2.6, 90)
t = 0
while len(dirt) < 46 and t < 2000:
    t += 1; x, z = random.uniform(-28, 28), random.uniform(-28, 28)
    if free(x, z, 1.2) and all(hypot(x-q[0], z-q[1]) > 4.5 for q in dirt): patch(x, z, random.uniform(1.6, 3.8), random.uniform(1.6, 3.8), random.uniform(0, 360))
def bare(x, z): return any(hypot(x-q[0], z-q[1]) < min(q[2], q[3])*.34 for q in dirt)
for _ in range(9000):
    if len(put.get('grass_tuft', []))+len(put.get('grass_flowers', [])) >= 1500: break
    r = 33 if random.random() < .7 else 21; x, z = random.uniform(-r, r), random.uniform(-r, r)
    if min(abs(x), abs(z)) < ROAD+.22 and max(abs(x), abs(z)) < END+.5 or bare(x, z): continue
    if any(abs(x-b[0]) < b[2]+.12 and abs(z-b[1]) < b[3]+.12 for b in boxes if b[4] >= 5): continue
    add('grass_flowers' if random.random() < .16 else 'grass_tuft', x, z, random.uniform(0, 360), random.uniform(.75, 1.35))
for arm, side, p, q in [(A[n], s, p, q) for n, s, p, q in runs]:     # longer grass where the mower can't reach: under the fences
    d = p+.2
    while d < q: add('grass_tuft', *arm.at(d, side*(LINE+random.uniform(-.10, .26))), random.uniform(0, 360), random.uniform(.6, 1.0)); d += random.uniform(.35, .9)

# yards: the plot was kept clear like a house until here, so the rest of the village stays put
for g in ghosts: boxes.remove(g)
rnd = random.Random(5)
for x, z, r in lawns:
    patch(x, z, 8.4, 8.4, 40)
    for k in ('grass_tuft', 'grass_flowers'): put[k] = [p for p in put[k] if hypot(p[0]-x, p[1]-z) > 3.1]
    for _ in range(46): a, q = rnd.random()*2*pi, r*1.02*rnd.random()**.5; add('grass_tuft', x+q*cos(a), z+q*sin(a), rnd.uniform(0, 360), rnd.uniform(.6, 1.0))
    put['grass_tuft'] = [p for p in put['grass_tuft'] if hypot(p[0]-x, p[1]-z) > .34]; add('tree_apple', x, z, 200, 1.7); box(x, z, .29, .29, 5)      # one tall tree in the grass

# ---------------- the path out of the village, on the right: a winding dirt trail through a fir wood, as long as the village is wide
LONG = 2*END; EAST = [96.0, 13.0]                       # its length; the world reaches this far east there, and this far to each side of it
rnd = random.Random(11); lane = lambda x: 2.6*sin((x-END)/LONG*2*pi*1.2)*min(1, (x-END)/LONG*4)
trail = [[round(END+LONG*i/90, 2), round(lane(END+LONG*i/90), 2)] for i in range(91)]
off = lambda x, z: min(hypot(x-a, z-b) for a, b in trail)
for i in range(1, 91, 3):
    (x, z), (x0, z0) = trail[i], trail[i-1]; patch(x, z+rnd.uniform(-.12, .12), rnd.uniform(4.2, 5.2), rnd.uniform(3.0, 3.6), degrees(math.atan2(z0-z, x-x0))+rnd.uniform(-5, 5)+rnd.choice((0, 180)))
fx, fz = trail[-1]; patch(fx, fz, 7.5, 7, 20); patch(fx+.6, fz-.8, 6, 6.5, 100)         # a clearing at the far end
pebbles = [[round(x+rnd.uniform(-.2, .2), 2), round(z+rnd.choice((-1, 1))*rnd.uniform(1.25, 1.75), 2), round(rnd.uniform(.06, .17), 2)] for x, z in trail[3:-6] for _ in range(rnd.choice((0, 1, 1, 2)))]
benches = []
def bench(x, z, rot=0):                                 # rot 0 faces the viewer, 180 away
    s = 1 if rot == 0 else -1; add('bench', x, z, rot); box(x, z, .95, .25, .45); box(x, z-.21*s, .95, .06, 1.0); benches.append([round(x, 3), round(z, 3), rot])
bench(46.0, lane(46.0)-2.3); bench(fx, fz-3.2)
for x, z, s in ((44.3, lane(46)-2.5, .5), (47.7, lane(46)-2.5, .46), (fx-1.8, fz-3.4, .5), (fx+1.8, fz-3.4, .5)):
    add('bush_berry' if s == .5 else 'bush_flower', x, z, rnd.uniform(0, 360), s); box(x, z, .85*s, .72*s, 1.4)
def roomy(x, z, gap): return off(x, z) > gap and hypot(x-fx, z-fz) > 5.6 and all(hypot(x-b[0], z-b[1]) > 3 for b in benches) and not any(abs(x-b[0]) < b[2]+.9 and abs(z-b[1]) < b[3]+.9 for b in boxes)
got = []; t = 0
while len(got) < 92 and t < 6000:
    t += 1; x, z = rnd.uniform(33, 82), rnd.choice((-1, 1))*(3.8+17*rnd.random()**1.25); s = rnd.uniform(.85, 1.4)
    if roomy(x, z, 3.7) and all(hypot(x-u, z-v) > 1.9 for u, v in got): got.append((x, z)); add('tree_fir', x, z, rnd.uniform(0, 360), s); box(x, z, .17, .17, 5)
t = n = 0
while n < 640 and t < 9000:
    t += 1; x, z = rnd.uniform(27, 76), rnd.uniform(-15, 15)
    if x < 33 and abs(z) > 3.6 or off(x, z) < 1.45 or hypot(x-fx, z-fz) < 2.6 or any(abs(x-b[0]) < b[2]+.1 and abs(z-b[1]) < b[3]+.1 for b in boxes if b[4] < 5): continue
    n += 1; add('grass_flowers' if rnd.random() < .14 else 'grass_tuft', x, z, rnd.uniform(0, 360), rnd.uniform(.75, 1.4))
print('trail', round(sum(hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(trail, trail[1:])), 1), 'm, firs', len(got), 'nearest solid thing', round(min(hypot(max(abs(x-b[0])-b[2], 0), max(abs(z-b[1])-b[3], 0)) for x, z in trail for b in boxes), 2))

# a lamp at the very end of the road's fence, where the path begins
gate = (23.1, -2.45); add('streetlight', *gate, 0); box(*gate, .3, .3, 5); lamps.append([gate[0], 3.64, gate[1]])
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if hypot(p[0]-gate[0], p[1]-gate[1]) > .45]
# the village's east edge: closed by a fence that turns off at the end posts, then by a thicket of firs and bushes, so the road is the only way out to the path
rnd = random.Random(7); TURN = 17.0; near = lambda x, z, gap: any(abs(x-b[0]) < b[2]+gap and abs(z-b[1]) < b[3]+gap for b in boxes)
for side in (-1, 1):
    n = 8; L = (TURN-LINE)/n
    for i in range(n): add('fence', END, side*(TURN-i*L), 270 if side < 0 else 90, 1, L/2)      # each section starts with a post; the last one meets the road's own end post
    box(END, side*(TURN+LINE)/2, .11, (TURN-LINE)/2, 1.3)
    for i, z in enumerate([TURN+.7+j*1.25 for j in range(12)]):                                 # thicket: firs in a zigzag, bushes filling the gaps
        x = END+(-.55, .55)[i % 2]+rnd.uniform(-.2, .2); z *= side
        if not near(x, z, .75): add('tree_fir', x, z, rnd.uniform(0, 360), rnd.uniform(.95, 1.35)); box(x, z, .17, .17, 5)
        add('bush_berry' if i % 3 else 'bush_flower', END+rnd.uniform(-.15, .15), z+side*.6, rnd.uniform(0, 360), rnd.uniform(.6, .72))
    box(END, side*(TURN+HALF+1)/2, .5, (HALF+1-TURN)/2, 1.4)
    got = []; t = 0
    while len(got) < 11 and t < 3000:                                                           # and a loose stand of firs behind the fence
        t += 1; x, z = rnd.uniform(24.3, 29.5), side*rnd.uniform(5.2, 18)
        if not near(x, z, 1.1) and all(hypot(x-u, z-v) > 2.1 for u, v in got): got.append((x, z)); add('tree_fir', x, z, rnd.uniform(0, 360), rnd.uniform(.9, 1.35)); box(x, z, .17, .17, 5)
# the guide: blocks the road ('block': where he stands, and the line nobody passes) until you have heard two of his tips, then stands under that lamp.
# He gives his tips in turn (up = how much higher his bubble sits, for the owl; touch = the first tip on a touch screen)
npcs.append({'name': 'Howard', 'color': 'guide', 'size': 1.0, 'face': 270, 'route': [[23.2, -1.65]], 'home': 'path', 'up': .17, 'line': "Hello there!", 'greet': 'What would you like to learn?',
  'block': {'at': [22.9, 0], 'line': 23.7, 'needs': 2, 'hint': 'to open the path', 'open': 'The path is open!', 'hold': 'Hey! Hold on! Hear me out, before you adventure off.', 'bye': 'Good luck, friend!'},
  'lessons': [      # what his menu offers; 'touch' = the text for a phone
    {'id': 0, 'title': 'Controls', 'text': "Walk with W A S D, and hold Shift to run. Space jumps. E talks, opens doors and bonks. M opens the menu. Drag the mouse to look around.",
     'touch': "Push the stick to walk, and all the way up to run. Drag anywhere else to look around. The buttons jump, bonk, talk and open doors."},
    {'id': 1, 'title': 'Acquiring Toys', 'text': "Want toys of your own? Beat wild ones on the path. They drop scrap and blueprints. Then pick Workbench in the menu to build one. A toy starts at its blueprint's level, and scrap can raise that level."},
    {'id': 2, 'title': 'Battles', 'text': "Touch a toy to start a battle, or bonk it first for a free hit. Signs show what they are about to do, so brace, or pick who to hit first. Rat soldiers are tougher, but they pay gold for the market stall."}]})
# and again at the path's end, under a lamp of his own (nobody ever explains how he got there). He explains the types: keep his words in step with BEATS and TEAM in game_state.gd.
post2 = (72.0, 4.75); lamp2 = (72.35, 5.35)      # just inside the station's fence
add('streetlight', *lamp2, 180); box(*lamp2, .3, .3, 5); lamps.append([lamp2[0], 3.64, lamp2[1]])
npcs.append({'name': 'Howard', 'color': 'guide', 'size': 1.0, 'face': 270, 'route': [list(post2)], 'home': 'path', 'up': .17, 'line': "Hello again!", 'greet': "How did I get here first? I took the scenic route. Now, where was I?",
  'block': {'at': [71.8, 2.5], 'line': 72.6, 'face': 180, 'needs': 2, 'hint': 'to pass', 'open': 'The way is open!', 'hold': 'Oh, yeah, I forgot something!', 'bye': 'Good luck, friend!'},
  'lessons': [{'id': 3, 'title': 'Type Matchups', 'text': "Wood cracks Glass, Glass cuts Paper, Paper wraps up Plush, Plush jams Tin, and Tin saws Wood. The winning type hits 25% harder. Toy owners, like you and the rat soldiers, have no strength or weakness."},
    {'id': 4, 'title': 'Same Type Bonuses', 'text': "Toys of one type in your party boost each other. Wood gains Defense, Tin Attack, Paper Speed, Plush Health and Glass Luck. It costs a little of something else, though, so don't lean on one material too much!"}]})
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if hypot(p[0]-lamp2[0], p[1]-lamp2[1]) > .45]

# ---- Pine Block Station (models: station.py). From west to east: fence with one gap and the name sign, a cobbled square with a brown house on it, the station facing that house,
# the platform behind it, the train on its track (z = along the track). The train closes off the east side; the track runs on into the wood.
GAP2, FX = (.6, 4.4), 70.9; rnd = random.Random(21); ST = (88.4, -2.0); PLAT = {'x0': 90.6, 'x1': 94.2, 'z0': -12.0, 'z1': 10.5, 'slope': 0, 'top': .45}; STEPS = [(3.10, 5.55), (-9.60, -7.10)]; RUN = 1.35; TRACK = 96.0; HOME = (75.0, -6.0)
gone = [p for p in put['tree_fir'] if p[0] > FX-1.3 and (abs(p[1]) < 12.6 or p[0] < FX+1.3)]
put['tree_fir'] = [p for p in put['tree_fir'] if p not in gone]; at_ = {(p[0], p[1]) for p in gone}; boxes[:] = [q for q in boxes if (q[0], q[1]) not in at_ or q[2] != .17]
for a_, b_, rot in ((-13.4, GAP2[0], 270), (13.4, GAP2[1], 90)):                                 # each section starts with a post; one more closes the gap
    n = max(1, round(abs(b_-a_)/2)); L_ = (b_-a_)/n
    for i in range(n): add('fence', FX, a_+i*L_, rot, 1, abs(L_)/2)
    add('fence_post', FX, b_, rot); box(FX, (a_+b_)/2, .11, abs(b_-a_)/2+.1, 1.3)
add('house_station', *ST, 270); box(*ST, 2.25, 5.05, 6); box(ST[0]-2.4, ST[1], .2, 1.85, 6)
add('house_lodge', *HOME, 90); box(HOME[0], HOME[1], 3.09, 4.0, 6)
for q in (-1, 1): box(HOME[0]+3.81, HOME[1]+q*1.7, .55, .75, 1.4)                                # its porch
# STEPS = z from, to: a flight of steps up to the platform on either side of the station; their slope is RUN long
raised = [PLAT]+[{'x0': PLAT['x0'], 'x1': PLAT['x0']+.05, 'z0': a, 'z1': b, 'slope': RUN, 'top': PLAT['top']} for a, b in STEPS]
for a, b in ((PLAT['z0'], STEPS[1][0]), (STEPS[0][1], PLAT['z1'])): box(PLAT['x0']+.05, (a+b)/2, .05, (b-a)/2, PLAT['top'])      # you can't walk up its straight edges
for z in (PLAT['z0']+.05, PLAT['z1']-.05): box((PLAT['x0']+PLAT['x1'])/2, z, (PLAT['x1']-PLAT['x0'])/2, .05, PLAT['top'])
for z in (STEPS[0][0], STEPS[0][1], STEPS[1][0], STEPS[1][1]): box(PLAT['x0']-.42, z, .53, .04, 1.3)      # handrails
add('platform', PLAT['x1'], (PLAT['z0']+PLAT['z1'])/2); add('train', TRACK, 0); box(TRACK, -.4, 1.75, 13.6, 6)
for i in range(26): add('track', TRACK, (i-18)*2.4)                                              # from there it swings east, round the town: see "the clock bridge"
add('station_sign', 71.7, -1.05, 270); box(71.7, -1.05, .2, 1.6, 2.6)
box(91.95, -10.7, .5, 1.1, 1.3)                                                                   # trunks on the platform (part of its model)
cob = [(70.6, 79.5, .9, 4.1), (79.5, 86.35, -9.7, 6.0), (86.35, 90.6, 3.05, 5.6), (86.35, 90.6, -9.7, -7.05), (83.2, 86.35, 6.0, 8.2), (86.35, 89.0, 5.6, 8.2)]      # the road in, the square, the way to the steps on each side
for x, z in ((78.9, 5.3), (80.6, -9.2)): add('streetlight', x, z, 0); box(x, z, .3, .3, 5); lamps.append([x, 3.64, z])
for x, z in ((91.35, 8.9), (91.35, -11.3)): add('streetlight', x, z, 0, y=PLAT['top']); box(x, z, .3, .3, 5); lamps.append([x, round(3.64+PLAT['top'], 2), z])
for q in (-1, 1): add('wall_lamp', ST[0]-2.55, ST[1]+q*1.08, 270, y=2.02); lamps.append([round(ST[0]-2.99, 2), 2.02, ST[1]+q*1.08])      # either side of the door (low lamps: see village.gd)
bench(84.6, 7.2, 180)
bench(82.6, -9.15)
for x, z, s, k_ in ((85.55, 1.75, .46, 'bush_flower'), (85.55, -5.75, .46, 'bush_flower'), (78.7, -1.4, .46, 'bush_berry'), (74.4, 5.1, .46, 'bush_berry')): add(k_, x, z, rnd.uniform(0, 360), s); box(x, z, .85*s, .72*s, 1.4)
for x, z, s in ((73.4, 8.2, 1.1), (77.2, 8.3, .95), (85.6, -12.0, .95)): add('tree_apple', x, z, rnd.uniform(0, 360), s); box(x, z, .17, .17, 5)
def kerbs(x0, z0, x1, z1):                                                                       # a row of stones between two points
    d = hypot(x1-x0, z1-z0); n = max(1, round(d/2))
    for i in range(n): add('kerb', x0+(x1-x0)*i/n, z0+(z1-z0)*i/n, degrees(math.atan2(z0-z1, x1-x0)), 1, d/n/2)
for q in ((71.1, .85, 79.4, .85), (71.1, 4.15, 79.4, 4.15), (79.45, 4.15, 79.45, 8.65), (83.05, 6.3, 83.05, 8.25), (83.05, 8.25, 89.05, 8.25), (89.05, 8.25, 89.05, 5.65), (79.45, -9.75, 89.5, -9.75), (79.45, -9.75, 79.45, -7.3), (79.45, -4.7, 79.45, .85)): kerbs(*q)
# ---- the second path: out of the square on the right (as you come in), as long as the first, through a wood of its own to a tree line. A fence closes that side of the station
SOUTH = {'x0': 68.0, 'x1': 93.5, 'z0': 10.9, 'z1': 58.0}; GAP3 = (79.4, 83.0); Z0 = 8.3        # the world there; the opening in the fence; where the path starts
lane2 = lambda z: 81.2-2.8*sin((z-Z0)/LONG*2*pi*1.15)*min(1, (z-Z0)/LONG*4)
TOWN = {'x0': 42.0, 'x1': 99.0, 'z0': 57.0, 'z1': 134.0}                                          # the square at the end of that path (see "the town square")
trail2 = [[round(lane2(Z0+LONG*i/90), 2), round(Z0+LONG*i/90, 2)] for i in range(91)]; off2 = lambda x, z: min(hypot(x-a, z-b) for a, b in trail2); ex, ez = trail2[-1]
for a_, b_ in ((FX, GAP3[0]), (GAP3[1], 94.0)):
    n = round((b_-a_)/2); L_ = (b_-a_)/n
    for i in range(n): add('fence', a_+i*L_, SOUTH['z0'], 0, 1, L_/2)
    add('fence_post', b_, SOUTH['z0'], 0); box((a_+b_)/2, SOUTH['z0'], (b_-a_)/2+.1, .11, 1.3)
gone2 = {(p[0], p[1]) for p in put['tree_fir'] if p[0] > 60 and (off2(p[0], p[1]) < 4.2 or p[0] > FX-.6 and 9.5 < p[1] < 12.2)}; put['tree_fir'] = [p for p in put['tree_fir'] if (p[0], p[1]) not in gone2]
boxes[:] = [q for q in boxes if (q[0], q[1]) not in gone2 or q[2] != .17]
keep_ = list(boxes)                                                                              # nothing grows on the track, the platform and the cobbles
boxes += [[x, z, 2.7, .6, 1] for x, z in trail2[4:]]
boxes += [[TRACK, 0, 2.3, 60, 1], [92.4, -.75, 2.6, 12.0, 1]]+[[(a+b)/2, (c+d)/2, (b-a)/2, (d-c)/2, 1] for a, b, c, d in cob]
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if p[0] < 70 or not near(p[0], p[1], .15)]
got = [(p[0], p[1]) for p in put['tree_fir'] if p[0] > 66]; wood_, solid = [], []
def firs_in(n, x0, x1, z0, z1, gap=2.2):                                                         # firs all around, so nobody sees where the world ends (no shadows: see "ring")
    t = k_ = 0
    while k_ < n and t < 3000:
        t += 1; x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        if all(hypot(x-u, z-v) > gap for u, v in got) and not near(x, z, .9): k_ += 1; got.append((x, z)); wood_.append([round(x, 2), round(z, 2), round(rnd.uniform(0, 360), 1), round(rnd.uniform(1.0, 1.45), 2), 1]); solid.append([round(x, 3), round(z, 3), .17, .17, 5])
firs_in(10, 72.5, 88, 12.0, 17.5); firs_in(4, 86, 92.5, 15.2, 19); firs_in(9, 72.5, 86, -17.5, -11.6); firs_in(4, 86, 92.5, -20, -16.2); firs_in(26, 99.0, 105, -20, 20)
for s in (-1, 1): firs_in(9, 98.7, 102.5, *sorted((s*20, s*42))); firs_in(9, 90, 93.4, *sorted((s*17, s*42)))
del boxes[-len(cob)-2:-len(cob)]; firs_in(4, 93.5, 98.5, 45, 49, 1.5); firs_in(4, 93.5, 98.5, -49, -45, 1.5)
boxes += [[TRACK, 0, 1.9, 60, 1], [92.4, -.75, 1.9, 11.4, 1]]
patches = [['dirt', 70.3, 2.4, 2.6, 2.0, .013, 0]]+[['cobble', round((a+b)/2, 3), round((c+d)/2, 3), round((b-a)/2, 3), round((d-c)/2, 3), .024, 2.1] for a, b, c, d in cob]      # same form as "floor" below
t = n = 0
while n < 170 and t < 5000:
    t += 1; x, z = rnd.uniform(71.3, 91), rnd.uniform(-12.8, 12.8)
    if near(x, z, .15): continue
    n += 1; add('grass_flowers' if rnd.random() < .2 else 'grass_tuft', x, z, rnd.uniform(0, 360), rnd.uniform(.75, 1.35))
boxes[:] = keep_+solid
# its wood: firs with shadows beside the path, bushes at its foot, a tree line at the end, and firs without shadows further out
rnd = random.Random(43); got = [(p[0], p[1]) for p in put['tree_fir'] if p[0] > 55]+[(p[0], p[1]) for p in wood_]; k_ = t = 0
end_ = (ex+3.3, ez-.6); bench(*end_, 180)                                                        # a bench to rest on, looking back up the path
def fir2(x, z, s, sunny):                                                                        # the ones on the sunny side cast no shadow, or the low sun would never reach the path
    wood_.append([round(x, 2), round(z, 2), round(rnd.uniform(0, 360), 1), round(s, 2), 1]) if sunny else add('tree_fir', x, z, rnd.uniform(0, 360), s); box(x, z, .17, .17, 5)
while k_ < 58 and t < 6000:
    t += 1; x, z = rnd.uniform(69, 92.5), rnd.uniform(13, 54)
    if off2(x, z) > 4.3 and hypot(x-end_[0], z-end_[1]) > 2.6 and hypot(x-ex, z-ez) > 4.6 and all(hypot(x-u, z-v) > 1.9 for u, v in got) and not near(x, z, .9): k_ += 1; got.append((x, z)); fir2(x, z, rnd.uniform(.9, 1.4), x < lane2(z))
for i in range(17):                                                                              # the tree line: firs in a zigzag, bushes in the gaps
    x, z = 69+i*1.5+rnd.uniform(-.2, .2), 56.2+.9*(i % 2)+rnd.uniform(-.15, .15)
    if abs(x-ex) < 2.9: continue                                                                 # the road into the town square
    got.append((x, z)); fir2(x, z, rnd.uniform(1.05, 1.4), True)
    if i % 2 and abs(x-ex) > 3.2: add('bush_berry' if i % 4 == 1 else 'bush_flower', x, 55.9, rnd.uniform(0, 360), .62)
for a_, b_ in ((SOUTH['x0'], ex-2.5), (ex+2.5, SOUTH['x1'])): box((a_+b_)/2, 56.3, (b_-a_)/2, .45, 1.4)
def far_firs(n, x0, x1, z0, z1):
    k_ = t = 0
    while k_ < n and t < 3000:
        t += 1; x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        if all(hypot(x-u, z-v) > 2.1 for u, v in got) and not near(x, z, .9): k_ += 1; got.append((x, z)); wood_.append([round(x, 2), round(z, 2), round(rnd.uniform(0, 360), 1), round(rnd.uniform(1.05, 1.5), 2), 1])
far_firs(28, 58, 67.6, 21.5, 56); far_firs(14, 99.8, 105, 42, 66)
k_ = t = 0
while k_ < 330 and t < 6000:                                                                     # grass, thickest along its edges
    t += 1; z = rnd.uniform(11.5, 55); x = lane2(z)+rnd.choice((-1, 1))*(1.5+9*rnd.random()**2)
    if off2(x, z) < 1.45 or hypot(x-ex, z-ez) < 2.4 or not 69 < x < 93 or near(x, z, .1): continue
    k_ += 1; add('grass_flowers' if rnd.random() < .16 else 'grass_tuft', x, z, rnd.uniform(0, 360), rnd.uniform(.75, 1.4))
for i in range(12): z = min(Z0+1.7+i*4.0, ez-.6); patches.append(['dirt', round(lane2(z), 2), round(z, 2), 2.2, 3.1, .010+.003*(i % 3), 0])      # worn earth; the pieces overlap
patches += [['dirt', round(ex, 2), round(ez, 2), 3.4, 3.2, .019, 0], ['turf', 29.0, 86.0, 81.0, 34.0, 0, 2.3]]                                   # a clearing at its end; more ground, as the big piece stops at z = 52
# their story, the same in both games: they bar the way until they get the letter that Post has for them
PINE = 'Pine Block Village'
ORDERS = {'line': 9.9, 'rats': [[80.35, 10.75], [82.05, 10.75]], 'names': ['Rat Soldier', 'Rat Soldier'], 'from': 'Post', 'clear': 14.0,
  'halt': ["Halt! Nobody passes until our new orders come. Post might have them. He works on the train platform.", "Our orders are days late. Go and ask Post! He works up on the train platform."],
  'letter': "A paper dove dropped this letter in my box. It's for the two rat soldiers. Would you take it to them?", 'got': 'You have a letter for the rat soldiers',
  'thanks': "Thank you for making my delivery! Any little bit helps.", 'gift': 5, 'gave': 'You got 5 gold',      # once, when you come back to him
  'again': "The rat soldiers are just past the square, on the path into the wood.", 'read': "New orders! \"Nobody passes without a duel. One at a time!\" It's from our pal at the tree line.",
  'fight': 'Beat both rat soldiers to open the path', 'duel': ["Orders are orders. En garde!", "Not so fast! It's my turn. En garde!"],
  'lost': ["You win! I'm off to the tree line!", "Retreat! Wait for me!"], 'open': 'The path is open!',
  'stop': "Halt! Nobody gets past me. And hands off that parcel!", 'last': "So you got past my two pals. Well, this parcel stays with us! En garde!", 'brings': [['windup_rat'], ['windup_rat'], ['windup_rat', 'cannon']], 'levels': [4, 4, 6],
  # the milestone bonuses of each of those toys, one for every ten levels (0 or 1, see MILESTONES in game_state.gd)
  'picks': [[[1, 0, 0, 1, 0]], [[1, 1, 1, 1, 1]], [[0, 0, 0, 1, 1], [0, 0, 0, 1, 0]]], 'hide': "We did our best. He's next!", 'end': "Everybody into the trees! Forget the parcel!", 'gone': 'The rat soldiers ran away and left the parcel!',
  # Post's missing parcel. It lies beside the third soldier (at = metres from him) until he has run; Post gives you what is in it (an upgrade).
  # lost = what Post adds to his thanks, ask = until the third one is beaten, left = after that, here = you have it with you; nobody = you took it to the post office on the town square; gift = he opens it; bye = after the big moment, he asks for help with his rounds
  'parcel': {'at': [.85, .1], 'got': 'You picked up a parcel. The label says "To: Post".', 'nobody': 'Nobody is here. Post works on the station platform.', 'upgrade': 'Roller Skates',
    'lost': "One more thing. A parcel of mine never got here. It was coming up Station Lane South. Keep an eye out for it!",
    'ask': "Any sign of my parcel? It got lost somewhere on Station Lane South.",
    'left': "The rat soldiers ran off? Then my parcel must still be lying there, at the end of Station Lane South!",
    'here': "Wait... is that a parcel you've got there?",
    'gift': ["My missing parcel! So the rat soldiers had it all along.", "Let's open it up and see... Roller skates! I ordered these for my rounds.", "But you've done more delivering than I have lately. Take them. You've earned them!"],
    'bye': ["Look at you go! And now the mail can get through again.", "You know, I could really use your help. There's more mail than I can carry on foot.", "I'll have one letter a day for you to take to the village, and I'll pay you for each one.", "Talk to me whenever you're ready for the first!"]},
  # Post's rounds, once you have the skates: one letter a day (the real day), each time for somebody else. to = [who, where they are, what they say when they get it, their town (on the board in the post office: run homes.py -- kit post after a change)]; {} = who, or the gold
  'rounds': {'gold': 10, 'got': 'You have a letter for {}', 'gave': 'You delivered the letter and got {} gold', 'ask': ["Good timing! Today's letter is for {}.", "On those skates you'll be there in no time."],
    'still': "That letter is for {}.", 'done': "That's all the mail for today. Come back tomorrow for the next letter!",
    'to': [['Hazel', "You'll find Hazel by the crossing in the middle of the village.", "For me? Oh, it's from my sister. She wants to come and see the village!", PINE],
      ['Figgy', "Figgy lives on the first road in the village, as you come from the station.", "A photo of a roof. That's not real pine. I can always tell.", PINE],
      ['Rusk', "Rusk lives by the apple trees, on the far side of the village.", "It's from the geese. It just says \"Honk.\"", PINE],
      ['Barnaby', "Barnaby is on the road past the market stall.", "The stall's new price list! I read these like storybooks.", PINE],
      ['Tock', "Tock lives at the far end of the road across from the market stall.", "Rats have been seen past the pines, it says. I knew it!", PINE],
      ['Maple', "Maple is on the first road in the village, as you come from the station.", "My new gears are on the way! Best letter all year.", PINE],
      ['Wren', "Wren is out on the far side of the village.", "An invitation to go for a stroll. Don't mind if I do!", PINE],
      ['Lark', "Lark is by the crossing, close to the market stall.", "A recipe for apple pie! Now those apples just need to hurry up.", PINE],
      ['Bramble', "Bramble is on the road across from the market stall.", "An ad for a new broom! How did they know?", PINE],
      ['Pip', "Pip lives just past the village gate, near the crossing.", "A birthday card! My birthday was in spring, but still.", PINE],
      ['Juniper', "Juniper lives on the road past the market stall.", "First prize for my bushes! I'm going to frame this.", PINE],
      ['Alder', "Alder is out on the far side of the village.", "Somebody found my toy train! Oh. It's a different toy train.", PINE]]},
  # the goal line is switched off for now (user); to bring it back: 'goals': ['Find Post up on the platform', 'To: Rat Soldiers']
  # what the line on the screen says until then, from which x on, and the middle of the platform's steps
  'goals': [], 'near': 70, 'steps': [89.5, 4.3]}
# Minute City gets mail, too. For those who are indoors, the 5th entry is the door that leads to them: the letter floats over it while you are outside.
# (Not for Howard, Post himself, Gregg at his counter, and those who battle for fun.) The two places take turns.
CITY = 'Minute City'; CITY_MAIL = [
  ['Starling', "Starling stands by the clock tower in Minute City.", "Oh, such nice, crisp paper! I'll read it first. Then it gets wings.", CITY],
  ['Basil', "Basil sits on the bench closest to the market in Minute City.", "A letter? Let me sit down first. Oh. I'm already sitting.", CITY],
  ['Tin', "Tin works in Clock Repair, next to the market in Minute City.", "My bill for one thousand tiny springs. I counted them. Twice.", CITY, 'ClockShop'],
  ['Cotton', "Cotton walks round and round the two towers in Minute City.", "A coupon for a new hairbrush! Mine is down to its last bristle.", CITY],
  ['Thimble', "Thimble is at the desk of Toy Repair in Minute City.", "A thank-you card from a bear! He signed it with his paw.", CITY, 'RepairShop'],
  ['Robin', "Robin walks along the row houses in Minute City.", "Mmf mmf! I mean, scarves are half price this week! I only have one neck, but still.", CITY],
  ['Barley', "Barley is in the market hall in Minute City.", "The results of the pumpkin contest! Second place. Right behind a turnip.", CITY, 'Market'],
  ['Hickory', "Hickory sits by the fire in the log house in Minute City.", "More yarn is on the way! Good. That scarf isn't getting any shorter.", CITY, 'Hickory'],
  ['Oriole', "Oriole is in the little park in Minute City.", "It's a blank sheet of paper! Somebody knows me so well.", CITY],
  ['Pendle', "Pendle is inside the clock tower in Minute City.", "It's a lunch menu. Oh, that's just mean.", CITY, 'ClockTower'],
  ['Bodkin', "Bodkin mends toys at Toy Repair in Minute City.", "My new glue has been sent! The old glue won't let go of my other letters.", CITY, 'RepairShop'],
  ['Gale', "Gale lives at number 9 in Minute City, one floor up.", "Somebody saw my kite! It says it looked happy up there.", CITY, 'Nine1']]
ORDERS['rounds']['to'] = [p for two in zip(ORDERS['rounds']['to'], CITY_MAIL) for p in two]; assert len(ORDERS['rounds']['to']) == 24
# the third soldier waits at the end of the path; the other two run to him when they are beaten
ORDERS['line2'] = round(ez-2.4-.85, 2); ORDERS['flee'] = [[round(ex-9.5, 2), round(ez+1.0+.9*i, 2)] for i in range(3)]      # nobody gets past the third one either, until he has lost and all three run off to the side
e_ = ez-2.4; ORDERS['ends'] = [[round(lane2(e_)-1.3, 2), round(e_+1.0, 2)], [round(lane2(e_)+1.3, 2), round(e_+1.0, 2)], [round(lane2(e_), 2), round(e_, 2)]]
bad2 = [q for q in ORDERS['rats']+ORDERS['ends'] if any(abs(q[0]-b[0]) < b[2]+.4 and abs(q[1]-b[1]) < b[3]+.4 for b in boxes)]
print('second path', round(sum(hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(trail2, trail2[1:])), 1), 'm, first', round(sum(hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(trail, trail[1:])), 1), 'm; clear of solid things by', round(min(hypot(max(abs(x-b[0])-b[2], 0), max(abs(z-b[1])-b[3], 0)) for x, z in trail2 for b in boxes), 2), 'blocked', bad2)
npcs.append({'name': 'Sorrel', 'color': 'red', 'size': 1.0, 'face': 20, 'route': [[84.75, -8.9]], 'line': "The next train? Any minute now. It's always any minute.", 'home': 'station'})
# Marbles has a small clearing of his own beside Station Lane South, well before the third soldier: firs and bushes around it, worn earth, a bench
MB = (round(lane2(39.5)-4.7, 2), 39.5); mb_ = [p for p in wood_+put['tree_fir'] if hypot(p[0]-MB[0], p[1]-MB[1]) < 3.3 or MB[0]-1.2 < p[0] < MB[0]+4 and -6.2 < p[1]-MB[1] < 3]      # open towards whoever comes down the path
for l_ in (wood_, put['tree_fir']): l_[:] = [p for p in l_ if p not in mb_]
boxes[:] = [q for q in boxes if q[2] != .17 or not any(hypot(q[0]-p[0], q[1]-p[1]) < .02 for p in mb_)]
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if hypot(p[0]-MB[0], p[1]-MB[1]) > 2.1]
r2 = random.Random(8); patches += [['dirt', MB[0]-.1, MB[1], 2.7, 2.5, .0175, 0], ['dirt', MB[0]+2.4, MB[1], 1.7, 1.5, .0182, 0]]; bench(MB[0]+.1, MB[1]+2.05, 180)
for i, a in enumerate((118, 146, 180, 212, 240)): x, z = MB[0]+2.55*cos(radians(a)), MB[1]-2.55*sin(radians(a)); add('bush_flower' if i % 2 else 'bush_berry', x, z, r2.uniform(0, 360), .55); box(x, z, .45, .4, 1.4)
fx_ = [(p[0], p[1]) for p in wood_+put['tree_fir']]; n_ = 0
for a in range(130, 300, 20):                                                                    # firs close the gaps behind it
    x, z = MB[0]+3.75*cos(radians(a)), MB[1]-3.75*sin(radians(a))
    if all(hypot(x-u, z-v) > 1.35 for u, v in fx_): n_ += 1; fx_.append((x, z)); wood_.append([round(x, 2), round(z, 2), round(r2.uniform(0, 360), 1), round(r2.uniform(1.0, 1.3), 2), 1]); box(x, z, .17, .17, 5)
print('Marbles at', MB, 'firs taken out', len(mb_), 'put in', n_)
# he owns toys and battles for fun (friend.py, village/friends.gd). A 'duel' in the menu = a friendly battle; it pays gold the first time only
npcs.append({'name': 'Marbles', 'color': 'friend', 'size': .92, 'face': 90, 'route': [[MB[0]-.75, MB[1]]], 'line': "Come back when you want to play!", 'home': 'station',
  'greet': "Hello! I'm Marbles. I collect toys too! How about a friendly battle? No hard feelings, whoever wins.", 'again': "You're back! My toys are all wound up. One more friendly battle?",
  'lessons': [{'title': "Let's play!", 'duel': 1}], 'leave': 'Not now',
  'duel': {'species': 'friend', 'brings': ['train', 'golem'], 'picks': [[0, 1, 1, 1, 1], [0, 0, 0, 1, 0]], 'ready': "Hooray! May the best toys win!", 'win': "Well played! That gold is for you. Come back any time!", 'more': "You win again! I'm learning a lot from you.", 'lose': "Good game! That was close. Want to try again?", 'run': "That's all right. Maybe later!"}})
add('marble_ring', MB[0]-.25, MB[1]-1.1, 0, y=.026)
# Post and his box (post.py), at the top of the steps. 'hat' = what he wears on it
add('post_box', 91.2, 2.05, 40, y=PLAT['top']); box(91.2, 2.05, .40, .40, 1.75)
PERCH = {'name': 'Stamp', 'at': [91.2, PLAT['top'], 2.05, 30], 'up': 1.07, 'line': 'Prrrr-COOO!'}      # his Paper Dove Stamp sits on it, that much higher (perch.gd, perch.js)
PA = (86.55, 3.60); add('post_arrow', *PA, 0); box(*PA, .12, .12, 1.75)      # at the station's corner, pointing along its wall to the steps
npcs.append({'name': 'Post', 'color': 'blue', 'size': .96, 'face': 30, 'route': [[92.15, 1.75]], 'line': "Every letter gets there in the end!", 'home': 'station', 'y': PLAT['top'], 'hat': 'post_letter'})
# at the other end of the path, across the road from Howard: the village's own name sign, for whoever comes in from the path
VS = (23.55, 3.55); clear_ = [p for p in put['tree_fir'] if 22.7 < p[0] < 28.5 and 0 < p[1] < 6.4]; put['tree_fir'] = [p for p in put['tree_fir'] if p not in clear_]; at_ = {(p[0], p[1]) for p in clear_}; boxes[:] = [q for q in boxes if (q[0], q[1]) not in at_ or q[2] != .17]
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if abs(p[0]-VS[0]) > .3 or abs(p[1]-VS[1]) > 1.7]
add('village_sign', *VS, 90); box(*VS, .2, 1.6, 2.6); print('village sign: firs taken out', len(clear_))
# beside the way out to Station Lane South, just inside the fence: the station's name for whoever comes up the lane, the lane's name for whoever leaves
LS = (84.95, 9.65); hide_ = [p for p in wood_ if 83.4 < p[0] < 86.6 and 11 < p[1] < 13.4]; wood_[:] = [p for p in wood_ if p not in hide_]; boxes[:] = [q for q in boxes if q[2] != .17 or not any(hypot(q[0]-p[0], q[1]-p[1]) < .02 for p in hide_)]     # a fir that hid the sign; print('lane sign: firs taken out', len(hide_))
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if abs(p[0]-LS[0]) > 1.7 or abs(p[1]-LS[1]) > .3]
add('lane_sign', *LS, 0); box(*LS, 1.6, .2, 2.6)
print('station: firs taken out', len(gone), 'put in', len(wood_))

# ---- a wood all around the village: two staggered rows of firs along the edge of the world. They cast no shadows, or the low sun would leave the village in the dark
rnd = random.Random(31); ring = []; firs = [(p[0], p[1]) for p in put['tree_fir']]
for r_, step, wob in ((31.6, 2.9, .9), (36.0, 3.7, 1.1)):
    n = round(2*r_/step)
    for side in range(4):
        for i in range(n):
            u = -r_+2*r_*(i+.5)/n+rnd.uniform(-.7, .7); q = r_+rnd.uniform(-wob, wob); x, z = ((u, -q), (q, u), (-u, q), (-q, -u))[side]
            if side == 1 and abs(z) < 15 or any(hypot(x-a, z-b) < 2.3 for a, b in firs) or near(x, z, .7): continue      # the east side opens onto the path and its own wood
            firs.append((x, z)); ring.append([round(x, 2), round(z, 2), round(rnd.uniform(0, 360), 1), round(rnd.uniform(1.05, 1.5)+(.15 if r_ > 33 else 0), 2), 1])
            if r_ < 33: box(x, z, .17, .17, 5)
ring_own = len(ring); ring += wood_; print('ring', len(ring))

# ---- the station's waiting room (station_inside.py): far away in the same world. Its front (the square's side) is +z, the platform's side -z, just like the door you came in by
IN = {'x': 320, 'z': 0, 'hx': 5.5, 'hz': 3.5, 'tall': 4}
for x, z, hx, hz, top in ((-6.3, -1.4, 3.15, 2.1, 2.8), (-4.45, 2.35, .8, .5, 1.5), (4.75, -.35, .8, 1.0, 2.0), (2.3, -.1, .39, .70, .5), (4.95, -2.95, .28, .28, 1.3), (4.95, 2.95, .28, .28, 1.3)): box(IN['x']+x, IN['z']+z, hx, hz, top)      # ticket office, luggage, stove, coffee table, pots
bench(IN['x']+3.0, IN['z']-3.12); bench(IN['x']+3.0, IN['z']+3.12, 180)
for z in (-2.95, 2.95): add('tree_fir', IN['x']+4.95, IN['z']+z, 40*z, .21, 1, .36)
# 'pin' = stays exactly where he is (behind his counter, inside its solid box); 'roam' = wanders about freely in here: x and z from, x and z to
npcs.append({'name': 'Stub', 'color': 'green', 'size': 1.0, 'face': 90, 'route': [[IN['x']-3.95, IN['z']-1.4]], 'line': "No tickets today. I've only just got them all sorted.", 'home': 'inside', 'y': .5, 'pin': 1})
npcs.append({'name': 'Fidget', 'color': 'blue', 'size': .96, 'face': 200, 'route': [[IN['x']+.9, IN['z']-1.7]], 'line': "If I stop pacing, I'll miss the train. That's how it works.", 'home': 'inside', 'roam': [IN['x']-2.2, IN['z']-2.1, IN['x']+4.2, IN['z']+2.1]})
lamps += [[IN['x'], 2.92, IN['z']-.2], [IN['x']+2.3, 2.92, IN['z']-.1]]

# ---- the log house on the station's square (house_inside.py), further off still. Its only door is in the front wall (+z)
HM = {'x': 440, 'z': 0, 'hx': 4.3, 'hz': 3.2, 'tall': 3.5}
for x, z, hx, hz, top in ((-1.75, -2.68, .85, .34, .8), (-1.75, -2.12, .22, .22, .9), (-3.56, -1.82, .56, 1.10, .6), (-3.56, -.42, .49, .26, .5), (-3.92, 1.45, .27, .80, 2.2), (-3.72, 2.70, .28, .28, 1.3), (4.0, 2.0, .20, .70, 2.1), (2.2, 1.75, .52, .52, .75), (1.42, 1.75, .22, .22, .9), (2.98, 1.75, .22, .22, .9), (3.80, -.75, .28, .95, .45), (4.05, -.75, .08, .95, 1.0), (1.7, -2.82, .98, .42, 3.5), (.57, -2.80, .24, .24, .4)): box(HM['x']+x, HM['z']+z, hx, hz, top)      # desk and its chair, bed, trunk, dresser, pot, bookcase, table, two chairs, settee, fireplace, firewood
benches.append([HM['x']+3.80, HM['z']-.75, 270]); add('tree_fir', HM['x']-3.72, HM['z']+2.70, 120, .19, 1, .36)      # you can sit on the settee
lamps += [[HM['x'], 2.60, HM['z']-.1], [HM['x']+1.7, .75, HM['z']-2.2]]                               # the hanging lamp, the fire

# ---- the homes on the east road (homes.py), each a room of its own further off. A solid box is [x, z, half x, half z, top], seen from the middle of the room
def home(n, who, hx, hz, tall, solid, seat, lights, corners={}):
    x0 = 560+120*n
    for x, z, a, b, top in solid: box(x0+x, z, a, b, top)
    for (sx, sz), deep in corners.items():                # Pip's room has eight sides: a stair of boxes along each corner, 'deep' = how far the things along it stand out
        lim = (hx-deep)*2**.5; n_ = 6; w = (hx-(lim-hx))/n_
        for i in range(n_): a = lim-hx+w*i; e = lim-a-w/2; box(x0+sx*(a+w/2), sz*(hz+e)/2, w/2, (hz-e)/2, 3)
    x, z, turn = seat; benches.append([x0+x, z, turn]); b = 1 if x > 0 else -1; box(x0+x, z, .28, .95, .45); box(x0+x+.25*b, z, .08, .95, 1.0)      # a settee
    lamps.extend([x0+x, y, z] for x, y, z in lights)
    return {'x': x0, 'z': 0, 'hx': hx, 'hz': hz, 'tall': tall, 'tune': 'town', 'model': who.lower()+'_inside', 'home': who, 'ways': {'Front': who}, **({'sides': 8} if corners else {})}
HOMES = [
  home(0, 'Pip', 3.7, 3.7, 3.5, [(0, -3.28, 1.15, .36, .85), (-.35, -2.58, .21, .21, .5), (3.13, 0, .56, 1.10, .6)], (-3.20, 0, 90), [(0, 2.6, 0), (.28, 1.25, -3.2)],      # workbench, stool, bed
    {(-1, -1): .50, (1, -1): .72, (-1, 1): .55, (1, 1): .56}),                                          # lanterns, oil barrels, ladder, boot box
  home(1, 'Maple', 4.3, 3.3, 3.5, [(-2.15, -2.87, 1.65, .39, .87), (-1.55, -2.20, .21, .21, .55), (-2.75, -2.20, .21, .21, .55), (2.2, -2.90, .98, .42, 3.5), (.99, -2.85, .24, .24, .4),      # workbench, stools, hearth, firewood
    (3.95, 2.10, .27, 1.0, 2.1), (-3.82, -1.30, .30, .58, .7), (-3.62, 2.02, .56, 1.10, .6), (.95, -.15, .68, .42, 1.2)], (3.80, -.55, 270), [(.7, 2.6, .2), (-1.9, 2.5, -1.7), (2.2, .75, -2.3)]),      # bins, toy box, bed, horse
  home(2, 'Figgy', 3.9, 3.1, 3.3, [(-1.62, -2.70, .92, .35, .85), (-1.15, -2.06, .21, .21, .5), (1.9, -2.70, .98, .42, 3.3), (.76, -2.65, .24, .24, .4), (-3.24, -1.32, .56, 1.10, .6),      # bench, stool, hearth, firewood, bed
    (-2.25, 1.15, .52, .52, .75), (-2.25, .39, .22, .22, .9), (-2.25, 1.91, .22, .22, .9), (2.95, 1.95, .30, .85, .75), (-3.25, 2.45, .28, .28, 1.3)], (3.40, -.32, 270), [(-.4, 2.4, .3), (1.9, .75, -2.1)]),      # table, two chairs, sawhorse, pot
  home(3, 'Ours', 4.3, 3.4, 3.5, [*((x, -2.18, .56, 1.10, .6) for x in (-3.45, -1.95, -.45)), (2.2, -3.0, .98, .42, 3.5), (.88, -2.95, .24, .24, .4),      # three beds, hearth, firewood
    (-2.35, 1.55, .52, .52, .76), (-3.0, .82, .2, .2, .48), (-1.39, 1.355, .2, .2, .48), (-2.83, 2.40, .2, .2, .48), (3.80, 2.15, .30, .60, .76)], (3.80, -.35, 270), [(0, 2.6, -.1), (2.2, .75, -2.4)])]      # table, three stools, chest
add('tree_fir', 560+240-3.25, 2.45, 200, .25, 1, .36)
# ---- the clock bridge: a cobbled road leaves Minute City on the left (as you come in), past the post office, and climbs over the railway, which swings round the town.
# 'prof' = the height of the road along x: a ramp, a level piece over the track and a ramp down (town_houses.py builds the bridge to it); reg = where you can walk; pass = the same for the road on its other side, up to the castle towers
XB, ZB, BF, BL, BD, BE = 108.5, 69.3, 3.5, 14.0, 4.95, .22                                         # middle; half the level piece, one ramp, height, how much of a ramp is rounded off at each end
def rise(x):
    s = min(1, max(0, (BF+BL-abs(x))/BL)); v = 1/(1-BE); return BD*(v*s*s/(2*BE) if s < BE else 1-v*(1-s)**2/(2*BE) if s > 1-BE else v*(s-BE/2))
BRIDGE = {'x': XB, 'z': ZB, 'half': BF+BL, 'hw': 1.9, 'reg': [95.0, 133.0, ZB-3, ZB+3], 'pass': [131.0, 160.0, ZB-8, ZB+8], 'prof': [[round(XB-BF-BL+.7*i, 2), round(rise(.7*i-BF-BL), 3)] for i in range(51)]}
PE, PG = 155.5, 6.2; XE = PE-1.0                                                                   # the two castle towers: how far along, how far from the middle of the road; where the cobbles end, between them
rails, z_ = [], 18.0
while z_ < 148:                                                                                   # the track: a long, gentle bend, then straight on under the bridge
    k_ = pi*min(1, max(0, (z_-18)/44)); a_ = math.atan((XB-TRACK)/2*math.sin(k_)*pi/44); x_ = TRACK+(XB-TRACK)*(.5-.5*cos(k_)); rails.append((x_, z_)); add('track', x_, z_, degrees(a_)); z_ += 2.4*cos(a_)
# ---- the town square at the end of Station Lane South: the path turns into a cobbled road, which runs round a tower and a clock tower on a green island; the post office stands across the
# road from it, on the left as you come in (town_houses.py). Two more roads lead off to the west and the south, both to the second square: three double houses along its far side and
# a patch of grass in the middle with two more houses (X2 = its middle, HS = half its width, Z2 = where it begins, RD = how wide its road is, G2 = half the depth of the lawn, HZ = the middle of the houses).
rnd = random.Random(57); TX, TZ = ex, 77.0; SQ, ISLE, RW = 10.5, 4.9, 1.9; PO = (round(TX+SQ+4.3, 2), TZ); SH = (PO[0], 85.95); LO = (round(TX+6.75, 2), 92.35)      # middle of the tower; half the square, half the island, half a road; the post office; the keepsake shop next to it; the dark brown house next to that, round the corner
CX, CZ = TX-7.1, TZ-.9; WI, WQ = -11.1, -16.7; WX = TX-21.5; X2, HS, Z2, RD, G2 = (TX+WX)/2, 13.5, 96.2, 4.9, 6.4; Z3 = Z2+RD+2*G2; HZ = Z3+RD+3.75; HE, EZ = X2+HS+3.75, (101.8, 111.15); MA, CS, TL, WE, WZ = (51.2, TZ), (51.2, 85.9), (51.8, 93.2), X2-HS-3.75, (101.5, 110.85)      # (HE, EZ = the two houses along the east side; MA, CS, TL, WE, WZ = the market, the clock repair shop, a tall house and two more houses along the west side)  # the clock tower stands to the west of the tower; how far the island and the square reach on that side
# Two ways out besides the bridge. The road across the square from it runs west in cobbles up to R0, then as a winding path through the woods to R1; it also meets the west road in front of the market.
# YARD = the space behind the market and the clock repair shop (x0, x1, z0, z1): you only get there through the back door of that shop. A short path runs west from it, from W0 to W1.
# LANES = where you can walk out there, for both games [x0, x1, z0, z1]; they don't touch each other
exec(open(r'C:\BlenderAndAI\tools\build_scripts\ridge_shape.py').read()); YARD = (W0, R0, 73.2, 90.35); LANES = {'woods': [-5.0, 44.0, 55.0, 73.0], 'yard': [9.0, 44.0, 73.2, 90.4]}; off3 = lambda x, z: min(hypot(x-a, z-b) for a, b in trail3+trail4)      # (the two paths and the ridge beside them: ridge_shape.py)
WM = TZ-4.6; road = [(TX-RW, TX+RW, 54.9, TZ-SQ), (TX+WQ, TX+SQ, TZ-SQ, TZ-ISLE), (TX+WQ, TX+SQ, TZ+ISLE, TZ+SQ), (TX+WQ, TX+WI, TZ-ISLE, TZ+ISLE), (TX+ISLE, TX+SQ, TZ-ISLE, TZ+ISLE), (WX-RW, TX+WQ, TZ-RW, TZ+RW), (WX-RW, WX+RW, TZ+RW, Z2), (TX-RW, TX+RW, TZ+SQ, Z2), (X2-HS, X2+HS, Z2, Z2+RD), (X2-HS, X2-HS+RD, Z2+RD, Z3), (X2+HS-RD, X2+HS, Z2+RD, Z3), (X2-HS, X2+HS, Z3, HZ-2.6), (X2+HS, HE-2.6, EZ[0]-4.1, EZ[1]+4.1), (WE+2.6, X2-HS, WZ[0]-4.1, WZ[1]+4.1), (53.4, WX-RW, WM, Z2), (TX+SQ, PO[0]-3.4, TZ-1.6, TZ+1.6), (TX+SQ, SH[0]-2.9, SH[1]-3.45, TZ+SQ), (LO[0]-1.3, LO[0]+1.3, TZ+SQ, LO[1]-3.9), (X2-.9, X2+.9, TZ+SQ, Z2), (R0, TX+WQ, ZB-RW, ZB+RW), (WX-RW, WX+RW, ZB+RW, TZ-RW), (53.4, WX-RW, ZB+RW, WM), (TX+SQ, XB-BF-BL, ZB-RW, ZB+RW), (XB+BF+BL, XE, ZB-RW, ZB+RW)]
patches += [['cobble', round((a+b)/2, 3), round((c+d)/2, 3), round((b-a)/2, 3), round((d-c)/2, 3), .024, 2.1] for a, b, c, d in road]
patches += [['dirt', round(TX+a, 2), z, w, l, y, 0] for a, z, w, l, y in ((0, 55.3, 2.9, 2.3, .029), (-.7, 57.4, 1.7, 1.5, .031), (.8, 58.6, 1.3, 1.2, .033), (-.5, 60.2, .8, .9, .035), (.9, 61.6, .6, .7, .029))]      # earth trodden onto the first stones
def edge(x0, z0, x1, z1, *gaps):                                                                  # kerb stones along x or z, with openings [from, to]
    along = x0 != x1; p, e = (x0, x1) if along else (z0, z1)
    for a, b in sorted(gaps)+[(e, e)]:
        if a-p > .3: kerbs(*((p, z0, a, z0) if along else (x0, p, x0, a)))
        p = b
o_ = .05; edge(TX+WQ, TZ-SQ-o_, TX+SQ, TZ-SQ-o_, (TX-RW, TX+RW)); edge(TX+WQ, TZ+SQ+o_, TX+SQ, TZ+SQ+o_, (X2-.9, X2+.9), (TX-RW, TX+RW), (LO[0]-1.3, LO[0]+1.3)); edge(TX+WQ-o_, TZ-SQ, TX+WQ-o_, TZ+SQ, (ZB-RW, ZB+RW), (TZ-RW, TZ+RW)); edge(TX+SQ+o_, TZ-SQ, TX+SQ+o_, TZ+SQ, (ZB-RW, ZB+RW), (TZ-1.6, TZ+1.6), (SH[1]-3.45, TZ+SQ))
for s in (-1, 1): edge(TX+s*(RW+o_), 61.0, TX+s*(RW+o_), TZ-SQ); edge(TX+s*(RW+o_), TZ+SQ, TX+s*(RW+o_), Z2)
edge(WX+RW, TZ-RW-o_, TX+WQ, TZ-RW-o_); edge(WX+RW+o_, ZB+RW, WX+RW+o_, TZ-RW); edge(WX+RW, ZB+RW+o_, TX+WQ, ZB+RW+o_); edge(R0+.5, ZB-RW-o_, TX+WQ, ZB-RW-o_); edge(R0+.5, ZB+RW+o_, 53.4, ZB+RW+o_); edge(53.4, Z2+o_, X2-HS, Z2+o_); edge(WX+RW, TZ+RW+o_, TX+WQ, TZ+RW+o_); edge(WX+RW+o_, TZ+RW, WX+RW+o_, Z2)      # the west road and its corner
edge(X2-HS, Z2-o_, X2+HS, Z2-o_, (X2-HS, WX+RW), (X2-.9, X2+.9), (TX-RW, TX+RW)); [edge(X2+s*(HS+o_), Z2, X2+s*(HS+o_), HZ-2.6, (q_[0]-4.1, q_[1]+4.1)) for s, q_ in ((-1, WZ), (1, EZ))]; [edge(X2+HS, z, HE-2.6, z) for z in (EZ[0]-4.1-o_, EZ[1]+4.1+o_)]; [edge(WE+2.6, z, X2-HS, z) for z in (WZ[0]-4.1-o_, WZ[1]+4.1+o_)]
LW = HS-RD; [edge(X2-LW, z, X2+LW, z, *gaps) for z, gaps in ((Z2+RD+o_, [(X2-1.4, X2+1.4)]), (Z3-o_, [(X2+.25, X2+2.25)]))]; [edge(X2+s*(LW-o_), Z2+RD, X2+s*(LW-o_), Z3) for s in (-1, 1)]      # the lawn
edge(TX+WI, TZ-ISLE+o_, TX+ISLE, TZ-ISLE+o_, (CX-1.5, CX+1.5), (TX-1.5, TX+1.5)); edge(TX+WI, TZ+ISLE-o_, TX+ISLE, TZ+ISLE-o_); edge(TX+WI+o_, TZ-ISLE, TX+WI+o_, TZ+ISLE); edge(TX+ISLE-o_, TZ-ISLE, TX+ISLE-o_, TZ+ISLE)
add('house_tower', TX, TZ, 180); box(TX, TZ, 3.15, 3.15, 6); add('house_clock', CX, CZ, 180); box(CX, CZ, 2.4, 2.4, 6); box(CX-2.7, CZ, .4, 1.3, 6)      # and its bay window
for s in (-1, 1): box(TX+s*1.03, TZ-4.1, .11, .11, 3)                                              # its porch
add('house_post', *PO, 270); box(PO[0]-.02, PO[1], 2.98, 2.22, 6); box(PO[0]+.15, PO[1], 1.97, 4.55, 6); box(PO[0]-2.45, PO[1]+3.4, .70, .85, .9)      # its hall, its wings, the parcels under the awning
add('house_shop', *SH, 270); box(SH[0]+.1, SH[1], 2.6, 2.95, 6); box(SH[0]-2.85, SH[1]-1.93, .42, .85, 2.6); box(SH[0]-2.85, SH[1]+1.93, .42, .85, 2.6)      # and its two show windows
add('house_lodge', *LO, 180); box(LO[0], LO[1], 4.0, 3.09, 6)
for q in (-1, 1): box(LO[0]+q*1.7, LO[1]-3.81, .75, .55, 1.4)                                      # its porch
for x, z in ((WQ+.75, -(SQ-.75)), (WQ+.75, SQ-.75), (SQ-.75, 5.15)): x, z = TX+x, TZ+z; add('streetlight', x, z, degrees(math.atan2(TX-x, TZ-z))); box(x, z, .3, .3, 5); lamps.append([round(x, 2), 3.64, round(z, 2)])
x, z = TX-RW-.75, 60.2; add('streetlight', x, z, 90); box(x, z, .3, .3, 5); lamps.append([round(x, 2), 3.64, z])
def seat_(x, z, rot):                                                                             # a bench that faces along x: 90 = towards the right
    s = 1 if rot == 90 else -1; add('bench', x, z, rot); box(x, z, .25, .95, .45); box(x-.21*s, z, .06, .95, 1.0); benches.append([round(x, 3), round(z, 3), rot])
seat_(TX+WQ+.75, TZ-3.85, 90); seat_(TX+WQ+.75, TZ+5.2, 90); bench(TX+3.6, TZ+SQ-.75, 180); bench(TX-5.4, TZ+SQ-.75, 180)
for x, z, k_, s in ((WI+.7, -4.2, 'bush_flower', .5), (4.2, -4.2, 'bush_flower', .5), (WI+.7, 4.2, 'bush_berry', .5), (-7.1, 4.25, 'bush_flower', .5), (-3.6, 4.2, 'bush_berry', .5), (4.2, 4.2, 'bush_berry', .5), (-3.75, -4.2, 'bush_flower', .5), (2.3, -4.25, 'bush_berry', .42), (0, 4.25, 'bush_flower', .5)): add(k_, TX+x, TZ+z, rnd.uniform(0, 360), s); box(TX+x, TZ+z, .85*s, .72*s, 1.4)
for x, z in ((PO[0]-2.2, PO[1]-5.4), (LO[0]-3.2, LO[1]-3.75), (LO[0]+3.0, LO[1]-3.75)): rnd.uniform(0, 1); add('bush_flower', x, z, 40*x, .5); box(x, z, .42, .36, 1.4)
# the second square: three double houses, numbers 1 to 6 from left to right as you come up to them; lamps, benches and flowers on the lawn, apple trees between the two roads
# In the middle a tall house (number 9) that faces them, and behind it the toy repair shop, where numbers 7 and 8 used to be, that faces the clock tower
# and between the brown house and the row two more of the same houses, facing the lawn (10 to 13)
PAIRS = [(k, round(X2+(2-k)*9.35, 2), HZ, 180, 2*k-1, xd) for k, xd in ((1, (-1.05, 1.05)), (2, (-2.75, 2.75)), (3, (-2.75, 1.05)))]+[(3, round(HE, 2), EZ[0], 270, 10, (-2.75, 1.05)), (2, round(HE, 2), EZ[1], 270, 12, (-2.75, 2.75)), (1, round(WE, 2), WZ[0], 90, 15, (-1.05, 1.05)), (2, round(WE, 2), WZ[1], 90, 17, (-2.75, 2.75))]
beside = lambda x, z, rot, s: (round(x+s*round(cos(radians(rot))), 2), round(z-s*round(sin(radians(rot))), 2))             # a point s to the side of the middle of a house
REPAIR = (round(X2, 2), 105.0); add('house_repair', *REPAIR, 180); box(*REPAIR, 4.5, 2.9, 6); [box(REPAIR[0]+s*1.75, REPAIR[1]-3.15, .15, .15, 4) for s in (-1, 1)]      # and the posts of its porch
for s in (-1, 1):                                                                                 # its own two lamps, and a line of clipped bushes under each window
    x, z = REPAIR[0]+s*4.70, REPAIR[1]-3.55; add('streetlight', x, z, 180); box(x, z, .3, .3, 5); lamps.append([round(x, 2), 3.64, z])
    for k in range(4): x = REPAIR[0]+s*(2.30+.61*k); add('bush_box', x, z, 97*k+40*s, .50); box(x, z, .30, .30, .7)
TALLS = [(round(X2, 2), round(Z3-.15-3.4, 2), 0, 9), (*TL, 90, 14)]
for x, z, rot, n_ in TALLS:
    add('house_tall', x, z, rot); box(x, z, *((2.95, 2.2) if rot == 0 else (2.2, 2.95)), 6); bx_, bz_ = beside(x, z, rot, -1.2); box(bx_+(2.4 if rot else 0), bz_+(0 if rot else 2.4), *((.4, 1.1) if rot else (1.1, .4)), 6)      # and its bay
    nx_, nz_ = beside(x, z, rot, 1.25); add('number_%d' % n_, nx_-(.4 if rot else 0), nz_-(0 if rot else .4), rot)      # (its wall is .4 nearer to its middle than that of the double houses)
for k, x, z, rot, n_, xd in PAIRS:
    add('house_pair%d' % k, x, z, rot); box(x, z, *((3.98, 2.6) if rot == 180 else (2.6, 3.98)), 6); k == 1 and rot == 90 and [box(x+3.475, z+2.0*q, .11, .11, 3) for q in (-1, 0, 1)]
    for q, s_ in enumerate(xd): add('number_%d' % (n_+(1-q if rot == 90 else q)), *beside(x, z, rot, s_), rot)
for z in (EZ[0]-4.55, sum(EZ)/2, EZ[1]+4.7): add('bush_flower' if z < EZ[1] else 'bush_berry', HE-2.05, z, 50*z, .5); box(HE-2.05, z, .36, .42, 1.4)
for q in (-1, 0, 1): box(PAIRS[0][1]+2.0*q, HZ-3.475, .11, .11, 3)                                # the porch of the first
for x in (X2-HS-.35, X2-9.35/2, X2+9.35/2, X2+HS+.35): add('bush_berry' if abs(x-X2) < 9 else 'bush_flower', x, HZ-2.1, 50*x, .5); box(x, HZ-2.1, .42, .36, 1.4)
for s in (-1, 1):
    for z in (Z2+RD+.8, Z3-.8): x = X2+s*(LW-.8); add('streetlight', x, z, degrees(math.atan2(s, 0))); box(x, z, .3, .3, 5); lamps.append([round(x, 2), 3.64, round(z, 2)])
    bench(X2+s*5.8, Z3-.75, 0); bench(X2+s*5.8, Z2+RD+.75, 180)
    for x, z, k_ in ((4.75, Z3-3.0, 'bush_flower'), (5.65, Z2+RD+3.6, 'bush_berry'), (LW-.75, Z3-3.4, 'bush_berry'), (LW-.75, Z2+RD+3.4, 'bush_flower'), (5.9, (Z2+RD+Z3)/2, 'bush_flower'), (4.0, Z3-.8, 'bush_berry')): add(k_, X2+s*x, z, 70*x*s, .5); box(X2+s*x, z, .42, .36, 1.4)
    x = (WX+RW+.8, TX-RW-.8)[s > 0]; add('streetlight', x, 93.0, 90*s); box(x, 93.0, .3, .3, 5); lamps.append([round(x, 2), 3.64, 93.0])
for x, z in ((X2-5.6, 91.9), (X2+5.8, 91.6)): add('tree_apple', x, z, 60*x); box(x, z, .3, .3, 5)
# the west side, across from the clock tower: the market at the end of the road, the clock repair shop next to it with a small yard behind its back door, then the houses
add('house_market', *MA, 90); box(MA[0], MA[1], 2.2, 4.3, 6); [box(MA[0]+3.0, MA[1]+s*2.72, .70, 1.45, 1.6) for s in (-1, 1)]; [box(MA[0]+3.85, MA[1]+s*2.72+q*1.35, .09, .09, 3) for s in (-1, 1) for q in (-1, 1)]
for a, b, r in ((-.905, 4.30, .40), (-.745, 4.35, .30), (.595, 4.33, .32), (.755, 4.30, .32)): box(MA[0]+b, MA[1]-a*5, r, r, .75)      # pumpkins, a barrel and a sack in front of the stalls
add('house_mender', *CS, 90); box(CS[0], CS[1], 2.3, 3.2, 6); box(CS[0]+2.62, CS[1]+2.08, .36, .85, 2.9)      # and its show window
for x, z, k_ in ((53.75, 81.75, 'bush_flower'), (54.2, 89.5, 'bush_berry'), (54.0, 97.0, 'bush_flower'), (53.0, 106.2, 'bush_berry'), (53.0, 115.6, 'bush_flower')): add(k_, x, z, 50*z, .5); box(x, z, .36, .42, 1.4)
seat_(42.3, 86.3, 90); bench(45.4, YARD[2]+1.0); add('streetlight', 45.4, 81.4, 90); box(45.4, 81.4, .3, .3, 5); lamps.append([45.4, 3.64, 81.4])
for x, z in ((42.9, 88.8), (42.6, 75.6)): add('tree_apple', x, z, 30*x); box(x, z, .3, .3, 5)
for x, z, r in ((48.3, 74.6, 8), (48.2, 75.6, 40)): add('crate', x, z, r, 1.5); box(x, z, .5, .5, .63)      # what the market has no room for
patches += [['dirt', round(CS[0]-4.6, 2), CS[1], 1.6, 1.5, .019, 0]]+[['dirt', x, z, 1.9, 1.7, y, 0] for x, z, y in ((44.9, 84.4, .021), (43.4, 82.6, .023), (41.6, 81.0, .017))]
add('rock_round', 39.05, 73.7, 65, 1.15); box(39.05, 73.7, .95, .74, 5)      # and a boulder where the fence stops short of the trees
for x, z, k_ in ((47.2, 89.2, 'bush_flower'), (47.9, 81.9, 'bush_berry')): add(k_, x, z, 40*x, .5); box(x, z, .42, .36, 1.4)
for i in range(12):                                                                               # a hedge along its far side, with an opening for the path; behind it a clearing, so that the camera sees past the trees
    z = 73.9+1.4*i
    if abs(z-WZ_) > 1.9: add('bush_berry' if i % 2 else 'bush_flower', YARD[0], z, 70*i, .55); box(YARD[0], z, .45, .72, 1.4)
# trees all round it, for now. They cast no shadows, or the low sun would never reach the square
def bridge_box(x, z, hx, hz, top): box(x, z, hx, hz, round(top, 2) if round(top, 2) != 6 else 6.01)      # (6 = a house, see village.gd)
for i in range(25):                                                                               # its railings
    x = XB-BF-BL+.7+1.4*i
    for s in (-1, 1): bridge_box(x, ZB+s*2.07, .7, .17, max(rise(x-XB-.7), rise(x-XB+.7))+1.05)
for s in (-1, 1): bridge_box(XB, ZB+s*2.35, .4, .35, BD+4); bridge_box(99.6, ZB+s*2.65, .3, .5, 3); bridge_box(XB+BF+BL, ZB+s*2.65, .3, .5, 2)      # the arch; nobody walks along the outside
LC, LS = .62, 1.34
for i in range(6):                                                                                # twelve lamps, one for each hour, built into its posts: LC = how much of a lamp is left out at the foot, LS = the top of the socket it stands in (town_kit.py, town_houses.py)
    x = XB-BF-BL+7*i
    for s in (-1, 1): y = round(rise(x-XB)+LS, 3); add('bridge_lamp', x, ZB+s*2.07, 0, .8, y=y); lamps.append([round(x, 2), round(y+(3.64-LC)*.8, 2), round(ZB+s*2.07, 2)])
add('house_bridge', XB, ZB)
exec(open(r'C:\BlenderAndAI\tools\build_scripts\mountain_shape.py', encoding='utf8').read()); PY = TOP; pass_z = lambda x: float(way(x)); BRIDGE['pass'][1] = FOOT+1; BRIDGE['yard'] = [FOOT-.6, 257.0, -3.0, 95.0]; BRIDGE['foot'] = FOOT; BRIDGE['village'] = [VILLAGE[0]-VEDGE-.5, FOOT+.4, VILLAGE[1]-VEDGE-.5, VILLAGE[1]+VEDGE+.5]; BRIDGE['wood'] = [WILDWOOD[0], WILDWOOD[1]+1, NORTHEND, WILDWOOD[3]]      # the road up the pass: behind the towers you can walk as far as WALLS lets you, on the ground in GROUND
WALLS = walls_(); GROUND = {'x': GRID[0], 'z': GRID[1], 'nx': GRID[2], 'nz': GRID[3], 'h': ground_table()}; on_deck = lambda x, z, gap: float(near_way(x, z, STREAM)) < gap+1.2 or hypot(x-POND[0], z-POND[1]) < POND[2]+gap
HX = 145.0                # (X0 = the foot of the mountains); the two houses in front of the towers
for s in (-1, 1): edge(XB+BF+BL, ZB+s*(RW+o_), XE-2.6, ZB+s*(RW+o_), (HX-GAP, HX+GAP)); edge(TX+SQ+.2, ZB+s*(RW+o_), XB-BF-BL-.2, ZB+s*(RW+o_))
SIGN = (TX+3.9, 60.4); add('town_sign', *SIGN, 180); box(*SIGN, 1.6, .2, 2.6)
patches += [['turf', 140, 86, 30, 34, 0, 2.3], ['turf', 212, 86, 42, 34, 0, 2.3], ['turf', 182, 27, 72, 25, 0, 2.3], ['turf', 212, 136, 42, 16, 0, 2.3], ['turf', 59, 136, 111, 16, 0, 2.3]]                                                # the ground goes on over there
for i in range(4): x = XE-.3+2.5*i; patches.append(['dirt', round(x, 2), round(pass_z(x)+.12*(-1)**i, 2), 2.5, 2.3, .029+.001*(i % 4), 0])      # trodden earth, through between the towers and on to the mountains
def paved(x, z, gap): return any(a-gap < x < b+gap and c-gap < z < d+gap for a, b, c, d in road+[(PO[0]-4.6, PO[0]+3.0, PO[1]-5.4, PO[1]+5.4), (TX+SQ, XE, ZB-2.2, ZB+2.2), (SH[0]-4.6, SH[0]+2.8, SH[1]-3.3, SH[1]+3.3), (LO[0]-4.4, LO[0]+4.4, TZ+SQ, LO[1]+3.4), (MA[0]-2.6, 55.5, MA[1]-4.8, MA[1]+4.8), (45.9, 55.5, CS[1]-3.4, CS[1]+3.4), (YARD[0]-.7, YARD[1], YARD[2]+.6, YARD[3]-.6), (TL[0]-2.6, 55.5, TL[1]-3.4, TL[1]+3.4), (WE-2.6, WE+3, WZ[0]-4.8, WZ[1]+4.8), (SIGN[0]-1, SIGN[0]+1, 57, SIGN[1])]+[(x-1.2, x+1.2, z-1.2, z+1.2) for x, z in rails])
got = [(p[0], p[1]) for p in put['tree_fir']+wood_ if p[0] > 40 and p[1] > 45]
def firs_round(n, x0, x1, z0, z1, gap, solid_, far=99):
    k_ = t = 0
    while k_ < n and t < 6000:
        t += 1; x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        if WX-RW < x < X2+HS+1.5 and TZ < z < HZ+4.5 or HE-4 < x < HE+3.6 and EZ[0]-5 < z < EZ[1]+5.2 or paved(x, z, 2.9) or off3(x, z) < 3.6 or abs(z-TZ) < SQ+4.8 and TX+WQ-4.8 < x < TX+SQ+1 or not paved(x, z, far) or any(hypot(x-u, z-v) < gap for u, v in got) or near(x, z, .8): continue
        k_ += 1; got.append((x, z)); wood_.append([round(x, 2), round(z, 2), round(rnd.uniform(0, 360), 1), round(rnd.uniform(1.0, 1.45), 2), 1]); solid_ and box(x, z, .17, .17, 5)
    return k_
print('town firs', firs_round(230, TOWN['x0']+.5, TOWN['x1']-.5, 57.6, TOWN['z1']-.5, 1.8, True, 6.0), firs_round(80, TOWN['x0']+.5, TOWN['x1']-.5, 57.6, TOWN['z1']-.5, 2.2, True), firs_round(190, 33, 107, 57.6, 147, 2.3, False), firs_round(130, 97, 132, 50, 96, 2.2, False), firs_round(25, 91, 112, 24, 52, 2.2, False), 'middle', TX, TZ, 'post office', PO)
# picket fences and more benches (placed after the trees, so that the woods stay as they are). The green between the two squares is a small park: a path through the middle, a gate
# at each end, two benches that face each other
def pickets(*pts):                                                                                # a fence from corner to corner, along x and z only; every section starts with a post
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = abs(c-a)+abs(d-b); n = max(1, round(L/2)); u, v = (c-a)/L, (d-b)/L; rot = {(1, 0): 0, (0, 1): 270, (-1, 0): 180, (0, -1): 90}[round(u), round(v)]
        for i in range(n): add('fence', a+u*L/n*i, b+v*L/n*i, rot, 1, L/n/2)
        box((a+c)/2, (b+d)/2, abs(c-a)/2+.1, abs(d-b)/2+.1, 1.3)
    add('fence_post', *pts[-1], rot)
IN_ = .38; GN, GS, GW, GE = TZ+SQ+IN_, Z2-IN_, WX+RW+IN_, TX-RW-IN_; NE_ = TZ-SQ-IN_               # how far a fence stands from the kerb; the four sides of the park; the north side of the square
for s, x in ((-1, GW), (1, GE)):
    pickets((X2+s*1.1, GN), (x, GN), (x, GS), (X2+s*1.1, GS)); seat_(X2+s*2.7, (GN+GS)/2, -90*s % 360)
    for q in (-1, 1): z = (GN+GS)/2+q*1.75; add('bush_flower' if q*s > 0 else 'bush_berry', X2+s*2.8, z, 70*q*s, .5); box(X2+s*2.8, z, .42, .36, 1.4)
    x = X2+s*(LW-.35); pickets((x-s*1.3, Z2+RD+.4), (x, Z2+RD+.4), (x, Z3-.4), (x-s*1.3, Z3-.4))    # the two sides of the lawn
pickets((WX+RW+2.2, TZ+RW+.4), (WX+RW+2.2, GN)); seat_(WX+RW+1.0, CS[1]-1.9, 270)                  # behind the benches of the first square, and a bench across from the clock repair shop
pickets((R0+.6, ZB-RW-IN_), (TX+WQ-IN_, ZB-RW-IN_), (TX+WQ-IN_, NE_), (GE, NE_), (GE, 61.2)); pickets((R0+.6, ZB+RW+IN_), (53.0, ZB+RW+IN_), (53.0, MA[1]-4.4))      # the edge of the town, from the road across from the bridge to the way in; and between that road and the market
for x, z, k_ in ((60.1, 72.1, 'bush_flower'), (61.2, 74.1, 'bush_berry'), (60.2, 74.2, 'bush_flower')): add(k_, x, z, 50*z, .5); box(x, z, .42, .36, 1.4)      # the patch of grass where it meets the west road
pickets((TX+RW+IN_, 61.2), (TX+RW+IN_, NE_), (TX+SQ+.4, NE_), (TX+SQ+.4, ZB-RW-.4))                # and on to the bridge
bench(CX-3.2, TZ-SQ+.7); bench(TX+6.2, TZ-SQ+.7)                                                  # in front of it, looking at the towers
pickets((YARD[0], YARD[2]), (YARD[1]+.1, YARD[2])); pickets((YARD[0], YARD[3]), (49.6, YARD[3]))     # both sides of the yard
pickets((53.0, MA[1]+4.3), (53.0, CS[1]-3.2)); pickets((53.0, CS[1]+3.2), (53.0, TL[1]-2.95))      # no way in between the houses
for a, b, c, d in ((YARD[0]-.5, YARD[1]+.2, YARD[2]-.1, YARD[2]+.1), (YARD[0]-.5, 49.7, YARD[3]-.1, YARD[3]+.1), (52.9, 53.1, MA[1]+4.2, CS[1]-3.1), (52.9, 53.1, CS[1]+3.1, TL[1]-2.85)): box((a+b)/2, (c+d)/2, (b-a)/2, (d-c)/2, 5)      # and nobody jumps over those four
pickets((X2-HS-IN_, WZ[1]+4.4), (X2-HS-IN_, HZ-2.7)); pickets((X2+HS+IN_, EZ[1]+4.5), (X2+HS+IN_, HZ-2.7))      # the two corners at the row houses
for x, z in ((R0-.1, ZB+RW+.95), (R0+3.4, ZB-RW-.95)): add('streetlight', x, z, 180 if z > ZB else 0); box(x, z, .3, .3, 5); lamps.append([round(x, 2), 3.64, round(z, 2)])      # the last lights before the woods
for x, z, k_ in ((57.5, 66.2, 'bush_berry'), (55.2, 65.9, 'bush_flower'), (51.2, 72.3, 'bush_flower')): add(k_, x, z, 50*z, .5); box(x, z, .42, .36, 1.4)
# ---- the two new paths: worn earth (pieces that overlap), firs, grass along the edges, a clearing at the end
patches += [['dirt', round(R0+a, 2), round(ZB+z, 2), w, l, y, 0] for a, z, w, l, y in ((-.4, 0, 2.3, 2.9, .029), (1.7, .7, 1.5, 1.7, .031), (2.9, -.8, 1.2, 1.3, .033), (4.5, .5, .9, .8, .035), (5.9, -.9, .7, .6, .029))]      # earth trodden onto the last stones
patches += [['dirt', round(x, 2), round(lane3(x), 2), 2.5, 2.3, round(.010+.003*(i % 3), 3), 0] for i in range(19) for x in [R0-1.6-2.55*i]]+[['dirt', R1-.4, round(lane3(R1), 2), 3.2, 3.4, .019, 0]]
patches += [['dirt', round(x, 2), round(lane4(x), 2), 2.6, 2.1, round(.010+.003*(i % 3), 3), 0] for i in range(9) for x in [W0-.6-2.95*i]]+[['dirt', W1-.6, round(lane4(W1), 2), 3.2, 3.1, .019, 0]]
rw = random.Random(91)
def wood3(n, x0, x1, z0, z1, gap, clear, solid_=False):                                           # solid ones stand near the path; the others are only there to be seen
    k_ = t = 0
    while k_ < n and t < 9000:
        t += 1; x, z = rw.uniform(x0, x1), rw.uniform(z0, z1)
        if off3(x, z) < clear or min(hypot(x-R1, z-lane3(R1)), hypot(x-W1, z-lane4(W1))) < 5 or paved(x, z, 2.9) or any(hypot(x-u, z-v) < gap for u, v in got) or near(x, z, .8): continue
        k_ += 1; got.append((x, z)); s = rw.uniform(1.0, 1.45)
        if solid_ and rw.random() < .5 and off3(x, z) < 7: add('tree_fir', x, z, rw.uniform(0, 360), s)      # some of them cast a shadow
        else: wood_.append([round(x, 2), round(z, 2), round(rw.uniform(0, 360), 1), round(s, 2), 1])
        solid_ and box(x, z, .17, .17, 5)
    return k_
a_, b_, c_, d_ = LANES['woods']; e_, f_, g_, h_ = LANES['yard']
print('new woods: between', wood3(135, a_+.5, 48.5, c_+.5, d_-.1, 1.9, 3.7, True), 'yard', wood3(60, e_+.5, 39.5, g_+.3, h_-.4, 1.9, 3.7, True), 'around', wood3(110, a_-14, 60, c_-13, c_, 2.2, 5), wood3(50, a_-14, a_, c_, h_+10, 2.2, 5), wood3(45, a_, e_, d_, h_+10, 2.2, 5), wood3(50, e_, 42, h_, h_+10, 2.2, 5))
# a little clearing where Peppercorn paces: room to stand beside him and to see him (filtered afterwards, so that no other tree moves)
PACE = [(x, float(lane4(x))) for x in (36.0, 34.0, 32.0, 30.0)]; in_way = lambda x, z: min(hypot(x-a, z-b) for a, b in PACE) < 6.3
gone_ = [p for p in put['tree_fir'] if in_way(p[0], p[1])]; put['tree_fir'] = [p for p in put['tree_fir'] if p not in gone_]; n_ = len(wood_); wood_[:] = [w for w in wood_ if not in_way(w[0], w[1])]
boxes[:] = [b for b in boxes if not (b[2] == b[3] == .17 and in_way(b[0], b[1]))]; print('clearing: trees taken out', len(gone_)+n_-len(wood_))
k_ = t = 0
while k_ < 330 and t < 9000:
    t += 1; (x, z), w_ = rw.choice(trail3+trail4), rw.choice((-1, 1))*(1.5+6*rw.random()**2); x, z = x+rw.uniform(-.5, .5), z+w_
    if off3(x, z) < 1.45 or min(hypot(x-R1, z-lane3(R1)), hypot(x-W1, z-lane4(W1))) < 2.4 or paved(x, z, .1) or x > YARD[0]-1 and z > YARD[2] or near(x, z, .1): continue
    k_ += 1; add('grass_flowers' if rw.random() < .16 else 'grass_tuft', x, z, rw.uniform(0, 360), rw.uniform(.75, 1.4))
# Cotton walks round the two towers, all day long
npcs.append({'name': 'Cotton', 'color': 'red', 'size': 1.0, 'face': 90, 'loop': 1, 'route': [[round(TX+a, 2), round(TZ+b, 2)] for a, b in ((WI-1.1, -ISLE-1.1), (ISLE+1.1, -ISLE-1.1), (ISLE+1.1, ISLE+1.1), (WI-1.1, ISLE+1.1))], 'line': "Notice anything? It's my hair! Real cotton. One hundred strokes with the brush, every single morning.", 'home': 'station'})
t = n = 0
while n < 520 and t < 15000:
    t += 1; x, z = rnd.uniform(TOWN['x0']+2, TOWN['x1']-1), rnd.uniform(57, TOWN['z1']-1); isle = TX+WI+.2 < x < TX+ISLE-.2 and abs(z-TZ) < ISLE-.2 or 4.6 < abs(x-X2) < LW-.2 and Z2+RD+.2 < z < Z3-.2
    if near(x, z, .15) or not isle and paved(x, z, .1) or min(abs(x-TX), abs(x-CX)) < 1.7 and TZ-ISLE-.3 < z < TZ: continue
    n += 1; add('grass_flowers' if rnd.random() < .2 else 'grass_tuft', x, z, rnd.uniform(0, 360), rnd.uniform(.7, 1.3))
def in_way(x, z, gap):                                                                            # the track (a wider view of it from the bridge), the bridge, and the way you look at the sign as you come in
    return any(hypot(x-a, z-b) < gap+(1.2 if gap > 3 and abs(b-ZB) < 28 else 0) for a, b in rails) or TX+SQ-.3 < x < XE and abs(z-ZB) < gap or gap > 3 and TX+1.5 < x < TX+6.4 and 50.5 < z < 61.8
# ---- the road to the mountain pass: firs on both sides, fewer and fewer of them, more and more boulders; at its end two castle towers with a sentry in each and a barrier between them.
# The mountains stand behind it (mountain_shape.py, mountains.py)
rp = random.Random(77); far_ = []; add('mountain', X0, MZ); add('mountain_strip', X0, MZ); add('snow', X0, MZ)
for s, h in ((-1, 'house_cottage'), (1, 'house_round')):                                          # a house on either side, just before the towers
    hw, fr, bk = SIZE[h]; f = 0 if s < 0 else 180; add(h, HX, ZB+s*(FRONT+fr), f); box(HX, ZB+s*(FRONT+fr+(bk-fr+.62)/2), hw, (fr-.62+bk)/2, 6); paths.append([HX, round(ZB+s*(RW+FRONT-.1)/2, 3), f, round(FRONT-.1-RW, 2)])
    for q in (-1, 1): x, z = HX+q*(hw-.9), ZB+s*(FRONT-.35); add('bush_flower' if q*s < 0 else 'bush_berry', x, z, 40*q, .5); box(x, z, .42, .36, 1.4)
    x, z = HX-5.4, ZB+s*2.75; add('streetlight', x, z, 0 if s < 0 else 180); box(x, z, .3, .3, 5); lamps.append([round(x, 2), 3.64, round(z, 2)])
def spot(n, x0, x1, z0, z1, gap, ok, what):
    k_ = t = 0
    while k_ < n and t < 5000:
        t += 1; x, z = rp.uniform(x0, x1), rp.uniform(z0, z1)
        if ok(x, z) and all(hypot(x-u, z-v) > gap for u, v in far_) and all(hypot(x-PE, z-ZB-s*PG) > 4.4 for s in (-1, 1)) and not (abs(x-HX) < 5.6 and abs(z-ZB) < 13): k_ += 1; far_.append((x, z)); what(x, z)
    return k_
off_ = lambda x, z: float(roadd(x, z)); mine = lambda x, z: x < 160 or hypot(x-202, z-67.2) > 3.9 and hypot(x-SIGN_AT[0], z-SIGN_AT[1]) > 2 and near_way(x, z, SPUR+[tuple(p[:2]) for p in TRAIL_]) > 1.9 and hypot(x-LEDGE[0], z-LEDGE[1]) > 8 and not on_deck(x, z, .8) and not (x < 178 and abs(z-LEDGE[1]) < 5+(178-x)*.25 and height(x, z) > 1.5)      # not in the way, and nothing that hides the view from the ledge
def rock(x, z, s, kind=None):
    k_ = kind or 'rock_snow' if x > PE+3 else rp.choice(('rock_round', 'rock_round', 'rock_tall')); y = max(0, float(height(x, z))); add(k_, x, z, rp.uniform(0, 360), s, rp.uniform(.85, 1.2), y=round(max(0, y-.05*s), 2))
    (abs(z-ZB) < 9 if x < 160 else outside(x, z) < .8) and box(x, z, .72*s, .64*s, round((1.6 if k_ == 'rock_tall' else 1.0)*s, 2), y if y > .02 else 0)
def fir(x, z):
    y = float(height(x, z)); wood_.append([round(x, 2), round(z, 2), round(rp.uniform(0, 360), 1), round(rp.uniform(1.0, 1.45), 2), 1]) if y < .02 and x < PE+2 else add('tree_snow', x, z, rp.uniform(0, 360), rp.uniform(.9, 1.4), 1, round(max(0, y-.15), 2)); (abs(z-ZB) < 9 if x < 160 else outside(x, z) < .8) and box(x, z, .17, .17, 5, y if y > .02 else 0)
for x, d, s in ((134.5, 3.7, .8), (137.6, -3.9, .9), (160.6, 5.6, 1.0), (161.8, -6.5, 1.2)): far_.append((x, pass_z(x)+d)); rock(x, pass_z(x)+d, s)
for x, z in ((164.9, 82.0), (170.2, 82.4), (166.4, 84.4), (169.6, 85.0)): far_.append((x, z)); fir(x, z)      # the clump of firs a certain rat soldier hides behind
open_ = lambda x, z: not on_deck(x, z, 3.4) and not (186 < x < 200 and 77 < z < 84)      # you can see the pond, the bridge and the frozen fall from the road
steep_ = lambda x, z: hypot(*np.subtract((height(x+.5, z), height(x, z+.5)), height(x, z)))*2
print('pass: rocks', spot(24, 148, 160, ZB-14, ZB+14, 1.8, lambda x, z: off_(x, z) > 3.4+(x < PE) and not (PE-8 < x < PE and abs(z-ZB) < 9.5) and rp.random() < (x-143)/20, lambda x, z: rock(x, z, rp.uniform(.6, 1.7))),
    'firs', spot(18, 131.5, 141, ZB-9, ZB+9, 1.9, lambda x, z: off_(x, z) > 4.6, fir), 'behind', spot(70, 131.5, 160, ZB-30, ZB+28, 2.4, lambda x, z: abs(z-ZB) > (9 if x < 148 else 11) and rp.random() < 1.05-(x-131)/32, fir),
    # the landing at the foot is wide and nearly bare: a few firs and boulders round its edge
    'on the landing', spot(7, 160, 172, 54, 86, 3.4, lambda x, z: -.4 < rim(x, z) < 4 and off_(x, z) > 5.5 and not (z > 80 and 165.5 < x < 170), fir), spot(9, 160, 173, 55, 85, 2.2, lambda x, z: -1.6 < rim(x, z) < 1 and off_(x, z) > 5 and not (z > 77 and 165 < x < 170), lambda x, z: rock(x, z, rp.uniform(.5, 1.3))),
    # further up they close in on the road
    'boulders by the road', spot(18, 173, 210, 57, 92, 2.6, lambda x, z: -.9 < rim(x, z) < .9 and 2.2 < off_(x, z) < 4.5 and mine(x, z), lambda x, z: rock(x, z, rp.uniform(.5, 1.3))), 'firs by the road', spot(21, 175, 212, 57, 96, 3.3, lambda x, z: .6 < rim(x, z) < 5.5 and off_(x, z) < 9 and mine(x, z) and open_(x, z) and steep_(x, z) < 1.3, fir),
    'round the cabin', spot(20, 176, 206, 36, 60, 2.6, lambda x, z: .3 < rim(x, z) < 4 and steep_(x, z) < 1.4 and off_(x, z) > 3.4, fir), 'at the top of the bank', spot(9, 184, 204, 63.3, 67, 2.0, lambda x, z: .1 < rim(x, z) and mine(x, z) and height(x, z) > 6.5, fir),
    'on the slopes', spot(56, 172, 222, ZB-60, ZB+60, 2.6, lambda x, z: rim(x, z) > 4 and mine(x, z) and .1 < height(x, z) < 20 and steep_(x, z) < 1.1, fir))
for s in (-1, 1):
    z = ZB+s*PG; add('house_castle', PE, z, 270-s*30); [box(PE, z, a, b, 6) for a, b in ((2.65, 1.5), (1.5, 2.65), (2.15, 2.15))]      # each looks a little towards the road
    d_ = radians(270-s*30); who = {-1: ('Rook', 'red', "Halt! Oh, it's you. Nobody goes up the mountain pass for fun. The snow is up to my hat. The real kind!"), 1: ('Bastion', 'green', "The road climbs from here, all the way up into the mountains. Rook and I keep an eye on it. Mostly on the snacks.")}[s]
    npcs.append({'name': who[0], 'color': who[1], 'size': 1.0, 'face': 270-s*30, 'route': [[round(PE+2.5*sin(d_), 2), round(z+2.5*cos(d_), 2)]], 'line': who[2], 'home': 'station', 'y': .31, 'pin': 1}); lamps.append([round(PE+2.1*sin(d_), 2), 2.65, round(z+2.1*cos(d_), 2)])
add('house_bar', PE+.6, ZB, 270, .86); [box(PE+.6, ZB+s*2.95, .25, .45, 1.6) for s in (-1, 1)]      # its pole and what you bump into: ERRAND
# further on the road cuts through the rock, and a roadblock closes it
add('roadblock', *BLOCK[:3], y=round(BLOCK[3], 2)); lamps += [[round(BLOCK[0]+s*2.5*cos(radians(BLOCK[2])), 2), round(BLOCK[3]+1.46, 2), round(BLOCK[1]-s*2.5*sin(radians(BLOCK[2])), 2)] for s in (-1,)]      # its lantern; somebody has dug a way past on the right
print('through the rock: boulders', spot(11, 210, 226, 48, 64, 2.2, lambda x, z: -.7 < rim(x, z) < .5 and off_(x, z) > 4.5, lambda x, z: rock(x, z, rp.uniform(.4, 1.0), 'rock_snow')), 'firs', spot(5, 210, 238, 44, 70, 4.0, lambda x, z: .8 < rim(x, z) < 3 and off_(x, z) > 6, fir))
# the rat soldiers' hideout at the end of it: an airship that came down here, and its cabin (hideout.py). What you bump into is in mountain_shape.py (_shut); these keep the camera out
for k, x, z, t, h in HIDE_PUT: add(k, x, z, t, y=round(float(climb(x, z))-h, 2)); k in ('test_model', 'works_sign', 'over_sign') and box(x, z, .22 if k == 'test_model' else .10, .22 if k == 'test_model' else .10, .7, round(float(climb(x, z)), 2))
lamps += [[x, round(y, 2), z] for x, y, z in HIDE_LAMPS]
for x, z, t, s in ((240.2, 81.3, 40, .90), (229.2, 79.9, 160, .82), (228.3, 76.2, 280, .78)): y = float(climb(x, z)); add('tree_snow', x, z, t, s, 1, round(y-.15, 2)); box(x, z, .17, .17, 5, y)      # firs on either side of their cabin
for k in range(6): t = (k+.5)/6; box(HULL[0][0]+(HULL[1][0]-HULL[0][0])*t, HULL[0][1]+(HULL[1][1]-HULL[0][1])*t, 1.7, 1.25, 6.5, HIDE)
box(HUT[0]-.3, HUT[1]+.05, 3.5, 1.2, 6.5, HIDE)
# the ice and the bridge over it
add('ice', X0, MZ); add('snow_bridge', *BRIDGE_[:3], y=round(float(climb(*BRIDGE_[:2]))+.05, 2))
# Brass's place, off the road: a cabin with a roof beside it over a fire pit, logs to sit on, a rail fence with a gap, and a sign where the path begins (mountain_pass.py)
add('house_brass', *CABIN, 0, y=PY); add('fire_pit', *FIRE, 20, y=PY); add('brass_sign', *SIGN_AT, y=PY); box(*SIGN_AT[:2], .45, .45, 1.7, PY); lamps.append([FIRE[0], PY+.55, FIRE[1]])
box(CABIN[0], CABIN[1], 2.95, 2.25, 8, PY); box(CABIN[0]+1.45, CABIN[1]-2.4, .46, .35, 8, PY); box(*FIRE, .60, .60, 1.1, PY); box(CABIN[0]-3.21, CABIN[1]-.93, .30, .75, .95, PY); box(CABIN[0]-3.47, CABIN[1]+.34, .27, .27, 1.05, PY)
for x in (-6.65, -3.05):
    for z in (2.15, -1.95): box(CABIN[0]+x, CABIN[1]+z, .15, .15, 3, PY)
for x, z, t in SEAT_LOGS: add('log_seat', x, z, t, y=PY); box(x, z, *((.98, .24) if t == 0 else (.24, .98)), .47, PY); benches.append([x, z, t, PY])
x0_, x1_, zf_, zb_ = RAILS
for x in [x0_+2*i for i in range(4)]+[x1_-2*i-2 for i in range(4)]: add('rail_fence', x, zf_, y=PY)
for x in (x0_, x1_): [add('rail_fence', x, zf_-2*i, 90, y=PY) for i in range(6)]; add('rail_post', x, zb_, y=PY); box(x, (zf_+zb_)/2, .10, (zf_-zb_)/2+.1, 1.1, PY)
for s, x in ((-1, x0_), (1, x1_)): e_ = BGAP[0]+s*BGAP[1]/2; s < 0 and add('rail_post', e_, zf_, y=PY); box((x+e_)/2, zf_, abs(x-e_)/2+.1, .10, 1.1, PY)
npcs.append({'name': 'Brass', 'color': 'brass', 'size': 1.0, 'face': 300, 'route': [[186.7, 48.55]], 'line': '...', 'home': 'station', 'y': PY, 'pin': 1})
trail5 = [[round(float(x), 2), round(float(z), 2)] for x, z, _h in ROAD_ if x > 163 and not on_deck(x, z, 3.2) and not (z < 64 and x < 204)]                       # where wild toys live: up to the last bend, but not on the bridge
hut_way = [[round(float(x), 2), round(float(z), 2)] for x, z, _h in STUB_ if x > 211]                       # the road on to the rat soldiers' hideout, where the Plush Yeti lives
t = n = 0
while n < 220 and t < 9000:
    t += 1; x, z = rp.uniform(127, 160), rp.uniform(ZB-9, ZB+9)
    if off_(x, z) < 2.3 or abs(x-HX) < 1 and off_(x, z) < FRONT or near(x, z, .15) or any(hypot(x-PE, z-ZB-s*PG) < 3.3 for s in (-1, 1)): continue
    n += 1; add('grass_flowers' if rp.random() < .15 else 'grass_tuft', x, z, rp.uniform(0, 360), rp.uniform(.7, 1.3))
wood_[:] = [p for p in wood_ if not in_way(p[0], p[1], 3.3) and not (p[1] > 45 and off3(p[0], p[1]) < 3.2)]                                       # nothing in the way of the track and the bridge
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if not in_way(p[0], p[1], 2.0)]
gone3 = {(p[0], p[1]) for p in put['tree_fir'] if in_way(p[0], p[1], 3.3) or p[1] > 45 and off3(p[0], p[1]) < 3.2}; put['tree_fir'] = [p for p in put['tree_fir'] if (p[0], p[1]) not in gone3]; boxes[:] = [q for q in boxes if (q[0], q[1]) not in gone3 or q[2] != .17]
# Ridge Line Road: its sign, on the grass behind the fence, and the ridge on its south side. Trees and grass stand on the slope; nothing stands in the cliff face or right in front of it, and nobody walks into the hill
RS = (60.6, 64.7); hide_ = {(p[0], p[1]) for p in wood_+put['tree_fir'] if abs(p[0]-RS[0]) < 5.5 and abs(p[1]-RS[1]) < 2.6}
def on_ridge(p):                                                                                  # the same tree at its height, or None where it can't stand
    x, z = p[0], p[1]; h = float(ridge(x, z)); d = z-float(foot(x)); g = float(grown(x))
    if LX0-1.7 < x < LX1+1.7 and foot(x)-.6 < z < wall(x)+1.5 or TX_-4 < x < TX_+1.6 and abs(z-TZ_) < 3.6: return None      # the ledge, and where the path goes into the dark forest
    if (x, z) in hide_ or RX0 < x < RX1 and g > .02 and -.6 < d < max(3.2, ramp(x)*g+.7) or p in trees_ and x < 44 and d < 0 and off3(x, z) < 5.0: return None      # room to see the cliffs
    return p if h < .03 else p[:5]+[round(h-.12, 2)]
trees_ = wood_+put['tree_fir']; stood = {(p[0], p[1]) for p in trees_}; wood_[:] = [q for q in map(on_ridge, wood_) if q]
boxes[:] = [b for b in boxes if not (b[2] == .17 and b[4] == 5 and b[1] > 45 and b[0] < 64 and on_ridge([b[0], b[1]]) is None)]      # no trunk without its tree
for k_ in ('tree_fir', 'grass_tuft', 'grass_flowers'): put[k_] = [q for q in (on_ridge(p) if p[1] > 45 and p[0] < 64 else p for p in put[k_]) if q]
stood -= {(p[0], p[1]) for p in wood_+put['tree_fir']}; boxes[:] = [q for q in boxes if (q[0], q[1]) not in stood or q[2] != .17]; print('ridge: firs taken out', len(stood))
for i in range(47):
    x = -4.5+i; f_ = min(float(foot(x+k)) for k in (-.5, 0, .5))+.1; b_ = 75.0 if x < 9 else min(75.0, float(lane4(min(x, W0)))-3.2)
    if grown(x) > .02 and not LX0 < x < LX1: box(x, (f_+b_)/2, .5, (b_-f_)/2, 6)
# the ledge above the road, where the way through the rock comes out: you can jump down from it, and never back up
for i in range(round((LX1-LX0)*2)): x = LX0+.25+i*.5; f_ = float(foot(x))+.12; box(x, (f_+LZ)/2, .25, (LZ-f_)/2, LH); box(x, (LZ+75)/2, .25, (75-LZ)/2, 9)
for x in (LX0-.25, LX1+.25): box(x, LZ-1.5, .25, 3, 9)
add('forest_gate', TX_, TZ_, 90); add('forest_gate', UX, LZ, 180, 1, 1, LH); box(TX_-1.2, TZ_, 1.0, 4.4, 9)
ledge_way = [(UX, LZ-.9*k) for k in (-1.6, -.6, .4, 1.4)]+[(UX-.9, LZ-2.4), (UX-2.0, LZ-3.1), (UX-3.0, LZ-3.6)]; patches += [['dirt', round(x, 2), round(z, 2), 1.35, 1.35, round(LH+.010+.003*(i % 3), 3), 0] for i, (x, z) in enumerate(ledge_way)]
patches += [['dirt', round(TX_-.2-1.4*i, 2), TZ_, 1.6, 1.4, round(.013+.003*(i % 2), 3), 0] for i in range(3)]
rl = random.Random(5)
for i in range(70):
    x = rl.uniform(LX0+.3, LX1-.3); z = rl.uniform(float(foot(x))+.6, LZ-.25)
    if min(hypot(x-a, z-b) for a, b in ledge_way) > 1.15 and abs(x-UX) > 1.1: add('grass_flowers' if rl.random() < .2 else 'grass_tuft', x, z, rl.uniform(0, 360), rl.uniform(.7, 1.3), 1, LH)
for x, z, s in ((LX0+.5, 69.6, .9), (LX1-.5, 69.7, 1.0), (LX1-.9, 68.9, .8)): add('bush_flower', x, z, rl.uniform(0, 360), s, 1, LH); box(x, z, .3, .3, LH+.8)
add('ridge', 0, 0, 0); add('ridge_sign', *RS, 270); box(*RS, .2, 1.6, 2.6)
rr = random.Random(77)                                                                            # fallen rocks and bushes along its foot, more of them the higher it gets
for i in range(44):
    x = 39.5-i+rr.uniform(-.3, .3); z = float(foot(x)); g = float(grown(x))
    if rr.random() < .25+.45*g: s = rr.uniform(.22, .4+.45*g); rock(x, z+.15*s, s, rr.choice(('rock_round', 'rock_tall'))); s > .4 and box(x, z+.15*s, .72*s, .64*s, 1.0*s)
    elif rr.random() < .5: add(rr.choice(('bush_berry', 'bush_flower')), x, z+.2, rr.uniform(0, 360), rr.uniform(.8, 1.2))
    for _ in range(3): add('grass_tuft', x+rr.uniform(-.5, .5), z+rr.uniform(-.35, .1), rr.uniform(0, 360), rr.uniform(.8, 1.4))
# ---- the rest of Ridge Line Road: from its bend it goes on as a wide path, past a second toy repair shop, to the south side of the village.
# A fir fell across it, right behind the barrier (road_kit.py). It lies there until somebody comes round the bend from Minute City for the first time (shortcut.gd, shortcut.js).
# reg = where you can walk; opens = west and north of here you are round the bend
rs = random.Random(17); SHOP2 = (-7.4, 38.7); SHORT = {'id': 53, 'reg': [-13.5, 9.5, 30.0, 56.5], 'opens': [1.5, 62.5], 'bar': [0, 28.0, 180], 'tree': [-3.75, 30.35, 1.2], 'stump': [-4.05, 30.35, 20], 'logs': [4.75, 32.6, 250], 'solid': [.2, 29.95, 3.1, 1.0], 'wall': [0, 28.0, 2.5, .3], 'logbox': [4.75, 32.5, .95, 1.35, 1.0], 'toast': 'The road to Pine Block Village is clear!'}
def curve_(pts, n=12):                                                                            # a smooth line through these points
    p = [pts[0]]+list(pts)+[pts[-1]]; return [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(*p[i:i+4])) for i in range(len(p)-3) for t in (k/n for k in range(n))]+[tuple(pts[-1])]
trail6 = curve_([(0, 22.6), (0, 28), (1.5, 34.5), (2.3, 41), (.6, 47.5), (-1.2, 53), (-2.5, 57.7), (-3.0, 62), (-1.6, 65.8), (R1, float(lane3(R1)))]); TURN = (1.8, 61.8); turn = lambda x, z: hypot(x-TURN[0], z-TURN[1])      # the bend: a round place, wide enough to go round either side of the trees and boulders in its middle
off6 = lambda x, z: min(hypot(x-a, z-b) for a, b in trail6)
yard6 = lambda x, z: -12.9 < x < -1 and 30.9 < z < 42.6 or hypot(x-SHORT['logs'][0], z-SHORT['logs'][1]) < 2.2 or -13.5 < x < -2 and 27.5 < z < 31                       # the shop, the earth in front of it, the logs, and the view of its sign from the village
way6 = lambda x, z: z < 58 and off6(x, z) < 3.7 or yard6(x, z) or turn(x, z) < 6.5 or x < -3.9 and 64 < z < 68 and x > -5
gone6 = {(p[0], p[1]) for l_ in (put['tree_fir'], wood_, ring[:ring_own]) for p in l_ if 26 < p[1] < 66 and way6(p[0], p[1])}
own_ = [p for p in ring[:ring_own] if (p[0], p[1]) not in gone6]; ring_own = len(own_); ring[:] = own_; wood_[:] = [p for p in wood_ if (p[0], p[1]) not in gone6]; put['tree_fir'] = [p for p in put['tree_fir'] if (p[0], p[1]) not in gone6]
boxes[:] = [b for b in boxes if b[2] != .17 or not (24 < b[1] < 66 and way6(b[0], b[1]) or any(hypot(b[0]-a, b[1]-c) < .02 for a, c in gone6))]; got6 = [(p[0], p[1]) for p in put['tree_fir']+wood_+ring if -30 < p[0] < 28 and 24 < p[1] < 62]
a_, b_, c_, d_ = SHORT['reg']; in6 = lambda x, z, m=0: a_-m < x < b_+m and c_-m < z < d_+m
for x, z in got6:                                                                                 # some of these only stood there to be seen until now
    if in6(x, z) and not near(x, z, .02): box(x, z, .17, .17, 5)
dirt[:] = [q for q in dirt if not (abs(q[0]) < 2 and 22 < q[1] < 28)]                             # the cobbles go on over the old end of the road, then the earth creeps over them
patches += [['cobble', 0, 24.6, 1.6, 2.4, .024, 2.1]]+[['dirt', x, z, w, l, y, 0] for x, z, w, l, y in ((-.9, 24.9, .8, .7, .027), (.8, 25.6, 1.0, .9, .029), (-.6, 26.4, 1.5, 1.2, .031), (.2, 27.6, 3.0, 2.2, .033))]
for s in (-1, 1): kerbs(s*1.66, 22.7, s*1.66, 25.4 if s > 0 else 24.6)
i6 = [p for i, p in enumerate(trail6) if i % 4 == 0 and 28.5 < p[1]]; patches += [['dirt', round(x, 2), round(z, 2), 3.5, 3.1, round(.010+.003*(i % 3), 3), 0] for i, (x, z) in enumerate(i6)]
patches += [['dirt', x, z, w, l, y, 0] for x, z, w, l, y in ((-2.4, 32.7, 2.9, 1.9, .0195), (-5.2, 32.7, 3.0, 1.8, .021), (-7.6, 32.9, 2.8, 1.7, .0225), (4.4, 32.3, 1.9, 2.1, .0195))]      # to the shop's door, and around the logs
add('house_repair', *SHOP2, 180); box(*SHOP2, 4.5, 2.9, 6); [box(SHOP2[0]+s*1.75, SHOP2[1]-3.15, .15, .15, 4) for s in (-1, 1)]
for s in (-1, 1):                                                                                 # its lamps and its bushes, like the one in the city
    x, z = SHOP2[0]+s*4.70, round(SHOP2[1]-3.55, 2); add('streetlight', x, z, 180); box(x, z, .3, .3, 5); lamps.append([round(x, 2), 3.64, z])
    for k in range(4): x = SHOP2[0]+s*(2.30+.61*k); add('bush_box', x, z, 97*k+40*s, .50); box(x, z, .30, .30, .7)
x, z = 6.0, 24.3; add('streetlight', x, z, 180); box(x, z, .3, .3, 5); lamps.append([x, 3.64, z]); ES = (3.95, 24.7); add('ridge_end_sign', *ES, 0); box(*ES, 1.6, .2, 2.6)                                                                                # one where the village ends, beside the name sign: Ridge Line Road for whoever leaves, Pine Block Village for whoever comes in
for x0_, x1_ in ((a_, -3.0), (3.0, b_)):                                                          # bushes on both sides of the fallen tree, so the road is the only way out. Low ones, or they would hide the shop
    n_ = round((x1_-x0_)/1.2); box((x0_+x1_)/2, 30.35, (x1_-x0_)/2, .45, 1.4)
    for k in range(n_): add('bush_berry' if k % 3 else 'bush_flower', x0_+(x1_-x0_)*(k+.5)/n_, 30.35+rs.uniform(-.15, .15), rs.uniform(0, 360), rs.uniform(.56, .66))
def plant6(n, solid_):
    k_ = t = 0
    while k_ < n and t < 9000:
        t += 1; x, z = (rs.uniform(a_+.4, b_-.4), rs.uniform(c_+1.2, d_-.3)) if solid_ else (rs.uniform(a_-12, b_+13), rs.uniform(37.5, 56))
        if solid_ != in6(x, z) or off6(x, z) < 3.8 or turn(x, z) < 6.7 or yard6(x, z) or near(x, z, .8) or any(hypot(x-u, z-v) < 1.9 for u, v in got6): continue
        k_ += 1; got6.append((x, z)); s = rs.uniform(1.0, 1.45)
        if solid_ and x > trail6[min(range(len(trail6)), key=lambda i: abs(trail6[i][1]-z))][0]: add('tree_fir', x, z, rs.uniform(0, 360), s)      # shadows only from the side away from the sun
        else: wood_.append([round(x, 2), round(z, 2), round(rs.uniform(0, 360), 1), round(s, 2), 1])
        solid_ and box(x, z, .17, .17, 5)
    return k_
print('short cut:', round(sum(hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(trail6, trail6[1:])), 1), 'm; firs taken out', len(gone6), 'planted', plant6(60, True), plant6(70, False))
near6 = lambda x, z: -12 < x < -2 and 31.4 < z < 34.6 or abs(x-SHOP2[0]) < 4.6 and 34 < z < 41.8 or hypot(x-4.75, z-32.5) < 1.5
patches += [['dirt', round(TURN[0]+4.2*cos(pi*i/6), 2), round(TURN[1]+4.2*sin(pi*i/6), 2), 2.7, 2.6, round(.0115+.003*(i % 3), 4), 0] for i in range(12)]+[['dirt', 6.9, 62.3, 2.6, 2.2, .0205, 0]]      # trodden all the way round, grass in the middle
for x, z, s in ((.35, 61.1, 1.12), (1.95, 61.55, .84), (.85, 62.7, .66)): add('tree_fir', TURN[0]-1+x, TURN[1]-61.8+z, rs.uniform(0, 360), s); box(TURN[0]-1+x, TURN[1]-61.8+z, .20, .20, 5)
for a, r_, s, k in ((20, 2.45, 1.25, 'rock_round'), (52, 2.65, .72, 'rock_tall'), (100, 2.35, 1.05, 'rock_tall'), (128, 2.75, .55, 'rock_round'), (188, 2.40, 1.30, 'rock_round'), (222, 2.75, .62, 'rock_tall'), (285, 2.40, 1.10, 'rock_round'), (322, 2.70, .60, 'rock_round')):
    x, z = TURN[0]+r_*cos(radians(a)), TURN[1]+r_*sin(radians(a)); add(k, x, z, rs.uniform(0, 360), s); box(x, z, .72*s, .68*s, (1.4 if k == 'rock_tall' else 1.0)*s)
k_ = t = 0
while k_ < 11 and t < 3000:                                                                        # and firs west of it, or you would look out of the woods there
    t += 1; x, z = rs.uniform(-11, -6.2), rs.uniform(56.5, 69.5)
    if turn(x, z) < 7.2 or near(x, z, .8) or any(hypot(x-u, z-v) < 1.9 for u, v in got6): continue
    k_ += 1; got6.append((x, z)); wood_.append([round(x, 2), round(z, 2), round(rs.uniform(0, 360), 1), round(rs.uniform(1.0, 1.4), 2), 1])
for i in range(10): x, z, s = -5.15+rs.uniform(-.15, .15), 57.4+1.25*i, rs.uniform(.62, .8); add('rock_round' if i in (3, 7) else 'bush_berry' if i % 3 else 'bush_flower', x, z, rs.uniform(0, 360), s); box(x, z, .4, .5, .8)      # where the clearing ends
print('the bend: firs to the west', k_)
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if not turn(p[0], p[1]) < 5.9]
for k_ in range(34): a, r_ = rs.uniform(0, 2*pi), 3.1*rs.random()**.5; x, z = TURN[0]+r_*cos(a), TURN[1]+r_*sin(a); near(x, z, .05) or add('grass_flowers' if rs.random() < .3 else 'grass_tuft', x, z, rs.uniform(0, 360), rs.uniform(.7, 1.3))
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if not (22.6 < p[1] < 58 and (off6(p[0], p[1]) < 1.9 or abs(p[0]) < 1.9 and p[1] < 27)) and not near6(p[0], p[1]) and not (abs(p[0]-ES[0]) < 1.7 and abs(p[1]-ES[1]) < .3)]
k_ = t = 0
while k_ < 260 and t < 9000:
    t += 1; (x, z), w_ = rs.choice(trail6), rs.choice((-1, 1))*(2.1+6*rs.random()**2); x, z = x+w_, z+rs.uniform(-.5, .5)
    if z < 31 or z > 61 or turn(x, z) < 6 or off6(x, z) < 2.1 or near6(x, z) or near(x, z, .1) or hypot(x-R1, z-lane3(R1)) < 3: continue
    k_ += 1; add('grass_flowers' if rs.random() < .16 else 'grass_tuft', x, z, rs.uniform(0, 360), rs.uniform(.75, 1.4))
pebbles += [[round(x+rs.choice((-1, 1))*rs.uniform(2.0, 2.6), 2), round(z+rs.uniform(-.2, .2), 2), round(rs.uniform(.06, .17), 2)] for x, z in trail6 if 31 < z < 56 for _ in range(rs.choice((0, 1, 1)))]
print('clear of solid things by', round(min(hypot(max(abs(x-b[0])-b[2], 0), max(abs(z-b[1])-b[3], 0)) for x, z in trail6 for b in boxes if b[4] < 90), 2))
# ---- the pond at the end of the village's north road (pond_shape.py, pond_kit.py): a dock, somebody whose toy boat is stuck, and stepping stones to it (pond.gd, pond.js).
# A secret: behind the reeds that hold the boat more stones go on, to a gap between the firs on the far shore. There, in no other way to reach, is the Secret Harbour with a chest.
exec(open(r'C:\BlenderAndAI\tools\build_scripts\pond_shape.py', encoding='utf8').read()); rl = random.Random(23)
STONES = [(4.0, -34.7), (4.6, -36.1), (3.9, -37.5), (4.4, -38.9), (4.0, -40.3), (5.1, -41.6), (5.5, -43.1), (4.6, -44.5), (4.0, -45.9), (3.0, -47.2)]      # the first five lead to the boat
COVE, HARBOUR = [-3.0, 7.0, -58.0, -48.5], (-1.2, -55.9, 55)
POND = {'ids': {'asked': 55, 'free': 56, 'done': 57, 'secret': 58}, 'regs': [[-16.0, 14.5, -44.2, -30.0], [0.0, 7.0, -49.5, -43.0], COVE], 'cove': COVE, 'at': POND_AT, 'r': POND_R, 'wave': POND_WAVE, 'dry': .15, 'keep': 11, 'who': 'Minnow',
  'boat': [2.5, -41.0, 200], 'reach': 1.9, 'way': [[2.5, -41.0], [-.5, -42.6], [-3.6, -41.2], [-4.3, -38.6], [-5.6, -37.75]], 'card': 'Push the boat   E', 'pushed': 'Off it goes!', 'found': 'You found a secret: the Secret Harbour!', 'gold': 5, 'item': 'Patch Kit',
  'gave': 'Minnow gave you a Patch Kit and %d gold', 'gave_gold': 'Minnow gave you %d gold', 'more': 5,
  'ask': ["Oh, hello! You haven't got a very long arm, have you? My boat is stuck in the reeds, right in the middle of the pond.", "The wind took her out there, and now she won't come back. I can't swim. I'm made of wood, so I'd float. But still.", "Those stones by the south shore go nearly all the way to her. My legs are too short for that kind of jumping. Yours aren't!"],
  'wait': ["She's still stuck. Hop over the stones by the south shore and give her a push. If you run first, you jump further."],
  'back': ["She's back! And hardly a scratch on her! You pushed her, didn't you? I saw the whole thing!", "Here, this is for you. I keep it for boat repairs, but it works on toys, too."],
  'after': ["Isn't she fast? One day I'll have a whole fleet.", "Funny thing about those stones. From the end of the dock I always count ten. But there are only five to the boat."],
  'knows': ["You've got fir needles all over your hat. So you found it, didn't you? Shh! It's called a Secret Harbour for a reason."]}
clear7 = lambda x, z: abs(x) < 16.6 and -62 < z < -27.2
got7 = {(p[0], p[1]) for l_ in (put['tree_fir'], wood_, ring[:ring_own]) for p in l_ if clear7(p[0], p[1])}
own_ = [p for p in ring[:ring_own] if (p[0], p[1]) not in got7]; ring_own = len(own_); ring[:] = own_; wood_[:] = [p for p in wood_ if (p[0], p[1]) not in got7]; put['tree_fir'] = [p for p in put['tree_fir'] if (p[0], p[1]) not in got7]
boxes[:] = [b for b in boxes if b[2] > .25 or b[4] < 3 or not any(hypot(b[0]-x, b[1]-z) < .05 for x, z in got7)]
for k_ in list(put): put[k_] = [p for p in put[k_] if not (k_[:5] in ('grass', 'bush_') and abs(p[0]) < 16 and p[1] < -27.2)]
patches += [['turf', 0, -63.5, 34, 12.5, -.006, 2.3]]+[['dirt', x, z, w, l, y, 0] for x, z, w, l, y in ((0, -26.5, 2.4, 2.6, .012), (.3, -29.4, 2.3, 2.5, .015), (2.4, -32.0, 2.8, 1.9, .018), (3.9, -33.4, 1.9, 1.5, .021), (-2.8, -31.5, 2.6, 1.6, .012), (-6.4, -32.6, 2.8, 1.6, .015), (-10.0, -34.2, 2.5, 1.8, .018), (-12.4, -36.8, 1.7, 2.2, .021), (-12.3, -39.0, 1.6, 1.6, .024), (2.6, -49.4, 1.5, 1.6, .012), (2.2, -52.2, 1.8, 2.2, .015), (2.4, -54.2, 2.2, 1.8, .018), (.4, -55.1, 1.8, 1.5, .021))]
patches += [['dirt', *(round(v, 2) for v in bank(2*pi*i/22, 1.0)), 1.9, 1.7, round(.010+.003*(i % 3), 3), 0] for i in range(22)]                     # wet earth all along the shore
raised.append({'x0': DOCK[0], 'x1': DOCK[1], 'z0': DOCK[2]-DOCK[3], 'z1': DOCK[2]+DOCK[3], 'slope': .8, 'top': DOCK[4]})
for i, (x, z) in enumerate(STONES): add('step_stone', x, z, 47*i, 1); box(x, z, .37, .37, .24)
for x, z, s in ((3.0, -42.2, 1.15), (3.75, -42.35, 1.0), (2.2, -42.1, .9), (6.5, -41.2, 1.0), (6.9, -42.3, .9), (6.8, -44.4, 1.0), (3.2, -44.2, .95), (.4, -47.6, 1.1), (1.0, -48.2, .9), (4.9, -47.5, 1.15), (5.7, -47.6, 1.0)): add('reeds', x, z, rl.uniform(0, 360), s)
for i in range(26):
    a = 2*pi*(i+rl.random())/26; x, z = bank(a, rl.uniform(.93, 1.0))
    if hypot(x-4, z+34) < 1.7 or abs(z-DOCK[2]) < 1.9 and x < 0 or 1.2 < x < 4.6 and z < -46 or -6 < x < 2 and z > -36: continue
    add('reeds', x, z, rl.uniform(0, 360), rl.uniform(.7, 1.1))
for x, z in ((5.9, -40.0), (1.0, -43.6), (6.7, -45.8), (5.3, -46.3), (2.0, -45.4), (-7.2, -43.8), (-6.0, -44.9), (-3.2, -45.8), (8.4, -38.4), (7.7, -37.1), (-2.2, -35.6)): add('lily', x, z, rl.uniform(0, 360), rl.uniform(.85, 1.25))
for i in range(90):
    x, z = bank(rl.uniform(0, 2*pi), rl.uniform(.985, 1.05))
    if not (abs(z-DOCK[2]) < 1 and x < 0 or hypot(x-2.6, z+48.6) < .8): add(rl.choice(('rock_round', 'rock_round', 'rock_tall')), x, z, rl.uniform(0, 360), rl.uniform(.10, .30))
add('pond_water', 0, 0); add('pond_dock', (DOCK[0]+DOCK[1])/2, DOCK[2]); add('rowboat', -7.6, -40.5, 6, 1, 1, -.06)
bench(-4.2, -32.0, 180); add('harbour_sign', 4.0, -52.4, 335); box(4.0, -52.4, .2, .1, 1.2)
for x, z, rot, k in ((1.6, -56.3, 20, 'toy_boat'), (4.9, -55.3, 100, 'toy_boat'), (3.4, -56.6, 150, 'toy_boat')): add(k, x, z, rot, 1.0, 1, .02); box(x, z, .22, .22, .5)      # somebody else's fleet. One sail can be seen between the firs from the stones: the clue. The chest can't
for x, z, s in ((-.5, -49.5, .95), (5.9, -49.7, .95), (-2.9, -50.7, .9), (-5.2, -53.4, 1.1), (6.5, -51.8, 1.0)): add('tree_fir', x, z, rl.uniform(0, 360), s); box(x, z, .17, .17, 5)                             # their branches close over the gap
for x in (-2.3, -1.2, 6.6, 7.7): add('bush_berry', x, -49.0, rl.uniform(0, 360), .62); box(x, -49.0, .6, .75, 1.4)
add('bush_berry', .2, -52.7, 40, .68); box(.2, -52.7, .62, .6, 1.4)                                # hides the chest from the stones
for x0_, x1_ in ((-16, -10.0), (10.0, 14.5)):                                                      # and nobody walks round the pond
    n_ = round((x1_-x0_)/1.1)
    for k in range(n_): add('bush_flower' if k % 3 == 1 else 'bush_berry', x0_+(x1_-x0_)*(k+.5)/n_, -44.6+rl.uniform(-.15, .15), rl.uniform(0, 360), rl.uniform(.6, .7))
    box((x0_+x1_)/2, -44.6, (x1_-x0_)/2, .45, 1.4)
k_ = t = 0; T7 = []
while k_ < 120 and t < 20000:                                                                      # firs all round, so that it is a clearing
    t += 1; x, z = rl.uniform(-25, 24), rl.uniform(-67, -31.5)
    if -17.0 < x < 15.5 and z > -45.5 or wet(x, z) < 1.27 or COVE[0]-1.1 < x < COVE[1]+1.1 and z > COVE[2]-1.1 or any(hypot(x-u, z-v) < 1.9 for u, v in T7) or near(x, z, .6) or any(hypot(x-p[0], z-p[1]) < 1.9 for p in put['tree_fir']+wood_+ring): continue
    k_ += 1; T7.append((x, z)); wood_.append([round(x, 2), round(z, 2), round(rl.uniform(0, 360), 1), round(rl.uniform(1.0, 1.45), 2), 1])
POND_TREES = [('tree_apple', -7.8, -29.9, .95), ('tree_apple', 9.4, -31.6, 1.0), ('tree_oak', -14.3, -34.0, 1.1), ('tree_oak', 13.0, -36.2, 1.15), ('tree_oak', 13.1, -41.4, .95), ('tree_oak', 9.6, -47.6, 1.05), ('tree_dead', -5.8, -49.4, 1.0), ('tree_dead', -14.4, -41.6, .9)]      # not only firs: apple trees on the village's side, oaks on the banks, two bare ones across the water
for l_ in (wood_, put['tree_fir']): l_[:] = [p for p in l_ if not any(hypot(p[0]-x, p[1]-z) < 2.5 for _, x, z, _ in POND_TREES)]
boxes[:] = [b for b in boxes if b[2] != .17 or not any(hypot(b[0]-x, b[1]-z) < 2.5 for _, x, z, _ in POND_TREES)]
for k, x, z, s in POND_TREES: add(k, x, z, rl.uniform(0, 360), s); box(x, z, .29, .29, 5)
k_ = t = 0
while k_ < 330 and t < 9000:
    t += 1; x, z = rl.uniform(-16, 14.5), rl.uniform(-57.5, -27.3)
    if wet(x, z) < 1.04 or hypot(x-HARBOUR[0], z-HARBOUR[1]) < 1.1 or near(x, z, .08) or abs(x) < 1.7 and z > -31 or any(q[0] == 'dirt' and abs(x-q[1]) < q[3]*.62 and abs(z-q[2]) < q[4]*.62 for q in patches[-60:]) and rl.random() < .85: continue
    k_ += 1; add('grass_flowers' if rl.random() < .2 else 'grass_tuft', x, z, rl.uniform(0, 360), rl.uniform(.75, 1.4))
print('pond: firs taken out', len(got7), 'planted', len(T7), 'stones apart', [round(hypot(a[0]-b[0], a[1]-b[1]), 2) for a, b in zip(STONES, STONES[1:])], 'wet', [round(wet(*q), 2) for q in STONES], 'dock', round(wet(DOCK[0]-.8, DOCK[2]), 2), round(wet(DOCK[0], DOCK[2]), 2), round(wet(DOCK[1], DOCK[2]), 2))
ring[:] = ring[:ring_own]+wood_
# their rooms (town_rooms.py). 'stairs' = where a flight begins, seen from the middle of the room: rot = the way you come off it, up = 1 or -1, off = how far from it you arrive;
# 'in' and 'out' pair the two ends like those of a door, 'to' = the room at its other end
exec(open(r'C:\BlenderAndAI\tools\build_scripts\forest_shape.py', encoding='utf8').read())
def room(n, key, model, hx, hz, solid, lights, seat=None, ways={}, stairs=()):
    x0 = 1040+120*n; lamps.extend([x0+x, y, z] for x, y, z in lights)
    for x, z, a, b, top in solid: box(x0+x, z, a, b, top)
    if seat: x, z, turn, back = seat; benches.append([x0+x, z, turn]); box(x0+x, z, .28, .95, .45); back and box(x0+x+(.25 if x > 0 else -.25), z, .08, .95, 1.0)
    return {'x': x0, 'z': 0, 'hx': hx, 'hz': hz, 'tall': {'PostOffice': 3.7, 'Shop': 3.6, 'Market': 3.7, 'ClockTower': 4.7, 'ClockLoft': 4.2, 'RepairShop': 3.7, 'RepairShop2': 3.7}.get(key, 3.5), 'tune': 'town', 'model': model, 'home': key, 'ways': ways, 'stairs': list(stairs)}
flight = lambda x, z, rot, up, off, way, to: {'at': [x, z], 'rot': rot, 'up': up, 'off': off, 'in': way if up > 0 else '', 'out': '' if up > 0 else way, 'to': to}
ladder = lambda *a: {**flight(*a), 'ladder': 1}
TOWNROOMS = [
  room(0, 'PostOffice', 'post_inside', 4.8, 3.5, [(0, -3.23, 2.2, .29, 3), (0, -.62, 2.08, .38, 1.06), (3.0, -2.85, .72, .4, .8), (-.55, -1.65, .21, .21, .56), (4.5, .55, .31, 1.4, 2.6), (3.55, 2.55, .65, .5, 1.2),      # pigeonholes, counter, sacks, stool, parcels, cart
    (-4.65, .95, .17, 1.0, 1.5), (-4.35, -1.35, .33, .65, 1.1), (-3.65, -1.35, .21, .21, .5)], [(-2.0, 2.7, .9), (2.0, 2.7, .9)], None, {'Front': 'PostOffice'}),      # letter boxes, desk, stool
  room(1, 'Tower', 'tower1_inside', 3.6, 3.4, [(.135, -2.875, 1.885, .56, 3.5), (2.85, -2.8, .6, .45, .8), (2.72, -2.2, .28, .25, .45), (3.24, 1.85, .28, .37, 2.8), (1.55, 1.15, .3, .3, 1.1), (1.35, 3.0, .2, .2, .9)],      # stairs, barrels, crate, clock, guest book, umbrellas
    [(0, 2.6, .55)], (-3.10, .55, 90, 1), {'Front': 'Tower'}, [flight(-1.75, -2.875, 270, 1, 1.0, 'Hall stairs', 'Library')]),
  room(2, 'Library', 'tower2_inside', 3.5, 3.2, [(.68, -2.675, 1.24, .58, 1.1), (-1.75, -3.03, .82, .2, 2.6), (3.3, -.75, .2, .97, 2.6), (3.3, 1.75, .2, .97, 2.6), (0, 3.0, .75, .2, 2.6), (2.62, -.75, .35, .22, 2.3),      # the way down, four bookcases, ladder
    (.35, .55, .92, .52, .8), (-.10, 1.40, .22, .22, .9), (.80, 1.40, .22, .22, .9), (-1.05, 2.95, .30, .18, .35), (-2.97, -.135, .56, 1.885, 3.5)], [(.35, 2.5, .55)], None, {},      # table, chairs, books, stairs
    [flight(1.85, -2.675, 90, -1, .75, 'Hall stairs', 'Tower'), flight(-2.975, 1.75, 0, 1, .75, 'Library stairs', 'Lookout')]),
  room(3, 'Lookout', 'tower3_inside', 3.3, 3.0, [(-2.78, -.58, .58, 1.2, 1.1), (-.55, -2.55, .66, .37, .9), (-.55, -1.85, .21, .21, .5), (1.10, -1.35, .42, .42, 1.4), (1.35, 2.72, .2, .2, 1.2)],      # the way down, chart table, stool, telescope, flags
    [(-.9, 2.7, .9), (1.6, 2.7, -.3)], (3.0, -1.75, 270, 0), {'Front': ''}, [flight(-2.775, -1.75, 180, -1, .65, 'Library stairs', 'Library')])]      # its door, to the walk outside, is locked for now
TOWNROOMS[-1:] = [TOWNROOMS[-1], room(4, 'Shop', 'shop_inside', 4.0, 3.3, [(0, -.55, 2.18, .40, 1.1), (2.72, -.55, .47, .37, 1.5), (0, -3.07, 2.65, .26, 2.7), (3.82, -.85, .20, 1.0, 2.2), (3.35, 2.05, .40, .40, 1.7), (-3.55, -.95, .38, 1.1, 1.2), (-3.45, -2.55, .33, .30, .9), (-1.95, 1.45, .50, .50, 1.1)],      # counter, till, shelves, hats, mirror, gift table, presents, round table
    [(-1.5, 2.75, .7), (1.5, 2.75, .7)], None, {'Front': 'Shop'}),
  room(5, 'ClockShop', 'clockshop_inside', 4.2, 3.4, [(-2.35, -.30, 1.5, .32, 1.1), (-2.35, -.95, .65, .28, .48), (-2.45, -3.14, 1.55, .27, 1.8), (2.35, -3.10, 1.27, .28, 2.7), (3.74, -.15, .42, 1.27, 1.15), (2.95, -.15, .21, .21, .56), (3.25, 2.72, .70, .42, 1.7), (2.08, 3.22, .22, .15, 1.3), (-3.55, .72, .32, .32, 1.1)],      # counter, step, drawers, tall clocks, workbench, stool, spare dial and its hands, small table
    [(-2.35, 2.42, .35), (2.45, 2.42, .75)], (-3.70, 1.95, 90, 1), {'Front': 'ClockShop', 'Back': 'ClockShopBack'}),
  {**room(6, 'DarkForest', 'forest_inside', FH, FH, [], [], None, {}), 'gates': {k: list(v) for k, v in FGATES.items()}, 'tall': 14, 'tune': 'forest', 'light': 'dark'}]      # not a room but a wood, a place of its own (forest_shape.py, forest.py)
TOWNROOMS[-1:-1] = [      # (city_rooms.py; the forest stays the last one)
  room(14, 'RepairShop', 'repair_inside', 4.4, 3.3, [(1.70, -1.08, 1.53, .40, 1.06), (1.70, -1.76, .65, .28, .48), (-1.30, .05, .88, .38, .9), (-.85, -.57, .45, .20, .48), (-2.42, .30, .21, .21, .55), (-2.72, -2.44, 1.38, .74, .75), (-4.17, -.60, .24, 1.08, 1.9), (3.95, -2.85, .32, .32, .9)],      # desk and step, table and step, stool, the three beds, spare parts, the pot
    [(1.7, 2.45, -.6), (-1.3, 2.4, .05), (-2.6, 2.6, -1.8)], (3.80, 1.30, 270, 1), {'Front': 'RepairShop'}),
  room(15, 'RepairShop2', 'repair_inside', 4.4, 3.3, [(1.70, -1.08, 1.53, .40, 1.06), (1.70, -1.76, .65, .28, .48), (-1.30, .05, .88, .38, .9), (-.85, -.57, .45, .20, .48), (-2.42, .30, .21, .21, .55), (-2.72, -2.44, 1.38, .74, .75), (-4.17, -.60, .24, 1.08, 1.9), (3.95, -2.85, .32, .32, .9)],
    [(1.7, 2.45, -.6), (-1.3, 2.4, .05), (-2.6, 2.6, -1.8)], (3.80, 1.30, 270, 1), {'Front': 'RepairShop2'}),      # the same room again, in the shop on the short cut
  room(7, 'Market', 'market_inside', 4.4, 3.3, [(-2.05, -.30, 1.55, .38, 1.1), (-2.05, -.95, .65, .28, .48), (-.60, -3.08, 2.35, .24, 2.6), (1.75, -.20, 1.0, .62, 1.6), (1.75, -.20, .62, 1.0, 1.6), (1.75, .92, .46, .06, .85),      # counter, step, shelves, the pyramid and its sign
    (-4.0, .95, .45, 1.38, .9), (3.98, 1.35, .32, .32, .9), (3.95, 2.10, .32, .32, .9), (4.0, -1.43, .33, 1.02, .8)], [(-2.05, 2.5, .45), (1.75, 2.5, .9)], None, {'Front': 'Market'}),      # fruit and vegetables, barrels, turnips
  room(8, 'ClockTower', 'clocktower_inside', 3.7, 3.5, [(-.90, -2.52, 2.80, .98, 4), (2.85, -2.50, .35, .30, 2), (2.55, 1.55, .55, .55, .8), (1.70, 1.30, .21, .21, .5), (3.54, 1.75, .16, .76, 1.9), (-3.46, 2.55, .24, .28, 4)],      # the works behind their rope, bell ropes, table, stool, shelf, ladder
    [(1.35, 2.95, .6), (-1.35, 2.95, .6)], (-3.20, .55, 90, 1), {'Front': 'ClockTower'}, [ladder(-3.0, 2.55, 90, 1, .75, 'Clock ladder', 'ClockLoft')]),
  room(9, 'Hickory', 'hickory_inside', 4.3, 3.3, [(-1.75, -3.06, 1.5, .26, 2.4), (2.2, -2.90, .98, .42, 3.5), (.85, -2.85, .24, .24, .4), (-2.65, -.15, .52, 1.12, .95), (-1.75, -.10, .21, .21, .5), (.55, -1.15, .42, .45, 1.3),      # wool, hearth, firewood, quilt frame, stool, rocking chair
    (-3.05, 2.25, .75, .60, .7), (-.75, -1.75, .36, .36, .4), (3.35, 2.35, .62, .32, 1.2)], [(.9, 2.45, .4), (-1.9, 2.4, -.2), (2.2, .8, -2.3)], (3.80, .55, 270, 1), {'Front': 'Hickory'}),      # the scarf, basket, spinning wheel
  # (tall_rooms.py) behind the faces of the clock tower, and the three floors of number 9
  room(10, 'ClockLoft', 'clocktop_inside', 3.2, 3.2, [(0, 0, .66, .66, 1.1), (2.60, -2.42, .32, .28, 4), (-2.45, -2.40, .24, .24, .5), (-1.80, -2.62, .21, .21, .5), (-2.62, 2.10, .58, .58, 1.1)],      # the shaft, ropes, bucket, stool, hatch
    [(1.3, 3.2, -1.3), (-1.3, 3.2, 1.3)], (2.70, 1.35, 270, 1), {}, [ladder(-2.05, 2.10, 90, -1, .75, 'Clock ladder', 'ClockTower')]),
  room(11, 'Nine1', 'nine1_inside', 3.5, 3.0, [(.135, -2.475, 1.885, .56, 3.5), (-1.35, .35, .50, .50, .8), (-1.35, 1.27, .23, .23, .9), (-1.35, -.57, .23, .23, .9), (3.10, -.30, .40, .52, 2), (3.18, .90, .33, .57, 1), (1.24, 2.74, .25, .22, .45), (2.55, -2.45, .32, .32, .8), (3.05, -2.10, .30, .30, .8)],      # stairs, table, chairs, stove, sink, boots, barrel, parcels
    [(-1.35, 2.4, .35), (1.8, 2.7, .6)], (-3.0, .90, 90, 1), {'Front': 'Nine1'}, [flight(-1.75, -2.475, 270, 1, 1.0, 'Nine stairs', 'Nine2')]),
  room(12, 'Nine2', 'nine2_inside', 3.5, 3.0, [(.68, -2.475, 1.24, .58, 1.1), (-2.97, -.135, .56, 1.885, 3.5), (.75, .45, 1.05, .53, .9), (.40, 1.37, .21, .21, .5), (3.29, -.06, .21, 1.18, 2.4), (-1.0, -2.55, .20, .20, 1.2)],      # the way down, stairs, table, stool, shelves, sticks
    [(.75, 2.3, .45), (-1.9, 2.7, 1.4)], (3.0, 2.05, 270, 1), {}, [flight(1.85, -2.475, 90, -1, .75, 'Nine stairs', 'Nine1'), flight(-2.975, 1.75, 0, 1, .75, 'Attic stairs', 'Nine3')]),
  room(13, 'Nine3', 'nine3_inside', 3.5, 3.0, [(-2.98, -.58, .58, 1.2, 1.1), (2.75, -1.90, .56, 1.10, .7), (1.85, -2.68, .28, .26, .8), (-.35, -2.45, .68, .36, .9), (-.35, -1.85, .21, .21, .5), (-1.95, 2.62, .50, .30, .8)],      # the way down, bed, nightstand, desk, stool, chest
    [(.55, 2.4, .45), (-1.8, 2.7, 1.0), (2.0, 2.6, -1.2)], (3.0, 1.05, 270, 1), {}, [flight(-2.975, -1.75, 180, -1, .65, 'Attic stairs', 'Nine2')])]
FO = 1040+120*6; at_ = lambda x: FO+x; patches.append(['turf', FO, 0, 34, 34, 0, 2.3])
for w_ in FWAYS:                                                                                  # its paths, trodden earth
    for (a_, b_), (c_, d_) in zip(w_, w_[1:]):
        n_ = max(1, round(hypot(c_-a_, d_-b_)/1.25))
        for i in range(n_): patches.append(['dirt', round(at_(a_+(c_-a_)*i/n_), 2), round(b_+(d_-b_)*i/n_, 2), 1.55, 1.45, round(.012+.003*(len(patches) % 5), 3), 0])
rf = random.Random(6)
KIND_ = ('tree_fir', 'tree_oak', 'tree_dead')
for (x, z), k in zip(FWALL, FWALLK): add(KIND_[k], at_(x), z, rf.uniform(0, 360), rf.uniform(.95, 1.3)); box(at_(x), z, 1.3, 1.3, 8)      # (8 = the camera stays out of them too)
for (x, z), k in zip(FTREES, FTREESK): add(KIND_[k], at_(x), z, rf.uniform(0, 360), rf.uniform(1.15, 1.75) if k == 0 else rf.uniform(1.0, 1.35))
for x, z, k in FSTAND: add(KIND_[k], at_(x), z, rf.uniform(0, 360), rf.uniform(.85, 1.1), 1, round(fhill(x, z), 3)); box(at_(x), z, .32, .32, 5)
for x, z, s, turn, sx, k in FROCKS: fmossy(x, z) or add(k, at_(x), z, turn, s, sx); box(at_(x), z, .72*s*sx, .66*s, round(1.05*s+fhill(x, z), 2))      # (the mossy ones are in forest_inside.glb)
for x, z, turn, *_ in FCHESTS.values(): c_, s_ = abs(cos(radians(turn))), abs(sin(radians(turn))); box(at_(x), z, .47*c_+.30*s_, .47*s_+.30*c_, .62)
for _, k, x, z, turn, s, back, side, deep, solid in FCLOCKS:                                       # the lost clocks (forest_clocks.py), with grass round them
    if solid: a_, b_, p, q, h = solid; box(at_(x+a_), z+b_, p, q, h)
    if solid:
        for i in range(7): a_ = i*.9+rf.uniform(-.3, .3); add('grass_tuft', at_(x+solid[0]+cos(a_)*(solid[2]+.12)), z+solid[1]+sin(a_)*(solid[3]+.12), rf.uniform(0, 360), rf.uniform(.55, .85), 1, round(fhill(x, z), 3))
box(at_(FGREAT[0]), FGREAT[1], 1.12, 1.25, 4.4)                                                      # the great clock
# treasure chests, opened once each: what they hold (names in CONSUMABLES) and how much gold. In the room's model they are called Chest + id: Lid turns about its hinge, Loot0, Loot1... rise out of it (gold last).
# 'wind' = where the great clock is: this chest holds one of the things in the list, and winding the clock fills it again, once a day
chests = [{'id': k, 'home': 'DarkForest', 'x': at_(x), 'z': z, 'rot': turn, 'holds': holds_, 'gold': gold_, **({'wind': [round(at_(FGREAT[0]), 2), FGREAT[1], FGREAT[2]]} if k == 'GreatClock' else {})} for k, (x, z, turn, holds_, gold_) in FCHESTS.items()]
chests.append({'id': 'Cove', 'home': '', 'x': HARBOUR[0], 'z': HARBOUR[1], 'y': 0, 'rot': HARBOUR[2], 'holds': ['Spare Spring'], 'gold': 5}); box(HARBOUR[0], HARBOUR[1], .47, .30, .62)      # in the Secret Harbour at the pond: a piece of home_kit.glb
chests.append({'id': 'Ledge', 'home': '', 'x': CHEST_AT[0], 'z': CHEST_AT[1], 'y': PY, 'rot': CHEST_AT[2], 'holds': ['Spare Spring', 'Patch Kit'], 'gold': 10})      # out on the mountain pass, in no room: a piece of pass_kit.glb
chests.append({'id': 'Den', 'home': '', 'x': DEN_CHEST[0], 'z': DEN_CHEST[1], 'y': round(float(climb(*DEN_CHEST[:2])), 2), 'rot': DEN_CHEST[2], 'holds': ['Snow Globe', 'Snow Globe'], 'gold': 0}); box(*DEN_CHEST[:2], .42, .42, round(float(climb(*DEN_CHEST[:2]))+.62, 2), round(float(climb(*DEN_CHEST[:2])), 2))      # hidden in the yetis' hollow
c_, s_ = abs(cos(radians(CHEST_AT[2]))), abs(sin(radians(CHEST_AT[2]))); box(*CHEST_AT[:2], .47*c_+.30*s_, .47*s_+.30*c_, .62, PY)
hills = [[at_(FHILL[0]), *FHILL[1:], 2.3]]                                                        # round, low hills of turf: x, z, radius, height, metres per tile. You can walk over them
x, z, turn, l, w = FLEAN; c_, s_ = cos(radians(turn)), sin(radians(turn))
for i in range(5): u = .25+.55*i; box(at_(x+u*c_), z+u*s_, .28*abs(c_)+w*abs(s_), .28*abs(s_)+w*abs(c_), round(.8+.42*i, 2))      # its lower part; the rest lies above the boulders
for x, z, turn, l, w in FLOGS:
    for i in (-1, 0, 1): c_, s_ = cos(radians(turn)), sin(radians(turn)); box(at_(x+i*l/3*c_), z-i*l/3*s_, l/6*c_+w*abs(s_), l/6*abs(s_)+w, round(1.75*w, 2))
for x, z, turn, s, k in FSHROOMS: lamps.append([round(at_(x), 2), round(.5*s+fhill(x, z), 2), round(z, 2), k+1])      # (a fourth number: not a lamp but a mushroom, 1 = blue-green, 2 = violet)
for x, z, turn in FGATES.values():                                                                # beside and behind the two ways out
    c_, s_ = cos(radians(turn)), sin(radians(turn))
    for u, v, p, q in ((-2.75, -1.6, .95, 1.6), (2.75, -1.6, .95, 1.6), (0, -2.6, 2.6, .6)): box(at_(x+u*c_+v*s_), z-u*s_+v*c_, abs(p*c_)+abs(q*s_), abs(p*s_)+abs(q*c_), 8)
for i in range(420):
    x, z = rf.uniform(-FH, FH), rf.uniform(-FH, FH); e_ = fedge(x, z)
    if -1.1 < e_ < .5 and fway(x, z) > 1.3 and all(hypot(x-q[0], z-q[1]) > .75*q[2] for q in FROCKS) and not _log(x, z): add('grass_flowers' if rf.random() < .06 else 'grass_tuft', at_(x), z, rf.uniform(0, 360), rf.uniform(.7, 1.25), 1, round(fhill(x, z), 3))
for i in range(150):                                                                              # and on the hill
    a_, d_ = rf.uniform(0, 2*pi), FHILL[2]*rf.uniform(.2, 1.05); x, z = FHILL[0]+d_*cos(a_), FHILL[1]+d_*sin(a_)
    if all(hypot(x-q[0], z-q[1]) > .75*q[2] for q in FROCKS) and hypot(x-FITEM[0], z-FITEM[1]) > .7 and all(hypot(x-q[0], z-q[1]) > .85 for q in FCHESTS.values()) and fway(x, z) > .9: add('grass_flowers' if rf.random() < .08 else 'grass_tuft', at_(x), z, rf.uniform(0, 360), rf.uniform(.6, 1.15), 1, round(fhill(x, z), 3))
# where its wild toys walk: open, level ground, away from the two ways in
trail4 = [[round(at_(x), 2), round(z, 2)] for x, z in ((i*.8-FH, j*.8-FH) for i in range(61) for j in range(61))
    if fedge(x, z) < -.9 and fhill(x, z) < .02 and all(hypot(x-a, z-b) > 4.5 for a, b, _ in FGATES.values()) and not any(abs(at_(x)-b[0]) < b[2]+.45 and abs(z-b[1]) < b[3]+.45 for b in boxes)]
npcs.append({'name': 'Gregg', 'color': 'gregg', 'size': 1.0, 'face': 0, 'route': [[1040+120*4+.43, -1.55]], 'line': 'Welcome, welcome!', 'home': 'inside', 'y': .55, 'pin': 1})      # the shopkeeper, on a step behind it
npcs.append({'name': 'Tin', 'color': 'tin', 'size': 1.0, 'face': 0, 'route': [[1040+120*5-2.35, -.95]], 'line': "The big clock on the square? Stuck at ten past ten, as long as I can remember. So I set all of mine to match. Avery doesn't mind.", 'home': 'inside', 'y': .48, 'pin': 1})      # he mends clocks
npcs.append({'name': 'Avery', 'pet': 'cannon', 'color': '', 'size': 1.0, 'face': 20, 'up': -.65, 'route': [[1040+120*5+.5, -.3]], 'roam': [1040+120*5+.25, -2.0, 1040+120*5+1.4, .8], 'line': "Pop! (A cork bounces off the ceiling. Avery looks very proud.)", 'home': 'inside'})      # Tin's pet, a Tin Cannon
# ---- the people of Minute City. 'sits' = how high off the ground somebody's feet would be while he sits; nobody else gets that half of the bench ('at' = where he sits on it)
KEPT = [WX+RW+1.0, CS[1]-1.9]; assert any(hypot(b[0]-KEPT[0], b[1]-KEPT[1]) < .02 for b in benches), 'the bench across from the clock repair shop has moved'
npcs += [{'name': 'Basil', 'color': 'green', 'size': 1.0, 'face': 270, 'route': [[round(KEPT[0]-.07, 2), round(KEPT[1]-.45, 2)]], 'line': "I only came for one turnip. That was this morning. It's a very comfortable bench.", 'home': 'town', 'y': .17, 'pin': 1, 'sits': 1},
  {'name': 'Robin', 'color': 'scarf_red', 'size': 1.0, 'face': 90, 'route': [[round(X2+q, 2), 116.6] for q in (-11, 0, 11)], 'line': "Mmf mmf mm! Oh, the scarf. I said, isn't it cozy? Starling, Oriole and I all got one.", 'home': 'town'},
  {'name': 'Starling', 'color': 'scarf_purple', 'size': 1.0, 'face': 180, 'route': [[round(CX-2.05, 2), 72.55]], 'line': "Robin, Oriole and I fold new paper birds every morning. Mine always sits up straight.", 'home': 'town'},
  {'name': 'Oriole', 'color': 'scarf_yellow', 'size': .96, 'face': 180, 'route': [[X2, 93.0]], 'roam': [60.2, 88.5, 76.2, 95.2], 'line': "I'm looking for something to fold. Starling says leaves don't count. They do if you're quick!", 'home': 'town'},
  {'name': 'Barley', 'color': 'blue', 'size': 1.0, 'face': 0, 'route': [[1040+120*7-2.05, -.95]], 'line': "Careful with the pumpkins! It took me all week to stack them. So no, nobody may buy one.", 'home': 'inside', 'y': .48, 'pin': 1},
  {'name': 'Pendle', 'color': 'red', 'size': 1.0, 'face': 20, 'route': [[1040+120*8+.85, -1.05]], 'line': "My lunch break starts at noon. It's been ten past ten for years. I'm very, very hungry.", 'home': 'inside'},
  {'name': 'Thimble', 'color': 'thimble', 'size': 1.0, 'face': 0, 'route': [[1040+120*14+1.70, -1.70]], 'line': "Welcome to Toy Repair!", 'home': 'inside', 'y': .48, 'pin': 1},      # behind the desk of the toy repair shop
  {'name': 'Bodkin', 'color': 'bodkin', 'size': 1.0, 'face': 0, 'route': [[1040+120*14-.85, -.55]], 'line': "This one bumped his head. He's being very brave. Braver than I was.", 'home': 'inside', 'y': .48, 'pin': 1},
  {'name': 'Bobbin', 'color': 'thimble', 'size': 1.0, 'face': 0, 'route': [[1040+120*15+1.70, -1.70]], 'line': "Welcome to Toy Repair!", 'home': 'inside', 'y': .48, 'pin': 1},      # and in the shop on the short cut: Thimble's twin sister and Bodkin's twin brother
  {'name': 'Rivet', 'color': 'bodkin', 'size': 1.0, 'face': 0, 'route': [[1040+120*15-.85, -.55]], 'line': "I sawed up that whole tree by myself. Now everything I own smells of pine.", 'home': 'inside', 'y': .48, 'pin': 1},
  {'name': 'Minnow', 'color': 'blue', 'size': .94, 'face': 90, 'route': [[-6.0, -39.0]], 'line': "Isn't she fast? One day I'll have a whole fleet.", 'home': 'pond', 'y': DOCK[4], 'pin': 1},      # at the end of the dock
  {'name': 'Hickory', 'color': 'green', 'size': 1.0, 'face': 31.5, 'route': [[1040+120*9+.57, -1.10]], 'line': "Somebody up the mountain ordered a scarf. A very, very wide one. I didn't ask.", 'home': 'inside', 'y': .21, 'pin': 1, 'sits': 1},
  {'name': 'Gale', 'color': 'blue', 'size': .95, 'face': 75, 'route': [[1040+120*12-.75, .30]], 'line': 'I make kites! I tested the last one from the balcony. If you see it, tell it to come home.', 'home': 'inside'}]
# Peppercorn paces up and down the path behind Clock Repair, and he owns toys (peppercorn.py): a friendly battle, like the one with Marbles
npcs.append({'name': 'Peppercorn', 'color': 'pepper', 'size': 1.0, 'face': 90, 'route': [[round(x, 2), round(z, 2)] for x, z in PACE], 'line': "Ah... ah... No. It's gone.", 'home': 'town',
  'greet': "Mind the beard, it's mostly pepper. I'm Peppercorn, and I think best on my feet. A friendly battle might help! Ah... ah... No. It's gone.", 'again': "Back for more? Splendid! I've been pacing over my plan. Another friendly battle?",
  'lessons': [{'title': "Let's play!", 'duel': 1}], 'leave': 'Not now',
  'duel': {'species': 'pepper', 'brings': ['dove', 'goose'], 'picks': [[0, 1, 0, 1, 0], [0, 0, 1, 0, 1]], 'ready': "Splendid! Stand well back. I may sneeze.", 'win': "Achoo! Well, bless me, you won! The gold is yours.", 'more': "Beaten again! Back to pacing, then.", 'lose': "Ha! It's the pepper that does it. Mend your toys, and come back for more!", 'run': "Quite right. I felt a big one coming."}})
# Viola leads a band of toys (viola.py). The town asked her to practise somewhere else, so she sits on a bench of her own, a bit south of Peppercorn's path, and looks towards it
VB = (33.0, round(float(lane4(33.0))+3.3, 2)); bench(*VB, 180); patches += [['dirt', VB[0], VB[1]-1.15, 1.75, 1.25, .0175, 0], ['dirt', VB[0]+.1, VB[1]-2.2, 1.0, 1.0, .0182, 0]]
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if hypot((p[0]-VB[0])/1.5, p[1]-VB[1]+.9) > 1.1]
npcs.append({'name': 'Viola', 'color': 'viola', 'size': .97, 'face': 180, 'route': [[round(VB[0]+.45, 2), round(VB[1]-.07, 2)]], 'line': "And a one, and a two...", 'home': 'town', 'y': .17, 'pin': 1, 'sits': 1,
  'greet': "Shh, count the beat with me. One, two, three... I'm Viola! The town said my band was too loud, so we practice out here. Shall we play for you?", 'again': "An encore? My favorite word! The band is warmed up. Ready when you are.",
  'lessons': [{'title': "Let's play!", 'duel': 1}], 'leave': 'Not now',
  'duel': {'species': 'viola', 'brings': ['bear', 'fairy'], 'picks': [[0, 0, 1, 0, 0], [0, 1, 0, 0, 1]], 'ready': "Places, everybody! From the top. And... one!", 'win': "Bravo! You kept perfect time. This gold is from the whole band.", 'more': "Bravo again! You're my best audience. And my loudest.", 'lose': "What a finale! Catch your breath. Then once more, from the top?", 'run': "A short concert, then. We're here every day!"}})
STALL2 = {'x': 1040+120*4, 'z': -.55, 'hx': 2.18, 'hz': .40, 'top': 1.1}      # the counter where the keepsakes are sold (shop.gd, shop.js)
MARKET = {'x': 1040+120*7-2.05, 'z': -.30, 'hx': 1.55, 'hz': .38, 'top': 1.1, 'keeper': 'Barley', 'room': 'Market', 'sells': ['Pepper Spray', 'Birdseed'], 'daily': 1, 'title': 'Market Hall', 'foot': 'A new bundle comes in every day.',
  'hello': "Welcome! Everything on the counter is for sale. Everything else is for looking at. Especially the pumpkins.", 'Birdseed': "Toys can't stay away from it. I can't either. It's very crunchy.",
  'Pepper Spray': "Toys can't stand the smell. Rat soldiers don't mind it. They think it's perfume.",
  'Mystery Crate': "I don't know what's in it either! I only do the nailing.", 'Bundle': "Tied that bow myself. It took me all morning."}      # Barley's counter (shop.gd, market.js): 'sells' = what to use up, 'daily' = also the crate and the bundle of the day
NX = 1040+120*21; NIGHT = {'x': NX+.95, 'z': -.30, 'hx': 1.39, 'hz': .40, 'top': 1.1, 'room': 'NightShop', 'keeper': 'Wick', 'title': 'The Night Light', 'foot': "Open all evening. It's always evening.", 'sells': ['Patch Kit', 'Pepper Spray', 'Birdseed'],
  'hello': "Shh. Welcome to The Night Light! Mind the candles. I dipped every one of them myself.", 'Patch Kit': "For bumps and dents. Keep one by your bed, next to the candle.", 'Birdseed': "Scatter it softly, please. The birds are asleep.",
  'Pepper Spray': "Careful where you squeeze that. Nobody here sleeps through a sneeze."}      # Wick's counter in Lantern Village
COUNTERS = [MARKET, NIGHT]
npcs.append({'name': 'Wick', 'color': 'scarf_yellow', 'size': 1.0, 'face': 0, 'route': [[round(NX+.95, 2), -.95]], 'line': "Forty dips for one candle. I count them like sheep. That's why I never finish fifty.", 'home': 'inside', 'y': .48, 'pin': 1})
TOWNROOMS.insert(-1, room(22, 'RepairShop3', 'repair_inside', 4.4, 3.3, [(1.70, -1.08, 1.53, .40, 1.06), (1.70, -1.76, .65, .28, .48), (-1.30, .05, .88, .38, .9), (-.85, -.57, .45, .20, .48), (-2.42, .30, .21, .21, .55), (-2.72, -2.44, 1.38, .74, .75), (-4.17, -.60, .24, 1.08, 1.9), (3.95, -2.85, .32, .32, .9)],
  [(1.7, 2.45, -.6), (-1.3, 2.4, .05), (-2.6, 2.6, -1.8)], (3.80, 1.30, 270, 1), {'Front': 'RepairShop3'}))      # the same room once more, in Lantern Village's repair shop
npcs += [{'name': 'Purl', 'color': 'thimble', 'size': 1.0, 'face': 0, 'route': [[1040+120*22+1.70, -1.70]], 'line': "Welcome to Toy Repair!", 'home': 'inside', 'y': .48, 'pin': 1},      # Lantern Village's menders: cousins of the other four
  {'name': 'Dowel', 'color': 'bodkin', 'size': 1.0, 'face': 0, 'route': [[1040+120*22-.85, -.55]], 'line': "I wrapped my mallet in wool so it wouldn't wake anybody. Now it bounces.", 'home': 'inside', 'y': .48, 'pin': 1}]
TOWNROOMS.insert(-1, room(23, 'DillHome', 'dill_inside', 3.8, 3.2, [(-2.95, -2.02, .56, 1.10, .7), (-3.25, 2.05, .50, .78, .5), (1.55, -.35, .62, .46, .8), (.62, -.35, .24, .24, .9), (2.52, -2.62, .62, .50, 2.4), (3.46, .95, .30, .72, 1.1), (1.95, 2.95, .78, .22, 1.5), (-.35, -2.95, .62, .24, 2.0)],      # bed, the yetis' straw, table, chair, stove, chest of seeds, the tools by the door, shelf (dill_room.py)
  [(1.55, -.35, 1.25), (-1.6, .6, .2), (2.3, -2.2, 1.9)], None, {'Front': 'DillHome'}))      # Dill's house, in the tree stump
TOWNROOMS.insert(-1, room(24, 'OldHome', 'heather_inside', 4.3, 3.3, [(-3.18, -1.96, .90, 1.12, .7), (-1.92, -2.84, .27, .25, .6), (-.55, -3.10, .80, .22, 2.1), (2.2, -2.90, .98, .42, 3.5), (1.01, -2.92, .24, .24, .4), (1.62, -.52, .46, .44, .95), (2.76, -.52, .46, .44, .95), (3.66, -.70, .30, .30, .7), (-1.95, 1.10, .65, .43, .8), (-2.90, 1.10, .24, .24, .9), (-1.00, 1.10, .24, .24, .9), (3.72, 2.30, .34, .60, .6), (-4.05, 2.72, .25, .15, 1.5)],      # bed, nightstand, stories, hearth, firewood, two armchairs, side table, table, two chairs, the box, the board left over (heather_room.py)
  [(-1.95, 2.3, 1.05), (2.2, 2.5, -.5), (2.2, .8, -2.2)], None, {'Front': 'OldHome'}))      # Heather and Sage's
TOWNROOMS.insert(-1, room(25, 'QuietHome', 'thistle_inside', 3.8, 3.1, [(-2.0, -2.70, .98, .42, 3.5), (-.71, -2.78, .24, .24, .4), (-1.55, -.52, .48, .46, .95), (-3.58, -1.35, .24, .33, 2.3), (1.75, -2.66, .95, .34, .9), (1.55, -1.92, .21, .21, .5), (3.62, 1.95, .20, .82, 1.5), (-3.02, 1.90, .56, 1.10, .7), (1.50, .45, .58, .40, .8), (.62, .45, .24, .24, .9), (1.95, 2.90, .56, .20, .75)],      # hearth, firewood, armchair, clock, bench, stool, brooms, bed, table, chair, slippers (thistle_room.py)
  [(1.5, 2.3, .45), (-1.3, 2.45, -.3), (-2.0, .8, -2.0)], None, {'Front': 'QuietHome'}))      # Thistle's
TOWNROOMS.insert(-1, room(21, 'NightShop', 'nightshop_inside', 3.7, 3.1, [(.95, -.30, 1.39, .40, 1.1), (.95, -.95, .65, .28, .48), (.55, -2.88, 2.18, .23, 2.5), (-2.75, -.95, .46, .46, .8), (-2.55, -1.95, .92, .34, 1.9), (3.05, -1.35, .32, .52, .8)],      # counter, step, shelves, tub of wax, drying rack, little table (night_room.py)
  [(.95, 2.3, .55), (-2.0, 2.4, -.3), (0, 2.6, 1.6)], (3.10, 1.20, 270, 1), {'Front': 'NightShop'}))
# ---- the shop symbols (shop_signs.py): a basket where things to use up are sold, sword and shield where there are things to wear or hold; x = to the right along the front, out = from the middle of the house
def on_front(k, h, x, y, out, s=1): t = math.radians(h[2]); add(k, h[0]+x*cos(t)+out*sin(t), h[1]-x*sin(t)+out*cos(t), h[2], s, 1, y)
on_front('sign_goods', (*MA, 90), 0, 5.50, 3.04, .94)
for s in (-1, 1): on_front('sign_gear', (*SH, 270), s*2.12, 3.675, 2.82, .74)
on_front('sign_goods_arm', NIGHTSHOP, 3.12, 3.02, 2.20)
st_ = (*stall, A['S'].face(-1)); on_front('sign_stall', st_, 0, 0, -.70)      # Pine Block Village's stall sells both
for s in (-1, 1): t = math.radians(st_[2]); box(st_[0]+s*1.3*cos(t)-.70*sin(t), st_[1]-s*1.3*sin(t)-.70*cos(t), .07, .07, 2.6)
# ---- how a game begins: the red one in front of their house, looking down the road; the other two on a bench under the apple tree, on the way into the village
bench(-8.2, -6.7)
START = {'at': [-17.7, -3.1], 'face': 85, 'bench': len(benches)-1}
# The house across from the players' own is Howard's (howard_house.py). It was a brown lodge, and is only swapped here: all trees and grass were planted around that one, and stay where they are.
# Alder, who lived there, is out on the road looking for his toy train. The stone owl stands in the front yard
d, side = SPOTS[2]; W_ = A['W']; lodge = [round(v, 3) for v in W_.at(d, side*(FRONT+SIZE['house_lodge'][1]))]; put['house_lodge'] = [p for p in put['house_lodge'] if p[:2] != lodge]
was = [b for b in boxes if abs(b[0]-lodge[0]) < 2 and 4.6 < b[1] < 12.5 and b[2] > .5]; assert len(was) == 3, was; boxes[:] = [b for b in boxes if b not in was]; hw, fr, bk = SIZE['house_howard']
add('house_howard', *W_.at(d, side*(FRONT+fr)), W_.face(side)); W_.box(d, side*(FRONT+fr+(bk-fr+.62)/2), hw, (fr-.62+bk)/2, 6); next(q for q in houses if q[0] == 'W' and q[3] == 'house_lodge')[3] = 'house_howard'
next(n for n in npcs if n['name'] == 'Alder').update(home='', route=[[-21.6, 1.05], [-10.5, 1.05]])
OWL = (-15.35, 3.25); add('owl_statue', *OWL, 180); box(*OWL, .40, .40, 1.85); LUG = (-19.73, 5.26); box(*LUG, .66, .36, 1.2)      # the owl, and his luggage below the window on the other side (howard_house.py)
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if hypot(p[0]-OWL[0], p[1]-OWL[1]) > .5 and not (abs(p[0]-LUG[0]) < .9 and abs(p[1]-LUG[1]) < .55)]
# Howard's room (homes.py), added last so that the seats before it keep their numbers
TOWNROOMS.insert(-1, room(16, 'Howard', 'howard_inside', 4.3, 3.4, [(-1.60, -3.0, 1.03, .33, .85), (-1.90, -2.22, .21, .21, .5), (-.05, -2.85, .30, .30, 1.1), (2.2, -3.0, .98, .42, 3.5), (.88, -2.95, .24, .24, .4),      # desk, stool, globe, hearth, firewood
  (-4.05, -1.30, .24, .86, 2.2), (-3.62, 2.20, .56, 1.10, .6), (3.80, 2.20, .42, .60, .9)], [(-.3, 2.6, -.1), (2.2, .75, -2.4)], (3.80, -.35, 270, 1), {'Front': 'Howard'}))      # bookcase, bed, trunk
# ---- a small garden where the west road ends, just past the players' house and Howard's: a bench among flowering bushes, looking back down the road, with a golden oak behind it and a chest behind the oak
GX, GT, GC_ = -25.7, -27.55, (-28.45, 0)                   # the bench, the tree, the chest
put['bench'].append([GX, 0, 90, 1, 1]); box(GX, 0, .25, .95, .45); box(GX-.21, 0, .06, .95, 1.0); benches.append([GX, 0, 90]); add('tree_oak', GT, 0, 70, .92); box(GT, 0, .27, .27, 5)
garden_ = [('bush_flower', -25.55, 1.75, .62), ('bush_flower', -25.55, -1.75, .62), ('bush_berry', -26.55, 2.55, .66), ('bush_berry', -26.55, -2.55, .66), ('bush_flower', -24.55, 2.75, .50), ('bush_berry', -27.25, 1.75, .60), ('bush_berry', -27.25, -1.75, .60),
  ('bush_berry', -28.0, .98, .86), ('bush_berry', -28.0, -.98, .86), ('bush_flower', -28.95, 1.12, .74), ('bush_flower', -28.95, -1.12, .74)]      # these four close the gaps beside the trunk: you only see the chest once you are behind it, with its narrow end towards the tree
chests.append({'id': 'Garden', 'home': '', 'x': GC_[0], 'z': GC_[1], 'y': 0, 'rot': 0, 'holds': [], 'gold': 5}); rg = random.Random(12)
for k_ in ('grass_tuft', 'grass_flowers'): put[k_] = [p for p in put[k_] if not (-26.3 < p[0] < -24.9 and abs(p[1]) < 1.2) and hypot(p[0]-GC_[0], p[1]-GC_[1]) > .8 and hypot(p[0]-GT, p[1]) > .5]
add('streetlight', -24.45, -2.75, 60); box(-24.45, -2.75, .3, .3, 5); lamps.append([-24.45, 3.64, -2.75])
for q in ring[:ring_own]:                                   # the nearest firs of the wood step back, so that there is room behind the chest, for the camera as well
    if -33.5 < q[0] < -30 and abs(q[1]) < 4.9: b_ = next(b for b in boxes if hypot(b[0]-q[0], b[1]-q[1]) < .05); q[0] = b_[0] = round(-37.9+abs(q[1])*.15, 2)
for k_, x, z, s in garden_: add(k_, x, z, rg.uniform(0, 360), s); box(x, z, .78*s, .70*s, 1.4)
box(*GC_, .47, .30, .62)
for i in range(26):                                         # flowers in the grass between them
    a, r_ = rg.uniform(0, 2*pi), rg.uniform(1.5, 3.9); x, z = -26.4+r_*cos(a), r_*sin(a)
    if (x < -24.2 and abs(z) > 1.2 or x < -26.6) and not any(abs(x-b[0]) < b[2]+.12 and abs(z-b[1]) < b[3]+.12 for b in boxes): add('grass_flowers', x, z, rg.uniform(0, 360), rg.uniform(.9, 1.3))
exec(open(r'C:\BlenderAndAI\tools\build_scripts\hideout_plan.py', encoding='utf8').read().split('\nROADOUT = ')[0]); TOWNROOMS[-1:-1] = hut_rooms()      # inside the rat soldiers' cabin
# 'ways' = its doors, and the 'in' of the house door each of them belongs to; 'tune' = the music in there; 'sides': 8 = its corners are walls as well
ROOMS = [{**IN, 'tune': 'station', 'model': 'station_inside', 'ways': {'Front': 'Front', 'Back': 'Back'}}, {**HM, 'tune': 'station', 'model': 'house_inside', 'ways': {'Front': 'Home'}}, *HOMES, *TOWNROOMS]

# ---- battle screens: small stages far from everything, made of the same pieces, and the only thing drawn during a battle.
# 'from' = used for battles that start east of this x (the last one that fits). Middle of the fight = 0, 0. The cameras stand at (0, +4) and,
# on an upright phone, (-5.5, +4.4), so nothing may stand near them: scenery goes behind (z < -2.4) and to the right (x > 5).
# floor: [material, x, z, half x, half z, height, metres per texture tile (0 = one picture)]
def scene(name, start, floor, build):
    global put; keep, put = put, {}; build(random.Random(3)); arenas.append({'name': name, 'from': start, 'floor': floor, 'put': put}); put = keep
def tufts(rnd, n, zs):
    for _ in range(n): add('grass_flowers' if rnd.random() < .2 else 'grass_tuft', rnd.uniform(-8, 9), rnd.uniform(*zs), rnd.uniform(0, 360), rnd.uniform(.7, 1.2))
def at_village(rnd):
    for i in range(11): add('fence', -10+i*2, -2.7, 0)
    add('fence_post', 12, -2.7, 0); add('house_cottage', -4.6, -9.6, 0); add('house_round', 4.2, -10.4, 0); add('house_lodge', 14.5, -8.5, 320); add('streetlight', 1.0, -3.4, 0)
    for x, z, s in ((-.4, -9, 1.0), (9, -6.5, 1.05), (-10.5, -8, 1.1)): add('tree_apple', x, z, rnd.uniform(0, 360), s)
    for x in (-3.4, -1.7, 3.2, 5): add('bush_flower' if x < 0 else 'bush_berry', x, -3.5, rnd.uniform(0, 360), .5)
    tufts(rnd, 34, (-3.1, -2.4))
def at_path(rnd):
    for x, z, s in ((-9, -5.5, 1.2), (-6.4, -7.4, 1.35), (-4.2, -5.2, 1.0), (-2.2, -8, 1.3), (.6, -6, 1.05), (3.2, -7.6, 1.35), (5.3, -5, 1.1), (7.6, -6.8, 1.25), (9, -3, 1.1), (11.5, -5.4, 1.35), (10.8, 0, 1.2)): add('tree_fir', x, z, rnd.uniform(0, 360), s)
    for x, z in ((-2.4, -3.7), (2.6, -3.9), (6.9, -2.6)): add('bush_berry', x, z, rnd.uniform(0, 360), .55)
    tufts(rnd, 44, (-4.6, -1.9))
def at_station(rnd):
    add('house_station', -.5, -8.4, 0); [add('wall_lamp', -.5+q*1.08, -5.85, 0, y=2.02) for q in (-1, 1)]; add('streetlight', -6.6, -3.6, 0); add('streetlight', 5.6, -3.6, 0); add('bench', 2.9, -4.3, 0)
    for i in range(10): add('kerb', -10+i*2, -2.75, 0)
    for x, z, s in ((-9.5, -8, 1.3), (-12, -5, 1.2), (8.2, -8.5, 1.3), (10.5, -6, 1.2), (12, -2.5, 1.3)): add('tree_fir', x, z, rnd.uniform(0, 360), s)
    for x in (-4.3, 5.0): add('bush_flower', x, -5.0, rnd.uniform(0, 360), .5)
    tufts(rnd, 26, (-3.6, -2.95))
def at_forest(rnd):                                        # the dark forest behind Clock Repair
    for i in range(13): add('tree_fir', -10.5+i*1.75+rnd.uniform(-.3, .3), -4.9-(i % 2)*1.5, rnd.uniform(0, 360), rnd.uniform(1.15, 1.6))
    for x, z in ((8.6, -2.6), (10.2, -.6), (11.2, 1.6), (-10.4, -2.4)): add('tree_fir', x, z, rnd.uniform(0, 360), 1.3)
    for x, z, s, k in ((-3.6, -3.6, 1.2, 'rock_round'), (-4.9, -3.2, .6, 'rock_tall'), (4.7, -3.7, 1.35, 'rock_tall'), (.6, -4.0, .7, 'rock_round')): add(k, x, z, rnd.uniform(0, 360), s)
    add('tree_oak', -6.0, -4.6, 40, 1.0); add('tree_dead', 4.1, -3.6, 200, .95)
    for x, z, s, k in ((-2.35, -2.75, 1.5, 'teal'), (1.75, -3.1, 1.7, 'violet'), (6.0, -2.7, 1.6, 'teal')): add('glow_shroom_'+k, x, z, rnd.uniform(0, 360), s)
    tufts(rnd, 40, (-4.4, -1.9))
arenas = []; TURF = ['turf', 0, 0, 80, 80, 0, 2.3]
scene('village', -999, [TURF, ['cobble', 0, 0, 60, 2.1, .02, 2.1]], at_village)
scene('path', END, [TURF, ['dirt', -4.6, .1, 3.9, 2.7, .012, 0], ['dirt', 4.7, -.1, 3.9, 2.7, .015, 0], ['dirt', 0, 0, 3.8, 2.9, .018, 0]], at_path)
scene('station', FX, [TURF, ['cobble', 0, 14.7, 30, 17.4, .02, 2.1]], at_station)
scene('forest', FO-60, [TURF, ['dirt', -4.6, .1, 3.9, 2.7, .012, 0], ['dirt', 4.7, -.1, 3.9, 2.7, .015, 0], ['dirt', 0, 0, 3.8, 2.9, .018, 0]], at_forest)
arenas[-1]['glow'] = [[-2.35, .95, -2.2, 1], [1.75, 1.0, -2.5, 2]]      # light from its mushrooms: x, height, z, colour as in lamps
def at_pass(rnd):                                          # the snowy road up the mountain pass
    add('snow_stage', 0, 0)
    for x, z, s in ((-9.5, -5.0, 1.2), (-7.2, -6.6, 1.3), (-5.0, -5.4, 1.0), (-1.4, -7.0, 1.25), (2.2, -6.2, 1.1), (6.6, -6.8, 1.3), (8.8, -4.6, 1.1), (11.0, -5.6, 1.3), (-11.4, -2.2, 1.1), (10.9, -.4, 1.15)): add('tree_snow', x, z, rnd.uniform(0, 360), s)
    for x, z, s in ((-3.4, -4.6, 1.3), (-2.2, -4.1, .6), (4.4, -4.9, 1.6), (5.8, -4.2, .7), (.4, -4.8, .8), (8.2, -2.7, .9)): add('rock_snow', x, z, rnd.uniform(0, 360), s)
scene('pass', 1e6, [], at_pass)                         # (chosen by name, not by how far along you are)
def at_taiga(rnd):                                         # the wood around Lantern Village, in the light of one of its lanterns
    for x, z, s, k in ((-9.6, -5.4, 1.1, 'fir'), (-7.0, -7.4, 1.2, 'fir'), (-4.9, -5.2, 1.1, 'birch'), (-2.0, -8.4, 1.25, 'fir'), (.9, -6.6, .95, 'poplar'), (3.6, -8.2, 1.3, 'fir'), (5.4, -5.0, 1.05, 'birch'), (8.2, -6.6, 1.2, 'fir'), (11.3, -4.8, 1.2, 'fir'), (10.4, -.6, .9, 'birch')): add('tree_'+k, x, z, rnd.uniform(0, 360), s)
    add('way_lantern', -1.5, -3.9, 20); add('rock_round', 2.9, -3.9, 40, 1.0); add('bush_berry', 7.2, -2.9, 80, .6); add('fence_rail', 12.0, -3.4, 0); tufts(rnd, 44, (-4.6, -1.9))
scene('taiga', 2e6, [TURF, ['dirt', -4.6, .1, 3.9, 2.7, .012, 0], ['dirt', 4.7, -.1, 3.9, 2.7, .015, 0], ['dirt', 0, 0, 3.8, 2.9, .018, 0]], at_taiga)      # (by name, like the pass)
arenas[-1]['glow'] = [[-1.3, 2.5, -3.2, 3], [2.5, 2.9, 1.8, 3]]
scene('hut', HX_['HutHall']-60, [], hut_stage_)          # inside the rat soldiers' cabin (the last of the rooms)
arenas[-1]['glow'] = [[-2.1, 1.75, -2.5, 3], [3.4, 1.9, -2.2, 3], [0, 2.6, 1.5, 3]]      # 3 = lantern light
# doors, seen from the house: wall = the door's face, front = edge of the doorstep, top / hw = its height and half width, stand = where E works
DOOR = {'house_cottage': (2.325, 3.075, .2, .9, 3.0), 'house_player': (2.325, 3.075, .2, .9, 3.0), 'house_howard': (2.325, 3.075, .2, .9, 3.0), 'house_lodge': (2.725, 4.15, .25, .95, 3.9), 'house_round': (2.45, 3.725, .2, .75, 3.6), 'house_station': (2.67, 3.33, .15, 1.0, 3.3)}
doors = [{'house': k, 'at': p[:2], 'rot': p[2], **dict(zip(('wall', 'front', 'top', 'hw', 'stand'), v))} for k, v in DOOR.items() for p in put[k]]
for d in doors:
    if d['at'] == list(HOME): d['in'] = 'Home'
    if d['house'] == 'house_player': d['in'] = 'Ours'
    if d['house'] == 'house_howard': d['in'] = 'Howard'
    if d['at'] == list(LO): d['in'] = 'Hickory'
    for who, (d_, side), h in zip(('Pip', 'Maple', 'Figgy'), SPOTS, PLAN['E']):
        if hypot(d['at'][0]-A['E'].at(d_, side*(FRONT+SIZE[h][1]))[0], d['at'][1]-A['E'].at(d_, side*(FRONT+SIZE[h][1]))[1]) < .1: d['in'] = who
# the station has a room of its own ('in' = which of its doors this one leads to; all other doors are locked), and a door at the back, on the platform
doors[-1]['in'] = 'Front'; doors.append({'house': 'house_station', 'at': list(ST), 'rot': 90, 'wall': 2.315, 'front': 9, 'top': PLAT['top'], 'hw': 0, 'stand': 3.15, 'leaf': 'StationRearDoor', 'behind': 1, 'in': 'Back'})
doors += [{'house': 'house_tower', 'at': [TX, TZ], 'rot': 180, 'wall': 3.325, 'front': 4.5, 'top': .2, 'hw': .9, 'stand': 4.3, 'leaf': 'TowerDoor', 'in': 'Tower'},
  {'house': 'house_post', 'at': list(PO), 'rot': 270, 'wall': 3.225, 'front': 4.2, 'top': .2, 'hw': 1.0, 'stand': 4.0, 'leaf': 'PostDoor', 'in': 'PostOffice'},
  {'house': 'house_shop', 'at': list(SH), 'rot': 270, 'wall': 2.725, 'front': 3.9, 'top': .2, 'hw': 1.0, 'stand': 3.75, 'leaf': 'ShopDoor', 'in': 'Shop'},
  {'house': 'house_clock', 'at': [round(CX, 2), CZ], 'rot': 180, 'wall': 2.575, 'front': 3.95, 'top': .2, 'hw': .9, 'stand': 3.7, 'leaf': 'ClockDoor', 'in': 'ClockTower'},
  {'house': 'house_market', 'at': list(MA), 'rot': 90, 'wall': 2.425, 'front': 3.6, 'top': .2, 'hw': 1.0, 'stand': 3.45, 'leaf': 'MarketDoor', 'in': 'Market'},
  {'house': 'house_mender', 'at': list(CS), 'rot': 90, 'wall': 2.525, 'front': 3.7, 'top': .2, 'hw': 1.0, 'stand': 3.55, 'leaf': 'RepairsDoor', 'in': 'ClockShop'},
  {'house': 'house_mender', 'at': list(CS), 'rot': 270, 'wall': 2.525, 'front': 3.7, 'top': .2, 'hw': 1.0, 'stand': 3.55, 'leaf': 'RepairsRearDoor', 'behind': 1, 'in': 'ClockShopBack', 'to': 'ClockShop'},
  # no doors: you walk into the dark forest, and come out of it somewhere else. trip = how near its edge you are taken in
  *({'gate': 1, 'house': '', 'at': [x, z], 'y': y, 'rot': rot, 'wall': 0, 'front': 0, 'top': 0, 'hw': 0, 'stand': 0, 'trip': .65, 'off': 1.7, 'in': way, 'to': 'DarkForest'} for x, z, y, rot, way in ((TX_, TZ_, 0, 90, 'ForestIn'), (UX, LZ, LH, 180, 'ForestOut')))]      # locked: no room inside yet
doors += [{'house': 'house_brass', 'at': list(CABIN), 'y': PY, 'rot': 0, 'wall': 2.15, 'front': 2.15, 'top': 0, 'hw': 0, 'stand': 2.95, 'leaf': 'BrassDoor'}]      # Brass's cabin, locked
doors += [{'house': 'house_forest', 'at': list(COTTAGE[:2]), 'rot': COTTAGE[2], 'wall': 2.515, 'front': 2.515, 'top': 0, 'hw': 0, 'stand': 4.0, 'leaf': 'ForestDoor'}]      # the cottage by the stream, locked
doors += [{'house': k, 'at': list(at[:2]), 'rot': at[2], 'wall': w, 'front': w, 'top': 0, 'hw': 0, 'stand': s, 'leaf': l, **({'in': 'QuietHome'} if l == 'Forest2Door' else {})} for k, at, w, s, l in (('house_log', LOGHOUSE, 2.455, 3.6, 'LogDoor'), ('house_log2', LOG2, 2.455, 3.6, 'Log2Door'), ('house_forest2', FOREST2, 2.455, 3.9, 'Forest2Door'))]      # and the others round the lantern
doors.append({'house': 'house_lodge', 'at': list(OLDHOME[:2]), 'rot': OLDHOME[2], **dict(zip(('wall', 'front', 'top', 'hw', 'stand'), DOOR['house_lodge'])), 'in': 'OldHome'})      # Heather and Sage's brown house
doors += [{'house': 'house_nightshop', 'at': list(NIGHTSHOP[:2]), 'rot': NIGHTSHOP[2], 'wall': 2.475, 'front': 3.5, 'top': .2, 'hw': 1.05, 'stand': 3.3, 'leaf': 'NightDoor', 'in': 'NightShop'}]      # The Night Light
doors += [{'house': 'ship_hut', 'at': list(HUT[:2]), 'y': HIDE, 'rot': HUT[2], 'wall': 1.245, 'front': 1.245, 'top': 0, 'hw': 0, 'stand': 2.1, 'leaf': 'HutDoor', 'in': 'HutHall'}]      # the rat soldiers' cabin (shut until the two in front of it are gone: hideout.gd)
doors += [{'house': 'house_stump', 'at': list(STUMP[:2]), 'rot': STUMP[2], 'wall': 3.015, 'front': 3.015, 'top': 0, 'hw': 0, 'stand': 3.85, 'leaf': 'StumpDoor', 'in': 'DillHome'}]      # Dill's house
doors += [{'house': 'house_mendshop', 'at': list(MENDSHOP[:2]), 'rot': MENDSHOP[2], 'wall': 2.465, 'front': 3.55, 'top': .2, 'hw': 1.15, 'stand': 3.35, 'leaf': 'MendDoor', 'in': 'RepairShop3'}]      # Lantern Village's repair shop
doors += [{'house': 'house_repair', 'at': list(at), 'rot': 180, 'wall': 3.125, 'front': 4.4, 'top': .2, 'hw': 1.3, 'stand': 4.2, 'leaf': 'RepairShopDoor', 'in': way} for at, way in ((REPAIR, 'RepairShop'), (SHOP2, 'RepairShop2'))]
doors += [{'house': 'house_pair%d' % k, 'at': [*beside(x, z, rot, s_)], 'rot': rot, 'wall': 2.625, 'front': 3.8, 'top': .2, 'hw': 1.0, 'stand': 3.65, 'leaf': 'Pair%d%sDoor' % (k, w_), 'side': s_} for k, x, z, rot, _n, xd in PAIRS for w_, s_ in zip(('Left', 'Right'), xd)]+[{'house': 'house_tall', 'at': [*beside(x, z, rot, 1.25)], 'rot': rot, 'wall': 2.225, 'front': 3.4, 'top': .2, 'hw': 1.05, 'stand': 3.3, 'leaf': 'TallDoor', 'side': 1.25, **({'in': 'Nine1'} if n_ == 9 else {})} for x, z, rot, n_ in TALLS]      # side = how far from the middle of the house; all locked but number 9

# how strong wild toys are on each path (lowest and highest level; the same order as PATHS in game_state.gd). The rat soldiers have set levels, too ('levels' in ORDERS); Marbles goes by the player's
LEVELS = [[1, 3], [3, 6], [3, 6], [4, 8], [4, 7], [6, 8], [7, 9], [7, 9], [8, 10]]
# Tin's errand (errand.gd, errand.js; how far it is: Game.errand): 0 = not asked yet, 1 = off to Brass, up in the mountains, 2 = on the way back with his note, 3 = the clock stands again and the back door is free
# the toy repair shop (menders.py, repairs.gd, repairs.js): who is behind the desk, who does the hammering, and what they say
REPAIRS = {'none': "No toys yet? Come back when you have some. We'll keep the glue warm.", 'fine': "I've looked them all over. Not a scratch!",
  'one': "One of your toys needs mending. Shall we?", 'many': "%d of your toys need mending. Shall we?", 'yes': 'Yes, please!', 'no': 'Not now', 'later': "We're always here. Ring twice for glue.",
  'tap': "Tap, tap, tap...", 'toast': 'All your toys are mended', 'shops': [
  {'id': 52, 'room': 'RepairShop', 'desk': 'Thimble', 'bench': 'Bodkin', 'done': "There! Every one as good as new. Bodkin even kissed the bear better.",
   'hello': ["Welcome to Toy Repair! I'm Thimble, and that's Bodkin at the table.", "Toys don't get better by themselves. So bring them to us! We mend them all, and it doesn't cost a thing."]},
  {'id': 54, 'room': 'RepairShop2', 'desk': 'Bobbin', 'bench': 'Rivet', 'done': "There! Every one as good as new. Rivet says the bear was very brave.",
   'hello': ["Welcome to Toy Repair! No, I'm not Thimble. I'm Bobbin, her twin sister. That's Rivet at the table. He's a twin, too.", "A tree fell on our road, and nobody came for ages! Rivet has just sawn it up. Trees are easy. Bears are hard.", "We mend all your toys here, just like in the city. And it doesn't cost a thing."]}]}
REPAIRS['shops'].append({'id': 82, 'room': 'RepairShop3', 'desk': 'Purl', 'bench': 'Dowel', 'done': "There! Every one as good as new. Dowel even tucked them in.", 'tap': "Tip, tip, tip...",
  'hello': ["Welcome to Toy Repair! Not so loud, please. The bears are napping.", "No, I'm not Thimble. I'm not Bobbin, either. I'm Purl, their cousin, and that's Dowel. At family parties we all wear name tags.", "We mend all your toys here. Even the loud ones. And it doesn't cost a thing."]})
# Bertram, who taught the two in Minute City (bertram.gd): he sits at the station until you get to the city for the first time, and mends toys there as far as 'share' goes; then he moves to Toy Repair.
# spots = [x, z, which way] at the station and in the city; been = older saves that know one of these have been to the city
BERT = {'name': 'Bertram', 'id': 79, 'met': 80, 'share': .75, 'city': [42, 99, 72, 134], 'been': [52, 53, 54, 66], 'spots': {'Bertram': [[84.15, 7.13, 180], [2723.73, .85, 270]], 'Toot': [[83.42, 6.12, 180], [2723.45, -.15, 285]]},
  'there': ["There you are! The station got too quiet for me. So Toot and I came to look in on my pupils.", "Thimble and Bodkin learned everything at that table. Well, Bodkin learned it under the table. That's where his screws had rolled.",
    "They don't need my help any more. Ask Thimble, and she'll mend your toys all the way. I'm only here to nod."],
  'pupils': ["On his first day, Bodkin glued himself to a chair. He sat there until Thursday. Very patient boy.", "Thimble never forgets a stitch. I taught her that. Or did she teach me? Ask her, she'll know.",
    "See how gently they hold that little one? That's the first lesson. Glue is the second."]}
at_ = lambda q: any(abs(b[0]-q[0]) < 1.0 and abs(b[1]-q[1]) < 1.0 for b in benches); assert all(at_(q) for q in BERT['spots']['Bertram']), "Bertram's bench has moved"
npcs += [{'name': 'Bertram', 'color': 'bertram', 'size': 1.0, 'face': 180, 'route': [BERT['spots']['Bertram'][0][:2]], 'line': "Let me have a look at your toys.", 'home': 'station', 'y': .17, 'pin': 1, 'sits': 1},
  {'name': 'Toot', 'pet': 'fairy', 'color': '', 'size': .9, 'face': 180, 'up': -.45, 'route': [BERT['spots']['Toot'][0][:2]], 'line': "Toooot...? (Toot looks you over from head to toe. Are you all right? Are you really all right?)", 'home': 'station', 'worries': 1}]
REPAIRS['shops'].append({'id': 81, 'room': '', 'desk': 'Bertram', 'bench': 'Toot', 'share': BERT['share'],
  'none': "No toys yet? Then you can't have any broken ones. Clever!", 'fine': "That's as good as I can get them out here. Good enough for a fight, if you ask me!",
  'one': "One of your toys could use a hand. Shall I?", 'many': "%d of your toys could use a hand. Shall I?", 'later': "We're not going anywhere. I only just got comfortable.",
  'tap': "Toot-toot-toot!", 'toast': 'Your toys are patched up', 'done': "There. Not as good as new, but good enough. Toot would like you to be careful.",
  'hello': ["Hello there! I'm Bertram. I've been mending toys since my beard was brown. And this is Toot, my nurse.", "The rat soldiers down that road are a rough bunch. So whenever your toys get hurt, bring them to me. It doesn't cost a thing.",
    "All I have is what fits in my apron, so I can't make them as good as new. Toy Repair in Minute City can. But I can get them back on their feet!"]})
ERRAND = {'id': 50, 'from': 'Tin', 'to': 'Brass', 'guards': ['Rook', 'Bastion'],
  'bar': {'at': [round(PE+.6, 2), ZB], 'rot': 270, 's': .86, 'half': 2.5, 'near': 6.5}, 'fire': [FIRE[0], PY, FIRE[1]],
  'clock': {'x': 1640, 'door': 'ClockShopBack', 'down': [-.1, -2.50, 1.5, .38, .56], 'up': [-.50, -.32, .38, .29, 2.8]},
  'stuck': "Careful! Please don't push him. One more bump and he may never tick again.",
  'squeeze': "You squeeze past the fallen clock.",
  'ask': ["Oh, hello. Mind your step at the back. My grandfather clock fell over, right across the door. Cracked his poor face, too.",
    "I can't lift him by myself. And I won't let just anyone try. He's old, and he's all I have from my grandfather. Well, he IS my grandfather's clock.",
    "But there's somebody whose word I trust. Brass. He mends clocks too, up in the mountains. He keeps to himself."],
  'again': "Have you thought about it? The clock is still lying there. He's very patient.",
  'please': "Would you go on a short \"Quest\" for me? Find Brass, and tell him what happened.",
  'yes': "I'll go!", 'no': "Not now", 'later': "No hurry. He isn't going anywhere.",
  'got': "Tin's quest: find Brass, up the Mountain Pass",
  'go': ["You will? Oh, thank you! Go over the clock bridge and between the two castle towers. Tell the guards I sent you.",
    "Follow the road up the mountain and over the little wooden bridge. Brass lives at the very top. Watch out for wild toys. And don't mind Brass if he doesn't say much."],
  'where': "Brass lives up the Mountain Pass. Over the clock bridge, between the two towers, then up the road and across the wooden bridge. Look for his fire at the top.",
  'open': "Halt! Nobody goes up the... Tin sent you? To Brass? That's different. Mind the wild toys. Up you go!",
  'guard': ["Brass? Follow the road all the way up, past the frozen pond and over the wooden bridge. If he says nothing, that's just how he says hello.", "In all these years Brass has said four words to me. One of them was \"no.\""],
  'hush': "...", 'well': "... You're still here. Go on, then. What is it?",
  'tell': [["Tin sent me.", "Tin. Hm. What did he drop this time?"], ["His clock fell over.", "The grandfather clock? ... Is his face all right?"], ["It's cracked.", "... And he can't lift him alone. And he won't ask just anyone. That's Tin."]],
  'leave': "Never mind",
  'note': ["... I built the case of that clock. Tin's grandfather did the works. We were very young.",
    "You walked all the way up here, past all those toys, for somebody else's clock. Hm. You'll do.",
    "Here. Give Tin this note. It says you have careful hands. Two can lift him. Slowly. And bend your knees."],
  'noted': "You got Brass's note! Bring it to Tin.",
  'after': "... Still here? The logs are for sitting. Tin is waiting for that note, though.",
  'read': ["A note from Brass? He wrote... one, two... NINE words! He must really like you.", "\"Careful hands. Let them help. Bend your knees. Brass.\" Well! Then let's lift him. You take the bottom. Ready?"],
  'lift': "One... two... UP!",
  'up': ["There he stands! Look at him. His face is still cracked, but that can wait. Clocks are good at waiting.", "Thank you. The back door is free now. It only leads to my yard, and to the woods. They're dark, so keep your toys close."],
  'free': "The clock stands again! Tin's back door is open.",
  'done': "He's still cracked, but he's standing. Go through the back whenever you like. Avery says thank you, too. I think that was a thank you.",
  'told': "He's standing again? ... Hm. Good. ... Good.",
  # a rat soldier on that road: first he lets nobody up, then, when you have Brass's note, nobody down (his two turns). lines = where you are stopped, near = where he comes out of the trees again,
  # flee = his way into them, toys = no wild toys before that x, rest = by the fire, where you wake up if you lose with the note in your pocket
  'rat': {'at': [164.5, 71.3], 'lines': [163.3, 165.7], 'near': 174.5, 'flee': [[166.6, 75.0], [167.6, 79.5], [167.8, 83.6]], 'toys': 173.0, 'rest': [186.6, 50.6],
    'levels': [6, 7], 'brings': ['windup_rat', 'cannon'], 'picks': [[0, 0, 0, 1, 1], [0, 0, 0, 1, 0]],
    'first': [["Halt! I have orders. \"Guard the mountain road. Nobody goes up.\"", "It doesn't say who they're from. That's how you know they're important.", "And orders are orders. En garde!"],
      ["There you are! I've been waiting in those trees all this time.", "This isn't about orders. This one's for me. I want a rematch!", "Nobody goes back to town until I get it. En garde!"]],
    'again': ["My orders haven't changed. Nobody goes up. En garde!", "You still owe me a rematch! En garde!"],
    'lost': ["My orders don't say what to do if I lose! Retreat!", "Fine! You're just better! Don't tell the others!"],
    'open': ["The road up the mountain is open!", "The way back to town is open!"], 'hide': "No time to talk! I'm retreating!", 'woke': "You wake up by Brass's fire, good as new."}}
# the quests you have said yes to (quests.gd, quests.js; which step it is comes from the story itself). {} = a number or a name
QUESTS = [{'id': 'boat', 'name': "Minnow's Stuck Boat", 'from': 'Minnow', 'steps': ["Hop over the stepping stones by the pond's south shore and push the boat out of the reeds.", "The boat is free. Talk to Minnow on the dock."], 'done': "Minnow's boat is back at the dock."},
  {'id': 'yam', 'name': "A Friend for Wheat", 'from': 'Dill', 'steps': ["Dill needs a yeti for the farm in Lantern Village. Beat yetis in the wood around the village or on the snowy mountain road until one leaves its blueprint.", "You have a yeti blueprint. Build a Plush Yeti at the workbench.", "Bring Dill a yeti that is not in your party."], 'done': "Yam lives on Dill's farm now, and follows Wheat everywhere."},
  {'id': 'letter', 'name': "The Rat Soldiers' Letter", 'from': 'Post', 'steps': ["Bring the letter to the two rat soldiers on Station Lane South.", "The letter is delivered. Tell Post at the station."], 'done': "You brought the rat soldiers their orders."},
  {'id': 'parcel', 'name': "Post's Missing Parcel", 'from': 'Post', 'steps': ["Beat the rat soldiers on Station Lane South, one at a time. {} of 3 beaten.", "The rat soldiers left the parcel behind. Pick it up at the end of Station Lane South.", "Bring the parcel to Post at the station."], 'done': "Post has his parcel back, and you have the Roller Skates."},
  {'id': 'rounds', 'name': "Post's Rounds", 'from': 'Post', 'steps': ["Bring today's letter to {}."], 'done': ''},
  {'id': 'clock', 'name': "Tin's Fallen Clock", 'from': 'Tin', 'steps': ["Find Brass at the very top of the Mountain Pass. Go over the clock bridge and between the two castle towers.", "Bring Brass's note to Tin at Clock Repair."], 'done': "The grandfather clock stands again, and Tin's back door is free."},
  {'id': 'rats', 'name': "Rats Who Want to Fly", 'from': 'Howard', 'steps': ["Howard saw rat soldiers heading up the mountain, mumbling about flying. The castle guards don't let just anyone up there. See if somebody in Minute City needs something from the mountain.",
    "Howard saw rat soldiers heading up the mountain, mumbling about flying. Go up the Mountain Pass and find out what they're up to.",
    "The rat soldiers' hideout is open. The boss sees nobody without the two airship pages. Look in the other rooms.", "You have both pages. Go and see the boss.", "The boss is beaten, and his corner is full of secret parts. Follow the yellow arrows and take them!",
    "Put the pages and the parts together at the secret workbench outside, by the yellow footprints.", "The Mini-Zeppelin flies! Howard has something to tell you, up at the hideout."], 'done': "The rat soldiers are gone, and you have the Mini-Zeppelin."}]
# Howard away from the gates (tips.gd, tips.js): at the house he welcomes a new player; at the shops he calls out once. Everything he says about prices and shops has to stay in step with the shops
def howard(x, z, face, greet, tips, lessons): npcs.append({'name': 'Howard', 'color': 'guide', 'size': 1.0, 'face': face, 'route': [[x, z]], 'home': 'path', 'up': .17, 'line': 'Hello again!', 'greet': greet, 'tips': tips, 'lessons': [dict(zip(('id', 'title', 'text', 'touch'), l)) for l in lessons]})
howard(-15.9, -2.75, 270, "Off you go! Unless you'd like to hear something again?", {'welcome': True}, [
  (63, 'This Place', "Welcome to Pine Block Village! I'm Howard. The trees are real enough, but everything that was ever made around here is a toy. Even the station. Even you and me!"),
  (64, 'Toy Friends', "Wild toys roam the roads outside: wood, tin, paper, plush and glass. Some will want a battle. Win, and you can build toy friends of your own, who travel and battle at your side."),
  (65, 'What to Do', "So go and explore! Talk to everyone, try every door, and peek behind things. The more toy friends you collect, the further you'll get. When you're ready to leave the village, take the east road. I'll be there!")])
howard(77.7, 61.9, 180, "Don't ask which way I came. What would you like to know?", {'call': "Welcome to Minute City! In case you haven't been to any shops yet, come and ask me."}, [
  (59, 'Shops', "In case you haven't been to any yet: walk up to a counter and press E. The market stall in Pine Block Village sells XP Orbs and Patch Kits. You pay with gold, from rat soldiers, chests and people you help.", "In case you haven't been to any yet: walk up to a counter and tap Shop. The market stall in Pine Block Village sells XP Orbs and Patch Kits. You pay with gold, from rat soldiers, chests and people you help."),
  (60, 'Keepsakes', "Gregg's shop, here in Minute City, sells keepsakes. You wear one at a time, and each one helps you in its own way. Try them on in the Bag.")])
howard(65.9, 100.3, 180, "A dent or two is nothing to be ashamed of. What would you like to know?", {'call': "In case you haven't been to a repair shop yet, I can tell you how it works!"}, [
  (61, 'Repair Shops', "In case you haven't been to one yet: toys don't mend by themselves after a battle. Look for the red cross on the sign, go in and talk to whoever is at the desk. They mend all your toys, and it's free!"),
  (62, 'On the Road', "Far from a shop? A Patch Kit gives back some Health, and a Spare Spring gets a knocked-out toy up again. Both work from the Bag, even in battle. And there is a second repair shop where Ridge Line Road meets Pine Block Village.")])
# On the clock bridge he is on his way to the next town, lets nobody by until he has got them ready for the mountain, and then goes home for good (howard.gd, howard.js): id = heard once he has told you;
# from then on he is in his house, and nowhere else. line = nobody gets further than this before, home = his way off the bridge
HOWARD = {'id': 66, 'line': round(XB+1.65, 2), 'home': [[round(XB+.4, 2), ZB-1.15], [round(XB-9, 2), ZB-1.0], [round(XB-BF-BL-1.5, 2), ZB-.6], [round(XB-BF-BL-9, 2), ZB]], 'last': "I'll be careful!", 'got': "New quest: Rats Who Want to Fly", 'bye': "Right! Home it is.",
  'pages': ["Did you hear that? Another big bang! I'm on my way to the next town, on the other side of the mountain. But it's been going on for days, and I'm not so sure it's safe up there.",
    "You're going up anyway, aren't you? I know that look. Then let me get you ready! Two things.",
    "One: repair shops. Toys don't mend by themselves after a battle. Look for the red cross on the sign and talk to whoever is at the desk. They mend all your toys, and it's free! Toy Repair is right here in Minute City.",
    "Two: shopping. You pay with gold, from rat soldiers, chests and people you help. The market stall in Pine Block Village sells Patch Kits. One of those mends a toy far from any shop, even in the middle of a battle. So pack a few!",
    "There. Now you're ready, and I'm going home until it's quiet. I live right across from you, in the gray house with the owl. Come and see me if you want to hear any of it again.",
    "Oh, and one more thing. I saw a lot of rat soldiers heading up the mountain. They were mumbling something about flying. Flying! Rats!"]}
howard(XB+2.75, ZB, 270, '', None, []); npcs[-1].update(part='bridge'); [npcs[-1].pop(k_) for k_ in ('tips', 'lessons', 'greet')]
howard(2960-.55, -1.35, 15, "Come in, come in! Mind the trunk. It's almost packed. What would you like to know?", None, [
  (61, 'Repair Shops', "Toys don't mend by themselves after a battle. Look for the red cross on the sign, go in and talk to whoever is at the desk. They mend all your toys, and it's free!"),
  (59, 'Shops', "The market stall here in the village sells XP Orbs and Patch Kits. In Minute City, Gregg sells keepsakes, and Barley at the market sells birdseed and crates of scrap. You pay with gold, from rat soldiers, chests and people you help."),
  (62, 'On the Road', "Far from a shop? A Patch Kit gives back some Health, and a Spare Spring gets a knocked-out toy up again. Both work from the Bag, even in battle."),
  (67, 'Flying Rats', "A whole line of them, marching up the mountain with planks and rope and a very large cheese. One said \"up, up and away\", and the others shushed him. I don't like it. Do you think they can steer?")]); npcs[-1].update(part='home'); npcs[-1].pop('tips')
HX0_CLOCK = 1040+120*5; VIEW_ = [-50, 268, -79, 133]; exec(open(r'C:\BlenderAndAI\tools\build_scripts\hideout_plan.py', encoding='utf8').read().split('\ndef hut_stage_')[1].split('\n', 1)[1])      # the quest in there
npcs.append({'name': 'Howard', 'color': 'guide', 'size': 1.0, 'face': 180, 'route': [[234.4, 66.0]], 'home': 'path', 'up': .17, 'line': 'It flies! It really flies!', 'greet': '', 'y': round(HIDE, 2), 'part': 'hideout'})
# ---- the way north, which opens once the hideout is done with (mountain_shape.py: UP_, INTO_, DOWN_): snow and boulders across its mouth (village/north_road.gd, north_road.js), a sign at the second fork,
# the yetis' hollow with a chest at the back, and the road down to the clearing where the next village will stand, behind a gate
rn = random.Random(41); nway = [tuple(p[:2]) for L_ in (UP_, DOWN_, INTO_) for p in L_[::2]]; n_off = lambda x, z: min(hypot(x-a, z-b) for a, b in nway); y_ = lambda x, z: max(0, float(climb(x, z))); tall_ = y_
steep_ = lambda x, z: hypot(climb(x+.5, z)-climb(x, z), climb(x, z+.5)-climb(x, z))*2      # (POND means the other pond by now)
sy = y_(*SLIDE); NORTHWAY = {'id': 77, 'slide': [*SLIDE, round(sy, 2)], 'solid': [SLIDE[0], SLIDE[1], 5.2, 1.5, round(sy+3.5, 1)], 'near': [*NFORK[:2], 9], 'sign': [*BLOCK[:3], round(BLOCK[3], 2)],
    'rocks': [[round(SLIDE[0]+a, 2), round(SLIDE[1]+b, 2), t, s, round(sy+h, 2)] for a, b, t, s, h in ((-2.3, 1.15, 30, 1.25, .1), (.75, .9, 140, 1.0, .05), (2.9, 1.2, 250, 1.35, .1), (-.5, .1, 70, 1.1, .9), (1.6, .2, 200, .9, 1.15), (-3.4, .2, 10, 1.1, 1.3))],
    'toast': 'Rook and Bastion have cleared the road north! They look very pleased with their shovels.'}
def tree_(kind, x, z, s=None):
    s = s or {'tree_birch': rn.uniform(.9, 1.25), 'tree_poplar': rn.uniform(.85, 1.1), 'tree_dead': rn.uniform(.9, 1.15)}.get(kind, rn.uniform(.95, 1.4)); y = tall_(x, z); t = rn.uniform(0, 360)
    ring.append([round(x, 2), round(z, 2), round(t, 1), round(s, 2), 1]) if kind == 'tree_fir' and y < .02 else add(kind, x, z, t, s, 1, round(max(0, y-(.15 if y > .02 else 0)), 2))
    if x > 158 and float(outside(x, z)) < 1.0: box(x, z, .2, .2, round(y+5, 1), round(y, 2))
def stone_(x, z, s, kind='rock_snow'): y = tall_(x, z); add(kind, x, z, rn.uniform(0, 360), s, rn.uniform(.85, 1.2), round(max(0, y-.05*s), 2)); float(outside(x, z)) < 1.0 and box(x, z, .72*s, .64*s, round(y+1.0*s, 2), round(y, 2))
taiga = lambda: rn.choices(('tree_fir', 'tree_birch', 'tree_poplar', 'tree_dead'), (50, 28, 17, 5))[0]
placed = []
def scatter(n, x0, x1, z0, z1, gap, ok, what):
    k_ = 0
    for _ in range(n*60):
        if k_ == n: break
        x, z = rn.uniform(x0, x1), rn.uniform(z0, z1)
        if all(hypot(x-a, z-b) > gap for a, b in placed) and ok(x, z): k_ += 1; placed.append((x, z)); what(x, z)
    return k_
# the hollow: a light wood of snowy firs and a few dead trees; the chest stands at the back, behind boulders and firs
den_ = lambda x, z: -99 if x < DEN[0]-1 else float(rim(x, z)); hole = DEN_CHEST[:2]; aisle = lambda x, z: min(hypot(x-a, z-b) for a, b in nway+[(238.0, 14.0), (239.5, 19.5), (240.0, 9.5), (243.5, 13.5)])
for x, z, s in ((244.5, 6.7, 1.45), (242.9, 5.6, .8), (248.9, 8.3, 1.1)): placed.append((x, z)); stone_(x, z, s)
for x, z, s in ((246.7, 8.5, 1.15), (243.4, 8.9, 1.0), (248.6, 11.0, 1.2)): placed.append((x, z)); tree_('tree_snow', x, z, s)
placed += [hole, (245.5, 4.2), (248.0, 5.4)]
inside_den = lambda x, z: -6.5 < float(ground_(x, z)) < -1.0 and aisle(x, z) > 2.0
print('the hollow: firs', scatter(8, 233, 250, 4, 25, 3.3, inside_den, lambda x, z: tree_('tree_snow', x, z)), 'dead trees', scatter(3, 234, 250, 6, 24, 3.3, inside_den, lambda x, z: tree_('tree_dead', x, z)), 'boulders', scatter(5, 233, 250, 4, 25, 2.4, inside_den, lambda x, z: stone_(x, z, rn.uniform(.5, .95))),
    'round it', scatter(22, 226, 256, -4, 32, 2.5, lambda x, z: .6 < float(rim(x, z)) < 4.5 and steep_(x, z) < 1.5 and n_off(x, z) > 3.6, lambda x, z: tree_('tree_snow', x, z)))
# along the road: boulders at its edge, snowy firs further up, and the trees of the next valley as it comes down
print('the road north: boulders', scatter(17, 178, 236, 5, 48, 3.2, lambda x, z: -.5 < float(rim(x, z)) < .7 and n_off(x, z) > 2.5 and hypot(x-SLIDE[0], z-SLIDE[1]) > 5 and hypot(x-FORK_SIGN[0], z-FORK_SIGN[1]) > 2.5, lambda x, z: stone_(x, z, rn.uniform(.45, 1.2))),
    'firs', scatter(30, 186, 237, 3, 50, 3.0, lambda x, z: .7 < float(rim(x, z)) < 6 and steep_(x, z) < 1.4 and n_off(x, z) < 11 and hypot(x-FORK_SIGN[0], z-FORK_SIGN[1]) > 3, lambda x, z: tree_('tree_snow', x, z)),
    'lower down', scatter(34, 163, 187, -9, 18, 2.9, lambda x, z: .8 < float(rim(x, z)) and n_off(x, z) < 13 and steep_(x, z) < 1.3 and tall_(x, z) < 6, lambda x, z: (lambda k: tree_('tree_snow' if k == 'tree_fir' and tall_(x, z) > .02 else k, x, z))(taiga())))
add('fork_sign', *FORK_SIGN, y=round(tall_(*FORK_SIGN[:2]), 2)); box(*FORK_SIGN[:2], .15, .15, round(tall_(*FORK_SIGN[:2])+2, 1), round(tall_(*FORK_SIGN[:2]), 2))
# ---- Lantern Village (lantern_village.py): a gate that is always open, a fence to either side of it, and the clearing in a wood of firs, birches, poplars and a dead tree here and there
gx, gz, gt = VGATE; add('lantern_gate', gx, gz, gt); [box(gx, gz+s*5.15, .3, 3.3, 3) for s in (1, -1)]
for q in (8.05, 10.05, 12.05, 2.25, .25, -1.75): add('fence_rail', gx, round(q-4.15+gz, 2), 90)
add('fence_rail_post', gx, round(-3.75-4.15+gz, 2), 90)
for i in range(13): x = 168.5-2.0*i; patches.append(['dirt', round(x, 2), round(float(np.interp(x, [160, 166], [4.0, 4.2]))+.14*(-1)**i, 2), 2.1, 1.75+.15*(i % 3), round(.012+.003*(i % 5), 3), 0])
VX, VZ = VILLAGE[:2]; ARM = 15.5                            # the road runs into a circle with the great lantern; from there one path leads right (north, as you come in) and one left
for i in range(13): a = 2*pi*i/13; patches.append(['dirt', round(VX+3.9*cos(a), 2), round(VZ+3.9*sin(a), 2), 2.5, 2.5, round(.013+.003*(i % 5), 3), 0])
for s in (1, -1):
    for i in range(6): patches.append(['dirt', round(VX+.16*(-1)**i, 2), round(VZ+s*(5.6+1.9*i), 2), 1.75+.15*(i % 3), 2.1, round(.012+.003*(i % 5), 3), 0])
    patches.append(['dirt', VX, round(VZ+s*ARM, 2), 2.6, 2.4, .020, 0])      # a little wider at the end
add('great_lantern', VX, VZ, 30); box(VX, VZ, 1.45, 1.45, 5); lamps.append([VX, 2.6, VZ, 5])      # a 4th number: the lights of this village, 5 = the great one, 4 = a small one (see village.gd)
def way_lantern(x, z, tx, tz):                             # its crook reaches towards tx, tz
    a = math.atan2(tx-x, tz-z); add('way_lantern', round(x, 2), round(z, 2), round(degrees(a), 1)); box(round(x, 2), round(z, 2), .16, .16, 4); lamps.append([round(x+.56*sin(a), 2), 2.52, round(z+.56*cos(a), 2), 4])
for s in (1, -1): lamps.append([gx, 2.80, round(gz+s*2.52, 2), 4])
for x, s in ((157.6, 1), (148.7, -1)): z_ = float(np.interp(x, [160, 166], [4.0, 4.2])); way_lantern(x, z_+s*2.35, x, z_)
for k in range(4): a = pi/4+pi/2*k; way_lantern(VX+6.9*cos(a), VZ+6.9*sin(a), VX, VZ)
# the seating area: four benches look at the great lantern, each with a rail fence behind it; between the fences you can walk in and out on all four sides
LANTERN_BENCH = len(benches); SEATS_R, RAILS_R = 4.30, 5.55; step_ = 2*math.asin(1/RAILS_R)                                  # (each piece of fence is 2 m long)
for k in range(4):
    a = pi/4+pi/2*k; bx_, bz_, t = VX+SEATS_R*cos(a), VZ+SEATS_R*sin(a), math.atan2(-cos(a), -sin(a)); add('bench', round(bx_, 2), round(bz_, 2), round(degrees(t), 1)); benches.append([round(bx_, 3), round(bz_, 3), round(degrees(t), 1)])
    for q in range(-3, 4): u, b = q*.28, .21; box(round(bx_+u*cos(t), 2), round(bz_-u*sin(t), 2), .17, .17, .45); box(round(bx_+u*cos(t)-b*sin(t), 2), round(bz_-u*sin(t)-b*cos(t), 2), .10, .10, 1.0)
    P_ = [(VX+RAILS_R*cos(a+step_*j), VZ+RAILS_R*sin(a+step_*j)) for j in (-1.5, -.5, .5, 1.5)]; add('fence_rail_post', round(P_[3][0], 2), round(P_[3][1], 2), round(-degrees(a), 1))
    for (x0, z0), (x1, z1) in zip(P_, P_[1:]):
        add('fence_rail', round(x0, 2), round(z0, 2), round(degrees(math.atan2(z0-z1, x1-x0)), 1))
        for q in range(7): box(round(x0+(x1-x0)*q/6, 2), round(z0+(z1-z0)*q/6, 2), .15, .15, 1.1)
    for j, q in enumerate((-1.48, 1.48)): x, z = bx_+q*cos(t)-.06*sin(t), bz_-q*sin(t)-.06*cos(t); add('bush_flower' if k % 2 else 'bush_berry', round(x, 2), round(z, 2), 70*k+155*j, .60+.05*((k+j) % 2)); box(round(x, 2), round(z, 2), .34, .34, .8)      # a bush on each side of the bench
# Violet and Forest, a couple for a long, long time: hand in hand on the bench at the back left as you come in (the two talk to each other: sweethearts.gd, sweethearts.js).
# 'lean' = how they nestle up to each other: bone, then degrees forward, round and sideways
SWB = benches[LANTERN_BENCH+1]; SWT = math.radians(SWB[2]); SWEETS = {'who': ['Violet', 'Forest'], 'near': 6.5, 'far': 14, 'chats': [
  [[0, "Oh, hello! Do sit down. There's plenty of room."], [1, "Not on this bench, though."]],
  [[1, "We've been together since the great lantern was just a candle."], [0, "And you were just a twig."], [1, "You liked that twig."], [0, "I still do."]],
  [[0, "Are you cold, dear?"], [1, "Not next to you."], [0, "Good. You forgot your mittens again."]],
  [[1, "It's always evening here."], [0, "So every walk is an evening walk."], [1, "That's why I asked you to move here."], [0, "I asked you, dear."]],
  [[0, "He tells me the same joke every night."], [1, "And you laugh every night!"], [0, "I'm not laughing at the joke, my love."]],
  [[1, "You have the prettiest jaw in the whole village."], [0, "We're the only ones here."], [1, "I'd say it in a big city, too."]]]}
for n_, c_, s_, size_, lean_ in (('Violet', 'scarf_purple', 1, .95, [['Spine', 3, 0, 5], ['Head', 3, -12, 7], ['UpperArm_R', -40, 0, 0], ['ForeArm_R', -22, 0, 0], ['UpperArm_L', -26, 0, 0], ['ForeArm_L', -30, 0, 0]]), ('Forest', 'green', -1, 1.0, [['Spine', 3, 0, -4], ['Head', 4, 12, -3], ['UpperArm_L', -38, 0, 0], ['ForeArm_L', -20, 0, 0], ['UpperArm_R', -24, 0, 0], ['ForeArm_R', -26, 0, 0]])):
    npcs.append({'name': n_, 'color': c_, 'size': size_, 'face': SWB[2], 'route': [[round(SWB[0]+s_*.39*cos(SWT)+.07*sin(SWT), 3), round(SWB[1]-s_*.39*sin(SWT)+.07*cos(SWT), 3)]], 'line': SWEETS['chats'][0][0][1], 'home': 'lanterns', 'y': .17, 'pin': 1, 'sits': 1, 'lean': lean_})
# a few trees around it, outside the fences: [kind, angle, how far from the lantern, size]
for kind, a, r_, size in (('tree_birch', 27, 8.3, .95), ('tree_poplar', 64, 8.1, .75), ('tree_fir', 138, 9.3, .60), ('tree_birch', 242, 8.3, .90), ('tree_birch', 298, 8.6, 1.0), ('tree_poplar', 334, 9.0, .85)):
    x, z = round(VX+r_*cos(math.radians(a)), 2), round(VZ+r_*sin(math.radians(a)), 2); add(kind, x, z, a*7 % 360, size); box(x, z, .2, .2, 5)
for s in (1, -1): q = 9.3 if s > 0 else 9.0; way_lantern(VX+2.35, VZ+s*q, VX, VZ+s*q); way_lantern(VX-4.6, VZ+s*(ARM+.9), VX, VZ+s*(ARM-1))
# ---- the stream across the way in and its arched bridge; on the mountain's side a cottage (locked, nobody has a home there yet) and the wooden tower with the purple and green banner (shapes: mountain_shape.py)
bx0, bz0, HL_, HW_, UP_B = FOOTBRIDGE; add('village_stream', bx0, bz0); add('foot_bridge', bx0, bz0); humps = [[bx0, bz0, HL_, HW_+.08, UP_B]]      # somewhere to walk up and down again: x, z, half its length (along x) and width, how high
for s in (1, -1):
    for k in range(8): box(round(bx0-HL_+.30+(2*HL_-.60)*k/7, 2), bz0+s*(HW_+.14), .32, .09, 1.5)
add('house_forest', *COTTAGE); box(*COTTAGE[:2], 2.95, 2.55, 6); box(COTTAGE[0], COTTAGE[1]-3.10, .95, .52, .4); box(COTTAGE[0]-3.2, COTTAGE[1]-1.3, .35, .80, 1.0)      # its steps, and the firewood under the eaves
add('lookout', *LOOKOUT); box(*LOOKOUT[:2], 1.40, 1.40, 9); lamps.append([LOOKOUT[0], 5.6, LOOKOUT[1], 4])
lx_, lz_, lt_ = LOGHOUSE; add('house_log', *LOGHOUSE); box(lx_, lz_, 2.28, 3.15, 6); box(lx_-.6, lz_+3.3, .62, .45, 6); box(lx_+2.9, lz_, .65, 1.25, .3); box(lx_+3.8, lz_, .27, 1.0, .14); box(lx_+2.75, lz_-2.55, .34, .34, .55); lamps.append([lx_+3.2, 2.55, lz_, 4])
for s in (1, -1): box(lx_+3.22, lz_+s*1.08, .15, .15, 3)
sx_, sz_, st_ = STUMP; add('house_stump', *STUMP); lamps.append([sx_+3.0, 2.75, sz_-2.08, 4]); box(sx_+3.4, sz_, .55, .95, .35)
for a, b in ((2.85, 1.3), (2.35, 2.2), (1.3, 2.85)): box(sx_, sz_, a, b, 7)
patches += [['dirt', round(x, 2), z, w, .95, y, 0] for z, x0 in ((lz_, lx_+4.4), (sz_, sx_+4.4)) for x, w, y in ((x0, 1.1, .013), (x0+1.35, 1.0, .015), (x0+2.5, .9, .0165))]
nx_, nz_, nt_ = NIGHTSHOP; add('house_nightshop', *NIGHTSHOP); box(nx_+.15, nz_, 2.22, 3.10, 6); box(nx_-2.65, nz_+2.35, .32, .42, .5); box(nx_-2.60, nz_-2.40, .32, .42, .5); patches += [['dirt', round(nx_-4.2, 2), nz_, 1.3, 1.2, .013, 0], ['dirt', round(nx_-5.6, 2), nz_+.1, 1.2, 1.0, .015, 0]]
lamps += [[nx_-3.3, 2.4, nz_, 4], [nx_, 6.5, nz_, 4]]      # under its awning, and the lantern on its roof
qx_, qz_, qt_ = LOG2; add('house_log2', *LOG2); box(qx_, qz_, 2.28, 3.15, 6); box(qx_+.6, qz_+3.3, .62, .45, 6); box(qx_-2.9, qz_, .65, 1.25, .3); box(qx_-3.8, qz_, .27, 1.0, .14); box(qx_-2.75, qz_+2.55, .34, .34, .55); lamps.append([qx_-3.2, 2.55, qz_, 4])      # turned the other way round
for s in (1, -1): box(qx_-3.22, qz_+s*1.08, .15, .15, 3)
add('house_forest2', *FOREST2); box(FOREST2[0], FOREST2[1], 2.95, 2.55, 6); box(FOREST2[0], FOREST2[1]-3.10, .95, .52, .4); box(FOREST2[0]-3.2, FOREST2[1]-1.3, .35, .80, 1.0); lamps.append([FOREST2[0], 2.9, FOREST2[1]-3.6, 4])
ox_, oz_, ot_ = OLDHOME; add('house_lodge', *OLDHOME); box(ox_, oz_, 4.0, 3.09, 6); lamps.append([ox_, 2.7, oz_+3.9, 4])      # the brown house: Heather and Sage brought it along
for s in (1, -1): box(ox_+s*2.45, oz_+3.55, 1.50, .45, 1.1)      # the rails of its porch
patches += [['dirt', round(qx_-4.5, 2), qz_, 1.1, .95, .013, 0], ['dirt', round(qx_-5.8, 2), qz_, 1.1, .95, .015, 0], ['dirt', VX, 20.9, 1.5, 1.3, .014, 0], ['dirt', VX, -12.9, 1.7, 1.3, .014, 0]]
# the toy repair shop behind the log cottage, facing the path to the back gap, and behind it a chest with a Pepper Spray among five bushes. The log cottage and a bush close the one side, so the way in is between the shop and the fence
mx_, mz_, mt_ = MENDSHOP; add('house_mendshop', *MENDSHOP); box(mx_, mz_, 2.95, 2.30, 6); box(mx_-2.0, mz_-2.70, .80, .32, .8); lamps.append([mx_, 2.9, mz_-3.25, 4])
for s in (1, -1): box(mx_+s*1.08, mz_-3.32, .13, .13, 3)
patches += [['dirt', round(mx_+.1*(-1)**i, 2), round(mz_-3.7-.6*i, 2), 1.05, .8, round(.013+.002*i, 4), 0] for i in range(2)]
patches += [['dirt', round(119.6+1.45*i, 2), round(4+.10*(-1)**i, 2), 1.25, 1.05, round(.0125+.0022*(i % 4), 4), 0] for i in range(10)]      # the path to the back gap, without holes in it
chests.append({'id': 'Mend', 'home': '', 'x': MEND_CHEST[0], 'z': MEND_CHEST[1], 'y': 0, 'rot': MEND_CHEST[2], 'holds': ['Pepper Spray'], 'gold': 0}); box(*MEND_CHEST[:2], .30, .47, .62)
for k, x, z, size in (('bush_berry', 123.4, 14.85, .86), ('bush_flower', 124.9, 15.15, .84), ('bush_berry', 126.3, 14.4, .90), ('bush_flower', 126.75, 12.95, .72), ('bush_berry', 127.35, 11.60, .62)): add(k, x, z, 77*x % 360, size); box(x, z, .52*size, .52*size, .9)
# Heather and Sage, the old couple (old_couple.py; they lean on each other by themselves), on a bench of their own beside the path to their house
HBX, HBZ, HBT = 135.9, -10.2, 90; add('bench', HBX, HBZ, HBT); [box(HBX, round(HBZ+q*.28, 2), .17, .17, .45) for q in range(-3, 4)]; t = math.radians(HBT)
OLD = {'who': ['Heather', 'Sage'], 'near': 5.5, 'far': 11, 'chats': [
  [[0, "A visitor, Sage! Sit up straight."], [1, "I am sitting up straight, Heather. This is how I come now."]],
  [[1, "We liked our old brown house so much that we brought it along."], [0, "Over the mountain. Board by board."], [1, "You carried the doorknob."], [0, "It was a heavy doorknob, dear."]],
  [[0, "Look at Violet and Forest over there. So young."], [1, "Were we ever like that?"], [0, "You're holding my hand right now."], [1, "So I am!"]],
  [[1, "I had a very good story for you."], [0, "You told it this morning."], [1, "Was it still good?"], [0, "It gets better every time."]],
  [[0, "Did you wind the clock?"], [1, "It's ten past ten, dear. It's always ten past ten."], [0, "Then we have plenty of time."]],
  [[1, "You picked this sprig of fir for my hat."], [0, "And you picked these violets for me."], [1, "I only wanted to borrow your scissors that day."]]]}
for n_, c_, s_, size_ in (('Heather', 'old_lady', 1, .91), ('Sage', 'old_gentleman', -1, 1.0)): npcs.append({'name': n_, 'color': c_, 'size': size_, 'face': HBT, 'route': [[round(HBX+s_*.292*cos(t)+.07*sin(t), 3), round(HBZ-s_*.292*sin(t)+.07*cos(t), 3)]], 'line': OLD['chats'][0][0 if s_ > 0 else 1][1], 'home': 'lanterns', 'y': .17, 'pin': 1, 'sits': 1})
# four more ordinary people: Tansy and Bracken here, Quince and Mallow in Minute City
npcs += [{'name': 'Tansy', 'color': 'green', 'size': .94, 'face': 270, 'route': [[145.2, 4.9], [148.6, 4.9]], 'line': "I count the stars every evening. I always get to four. Then a lantern gets in the way.", 'home': 'lanterns'},
  {'name': 'Bracken', 'color': 'blue', 'size': 1.04, 'face': 235, 'route': [[142.3, -4.6]], 'line': "I grew up in a hollow log. Now I live in a whole stack of them. I've done very well for myself.", 'home': 'lanterns'},
  {'name': 'Quince', 'color': 'blue', 'size': .96, 'face': 0, 'route': [[57.0, 93.0], [57.0, 110.0]], 'line': "I'm either on my way to the market or on my way home. I'll know when I get there.", 'home': 'town'},
  {'name': 'Mallow', 'color': 'green', 'size': 1.0, 'face': 300, 'route': [[80.9, 102.85]], 'line': "I live at number 11. Number 10 looks just the same, so I've met the neighbors many, many times.", 'home': 'town'}]
# Goddard keeps watch at the foot of the tower (goddard.py), in the light of a lantern; three more live here: Nod looks after the lanterns, Fern watches the stream, Thistle sweeps the path to the shop
GOD = (156.7, -2.35); way_lantern(155.25, -.75, *GOD); npcs.append({'name': 'Goddard', 'color': 'goddard', 'size': 1.05, 'face': 15, 'route': [list(GOD)], 'line': "Halt! Who goes there? ...Oh. You do. Carry on, then. And I was NOT asleep. I was guarding with my eyes closed.", 'home': 'lanterns', 'pin': 1})
npcs += [{'name': 'Nod', 'color': 'blue', 'size': 1.0, 'face': 0, 'route': [[140.2, z_] for z_ in (11.4, 14.4, 17.2)], 'line': "I light every lantern at dusk and put them out in the morning. It's been dusk for so long. I could really use a morning.", 'home': 'lanterns'},
  {'name': 'Fern', 'color': 'scarf_red', 'size': .97, 'face': 75, 'route': [[149.3, 6.7]], 'line': "I send a leaf down the stream every evening. One day one of them will come back and tell me where it goes.", 'home': 'lanterns'},
  {'name': 'Thistle', 'color': 'red', 'size': .95, 'face': 180, 'route': [[137.9, -3.2], [137.8, -6.4], [138.0, -9.6]], 'line': "Shhh! You walk like a marching band. Heel, then toe. Heel, then toe. See? Much better.", 'home': 'lanterns'}]
# ---- Dill's small farm (farm_kit.py, dill.py), on the lawn between the tree stump house and the fence: a rail fence of its own with three ways in (from the path under the gate with the pumpkin, from the great lantern, from the stump house)
# a shelter with a bed of straw at the back for Wheat, Dill's friend, a Plush Yeti in a straw hat who never fights; a small field of real wheat, and beds of carrots, cabbages and pumpkins. Dirt paths join the ways in
fx0, fx1, fz0, fz1, fx2, fz2 = FARM; rf = random.Random(44); in_farm = lambda x, z, e=0: (fx0-e < x < fx1+e and fz0-e < z < fz1+e) or (fx0-e < x < fx2+e and fz2-e < z < fz1+e)
def farm_rail(x0, z0, x1, z1, *ways):                      # 2 m pieces from corner to corner, without those that are ways in
    L_ = hypot(x1-x0, z1-z0); n_ = round(L_/2)
    for k in range(n_):
        (a, b), (c, d) = [(x0+(x1-x0)*q/n_, z0+(z1-z0)*q/n_) for q in (k, k+1)]
        if k in ways: add('fence_rail_post', round(a, 2), round(b, 2)); box(round(a, 2), round(b, 2), .15, .15, 1.1); continue
        add('fence_rail', round(a, 2), round(b, 2), round(degrees(math.atan2(b-d, c-a)), 1), 1, round(L_/n_/2, 3))
        for q in range(7): box(round(a+(c-a)*q/6, 2), round(b+(d-b)*q/6, 2), .16, .16, 1.1)
fxb = fx0+1.3                                              # the back corner stands a little further in, so that the village's fence has room
farm_rail(fx0, fz1, fx1, fz1, 2); farm_rail(fx1, fz1, fx1, fz0, 1); farm_rail(fx1, fz0, fx2, fz0); farm_rail(fx2, fz0, fx2, fz2, 0); farm_rail(fx2, fz2, fxb, fz2); farm_rail(fxb, fz2, fx0, fz1)
add('farm_gate', fx0+5, fz1+.02, 0); [box(round(fx0+5+s*1.0, 2), fz1, .15, .15, 3) for s in (1, -1)]; lane = fx0+5
SHEL = (124.3, -5.95); add('farm_shelter', *SHEL, 0, .72)      # its front looks towards the field
for dx, dz, hx, hz, top in ((-.97, 0, .09, .85, 3), (.97, 0, .09, .85, 3), (0, -.79, 1.03, .09, 3), (0, -.2, .74, .46, .30)): box(round(SHEL[0]+dx, 2), round(SHEL[1]+dz, 2), hx, hz, top)
box(SHEL[0]-1.40, SHEL[1]-.38, .20, .34, .7)
patches += [['dirt', round(x, 2), round(z, 2), w, h, round(.012+.0021*(i % 5), 4), 0] for i, (x, z, w, h) in enumerate([(lane, 2.9, 1.0, 1.0), (lane, 1.6, 1.0, 1.1), (lane+.05, .3, .95, 1.1), (lane, -1.0, 1.1, 1.1), (lane+1.4, -1.15, 1.15, .85), (lane+2.8, -1.05, 1.15, .85), (lane+4.2, -1.1, 1.15, .9), (fx1+.6, -1.0, 1.2, 1.0), (lane-1.3, -2.2, 1.0, 1.1), (fx2+.5, -2.9, 1.1, .95), (fx2-1.5, -3.5, 1.3, 1.0)])]
def bed(x0, x1, zs, kind, step, scale, solid=None):        # ridges of earth with something growing on them
    for z in zs:
        n_ = round(x1-x0); [add('farm_row', round(x0+(k+.5)*(x1-x0)/n_, 2), round(z, 2), 180*(k % 2), 1, round((x1-x0)/n_*1.02, 3)) for k in range(n_)]
        m_ = round((x1-x0-.2)/step)
        for k in range(m_): x = x0+.1+(k+.5)*(x1-x0-.2)/m_+rf.uniform(-.04, .04); add(kind, round(x, 2), round(z+rf.uniform(-.03, .03), 2), rf.uniform(0, 360), round(scale*rf.uniform(.86, 1.14), 2), 1, .05); solid and box(round(x, 2), round(z, 2), *solid)
bed(fx0+.5, lane-1.05, (1.35, .72), 'crop_carrot', .34, 1.0); bed(lane+1.1, fx1-.45, (1.45,), 'crop_cabbage', .68, 1.0, (.17, .17, .35)); bed(lane+1.1, fx1-.45, (.40,), 'crop_pumpkin', 1.25, .95, (.26, .26, .5))
for i in range(8):                                         # the wheat: you can walk through it
    for j in range(5): add('crop_wheat', round(fx0+.72+.36*i+rf.uniform(-.09, .09), 2), round(-1.62+.38*j+rf.uniform(-.09, .09), 2), rf.uniform(0, 360), round(rf.uniform(.84, 1.1), 2))
add('scarecrow', fx0+1.9, -.72, 12, 1.05); box(fx0+1.9, -.72, .14, .14, 2); add('farm_barrow', 123.9, 2.85, 83, 1.05); box(123.9, 2.85, .88, .32, .8); add('straw_bale', 125.0, -4.35, 84, .9); box(125.05, -4.35, .24, .42, .5)
way_lantern(lane+2.9, fz1+.5, lane+2.2, fz1+1.6); lamps.append([SHEL[0], 1.9, SHEL[1]+.5, 4])
FARMERS = {'who': ['Dill', 'Wheat', 'Yam'], 'more_at': 92, 'near': 4.6, 'far': 9, 'plain': 1, 'chats': [
  [[0, "Mind the cabbages, they're shy! I'm Dill. This is my farm, and that is Wheat, my best friend."], [1, "Hrrrm! (A big paw waves at you.)"], [0, "Wheat says hello. And that you smell like a long walk."]],
  [[0, "Wheat came down from the mountain one evening, and fell asleep in my straw."], [1, "Hrm."], [0, "I never asked for the straw back."]],
  [[1, "Hrr. Hrr. HRRRM."], [0, "That one's about a pumpkin. It's funnier in Yeti."]],
  [[0, "Who was nibbling at the carrots last night?"], [1, "..."], [0, "Wheat. You're orange."], [1, "Hrm."]],
  [[0, "The scarecrow is there to frighten off the doves."], [1, "Hrrrm?"], [0, "Yes, and you too. I know you hold its hand when it gets dark."]],
  [[0, "Which one is your favorite, Wheat? The field or the friend?"], [1, "Hrrrrm. (Wheat hugs the farmer, and then the field.)"]]],
  'more': [      # once Yam has moved in
  [[0, "Wheat is showing Yam around. Every row. Twice."], [1, "Hrrrm!"], [2, "Hrm?"]],
  [[2, "Hrrrm."], [0, "No, Yam, the scarecrow doesn't want another hug."], [1, "Hrr. Hrr."]],
  [[0, "Two yetis in one bed of straw. You should hear them snore."], [1, "Hrrr..."], [2, "...rrrm."]],
  [[1, "Hrm. Hrrrm."], [0, "Wheat says Yam learns fast."], [2, "Hrm! (Yam holds up a carrot. It is upside down.)"]],
  [[0, "We were done by noon today. By noon! I didn't know what to do with my hands."], [1, "Hrrrm."], [0, "Right. Hugs."]]]}
# Dill's favour (farm.gd, farm.js): another yeti for the farm. ids in Game.heard: asked, went = you said yes, given = Yam lives here, paid = you have the blueprint. While you look, a yeti leaves its blueprint
# with the chance "chance" as long as you hold none. 'reward' = the toy whose blueprint he gives you; '' = he has none yet. round = where Wheat walks once there is somebody to follow him
FAVOR = {'sign': [round(STUMP[0]+2.60, 2), 3.20, STUMP[1], STUMP[2]], 'from': 'Dill', 'friend': 'Wheat', 'new': 'Yam', 'species': 'yeti', 'chance': .75, 'reward': 'rooster', 'ids': {'asked': 90, 'went': 91, 'given': 92, 'paid': 93}, 'round': [[123.4, -3.25], [124.9, -2.55], [126.5, -1.35], [126.6, .85]],
  'ask': ["Wheat carries the water, pulls the plow and scares off the doves. All alone! Just look at those tired paws.", "What we need is another yeti, a friend to help Wheat tend the fields. But wild yetis don't listen to farmers. They listen to people like you."],
  'again': "Have you changed your mind? Wheat has been practicing how to share the straw.", 'please': "Would you bring us a yeti toy of your own, to stay here with us for good?", 'yes': "I'll find one!", 'no': "Not right now", 'later': "No hurry. Pumpkins are never in a hurry, either.",
  'go': ["Thank you! They live around this village and up on the snowy mountain road. They only look frightening.", "Beat one, and build a yeti from its blueprint. Then come back and see me!"],
  'none': "No yeti yet? Look in the wood around the village, or up on the snowy mountain road. Beat them until one leaves you its blueprint.", 'sheet': "Is that a yeti blueprint in your bag? Build one at your workbench, and come and see me!",
  'team': "Your yeti is in your party, and I won't break up a team! Take it out of the party in your Toy Box first, or build another one.", 'have': "You found one! Which yeti would like to live with us?", 'pick': "Choose a yeti", 'wait': "Not yet",
  'title': "A friend for Wheat", 'list': "Your yetis", 'note': "Yetis in your party stay with you, so they aren't shown here.", 'offer': "Offer to Dill", 'sure': "Are you sure? You're giving it to Dill for good.", 'sure_yes': "Yes, give it to Dill", 'sure_no': "No, not this one",
  'thanks': ["Thanks! Now, I'll be able to tend my crops much faster! I think I'll call him...Yam!"], 'gift': ["Here, I was going to build this toy to help, but I really need the strong back of a yeti."], 'take': "Take the blueprint", 'got': "You got a level {} blueprint: {}!\nBuild it at the workbench."}
npcs += [{'name': 'Dill', 'color': 'dill', 'size': 1.0, 'face': 20, 'route': [[round(lane+1.6, 2), -.45], [round(lane+2.8, 2), -.42], [round(lane+4.0, 2), -.45]], 'line': FARMERS['chats'][0][0][1], 'home': 'lanterns'},
  {'name': 'Wheat', 'pet': 'yeti', 'color': '', 'size': 1.45, 'face': 10, 'up': -.25, 'route': [[124.1, -3.6]], 'roam': [122.9, -4.3, 124.5, -2.6], 'hat': 'wheat_hat', 'on': 'YetiHead', 'line': FARMERS['chats'][0][1][1], 'home': 'lanterns'},
  {'name': 'Yam', 'pet': 'yeti', 'color': '', 'size': 1.36, 'face': 10, 'up': -.25, 'route': [[122.9, -4.1]], 'follows': 'Wheat', 'hat': 'yam_hat', 'on': 'YetiHead', 'line': "Hrrrm!", 'home': 'lanterns'}]
FRONT = lambda x, z, h: (lambda t: 0 < (x-h[0])*sin(t)+(z-h[1])*cos(t) < 5.6 and abs((x-h[0])*cos(t)-(z-h[1])*sin(t)) < 1.5)(math.radians(h[2]))      # before somebody's door
homes_ = lambda x, z, d: any(hypot(x-h[0], z-h[1]) < d for h in (COTTAGE, LOGHOUSE, STUMP, NIGHTSHOP, LOG2, FOREST2, OLDHOME, MENDSHOP))
near_new = lambda x, z: abs(x-float(brook(z))) < 2.3 or homes_(x, z, 5.4) or hypot(x-LOOKOUT[0], z-LOOKOUT[1]) < 3.6 or (151 < x < 164.5 and -5 < z < 11.8)
patches.append(['turf', 141, -30, 43, 32, 0, 2.3])      # the grass reached only this far north
v_ = lambda x, z: hypot(x-VILLAGE[0], z-VILLAGE[1])
# the village's border: a rail fence from bank to bank of the stream, with three gaps; a lantern and a sign at each of them, and a trail through the wood that joins them up
GAPS = (65, 180, 295); BORDER = 20.6; on_ = lambda a, r_: (VX+r_*cos(math.radians(a)), VZ+r_*sin(math.radians(a))); da = degrees(2*math.asin(1/BORDER))
for a0, a1 in ((52.5, GAPS[0]-4.4), (GAPS[0]+4.4, GAPS[1]-4.4), (GAPS[1]+4.4, GAPS[2]-4.4), (GAPS[2]+4.4, 307.5)):
    n_ = max(1, round((a1-a0)/da)); last = None
    for k in range(n_):
        (x0, z0), (x1, z1) = on_(a0+(a1-a0)*k/n_, BORDER), on_(a0+(a1-a0)*(k+1)/n_, BORDER)
        if any(abs((x0+x1)/2-h[0]) < hw and abs((z0+z1)/2-h[1]) < 3.3 for h, hw in ((OLDHOME, 4.3), (FOREST2, 3.3))): last = None; continue      # the two houses at the ends of the paths close the line themselves
        add('fence_rail', round(x0, 2), round(z0, 2), round(degrees(math.atan2(z0-z1, x1-x0)), 1)); last = (x1, z1)
        for q in range(7): box(round(x0+(x1-x0)*q/6, 2), round(z0+(z1-z0)*q/6, 2), .15, .15, 1.1)
        if k == n_-1 or any(abs(x1-h[0]) < hw+1.2 and abs(z1-h[1]) < 3.3 for h, hw in ((OLDHOME, 4.3), (FOREST2, 3.3))): add('fence_rail_post', round(x1, 2), round(z1, 2), 0)
for a in GAPS: x, z = on_(a+6.6, 21.7); way_lantern(x, z, *on_(a, 21.7)); x, z = on_(a-6.0, 19.7); add('wood_sign', round(x, 2), round(z, 2), round(degrees(math.atan2(VX-x, VZ-z)), 1)); box(round(x, 2), round(z, 2), .14, .14, 1.8)
bend_ = lambda a: 27.4+1.1*sin(math.radians(3*a+40)); wood_trail = [on_(a, bend_(a)) for a in np.arange(65, 295.1, 3.4)]
for a, start in zip(GAPS, ((139.8, 19.6), (131.5, 4), (139.8, -11.9))):      # from the village's own paths through the gaps
    L_ = [start, *([(143.2, 19.75 if a < 90 else -12.9)] if a != 180 else []), on_(a, 19.5), on_(a, BORDER+2), on_(a, bend_(a))]; W_ = [(x0+(x1-x0)*q/4, z0+(z1-z0)*q/4) for (x0, z0), (x1, z1) in zip(L_, L_[1:]) for q in range(4)]; wood_trail += [p for p in W_ if all(hypot(p[0]-o[0], p[1]-o[1]) > 1.1 for o in wood_trail)]
for i, (x, z) in enumerate(wood_trail): patches.append(['dirt', round(float(x), 2), round(float(z), 2), round(1.05+.12*(i % 3), 2), round(1.05+.10*(i % 4), 2), round(.012+.0025*(i % 5), 4), 0])
for a in (108, 146, 214, 252): x, z = on_(a, bend_(a)+1.75); way_lantern(float(x), float(z), *map(float, on_(a, bend_(a))))      # somebody walks out here to light these, too
off_trail = lambda x, z: min(hypot(x-a, z-b) for a, b in wood_trail); free_ = lambda x, z, d: not any(abs(x-b[0]) < b[2]+d and abs(z-b[1]) < b[3]+d for b in boxes if 99 < b[0] < 160)
def wood_tree(kind, x, z): tree_(kind, x, z, rn.uniform(.55, .95) if kind == 'tree_fir' else None); box(round(x, 2), round(z, 2), .22, .22, 5)
def wood_bush(x, z): k = rn.uniform(.65, 1.0); add('bush_berry', round(x, 2), round(z, 2), rn.uniform(0, 360), k); box(round(x, 2), round(z, 2), .5*k, .5*k, .8)
def wood_rock(x, z): k = rn.uniform(.5, 1.15); add('rock_round', round(x, 2), round(z, 2), rn.uniform(0, 360), k); box(round(x, 2), round(z, 2), .6*k, .6*k, round(.8*k, 2))
in_wood = lambda x, z, e=-.6: float(wildwood(x, z)) < e and v_(x, z) > 22.6 and not near_new(x, z)
print('the wood: trees', scatter(27, 102, 155, -34, 44, 5.6, lambda x, z: in_wood(x, z) and off_trail(x, z) > 2.3 and free_(x, z, .7), lambda x, z: wood_tree(rn.choices(('tree_fir', 'tree_birch', 'tree_poplar', 'tree_dead'), (40, 34, 16, 10))[0], x, z)), 'bushes', scatter(13, 102, 155, -34, 44, 2.6, lambda x, z: in_wood(x, z) and off_trail(x, z) > 1.8 and free_(x, z, .8), wood_bush),
    'rocks', scatter(11, 102, 155, -34, 44, 2.6, lambda x, z: in_wood(x, z) and off_trail(x, z) > 1.7 and free_(x, z, .8), wood_rock),
    'round it', scatter(210, 100.5, 161, -39, 46, 2.5, lambda x, z: 1.7 < float(wildwood(x, z)) < 8.5 and v_(x, z) > 24 and abs(x-float(brook(z))) > 1.8 and not (x > 155 and -14 < z < 24) and tall_(x, z) < .02, lambda x, z: tree_(taiga() if float(wildwood(x, z)) < 2.5 else 'tree_fir', x, z)),
    'grass', scatter(230, 102, 155, -34, 44, .8, lambda x, z: in_wood(x, z, .8) and off_trail(x, z) > 1.1 and free_(x, z, .15), lambda x, z: add('grass_flowers' if rn.random() < .2 else 'grass_tuft', x, z, rn.uniform(0, 360), rn.uniform(.7, 1.3))))
wood_way = [[x, z] for x in np.arange(103, 148.1, 1.5).round(2).tolist() for z in np.arange(-33, 42.1, 1.5).round(2).tolist() if float(wildwood(x, z)) < -1.3 and v_(x, z) > 23.4 and abs(x-float(brook(z))) > 2.2 and free_(x, z, .5)]      # where its toys live
print('the clearing: trees', scatter(125, 155.5, 172, -28, 37, 2.9, lambda x, z: VILLAGE[2]+1.5*sin(x*.4+z*.3) < v_(x, z) < VILLAGE[2]+8.5 and not (x > 139 and abs(z-4.1) < (4.6 if x < 163 else 9)) and not near_new(x, z) and tall_(x, z) < .02 and all(hypot(x-p[0], z-p[1]) > 2.6 for p in ring), lambda x, z: tree_(taiga(), x, z)),
    'grass', scatter(150, 120, 163, -16, 24, .7, lambda x, z: v_(x, z) < VILLAGE[2]+1 and v_(x, z) > 7 and not in_farm(x, z, .3) and abs(x-float(brook(z))) > 1.3 and not homes_(x, z, 3.6) and not any(FRONT(x, z, h) for h in (LOGHOUSE, STUMP, NIGHTSHOP, LOG2, FOREST2, OLDHOME, MENDSHOP)) and hypot(x-MEND_CHEST[0], z-MEND_CHEST[1]) > 2.6 and hypot(x-HBX, z-HBZ) > 1.5 and abs(z-4) > 2.1 and abs(x-VX) > (2.2 if abs(z-VZ) < ARM-2.5 else 3.2), lambda x, z: add('grass_flowers' if rn.random() < .25 else 'grass_tuft', x, z, rn.uniform(0, 360), rn.uniform(.7, 1.3))))
r5 = random.Random(21)                                     # grass and flowers on both banks, and between the cottage, the tower and the road
for k in range(64):
    z = r5.uniform(-15, 23); x = float(brook(z))+r5.choice((-1, 1))*(float(brook_w(z))+r5.uniform(.30, .95))
    if abs(z-4) > 2.0: add('grass_flowers' if k % 4 == 0 else 'grass_tuft', round(x, 2), round(z, 2), r5.uniform(0, 360), r5.uniform(.8, 1.35))
for k in range(60):
    x, z = r5.uniform(153.6, 163.6), r5.uniform(-4, 11.4)
    if abs(z-4.1) > 2.3 and hypot(x-LOOKOUT[0], z-LOOKOUT[1]) > 2.1 and not (abs(x-COTTAGE[0]) < 1.5 and z > 9): add('grass_flowers' if k % 5 == 0 else 'grass_tuft', round(x, 2), round(z, 2), r5.uniform(0, 360), r5.uniform(.7, 1.25))
patches += [['dirt', COTTAGE[0]+.15*(-1)**i, round(6.3+1.25*i, 2), .80, 1.0, .013+.002*i, 0] for i in range(4)]      # trodden earth up to the cottage's door
next_way = [[round(float(x), 2), round(float(z), 2)] for L_ in (UP_, DOWN_) for x, z, _h in L_ if z < 47 and x > 184]      # where the toys of the pass live too
den_way = [[x, z] for x in np.arange(233.5, 250.1, 1.5).round(2).tolist() for z in np.arange(5, 25.1, 1.5).round(2).tolist() if float(ground_(x, z)) < -1.1 and hypot(x-hole[0], z-hole[1]) > 3.5 and not any(abs(x-b[0]) < b[2]+.5 and abs(z-b[1]) < b[3]+.5 for b in boxes)]      # the hollow: only yetis and bears
# ---- the path north (mountain_shape.py: NPATH): thick taiga on both sides, a few trees right in the middle of it, which you walk around, and boulders across its end, for now. The railway goes on beside it, further north than before
rn = random.Random(63); nw_ = lambda x, z: float(northwood(x, z)); both_ = lambda x, z: min(nw_(x, z), float(wildwood(x, z))); np_ = [(float(p[0]), float(p[1])) for p in NPATH]; n_way = lambda x, z: min(hypot(x-a, z-b) for a, b in np_)
ring[:] = [p for p in ring if not (float(wildwood(p[0], p[1])) > 1.5 and nw_(p[0], p[1]) < 1.6 and p[1] < -20) and not (abs(p[0]-TRACK) < 2.8 and -50 < p[1] < -43)]
for k_ in ('tree_fir', 'tree_birch', 'tree_poplar', 'tree_dead'): put[k_] = [p for p in put[k_] if not (p[0] > 99 and p[1] < -20 and float(wildwood(p[0], p[1])) > 1.5 and nw_(p[0], p[1]) < 1.6)]
patches += [['turf', 74, -85, 24, 37, 0, 2.3], ['turf', 141, -92, 43, 30, 0, 2.3]]
MID = [(k, *np_[i], s) for k, i, s in (('tree_birch', 26, 1.2), ('tree_fir', 52, 1.05), ('tree_poplar', 78, 1.05), ('tree_fir', 82, .6), ('tree_birch', 102, 1.0))]; MID[3] = ('tree_fir', MID[2][1]+.55, MID[2][2]-1.25, .6)
for i, (x, z) in enumerate(np_[::2]):
    wide = max(0, 1-min(hypot(x-m[1], z-m[2]) for m in MID)/3.2); a, b = np_[min(2*i+1, len(np_)-1)], np_[max(0, 2*i-1)]; l = hypot(a[0]-b[0], a[1]-b[1]); nx, nz = -(a[1]-b[1])/l, (a[0]-b[0])/l
    for s in ((-1, 1) if wide > .05 else (0,)): patches.append(['dirt', round(x+s*nx*1.35*wide, 2), round(z+s*nz*1.35*wide, 2), round(1.25+.12*(i % 3), 2), round(1.25+.10*(i % 4), 2), round(.012+.0025*((i*2+(s > 0)) % 5), 4), 0])
for k, x, z, s in MID: placed.append((x, z)); tree_(k, x, z, s); box(round(x, 2), round(z, 2), .24, .24, 5)
for x, z, s in ((NEND[0]-1.9, NEND[1]-.9, 1.9), (NEND[0]-3.2, NEND[1]+1.4, 1.5), (NEND[0]-.6, NEND[1]-3.2, 1.55), (NEND[0]-3.6, NEND[1]-2.6, 2.1), (NEND[0]-4.6, NEND[1]+3.4, 1.2), (NEND[0]+1.1, NEND[1]-4.9, 1.15)): placed.append((x, z)); add('rock_round', round(x, 2), round(z, 2), rn.uniform(0, 360), s); box(round(x, 2), round(z, 2), .66*s, .66*s, round(.8*s, 2))
for i, s in ((14, 1), (40, -1), (68, 1)): (x, z), a, b = np_[i], np_[i+1], np_[i-1]; l = hypot(a[0]-b[0], a[1]-b[1]); q = (round(x-s*2.1*(a[1]-b[1])/l, 2), round(z+s*2.1*(a[0]-b[0])/l, 2)); placed.append(q); way_lantern(*q, x, z)
side_ = lambda x, z: z < -27 and both_(x, z) == nw_(x, z) and float(wildwood(x, z)) > -.6
print('the path north: trees you can walk between', scatter(34, 108, 150, -80, -27, 2.9, lambda x, z: side_(x, z) and nw_(x, z) < -.5 and n_way(x, z) > 2.7 and free_(x, z, .6), lambda x, z: wood_tree(taiga(), x, z)), 'bushes', scatter(9, 108, 150, -80, -27, 2.2, lambda x, z: side_(x, z) and nw_(x, z) < -.5 and n_way(x, z) > 2.3 and free_(x, z, .7), wood_bush), 'rocks', scatter(8, 108, 150, -80, -27, 2.2, lambda x, z: side_(x, z) and nw_(x, z) < -.5 and n_way(x, z) > 2.3 and free_(x, z, .7), wood_rock),
    'thick wood', scatter(190, 104, 160, -92, -27, 2.3, lambda x, z: .9 < both_(x, z) < 9 and nw_(x, z) < 9 and not (n_way(x, z) < 2.0) and abs(x-float(brook(max(z, -36)))) > (1.8 if z > -38 else -1), lambda x, z: tree_(taiga() if both_(x, z) < 4 else 'tree_fir', x, z)), 'behind it', scatter(120, 104, 176, -104, -36, 3.0, lambda x, z: 9 < both_(x, z) < 22 and nw_(x, z) < 30 and tall_(x, z) < .02 and all(hypot(x-p[0], z-p[1]) > 2.6 for p in ring[-400:]), lambda x, z: tree_('tree_fir', x, z)),
    'grass', scatter(150, 108, 150, -80, -26, .8, lambda x, z: side_(x, z) and nw_(x, z) < .8 and n_way(x, z) > 1.5 and free_(x, z, .15), lambda x, z: add('grass_flowers' if rn.random() < .2 else 'grass_tuft', x, z, rn.uniform(0, 360), rn.uniform(.7, 1.3))))
for i in range(30): add('track', TRACK, -45.6-2.4*i)
print('along the railway: firs', scatter(105, 84, 109, -116, -42, 2.4, lambda x, z: (x < 93.3 or x > 98.8) and n_way(x, z) > 2.6 and both_(x, z) > 2 and all(hypot(x-p[0], z-p[1]) > 2.2 for p in ring), lambda x, z: tree_('tree_fir', x, z)), 'at its end', scatter(9, 90, 102, -121, -116.5, 1.6, lambda x, z: True, lambda x, z: tree_('tree_fir', x, z)))
# ---- what stands where the thin strip of mountains is now: the trees at its foot climb a little way up, the others make room
def climbers(L, k):
    for p in L:
        h = float(ridgeh(p[0], p[1])) if STRIP[0] < p[0] < STRIP[1] and STRIP[2] < p[1] < STRIP[3] else -1
        if h < .02: yield p
        elif h < 4.2 and p[0] < 168: add('tree_fir' if k == 'ring' else k, p[0], p[1], p[2], p[3], 1, round(h-.15, 2))
up_ = {k: list(put[k]) for k in ('tree_fir', 'tree_birch', 'tree_poplar', 'tree_dead', 'grass_tuft', 'grass_flowers', 'rock_round', 'rock_tall')}
for k in up_: put[k] = []
for k in up_: stay = list(climbers(up_[k], k)) if 'tree' in k else [p for p in up_[k] if not (STRIP[0] < p[0] < STRIP[1] and STRIP[2] < p[1] < STRIP[3] and ridgeh(p[0], p[1]) > .02)]; put[k] += stay
n_ = len(ring); ring[:] = list(climbers(list(ring), 'ring')); print('the thin strip: trees moved up or away', n_-len(ring), 'solid things under it', [b for b in boxes if b[4] == 6 and STRIP[0] < b[0] < STRIP[1] and float(ridgeh(b[0], b[1]-b[3])) > .1 or b[4] == 6 and STRIP[0] < b[0] < STRIP[1] and float(ridgeh(b[0], b[1]+b[3])) > .1])
# trees close beside the road, mostly firs and a poplar now and then, and a few more firs round the second fork
rn = random.Random(12); by_road = lambda x, z: -1.8 < float(rim(x, z)) < 2.6 and 2.45 < n_off(x, z) < 6 and steep_(x, z) < 2.6 and hypot(x-SLIDE[0], z-SLIDE[1]) > 5.5 and hypot(x-FORK_SIGN[0], z-FORK_SIGN[1]) > 2.6; from_fork = lambda x, z: hypot(x-FORK_SIGN[0], z-FORK_SIGN[1]-1.5); kinds = iter(('tree_snow', 'tree_snow', 'tree_poplar', 'tree_snow')*9)
at_ = []; print('beside the road: firs at the fork', scatter(7, 217, 237, 20, 40, 2.3, lambda x, z: by_road(x, z) and from_fork(x, z) < 9.5, lambda x, z: (at_.append((x, z)), tree_('tree_snow', x, z, rn.uniform(.8, 1.25)))),
    'along it', scatter(20, 168, 237, 2, 49, 2.6, lambda x, z: by_road(x, z) and from_fork(x, z) > 9.5, lambda x, z: (at_.append((x, z)), tree_(next(kinds), x, z, rn.uniform(.8, 1.15)))), [(round(x), round(z)) for x, z in at_])
bad3 = [p for p in PLAN['fly']['places'] if any(abs(p[1]-b_[0]) < b_[2]+.45 and abs(p[2]-b_[1]) < b_[3]+.45 for b_ in boxes)]; print('landing places that are blocked', bad3)
NORTHWAY['need'] = PLAN['ids']['boss']
# where you wake up after losing a battle: at the last of these you came by. area = x from, to, z from, to (the first that fits counts); guess = for saves that don't know yet; need = only with this upgrade
HAVENS = [{'name': 'Pine Block Village', 'at': [0, 3.4], 'face': 0, 'area': [-31, 22, -31, 26], 'woke': 'You wake up in Pine Block Village, good as new.'},
    {'name': 'Pine Block Station', 'at': [73.9, 2.2], 'face': 90, 'area': [69, 98, -14, 10], 'guess': [50, 100, -20, 35], 'woke': 'You wake up at Pine Block Station, good as new.'},
    {'name': 'Lantern Village', 'at': [139.0, 10.0], 'face': 180, 'area': [121, 157, -13, 21], 'guess': [97, 165, -86, 48], 'woke': 'You wake up by the great lantern, good as new.'},
    {'name': 'Clock Repair', 'at': [56.2, 85.9], 'face': 90, 'area': [42, 61, 80, 91], 'woke': 'You wake up outside Clock Repair, good as new.'},
    {'name': 'Minute City', 'at': [78.93, 83.0], 'face': 0, 'area': [42, 99, 72, 134], 'guess': [19, 257, 57, 134], 'woke': 'You wake up in Minute City, good as new.'},
    {'name': 'South Road', 'at': [-7.4, 33.6], 'face': 180, 'area': [-14, 10, 29, 48], 'guess': [-14, 20, 27, 134], 'woke': "You wake up outside Bobbin and Rivet's repair shop, good as new."},
    {'name': "Brass's Cabin", 'at': [186.6, 50.6], 'face': 180, 'area': [174, 200, 38, 60], 'guess': [165, 257, -10, 57], 'woke': "You wake up by Brass's fire, good as new."},
    {'name': 'Rat Hideout', 'at': [234.4, 68.2], 'face': 180, 'area': [226, 244, 60, 82], 'need': PLAN['upgrade'], 'woke': 'You wake up outside the hideout, good as new.'}]
print('places to wake up that are blocked', [h['name'] for h in HAVENS if any(abs(h['at'][0]-b_[0]) < b_[2]+.45 and abs(h['at'][1]-b_[1]) < b_[3]+.45 for b_ in boxes)])
json.dump({'farm': FAVOR, 'havens': HAVENS, 'humps': humps, 'sweets': [SWEETS, OLD, FARMERS], 'north': NORTHWAY, 'next_way': next_way, 'den_way': den_way, 'wood_way': wood_way, 'wood': {'at': list(VILLAGE[:2]), 'edge': 21.3}, 'hideout': PLAN, 'howard': HOWARD, 'perch': PERCH, 'short': SHORT, 'pond': POND, 'quests': QUESTS, 'repairs': REPAIRS, 'bertram': BERT, 'start': START, 'levels': LEVELS, 'rooms': ROOMS, 'ring': ring, 'raised': raised, 'hills': hills, 'chests': chests, 'stall2': STALL2, 'counters': COUNTERS, 'patches': patches, 'arenas': arenas, 'trail2': trail2, 'trail3': [[round(x, 2), round(z, 2)] for x, z in trail3 if x < 42], 'trail4': trail4, 'trail5': trail5, 'hut_way': hut_way, 'errand': ERRAND, 'walls': WALLS, 'ground': GROUND, 'square': FX, 'south': SOUTH, 'town': TOWN, 'lanes': LANES, 'bridge': BRIDGE, 'orders': ORDERS, 'east': EAST, 'benches': benches, 'trail': trail, 'pebbles': pebbles, 'doors': doors, 'road': ROAD, 'end': END, 'half': HALF, 'put': put, 'boxes': boxes, 'npcs': npcs, 'lamps': lamps, 'picks': picks, 'orbs': orbs, 'train': train, 'dirt': dirt, 'lawns': lawns, 'paths': paths}, open(OUT, 'w'), separators=(',', ':'))
bad = [(n['name'], r) for n in npcs for r in n['route'] if any(abs(r[0]-b[0]) < b[2]+.3 and abs(r[1]-b[1]) < b[3]+.3 for b in boxes)]
print({k: len(v) for k, v in put.items()}, 'boxes', len(boxes), 'dirt', len(dirt), 'npcs', len(npcs), 'blocked npcs', bad)
hs = [b for b in boxes if b[4] == 6]; print('house overlaps', [(i, j) for i in range(len(hs)) for j in range(i) if abs(hs[i][0]-hs[j][0]) < hs[i][2]+hs[j][2] and abs(hs[i][1]-hs[j][1]) < hs[i][3]+hs[j][3]])
# quick map to look at
try:
    s = 12; L = HALF+4; W = lambda v: round((v+L)*s, 1); C = {'house_cottage': '#e8c33a', 'house_lodge': '#7a4a22', 'house_round': '#2a59b5', 'house_player': '#c22', 'tree_fir': '#0d5232', 'tree_apple': '#66a32c', 'bush_berry': '#a32', 'bush_flower': '#e78bb0', 'streetlight': '#fb0'}
    R = {'tree_fir': 1.9, 'tree_apple': 2, 'bush_berry': .5, 'bush_flower': .5, 'streetlight': .4}; o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{2*L*s}" height="{2*L*s}"><rect width="100%" height="100%" fill="#a9c48a"/>']
    for q in dirt: o.append(f'<ellipse cx="{W(q[0])}" cy="{W(q[1])}" rx="{q[2]*s/2*.8}" ry="{q[3]*s/2*.8}" transform="rotate({-q[4]} {W(q[0])} {W(q[1])})" fill="#b8925f"/>')
    for hx, hz in ((ROAD, END), (END, ROAD)): o.append(f'<rect x="{W(-hx)}" y="{W(-hz)}" width="{2*hx*s}" height="{2*hz*s}" fill="#888"/>')
    for b in boxes: o.append(f'<rect x="{W(b[0]-b[2])}" y="{W(b[1]-b[3])}" width="{2*b[2]*s}" height="{2*b[3]*s}" fill="{"#fff" if b[4] == 1.3 else "#543"}"/>')
    for k_, v in put.items():
        if k_ in R: o += [f'<circle cx="{W(p[0])}" cy="{W(p[1])}" r="{R[k_]*p[3]*s}" fill="{C[k_]}" fill-opacity=".7"/>' for p in v]
        elif k_ in C: o += [f'<circle cx="{W(p[0])}" cy="{W(p[1])}" r="20" fill="{C[k_]}"/><line x1="{W(p[0])}" y1="{W(p[1])}" x2="{W(p[0]+4*sin(radians(p[2])))}" y2="{W(p[1]+4*cos(radians(p[2])))}" stroke="red" stroke-width="3"/>' for p in v]
    for q in npcs: o.append('<polyline fill="none" stroke="#f0f" stroke-width="3" points="'+' '.join(f'{W(a)},{W(b)}' for a, b in q['route'])+f'"/><circle cx="{W(q["route"][0][0])}" cy="{W(q["route"][0][1])}" r="5" fill="#f0f"/>')
    import sys; open(sys.argv[1], 'w').write('\n'.join(o)+'</svg>')
except IndexError: pass
