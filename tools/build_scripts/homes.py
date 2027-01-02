# The insides of the village's houses, each a home that fits who lives there (all in game metres).
# blender -b --factory-startup --python homes.py -- kit pip|maple|figgy|ours          -> assets\models\<name>_inside.glb and test pictures <name>_*.png
#   pip: the round blue house, the lamp keeper's eight-sided room    maple: the brown lodge, the toy mender's workshop    figgy: the yellow cottage, all real pine
#   post, shop, clockshop, tower1, tower2, tower3: the post office, the keepsake shop, the clock repair shop and the tower's three floors (what is in them: town_rooms.py)
#   market, clocktower, hickory, repair: the market hall, the foot of the clock tower, the brown house and the toy repair shop in Minute City (city_rooms.py)
#   clocktop, nine1, nine2, nine3: behind the faces of the clock tower, and the three floors of the tall house, number 9 (tall_rooms.py)
#   howard: the gray house across from the players' own (howard_house.py)
#   huthall, hutclocks, hutrocks, hutboss: inside the rat soldiers' cabin on the mountain (hut_rooms.py)
#   nightshop: The Night Light, the shop in Lantern Village (night_room.py)
#   dill: the tree stump house in Lantern Village, where the farmer lives (dill_room.py)
#   heather, thistle: in Lantern Village, the old couple's brown house (heather_room.py) and the quiet cottage of Thistle, who sweeps the paths (thistle_room.py)
#   ours: the house of the three nutcrackers you play as (player_house.py), where the game begins
# The door is in the -Y wall. Walls are parts of their own, as in station_inside.py, whose helpers this borrows (and a few of house_inside.py's).
# Sizes, solid boxes, seats, the little fir and the lamps' light are in layout.py ("the homes on the east road")
import ast, json
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'; WHO = [q for q in ('pip', 'maple', 'figgy', 'ours', 'howard', 'post', 'shop', 'tower1', 'tower2', 'tower3', 'clockshop', 'market', 'clocktower', 'hickory', 'clocktop', 'nine1', 'nine2', 'nine3', 'repair', 'huthall', 'hutclocks', 'hutrocks', 'hutboss', 'nightshop', 'dill', 'heather', 'thistle') if q in __import__('sys').argv][0]
exec(open(BS+'station_inside.py', encoding='utf8').read().split("\nroot = empty('station_inside')")[0])
for r in WAYS:                                             # the station's own doors stay out of it
    for o in list(r.children)+[r]: bpy.data.objects.remove(o)
src = open(BS+'house_inside.py', encoding='utf8').read()
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in ('plate', 'mug', 'leg', 'chair', 'paper'): exec(ast.get_source_segment(src, n))
W, D, H = {'pip': (3.7, 3.7, 3.5), 'maple': (4.3, 3.3, 3.5), 'figgy': (3.9, 3.1, 3.3), 'ours': (4.3, 3.4, 3.5), 'howard': (4.3, 3.4, 3.5), 'post': (4.8, 3.5, 3.7), 'shop': (4.0, 3.3, 3.6), 'tower1': (3.6, 3.4, 3.5), 'tower2': (3.5, 3.2, 3.5), 'tower3': (3.3, 3.0, 3.5), 'clockshop': (4.2, 3.4, 3.7), 'market': (4.4, 3.3, 3.7), 'clocktower': (3.7, 3.5, 4.7), 'hickory': (4.3, 3.3, 3.5), 'clocktop': (3.2, 3.2, 4.2), 'nine1': (3.5, 3.0, 3.5), 'nine2': (3.5, 3.0, 3.5), 'nine3': (3.5, 3.0, 3.5), 'repair': (4.4, 3.3, 3.7), 'huthall': (3.0, 2.6, 2.7), 'hutclocks': (2.7, 2.4, 2.7), 'hutrocks': (2.7, 2.4, 2.7), 'hutboss': (4.3, 3.6, 3.0), 'nightshop': (3.7, 3.1, 3.5), 'dill': (3.8, 3.2, 3.5), 'heather': (4.3, 3.3, 3.5), 'thistle': (3.8, 3.1, 3.5)}[WHO]
WALL = {'Back': T3((0, D, 0)), 'Front': T3((0, -D, 0)) @ RZ(pi), 'Right': T3((W, 0, 0)) @ RZ(-pi/2), 'Left': T3((-W, 0, 0)) @ RZ(pi/2)}      # each is built facing -Y
if WHO == 'pip':                                           # eight sides: the four corners are walls as well
    for n, x, y, a in (('BackRight', 1, 1, -pi/4), ('BackLeft', -1, 1, pi/4), ('FrontRight', 1, -1, -3*pi/4), ('FrontLeft', -1, -1, 3*pi/4)): WALL[n] = T3((x*W/2**.5, y*W/2**.5, 0)) @ RZ(a)
G = {k: [] for k in WALL}; F = []; f = []; c = []; EXTRA = {}          # what hangs on each wall (and anything tall against it: it hides along with the wall), furniture on the floor, the floor, the ceiling
rnd = random.Random(7); GLASS = mat('LampGlass', (.42, .55, .60), 0, .25); BLUEP = mat('Blueprint', (.035, .13, .36), 0, .85); CHALK = mat('Chalk', (.72, .80, .88), 0, .9)

# ------------------------------------------------ things more than one home has
def rnd_window(r): return [cyl((0, -.05, 0), r+.13, .12, OAK, 'Y', 28), cyl((0, -.105, 0), r+.03, .03, GOLD, 'Y', 28), cyl((0, -.115, 0), r, .03, DUSK, 'Y', 28), bx((0, -.135, 0), (.05, .03, 2*r), OAK), bx((0, -.135, 0), (2*r, .03, .05), OAK)]
def front_door(col, light, like='plain'):
    global board; keep, board = board, lambda *a: []; w = doorway('Front', 'Front', col, light, '', like); board = keep; return w
def boards_floor(ms, n=16, wide=0):
    g = [bx((0, 0, -.08), (2*W+.32, 2*D+.32, .06), UMBER)]
    for k in range(n): y = -D+2*D*(k+.5)/n; m = rnd.uniform(-2, 2); g += [bx(((a+b)/2, y, -.03), (b-a-.015, 2*D/n-.012, .06), rnd.choice(ms)) for a, b in ((-W, m), (m, W))]
    return g
def mat_(m, y): return [bx((0, y, .007), (1.20, .66, .014), m), rect(0, y, 1.08, .54, CC, .018), rect(0, y, 1.00, .46, m, .022)]+[dia(x, y, .10, .13, CC, .026) for x in (-.32, 0, .32)]
def hanging(x, y, z, m, seg=20): return [cyl((x, y, (H+z+.24)/2), .016, H-z-.24, BRASS, 'Z', 6), cyl((x, y, H-.02), .10, .05, BRASS, 'Z', 12), turned([(.36, 0), (.33, .05), (.14, .17), (.05, .23), (1e-4, .24)], m, (x, y, z), 'Z', seg), turned([(.362, -.012), (.375, 0), (.362, .012)], BRASS, (x, y, z), 'Z', seg), sphere((x, y, z+.01), .13, GLOW, 1, 8)]
def settee(M, m, wood=WALNUT):                             # its seat is as high as a bench's, so that the same sitting down works
    s_ = [bx((0, 0, .22), (1.78, .56, .22), wood, .015)]+[bx((s*.43, -.03, .385), (.84, .56, .13), m, .045) for s in (1, -1)]+[bx((s*.43, .235, .74), (.84, .13, .60), m, .05) for s in (1, -1)]+[bx((0, .30, .68), (1.84, .07, .82), wood, .015), bx((0, .29, 1.10), (1.90, .11, .06), OAK, .015)]
    for s in (1, -1): s_ += [bx((s*.90, .0, .44), (.10, .56, .50), wood, .015), cyl((s*.90, -.02, .70), .075, .60, m, 'Y', 12), sphere((s*.90, -.32, .70), .05, GOLD, .6, 6)]+[turned([(.03, 0), (.045, .05), (.035, .12)], UMBER, (s*.80, y, 0), 'Z', 8) for y in (-.20, .22)]
    return put(s_, M)
def bed(M, quilt, squares, wood=WALNUT, post_=UMBER):      # head towards +Y
    q_ = [bx((0, 0, .27), (1.04, 2.08, .20), wood, .01), bx((0, 0, .42), (.98, 2.00, .16), CREAM, .03), bx((0, -.24, .435), (1.05, 1.54, .175), quilt, .03), bx((0, .72, .545), (.74, .40, .13), CREAM, .05)]
    for s in (1, -1): q_ += [cyl((s*.52, 1.04, .56), .045, 1.12, post_, 'Z', 12), sphere((s*.52, 1.04, 1.16), .065, GOLD, 1, 8), cyl((s*.52, -1.04, .38), .045, .76, post_, 'Z', 12), sphere((s*.52, -1.04, .80), .065, GOLD, 1, 8)]
    q_ += [bx((0, 1.04, .70), (1.0, .05, .50), OAK, .01), bx((0, 1.04, .98), (1.0, .07, .06), wood, .01), bx((0, -1.04, .46), (1.0, .05, .26), OAK, .01), bx((0, -1.04, .61), (1.0, .07, .05), wood, .01)]
    return put(q_+squares, M)
def hearth(x):                                             # under the chimney you see on the roof; what stands on the mantel (z 1.285) is up to each home
    g = [bx((0, -.55, .04), (1.9, 1.10, .08), STONE, 0, 2.6)]+[bx((s*.62, -.35, .60), (.46, .70, 1.20), STONE, 0, 2.6) for s in (1, -1)]+[bx((0, -.35, 1.05), (.80, .70, .30), STONE, 0, 2.6), bx((0, -.24, (1.2+H)/2), (1.36, .48, H-1.2), STONE, 0, 2.6)]
    g += [bx((0, -.02, .5), (.82, .03, .9), COAL), bx((0, -.40, 1.24), (1.96, .84, .09), WALNUT, .012)]+[bx((s*.78, -.66, 1.13), (.12, .14, .16), OAK) for s in (1, -1)]
    g += [bx(None, (.62, .10, .10), BARK, 0, 0, T3((0, -.36+.1*i, .17+.07*(i % 2))) @ RZ(.35*i)) for i in (-1, 0, 1)]+[turned([(1e-4, 0), (r*.75, .05*h), (r, .28*h), (r*.55, .62*h), (1e-4, h)], m, (a, y, .20), 'Z', 10) for a, y, r, h, m in ((-.13, -.34, .10, .34, EMBER), (.12, -.32, .11, .40, EMBER), (0, -.42, .10, .30, GLOW), (.0, -.26, .12, .48, EMBER))]
    g += [cyl((a, -.78, .20), .016, .30, BRASS, 'Z', 6) for a in (-.34, .34)]+[sphere((a, -.78, .37), .04, BRASS, 1, 6) for a in (-.34, .34)]+[cyl((0, -.78, .24), .012, .68, BRASS, 'X', 6)]
    on('Back', x, 0, g); return T3((x, D, 1.285))
def firewood(x, y): return [cyl((x+.15*i+.075*(j % 2), y, .08+.13*j), .072, .44, BARK, 'Y', 9) for j in range(3) for i in range(3-j)]+[cyl((x+.15*i+.075*(j % 2), y-.225, .08+.13*j), .058, .012, PINE, 'Y', 9) for j in range(3) for i in range(3-j)]
def candle(x, y, z, h=.16): return [turned([(.06, 0), (.06, .02), (.02, .035), (.018, .10), (.045, .115), (.045, .13), (1e-4, .13)], BRASS, (x, y, z), 'Z', 10), cyl((x, y, z+.13+h/2), .024, h, CREAM, 'Z', 8), sphere((x, y, z+.155+h), .020, GLOW, 1.6, 6)]
def gear(r, m, n=12, t=.06, hub=BRASS):                    # a wooden cog, facing -Y round 0, 0
    p = []
    for k in range(n):
        for q, w in ((.86, -.34), (1.0, -.20), (1.0, .20), (.86, .34)): a = 2*pi*(k+w)/n; p.append((r*q*cos(a), r*q*sin(a)))
    return [prism(p, -t, 0, m, 0), cyl((0, -t-.012, 0), r*.62, .025, hub, 'Y', 20), cyl((0, -t-.026, 0), r*.50, .02, m, 'Y', 20), cyl((0, -t-.045, 0), r*.16, .05, hub, 'Y', 10)]
def windup(x, y, z, s=1, M=None): return put([cyl((0, 0, .10), .022, .20, BRASS, 'Z', 8)]+[turned([(.055, -.016), (.085, 0), (.055, .016), (.055, -.016)], BRASS, (q*.085, 0, .25), 'Y', 14) for q in (1, -1)], T3((x, y, z)) @ (M or Matrix()) @ Matrix.Scale(s, 4))
def bench_top(M, w, d, h, m=OAK, wood=WALNUT): return put([bx((0, 0, h-.035), (w, d, .07), m, .01), bx((0, 0, h-.12), (w-.12, d-.12, .10), wood), bx((0, .02, .20), (w-.14, d-.14, .04), m)]+[bx((s*(w/2-.09), t*(d/2-.09), (h-.07)/2), (.10, .10, h-.07), wood) for s in (1, -1) for t in (1, -1)], M)
def stool(x, y, m, h=.50): return [cyl((x, y, h), .21, .06, m, 'Z', 14)]+[cyl((x+.13*cos(a), y+.13*sin(a), h/2-.01), .022, h-.03, OAK, 'Z', 6) for a in (.8, 2.9, 5.0)]
def lantern(x, y, z, s=1, m=INK, lit=1, a=.4):             # a candle lantern, like the ones along the road
    g = [cyl((0, 0, .02), .10, .04, m, 'Z', 12), cyl((0, 0, .15), .070, .22, GLOW if lit else GLASS, 'Z', 12), turned([(.105, 0), (.075, .05), (.035, .085), (.030, .11), (1e-4, .11)], m, (0, 0, .26), 'Z', 12), pipe([(.055*cos(pi*i/6), 0, .355+.075*sin(pi*i/6)) for i in range(7)], .008, BRASS, 5)]
    return put(g+[cyl((.078*cos(b), .078*sin(b), .15), .008, .22, m if m is not INK else BRASS, 'Z', 5) for b in (a, a+pi/2, a+pi, a-pi/2)], T3((x, y, z)) @ Matrix.Scale(s, 4))
def hooks(x, z, n, w=1.0): return [bx((x, -.03, z), (w, .06, .13), WALNUT, .01)]+[pipe([(x+w*.8*(k/(n-1)-.5), -.05, z-.02), (x+w*.8*(k/(n-1)-.5), -.13, z-.03), (x+w*.8*(k/(n-1)-.5), -.15, z+.03)], .013, BRASS, 6) for k in range(n)]
def scarf(x, z, m, stripe=CREAM, y=-.13): return [bx((x-.045, y, z-.24), (.10, .03, .56), m), bx((x+.05, y+.01, z-.17), (.10, .03, .42), m)]+[bx((x-.045, y-.003, z-q), (.104, .032, .04), stripe) for q in (.40, .47)]+[bx((x+.05, y+.007, z-q), (.104, .032, .04), stripe) for q in (.26, .33)]
def round_(r, m, z, n=32): return poly([(r*cos(2*pi*k/n), r*sin(2*pi*k/n)) for k in range(n)], m, z)
def sign_(words, w, h, size, m=RED, col=IVORY): return [bx((0, -.03, 0), (w, .06, h), m, .012), bx((0, -.035, h/2), (w+.05, .08, .035), BRASS), bx((0, -.035, -h/2), (w+.05, .08, .035), BRASS), xform(text(words, size, col, .01), T3((0, -.066, 0)))]
def pot(x, y): return [turned([(1e-4, 0), (.20, 0), (.27, .34), (.30, .35), (.30, .42), (.25, .42), (.24, .36), (1e-4, .36)], RED, (x, y, 0), 'Z', 18), turned([(.245, .17), (.255, .19), (.262, .23)], CREAM, (x, y, 0), 'Z', 18)]

# ================================================ Pip, who keeps the lamps lit
if WHO == 'pip':
    SIDE_ = 2*W*math.tan(pi/8)                             # how wide each of the eight walls is
    def wall8(name, gap=0):
        g = [bx((0, .08, H/2), (SIDE_+.13, .16, H), PLASTER)]
        for a, b in ((-SIDE_/2, -gap), (gap, SIDE_/2)):
            n = round((b-a)/.30); g += [bx((a+(b-a)*(k+.5)/n, -.015, .60), ((b-a)/n-.018, .05, 1.0), BLUE if k % 2 else CREAM) for k in range(n)]+[bx(((a+b)/2, -.05, z), (b-a, t, h), m) for z, h, t, m in ((.07, .14, .10, CREAM), (1.13, .07, .12, CREAM), (1.185, .04, .13, GOLD))]
        on(name, 0, 0, g+[bx((0, -.04, H-.16), (SIDE_, .08, .32), CREAM), bx((0, -.05, H-.34), (SIDE_, .10, .045), GOLD)]+[sphere(((k-2)*.62, -.085, H-.16), .052, RED, 1, 8) for k in range(5)])      # the same band and red beads as outside
    for k in WALL: wall8(k, .80 if k == 'Front' else 0)
    WAYS = [front_door(RED, RED2)]
    for k in ('Back', 'FrontRight', 'BackRight'): on(k, 0, 1.95, rnd_window(.42))
    # the lamp rounds: a map of the village with a gold light for every lamp that stands there
    M_ = json.load(open(r'C:\BlenderAndAI\assets\village.json')); b = [bx((0, -.03, 0), (1.86, .06, 1.62), WALNUT, .01), bx((0, -.065, 0), (1.74, .02, 1.50), PAPER), bx((0, -.078, .60), (1.62, .012, .24), BLUE), xform(text('Lamp Rounds', .19, IVORY, .01), T3((0, -.092, .60)))]
    q = .0225; b += [bx((0, -.078, -.13), (46*q, .008, 3.4*q), STONE), bx((0, -.0785, -.13), (3.4*q, .008, 46*q), STONE)]
    b += [bx((p[0]*q, -.080, -p[1]*q-.13), (.10, .014, .10), {'house_round': BLUE, 'house_lodge': WALNUT, 'house_cottage': YEL}[d]) for d in ('house_round', 'house_lodge', 'house_cottage') for p in M_['put'][d] if abs(p[0]) < 30]
    LA = sorted((round(l[0], 1), round(l[2], 1)) for l in M_['lamps'] if abs(l[0]) < 26 and abs(l[2]) < 26); print('lamps on the map', len(LA))
    b += [cyl((x*q, -.088, -z*q-.13), .026, .02, GOLD, 'Y', 10) for x, z in LA]+[xform(text('every one, every night', .085, INK, .008, 'georgiai.ttf'), T3((0, -.080, -.69)))]
    on('Left', 0, 2.10, b)
    # the bench where lamps get mended, and the big one off the road that stands on it
    F += bench_top(T3((0, 3.28, 0)), 2.3, .70, .82)+stool(-.35, 2.58, RED)
    F += lantern(.28, 3.30, .82, 2.0, INK, 1)+lantern(-.62, 3.34, .82, 1.0, BRASS, 0)+lantern(-.92, 3.20, .82, .85, RED, 0)+[bx(None, (.16, .012, .24), GLASS, 0, 0, T3((-.30, 3.42, .95)) @ R3(-.25, 4, 'X'))]
    F += [cyl((-.30+.05*k, 3.10, .835), .010, .20, CREAM, 'Y', 6) for k in range(4)]+[turned([(1e-4, 0), (.09, 0), (.10, .10), (.03, .19), (.012, .30), (1e-4, .30)], BRASS, (.82, 3.32, .82), 'Z', 14), pipe([(.90, 3.32, .88), (.98, 3.32, 1.0), (1.05, 3.32, 1.16)], .012, BRASS, 6)]+[bx((.78, 3.08, .835), (.26, .05, .03), OAK), bx((.62, 3.08, .835), (.08, .035, .02), IRON)]
    # a wall of lanterns, every colour the village has ever had
    s_ = [bx((0, -.02, 1.12), (2.0, .04, 2.24), BLUE)]+[bx((s*1.0, -.20, 1.12), (.06, .40, 2.24), CREAM) for s in (1, -1)]+[bx((0, -.20, z), (2.0, .40, .05), OAK) for z in (.10, .68, 1.26, 1.80)]+[bx((0, -.21, 2.26), (2.14, .46, .07), CREAM, .01), bx((0, -.22, 2.31), (2.18, .48, .03), GOLD)]
    for j, z in enumerate((.125, .705, 1.285)):
        for k in range(4): s_ += lantern(-.72+.48*k+rnd.uniform(-.03, .03), -.21, z, 1.05+.12*((j+k) % 2), (RED, INK, GREEN, YEL, BLUE, BRASS)[(k*2+j*3+(j == 1)) % 6], (j*3+k*2+j) % 5 != 0)
    s_ += [q_ for k in range(5) for q_ in [cyl((-.75+.13*k, -.20, 1.925), .045, .20, CREAM, 'Z', 8), sphere((-.75+.13*k, -.20, 2.035), .010, INK, 1.6, 5)]]+[bx((.45, -.20, 1.92), (.60, .28, .19), OAK), bx((.45, -.345, 1.92), (.34, .012, .10), PAPER), xform(text('Wicks', .085, INK, .006), T3((.45, -.354, 1.92)))]
    G['BackLeft'] += put(s_, WALL['BackLeft'] @ T3((0, -.05, 0)))
    # barrels of lamp oil by the other corner
    def barrel(x, y, m=OAK): return [turned([(1e-4, 0), (.22, 0), (.27, .16), (.285, .34), (.27, .52), (.22, .68), (.20, .68), (.195, .65), (1e-4, .65)], m, (x, y, 0), 'Z', 18)]+[turned([(r, z-.022), (r+.008, z), (r, z+.022)], BRASS, (x, y, 0), 'Z', 18) for r, z in ((.252, .10), (.284, .27), (.284, .42), (.250, .59))]
    F += put(barrel(-.36, 0)+barrel(.32, .02)+[bx((-.36, -.285, .345), (.24, .012, .13), PAPER), xform(text('Oil', .10, INK, .006), T3((-.36, -.293, .345)))]+[turned([(.02, 0), (.025, .08), (.12, .20), (.11, .20), (1e-4, .09)], BRASS, (.32, .02, .62), 'Z', 14)]+lantern(-.36, .02, .67, 1.1, YEL, 1), WALL['BackRight'] @ T3((0, -.38, 0)))
    # the bed, its quilt full of stars
    F += bed(T3((3.13, 0, 0)), CB, [q_ for i in range(3) for j in range(4) for q_ in [star_((i-1)*.31, -.86+j*.36, .13, .45, 5, CG if (i+j) % 2 else CC, .5245)]], CREAM, BLUE)
    F += settee(T3((-3.20, 0, 0)) @ RZ(pi/2), CR, CREAM)
    # the ladder and the long pole with a flame on it, by the door
    l_ = [bx(None, (.06, .05, 2.75), OAK, 0, 0, T3((s*.21, 0, 1.37))) for s in (1, -1)]+[cyl((0, 0, .30+.31*k), .022, .42, PINE, 'X', 8) for k in range(8)]
    G['FrontLeft'] += put(put(l_, T3((-.45, -.44, 0)) @ R3(-.13, 4, 'X')), WALL['FrontLeft'])
    G['FrontLeft'] += put(put([cyl((0, 0, 1.2), .022, 2.4, WALNUT, 'Z', 8), turned([(.03, 0), (.045, .04), (.03, .09), (1e-4, .09)], BRASS, (0, 0, 2.38), 'Z', 10), sphere((0, 0, 2.52), .035, GLOW, 1.7, 8), pipe([(0, 0, 2.30), (.09, 0, 2.34), (.12, 0, 2.42), (.07, 0, 2.46)], .010, BRASS, 6)], T3((.25, -.34, 0)) @ R3(-.10, 4, 'X')), WALL['FrontLeft'])
    G['FrontLeft'] += put(lantern(.72, -.30, 0, 1.3, RED, 1), WALL['FrontLeft'])
    # hooks and a boot box under the front window; it is colder out there at night than you would think
    on('FrontRight', 0, 1.22, hooks(0, 0, 4, 1.4)+scarf(-.56, -.10, YEL, BLUE)+scarf(.18, -.10, RED)); F += put([bx((0, 0, .20), (1.10, .40, .36), BLUE, .012), bx((0, 0, .41), (1.16, .46, .06), OAK, .012)]+[bx((x, -.205, .22), (.08, .02, .38), GOLD) for x in (-.36, .36)]+lantern(.30, 0, .44, 1.0, GREEN, 1), WALL['FrontRight'] @ T3((0, -.30, 0)))
    # floor, and a round rug like a compass
    f += boards_floor((OAK, PINE, OAK), 18)+[turned([(1e-4, 0), (1.62, 0), (1.62, .014), (1e-4, .014)], CG, (0, 0, 0), 'Z', 40)]+[round_(r, m, z, 40) for r, m, z in ((1.56, CB, .018), (1.22, CC, .022), (1.16, CB, .026))]
    f += [star_(0, 0, 1.10, .42, 8, CG, .030), star_(0, 0, 1.00, .40, 8, CC, .034), star_(0, 0, .62, .55, 8, CR, .038), star_(0, 0, .30, .6, 8, CG, .042)]+[star_(1.39*cos(2*pi*k/16), 1.39*sin(2*pi*k/16), .085, .45, 5, CC if k % 2 else CG, .023) for k in range(16)]+mat_(CR, -3.1)
    # ceiling: beams like the spokes of a wheel, and a ring of six lanterns
    c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), CREAM)]+[bx(None, (2*W, .16, .16), OAK, 0, 0, T3((0, 0, H-.08)) @ RZ(pi/8+k*pi/4)) for k in range(4)]+[cyl((0, 0, H-.12), .30, .20, GOLD, 'Z', 20), cyl((0, 0, H-.38), .02, .55, BRASS, 'Z', 6), pipe([(.62*cos(2*pi*k/24), .62*sin(2*pi*k/24), 2.86) for k in range(25)], .035, WALNUT, 8)]
    for k in range(6): a = 2*pi*k/6; c += [bar((.60*cos(a), .60*sin(a), 2.88), (0, 0, 3.12), .014, .014, BRASS)]+lantern(.62*cos(a), .62*sin(a), 2.47, .95, (RED, GREEN, BLUE)[k % 3], 1)
    LIGHTS = ((0, 0, 2.35), (.28, 2.9, 1.5)); CAMS = (('desk', (-.2, -.6, 1.9), (-.5, 3.4, 1.4)), ('door', (.9, 2.6, 2.3), (-.5, -3, 1.1)))

# ================================================ Maple, who mends toys
if WHO == 'maple':
    def logs(name, w, gap=0):
        g = [bx((0, .08, H/2), (w+.32, .16, H), PLASTER)]
        for a, b in ((-w/2, -gap), (gap, w/2)): g += [cyl(((a+b)/2, .03, .16+.30*k), .16, b-a, WALNUT if k % 2 else UMBER, 'X', 14) for k in range(4)]+[bx(((a+b)/2, -.08, 1.24), (b-a, .16, .07), RED)]
        on(name, 0, 0, g+[bx((0, -t/2, z), (w, t, h), UMBER) for z, h, t in ((2.98, .07, .08), (H-.06, .12, .14))])
    logs('Back', 2*W); logs('Front', 2*W, .80); logs('Right', 2*D); logs('Left', 2*D); WAYS = [front_door(RED, RED2)]
    for w_, x in (('Front', 2.5), ('Front', -2.5), ('Right', .0)): on(w_, x, 1.38, window_(1.0, 1.45))
    # a wall of cogs over the workbench
    for x, z, r, m, n, a in ((-3.42, 2.42, .46, RED, 14, 0), (-2.66, 2.70, .36, YEL, 11, .2), (-2.10, 2.27, .36, BLUE, 11, .1), (-1.44, 2.62, .40, GREEN, 12, .15), (-.86, 2.20, .32, RED, 10, .05), (-2.78, 1.92, .26, CREAM, 8, .3)): on('Back', x, z, put(gear(r, m, n), R3(a, 4, 'Y')))
    on('Back', -1.62, 1.62, [bx((0, -.025, 0), (1.50, .05, .56), OAK, .008)]+[bx((x, -.07, .22), (.03, .06, .03), IRON) for x in (-.60, -.35, -.10, .20, .52)]      # tools on a board: hammer, screwdrivers, spanner, saw
        +[bx((-.60, -.08, 0), (.035, .035, .40), PINE), bx((-.60, -.08, .18), (.17, .06, .06), IRON)]+[q_ for x, m in ((-.35, RED), (-.22, BLUE), (-.09, YEL)) for q_ in (cyl((x, -.08, .12), .026, .16, m, 'Z', 8), cyl((x, -.08, -.06), .009, .22, STEEL, 'Z', 6))]
        +[bx((.16, -.08, .0), (.045, .02, .32), STEEL), cyl((.16, -.08, .18), .055, .025, STEEL, 'Y', 6), cyl((.16, -.08, -.18), .045, .025, STEEL, 'Y', 6), prism([(.32, -.10), (.66, -.02), (.66, .10), (.32, .12)], -.09, -.08, STEEL, 0), bx((.28, -.085, .01), (.10, .04, .24), OAK, .01)])
    B_ = T3((-2.15, 2.87, 0)); F += bench_top(B_, 3.3, .76, .86)+stool(-1.55, 2.20, GREEN, .52)+stool(-2.75, 2.20, RED, .52)
    t_ = [bx((-1.30, -.18, .95), (.20, .30, .18), IRON), bx((-1.30, -.40, .98), (.20, .06, .14), IRON), cyl((-1.30, -.46, .93), .014, .26, STEEL, 'X', 6)]                     # a vice
    # on the bench: a tin mouse with its cover off, a drum, a jar of keys, spare wheels, a lamp
    t_ += put([turned([(1e-4, -.26), (.10, -.24), (.17, -.10), (.18, .06), (.12, .20), (.03, .29), (1e-4, .30)], STEEL, (0, 0, .17), 'X', 16), sphere((.30, 0, .17), .028, INK, 1, 8)]+[cyl((.13, s*.11, .30), .07, .02, PINK, 'Y', 12) for s in (1, -1)]+[sphere((.22, s*.07, .22), .018, INK, 1, 6) for s in (1, -1)]+[cyl((x, s*.13, .05), .05, .03, RED, 'Y', 10) for x in (-.10, .12) for s in (1, -1)]+[pipe([(-.24, 0, .16), (-.36, 0, .12), (-.44, .04, .16), (-.50, .02, .24)], .012, PINK, 6)]+windup(-.05, 0, .33, .9), T3((-.55, -.05, .86)) @ RZ(-.35))
    t_ += put([cyl((0, 0, .13), .17, .22, RED, 'Z', 20), turned([(.18, .01), (.19, .03), (.18, .05)], GOLD, (0, 0, 0), 'Z', 20), turned([(.18, .21), (.19, .23), (.18, .25)], GOLD, (0, 0, 0), 'Z', 20), cyl((0, 0, .245), .165, .012, CREAM, 'Z', 20)]+[bar((.172*cos(a), .172*sin(a), .05), (.172*cos(a+.3), .172*sin(a+.3), .21), .012, .012, GOLD) for a in [2*pi*k/10 for k in range(10)]], T3((.10, .08, .86)))
    t_ += [turned([(1e-4, 0), (.09, 0), (.095, .16), (.075, .19), (1e-4, .19)], GLASS, (.52, .16, .86), 'Z', 14)]+[q_ for k in range(3) for q_ in windup(.49+.035*k, .14+.03*k, .98, .55, R3(.35*(k-1), 4, 'Y'))]+[q_ for k, (x, y, m) in enumerate(((.45, -.20, YEL), (.60, -.22, BLUE), (.52, -.12, RED))) for q_ in (cyl((x, y, .885+.035*(k == 2)), .065, .035, m, 'Z', 12), cyl((x, y, .89+.035*(k == 2)), .018, .04, BRASS, 'Z', 6))]
    t_ += [cyl((1.05, .16, .88), .09, .03, BRASS, 'Z', 14), cyl((1.05, .16, 1.03), .014, .30, BRASS, 'Z', 6), turned([(.15, 0), (.12, .11), (.06, .15), (1e-4, .155)], RED, (1.05, .16, 1.15), 'Z', 16), sphere((1.05, .16, 1.16), .055, GLOW, 1, 8)]+paper(.98, -.18, .864, .2, .30, .22, 3, BLUEP)+paper(1.24, -.10, .864, -.25, .22, .28, 4)
    F += put(t_, B_)
    # the forge that heats the room, with a kettle and spare toy parts along the mantel
    Q = hearth(2.2); G['Back'] += put([turned([(1e-4, 0), (.10, 0), (.13, .05), (.12, .14), (.06, .19), (1e-4, .20)], BLUE, (-.62, -.56, 0), 'Z', 14), pipe([(-.51, -.56, .09), (-.44, -.56, .14), (-.41, -.56, .19)], .016, BLUE, 6), pipe([(-.72, -.56, .15), (-.70, -.56, .27), (-.55, -.56, .27), (-.52, -.56, .15)], .010, BRASS, 5)]
        +[q_ for k, (m, z0) in enumerate(((RED, .10), (YEL, .085), (GREEN, .07), (BLUE, .055))) for q_ in (cyl((0, -.56, .045+.075*k), z0+.05, .07, m, 'Z', 16),)]+[sphere((0, -.56, .37), .06, GOLD, 1, 10)]+candle(.40, -.56, 0)+candle(.62, -.56, 0, .11), Q)+put(put(gear(.42, WALNUT, 14, .07), R3(.1, 4, 'Y')), T3((2.2, D-.48, 2.45)))
    F += firewood(.85, 2.85)
    F += settee(T3((3.80, .55, 0)) @ RZ(-pi/2), CN)
    # bins of scrap, one for every material a toy can be made of
    s_ = [bx((0, -.02, .92), (1.90, .04, 1.84), UMBER)]+[bx((s*.95, -.21, .92), (.06, .42, 1.84), RED) for s in (1, -1)]+[bx((0, -.21, z), (1.90, .42, .05), OAK) for z in (.08, .68, 1.28)]+[bx((0, -.22, 1.86), (2.02, .48, .06), OAK, .01)]
    def bin_(x, z, words, w): return [bx((x, -.385, z+.13), (w, .03, .26), PINE), bx((x, -.20, z+.10), (w-.02, .34, .20), WALNUT), bx((x, -.406, z+.12), (.34, .012, .13), PAPER), xform(text(words, .10, INK, .006), T3((x, -.415, z+.12)))]
    for x, z, words, w in ((-.47, 1.305, 'Glass', .88), (.47, 1.305, 'Paper', .88), (-.47, .705, 'Tin', .88), (.47, .705, 'Plush', .88), (0, .105, 'Wood', 1.80)): s_ += bin_(x, z, words, w)
    for k in range(5): s_ += [sphere((-.78+.15*k, -.24, 1.535), .075, (GLASS, CB, GLASS, PINEG2, GLASS)[k], 1, 8), cyl((.14+.15*k, -.24, 1.57), .05, .22, (PAPER, CREAM, PAPER, YEL, PAPER)[k], 'Y', 10), bx(None, (.15, .13, .10), (STEEL, BRASS, STEEL, IRON, STEEL)[k], 0, 0, T3((-.78+.15*k, -.24, .935)) @ RZ(.4*k)), sphere((.15+.16*k, -.24, .925), .09, (CR, CC, CN, CG, CR)[k], .8, 8)]
    for k in range(8): s_ += [bx(None, (.16, .15, .15), (RED, OAK, BLUE, PINE, YEL, WALNUT, GREEN, OAK)[k], 0, 0, T3((-.72+.205*k, -.24, .345)) @ R3(.3*k, 4, 'Y'))]
    s_ += [cyl((-.55+.62*k, -.22, 1.97), .15, .16, (BLUE, YEL)[k], 'Z', 16) for k in (0, 1)]+[bx((.62, -.22, 1.98), (.30, .26, .18), RED)]      # hat boxes and tins on top
    G['Right'] += put(s_, WALL['Right'] @ T3((2.10, -.14, 0)))
    # plans for toys on the left wall, and a toy box under them
    def plan(x, z, w, h, art, a=0): return put([bx((0, -.10, 0), (w, .012, h), BLUEP), bx((0, -.104, h/2-.04), (w-.06, .008, .012), CHALK), bx((0, -.104, -h/2+.04), (w-.06, .008, .012), CHALK), sphere((0, -.112, h/2-.012), .020, RED, 1, 6)]+art, T3((x, 0, z)) @ R3(a, 4, 'Y'))
    hoop = lambda x, z, r, m=CHALK: turned([(r-.008, -.004), (r+.008, -.004), (r+.008, .004), (r-.008, .004), (r-.008, -.004)], m, (x, -.110, z), 'Y', 20)
    ln = lambda x0, z0, x1, z1: bar((x0, -.110, z0), (x1, -.110, z1), .010, .010, CHALK)
    on('Left', 1.55, 2.12, [bx((0, -.045, 0), (2.20, .09, 1.36), OAK, .01), bx((0, -.092, 0), (2.06, .008, 1.22), PINE)]+plan(-.62, .05, .66, .90, [hoop(0, .08, .20), hoop(0, .08, .07)]+[ln(.20*cos(a), .08+.20*sin(a), .26*cos(a), .08+.26*sin(a)) for a in [2*pi*k/10 for k in range(10)]]+[ln(-.22, -.30, .22, -.30), ln(-.22, -.27, -.22, -.33), ln(.22, -.27, .22, -.33)], .05)
        +plan(.10, .12, .62, .74, [ln(-.20, -.10, .20, -.10), ln(-.20, -.10, -.20, .16), ln(-.20, .16, -.06, .16), ln(-.06, .16, -.06, .04), ln(-.06, .04, .20, .04), ln(.20, .04, .20, -.10), ln(.12, .04, .12, .18), hoop(-.13, -.17, .06), hoop(.03, -.17, .05), hoop(.15, -.17, .05)], -.04)
        +plan(.74, -.02, .52, .86, [hoop(0, .10, .13), hoop(-.12, .24, .05), hoop(.12, .24, .05), hoop(0, -.17, .17), hoop(-.05, .13, .012), hoop(.05, .13, .012)], .03)+[xform(text('Plans', .13, INK, .008), T3((.12, -.10, -.48)))])
    F += put([bx((0, 0, .24), (1.10, .52, .44), YEL, .012), bx((0, 0, .04), (1.14, .56, .08), RED), bx(None, (1.14, .56, .05), RED, .01, 0, T3((0, .30, .68)) @ R3(1.15, 4, 'X')), xform(text('Fixed!', .19, RED, .012), T3((0, -.265, .25)))]
        +[sphere((-.34, -.02, .50), .13, RED, 1, 12), sphere((.02, .06, .50), .14, BARK, 1, 12), sphere((-.07, .04, .63), .05, BARK, 1, 8), sphere((.11, .04, .63), .05, BARK, 1, 8), sphere((-.03, -.07, .53), .018, INK, 1, 6), sphere((.07, -.07, .53), .018, INK, 1, 6), bx(None, (.20, .20, .20), BLUE, .01, 0, T3((.36, .0, .49)) @ RZ(.4) @ R3(.3, 4, 'X'))], T3((-3.82, 1.30, 0)) @ RZ(pi/2))
    F += bed(T3((-3.62, -2.02, 0)) @ RZ(pi), CR, [rect((i-2)*.205, -.24+(j-3.5)*.19, .185, .17, (CG, CC, CB, CC)[(i+2*j) % 4], .5245) for i in range(5) for j in range(8)])
    # the big job in the middle of the floor: a horse on wheels, one of them still off
    h_ = [bx((0, 0, .17), (1.30, .46, .07), GREEN, .015)]+[q_ for x, y in ((-.45, .27), (.45, .27), (-.45, -.27)) for q_ in (cyl((x, y, .15), .15, .06, YEL, 'Y', 18), cyl((x, y, .15), .05, .08, BRASS, 'Y', 10))]+[cyl((x, 0, .15), .025, .56, IRON, 'Y', 6) for x in (-.45, .45)]
    h_ += [cyl((x, y, .43), .055, .50, CREAM, 'Z', 10) for x in (-.34, .34) for y in (-.13, .13)]+[cyl((x, y, .24), .062, .08, INK, 'Z', 10) for x in (-.34, .34) for y in (-.13, .13)]+[turned([(1e-4, -.50), (.16, -.46), (.225, -.28), (.21, 0), (.225, .28), (.16, .46), (1e-4, .50)], CREAM, (0, 0, .80), 'X', 20)]
    h_ += [prism([(.24, .86), (.46, .78), (.60, 1.12), (.62, 1.22), (.86, 1.10), (.90, 1.20), (.70, 1.44), (.56, 1.50), (.42, 1.40)], -.085, .085, CREAM, .02)]+[prism([(.22, .92), (.32, .90), (.49, 1.42), (.56, 1.53), (.48, 1.56), (.34, 1.38)], -.035, .035, RED, .01)]+[sphere((.66, s*.09, 1.33), .026, INK, 1, 8) for s in (1, -1)]+[bx((.80, 0, 1.19), (.035, .20, .16), RED)]
    h_ += [turned([(.232, -.17), (.245, -.15), (.245, .15), (.232, .17)], BLUE, (-.02, 0, .80), 'X', 20), bx((-.02, 0, 1.055), (.34, .26, .06), RED, .02), pipe([(-.48, 0, .86), (-.62, 0, .92), (-.70, 0, .78), (-.68, 0, .56)], .045, RED, 8)]+windup(-.02, -.22, .82, 1.5, R3(pi/2, 4, 'X'))
    h_ += [bx((.45, -.27, .05), (.20, .16, .10), OAK), cyl((.72, -.52, .035), .15, .06, YEL, 'Z', 18), cyl((.72, -.52, .045), .05, .08, BRASS, 'Z', 10), bx(None, (.05, .30, .03), STEEL, 0, 0, T3((.42, -.60, .02)) @ RZ(.6)), cyl((.10, -.56, .06), .09, .12, BLUE, 'Z', 12), cyl((.10, -.56, .122), .078, .006, RED, 'Z', 12)]
    HX, HY = .95, .15; F += put(h_, T3((HX, HY, .02)) @ RZ(.35))
    # floor: a patched round rug under the horse
    f += boards_floor((OAK, WALNUT, OAK, PINE), 16)+[xform(q_, T3((HX, HY, 0))) for q_ in [turned([(1e-4, 0), (1.32, 0), (1.32, .012), (1e-4, .012)], CC, (0, 0, 0), 'Z', 36)]+[round_(r, m, z, 36) for r, m, z in ((1.26, CR, .015), (1.02, CG, .018), (.96, CN, .021), (.66, CC, .024), (.60, CR, .027))]]+mat_(CN, -2.72)
    c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), PINE)]+[cyl((x, 0, H-.08), .12, 2*D, UMBER, 'Y', 12) for x in (-2.9, -1.0, 1.0, 2.9)]+hanging(-1.9, 1.7, 2.62, GREEN)+hanging(.7, -.2, 2.70, GREEN)
    LIGHTS = ((.7, -.2, 2.45), (-1.9, 1.7, 2.4), (2.2, 2.3, .8)); CAMS = (('desk', (-.8, -.6, 1.9), (-2.3, 3.2, 1.5)), ('door', (-1.6, 2.4, 2.4), (1.4, -3, .9)))

# ================================================ Figgy, whose house is real pine
if WHO == 'figgy':
    def planks(name, w, gap=0):                            # pine from floor to ceiling
        g = [bx((0, .10, H/2), (w+.32, .12, H), PINE)]; n = 11
        for k in range(n):
            z = H*(k+.5)/n; low = z < 2.62
            for a, b in (((-w/2, -gap), (gap, w/2)) if gap and low else ((-w/2, w/2),)): g.append(bx(((a+b)/2, .022, z), (b-a, .05, H/n-.018), PINE))
        for z, h, t in ((.08, .16, .07), (H-.07, .14, .10)):
            for s in ((1, -1) if gap and z < 2 else (0,)): l = w/2-gap if s else w; g.append(bx((s*(gap+l/2), -t/2, z), (l, t, h), GREEN))
        on(name, 0, 0, g)
    planks('Back', 2*W); planks('Front', 2*W, .80); planks('Right', 2*D); planks('Left', 2*D); WAYS = [front_door(GREEN, PINEG2)]
    def curtain(w, h, m): return [cyl((0, -.13, h+.10), .018, w+.55, BRASS, 'X', 6)]+[sphere((s*(w/2+.29), -.13, h+.10), .035, BRASS, 1, 6) for s in (1, -1)]+[bx((s*(w/2+.10-.05*k), -.12-.02*(k % 2), h*.5+.02), (.055, .04, h+.12), m, .01) for s in (1, -1) for k in range(4)]
    for w_, x in (('Front', 2.3), ('Front', -2.3), ('Left', -1.05), ('Right', .3), ('Back', -1.55)): on(w_, x, 1.30, window_(1.0, 1.30)+curtain(1.0, 1.30, CR))
    Q = hearth(1.9)
    def cone(x, y, z, s=1): return [turned([(1e-4, 0), (.055, .02), (.07, .06), (.055, .11), (.03, .15), (1e-4, .17)], BARK, (x, y, z), 'Z', 10)]+[turned([(.068, q), (.078, q+.012), (.06, q+.022)], OAK, (x, y, z), 'Z', 10) for q in (.03, .065, .10)]
    def fir_(x, y, z, h, m=PINEG2): return [cyl((x, y, z+h*.08), h*.05, h*.18, UMBER, 'Z', 8)]+[turned([(1e-4, 0), (r*h, 0), (r*h*.35, .30*h), (1e-4, .34*h)], m, (x, y, z+q*h), 'Z', 14) for q, r in ((.14, .30), (.36, .24), (.60, .16))]
    G['Back'] += put(cone(-.78, -.58, 0)+cone(-.60, -.62, 0)+fir_(-.32, -.58, 0, .42)+fir_(-.08, -.60, 0, .30, GREEN)+cone(.12, -.62, 0)+candle(.40, -.58, 0)+candle(.72, -.58, 0, .12), Q)
    # the proud exhibit over the mantel: a slice of the very tree
    G['Back'] += put([cyl((0, -.05, .18), .40, .10, BARK, 'Y', 28), cyl((0, -.105, .18), .36, .02, PINE, 'Y', 28)]+[turned([(r-.006, -.003), (r+.006, -.003), (r+.006, .003), (r-.006, .003), (r-.006, -.003)], OAK, (.0, -.118, .18), 'Y', 24) for r in (.07, .14, .21, .28)]+put(sign_('Real Pine', 1.02, .26, .19, GREEN), T3((0, -.02, -.40))), T3((1.9, D-.48, 2.42)))
    # roof shingles to compare: figgy can always tell
    s_ = [bx((0, -.03, 0), (1.66, .05, 1.02), WALNUT, .01), bx((0, -.035, 0), (1.56, .06, .92), CREAM), xform(text('Know Your Roof', .13, INK, .008), T3((0, -.066, .35)))]
    for x, m, words in ((-.50, PINE, 'Pine'), (0, OAK, 'Pine'), (.50, STEEL, 'Not Pine')): s_ += [xform(arch(.32, .44, -.10, -.06, m, .006, 9), T3((x, 0, .22)) @ R3(pi, 4, 'Y')), bx((x, -.066, -.34), (.40, .012, .12), PAPER), xform(text(words, .083, RED if m is STEEL else INK, .006), T3((x, -.075, -.34)))]
    on('Right', 1.95, 1.78, s_)
    # a sawhorse with the next plank on it, and shavings everywhere
    h_ = [q_ for x in (-.50, .50) for q_ in [bx((x, 0, .58), (.09, .52, .09), OAK)]+[bar((x, s*.05, .56), (x, s*.27, .02), .06, .06, WALNUT) for s in (1, -1)]]+[bx((.04, 0, .655), (1.66, .26, .06), PINE), bx((-.35, .02, .75), (.34, .09, .11), WALNUT, .015), bx((-.24, .02, .84), (.05, .05, .11), RED, .01), prism([(.18, .69), (.68, .73), (.68, .87), (.18, .81)], .02, .032, STEEL, 0), bx((.74, .026, .80), (.14, .05, .20), RED, .015)]
    for k in range(16): a, r = rnd.uniform(0, 2*pi), rnd.uniform(.20, .62); h_.append(turned([(.035, -.018), (.038, 0), (.035, .018)], (PINE, CREAM, OAK)[k % 3], (r*1.25*cos(a), r*.75*sin(a), .034), 'XY'[k % 2], 8))
    F += put(h_, T3((2.95, -1.95, .0)) @ RZ(pi/2))
    # the bench at the back with a model of this very house
    B_ = T3((-1.62, 2.70, 0)); F += bench_top(B_, 1.80, .66, .84, OAK, GREEN)+stool(-1.15, 2.06, YEL, .50)
    p_ = [bx((0, 0, .02), (.72, .56, .04), GREEN), bx((0, 0, .17), (.42, .34, .26), CREAM), prism([(-.21, .30), (.21, .30), (0, .50)], -.17, .17, YEL, 0), bx((.10, .06, .50), (.07, .07, .16), BLUE), xform(arch(.09, .16, -.19, -.17, GREEN, 0, 7), T3((0, 0, .05)))]+[bx((s*.13, -.172, .19), (.06, .012, .07), GLOW) for s in (1, -1)]
    p_ += [bx(None, (.36, .44, .025), RED, 0, 0, T3((s*.135, 0, .405)) @ R3(s*.76, 4, 'Y')) for s in (1, -1)]+[bx((s*.23, -.24, .075), (.26, .012, .05), CREAM) for s in (1, -1)]+fir_(-.29, .16, .04, .24)+fir_(.30, .12, .04, .28)
    F += put(put(p_, T3((-.38, .02, .84)) @ Matrix.Scale(1.15, 4))+paper(.30, -.10, .844, .15, .34, .26, 3)+paper(.42, .10, .844, -.2, .22, .28, 4)+[cyl((.66, .15, .92), .05, .16, RED, 'Z', 12)]+[cyl((.64+.02*k, .14+.012*k, 1.03), .008, .16, (YEL, BLUE, PINE)[k], 'Z', 6) for k in range(3)]+cone(.62, -.16, .84), B_)
    F += bed(T3((-3.24, 1.32, 0)), CN, [q_ for i in range(3) for j in range(4) for q_ in [rect((i-1)*.32, -.86+j*.36, .29, .33, CC if (i+j) % 2 else CR, .5245), poly([((i-1)*.32-.10, -.96+j*.36), ((i-1)*.32+.10, -.96+j*.36), ((i-1)*.32, -.72+j*.36)], CN if (i+j) % 2 else CG, .5265)]], PINE, OAK)
    F += settee(T3((3.40, .32, 0)) @ RZ(-pi/2), CG, PINE); F += firewood(.62, 2.65)
    # breakfast for two, with a pie
    TX, TY = -2.25, -1.15; F += put([turned([(1e-4, .70), (.50, .70), (.53, .72), (.53, .745), (.50, .76), (1e-4, .76)], PINE, (0, 0, 0), 'Z', 28), turned([(.05, .0), (.09, .10), (.05, .20), (.05, .45), (.10, .60), (.14, .70)], OAK, (0, 0, 0), 'Z', 14)]+[bx(None, (.34, .07, .07), OAK, .01, 0, RZ(a) @ T3((.17, 0, .05))) for a in (.8, .8+pi/2, .8+pi, .8-pi/2)]+[round_(.34, CR, .764, 20), round_(.29, CC, .767, 20)]
        +mug(.10, .33, .765, GREEN)+mug(-.12, -.33, .765, RED)+[turned([(1e-4, .0), (.15, 0), (.19, .06), (.17, .075), (.15, .085), (.06, .11), (1e-4, .115)], OAK, (0, 0, .770), 'Z', 18), turned([(.165, .072), (.185, .085), (.165, .096)], PINE, (0, 0, .770), 'Z', 18)]+[bx(None, (.10, .014, .01), BARK, 0, 0, T3((0, 0, .884)) @ RZ(a) @ T3((.06, 0, 0))) for a in (0, 2.1, 4.2)], T3((TX, TY, 0)))
    F += chair(TX, TY+.76, 0, GREEN)+chair(TX, TY-.76, pi, GREEN)
    # a cuckoo clock that is, of course, a small pine house
    on('Left', 1.35, 2.05, [bx((0, -.12, 0), (.44, .24, .46), PINE, .01), prism([(-.22, .23), (.22, .23), (0, .44)], -.24, 0, OAK, 0)]+[bx(None, (.40, .32, .035), GREEN, 0, 0, T3((s*.145, -.13, .355)) @ R3(s*.76, 4, 'Y')) for s in (1, -1)]+[cyl((0, -.25, -.04), .15, .02, CREAM, 'Y', 18), bx((0, -.264, .02), (.014, .008, .11), INK), bx((.035, -.264, -.04), (.08, .008, .014), INK), bx((0, -.25, .26), (.11, .02, .12), RED), bx((0, -.18, -.24), (.50, .34, .03), GREEN)]
        +put([sphere((0, 0, 0), .035, YEL, 1, 8), bx((0, -.045, 0), (.014, .03, .012), RED)], T3((0, -.30, .27)))+[cyl((s*.09, -.12, -.46), .006, .42, BRASS, 'Z', 5) for s in (1, -1)]+[turned([(1e-4, 0), (.04, .02), (.045, .07), (.02, .13), (1e-4, .14)], BARK, (s*.09, -.12, -.80+.10*(s > 0)), 'Z', 8) for s in (1, -1)])
    on('Front', 1.50, 1.95, hooks(0, 0, 3, .66)+scarf(-.27, -.08, GREEN)); f += pot(-3.25, -2.45)
    f += boards_floor((OAK, OAK, WALNUT), 15)+[bx((1.75, .15, .007), (2.10, 1.90, .014), CC), rect(1.75, .15, 2.0, 1.8, CN, .018), rect(1.75, .15, 1.60, 1.40, CG, .022), rect(1.75, .15, 1.52, 1.32, CR, .026)]+[dia(1.75+x, .15+y, .13, .19, CC, .030) for x in (-.5, 0, .5) for y in (-.36, .36)]+[star_(1.75+x, .15, .16, .5, 8, CG, .030) for x in (-.5, 0, .5)]+mat_(CN, -2.52)
    c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), PINE)]+[bx((x, 0, H-.10), (.18, 2*D, .20), OAK) for x in (-2.7, -.9, .9, 2.7)]+hanging(-.4, -.3, 2.48, RED)
    LIGHTS = ((-.4, -.3, 2.25), (1.9, 2.1, .8)); CAMS = (('desk', (-.4, -.8, 1.9), (-1.6, 3, 1.3)), ('door', (.4, 2.6, 2.2), (.6, -3, 1.0)))

# ================================================ the three nutcrackers you play as: where the game begins
if WHO == 'ours':
    THREE = (('Blue Jay', BLUE, CB, -3.45), ('Goldfinch', GREEN, CN, -1.95), ('Cardinal', RED, CR, -.45))
    def panels(name, w, gap=0):                            # their coat again: red boards with gold buttons, a white belt, and cream above
        g = [bx((0, .08, H/2), (w+.32, .16, H), PLASTER)]
        for a, b in ((-w/2, -gap), (gap, w/2)):
            n = max(1, round((b-a)/.80)); q = (b-a)/n; m = (a+b)/2; g += [bx((m, -.01, .62), (b-a, .04, 1.10), RED), bx((m, -.04, .08), (b-a, .08, .16), BLUE), bx((m, -.05, 1.17), (b-a, .10, .11), CREAM), bx((m, -.052, 1.235), (b-a, .115, .025), GOLD), bx((m, -.052, 1.105), (b-a, .115, .025), GOLD)]
            for k in range(n): x = a+q*(k+.5); g += [bx((x, -.035, .62), (q-.16, .03, .72), RED2)]+[sphere((a+q*k+(.06 if k == 0 else 0), -.045, z), .030, GOLD, .8, 8) for z in (.36, .62, .88)]
        on(name, 0, 0, g+[bx((0, -.05, H-.07), (w, .10, .14), BLUE), bx((0, -.055, H-.155), (w, .11, .03), GOLD)])
    panels('Back', 2*W); panels('Front', 2*W, .80); panels('Right', 2*D); panels('Left', 2*D); WAYS = [front_door(BLUE, CREAM)]
    for w_, x in (('Front', 2.6), ('Front', -2.6), ('Left', .6), ('Right', .2)): on(w_, x, 1.42, window_(1.0, 1.35))
    # three beds in a row, each with its owner's name and color, and a bird of the same feather on the board
    def bird(m, wing): return [prism([(-.17, .02), (-.06, .10), (.03, .11), (.07, .17), (.13, .17), (.16, .12), (.21, .105), (.15, .08), (.12, -.02), (.02, -.08), (-.08, -.05), (-.24, -.06)], -.085, -.065, m, 0), prism([(-.12, .05), (.03, .06), (.05, .0), (-.10, -.02)], -.095, -.083, wing, 0), sphere((.115, -.086, .13), .013, INK, 1, 6)]
    for name, wood_, cloth, x in THREE:
        F += bed(T3((x, 2.18, 0)), cloth, [rect((i-1)*.32, -.86+j*.36, .28, .32, (CC, CG)[(i+j) % 2], .5245) for i in range(3) for j in range(4)]+[dia((i-1)*.32, -.86+j*.36, .10, .12, cloth, .5265) for i in range(3) for j in range(4)], CREAM, wood_)
        on('Back', x, 1.98, [bx((0, -.03, 0), (1.12, .06, .62), OAK, .012), bx((0, -.05, .0), (1.02, .04, .52), CREAM), xform(text(name, .16, wood_, .008), T3((0, -.074, -.15)))]+put(bird(wood_, YEL if wood_ is GREEN else INK if wood_ is RED else CREAM), T3((-.02, 0, .07))))
        on('Back', x, 2.55, [bx((0, -.13, 0), (1.0, .26, .04), OAK)]+[bx((s*.38, -.09, -.05), (.04, .16, .08), WALNUT) for s in (1, -1)])
    G['Back'] += put([cyl((0, 0, .15), .13, .30, DARK, 'Z', 18), turned([(.135, .01), (.145, .03), (.135, .05)], GOLD, (0, 0, 0), 'Z', 18), turned([(.135, .25), (.145, .27), (.135, .29)], GOLD, (0, 0, 0), 'Z', 18)], T3((-.65, D-.13, 2.57)))+candle(-.22, D-.13, 2.57)      # a spare hat
    G['Back'] += [bx((-2.25+.075*k, D-.13, 2.57+h/2), (.06, .18, h), m) for k, (h, m) in enumerate(((.26, RED), (.30, BLUE), (.24, YEL), (.28, GREEN), (.22, WALNUT), (.29, CREAM)))]+[turned([(1e-4, 0), (.06, 0), (.10, .10), (.05, .20), (.06, .24), (1e-4, .24)], YEL, (-1.62, D-.13, 2.57), 'Z', 14)]
    G['Back'] += put([bx((.0, 0, .06), (.30, .07, .05), RED), cyl((-.08, 0, .13), .045, .16, BLUE, 'X', 10), bx((.09, 0, .14), (.10, .08, .12), YEL)]+[cyl((x, s*.05, .035), .035, .02, INK, 'Y', 10) for x in (-.10, .0, .10) for s in (1, -1)], T3((-3.62, D-.13, 2.57)))+[sphere((-3.18, D-.13, 2.67), .10, RED, 1, 12)]
    Q = hearth(2.2); F += firewood(.88, 2.95)
    G['Back'] += put(candle(-.80, -.56, 0)+candle(.80, -.56, 0)+[q_ for k, (_, m, _, _) in enumerate(THREE) for q_ in mug(-.40+.30*k, -.56, 0, m)], Q)+put([star_(0, 0, .30, .62, 8, GILT, 0)], T3((2.2, D-.50, 2.42)) @ R3(pi/2, 4, 'X'))+[xform(q_, T3((2.2, D-.48, 2.42))) for q_ in (cyl((0, -.02, 0), .36, .05, WALNUT, 'Y', 24), cyl((0, -.05, 0), .32, .02, BLUE, 'Y', 24), prism([((.27 if k % 2 == 0 else .16)*sin(pi*k/8), (.27 if k % 2 == 0 else .16)*cos(pi*k/8)) for k in range(16)], -.085, -.055, YEL, 0))]
    # breakfast: a round table with a stool each and a bowl of walnuts, what else
    TX, TY = -2.35, -1.55; F += put([turned([(1e-4, .70), (.62, .70), (.65, .72), (.65, .745), (.62, .76), (1e-4, .76)], OAK, (0, 0, 0), 'Z', 28), turned([(.06, .0), (.10, .10), (.06, .20), (.06, .45), (.11, .60), (.16, .70)], WALNUT, (0, 0, 0), 'Z', 14)]+[bx(None, (.42, .07, .07), WALNUT, .01, 0, RZ(a) @ T3((.21, 0, .05))) for a in (.8, .8+pi/2, .8+pi, .8-pi/2)]
        +[turned([(1e-4, .0), (.10, 0), (.21, .10), (.195, .105), (.09, .02), (1e-4, .02)], BLUE, (0, 0, .762), 'Z', 18)]+[sphere((.10*cos(a)*q, .10*sin(a)*q, .84+.05*(1-q)), .048, BARK, .9, 8) for a, q in [(2*pi*k/6, 1) for k in range(6)]+[(0, 0)]]
        +[q_ for (_, m, _, _), a in zip(THREE, (2.3, .2, 4.2)) for q_ in [turned([(1e-4, 0), (.10, 0), (.13, .02), (.12, .025), (1e-4, .010)], CREAM, (.42*cos(a), .42*sin(a), .762), 'Z', 14)]+mug(.42*cos(a+.55), .42*sin(a+.55), .762, m)], T3((TX, TY, 0)))
    for (_, m, _, _), a in zip(THREE, (2.3, .2, 4.2)): F += stool(TX+.98*cos(a), TY+.98*sin(a), m, .48)
    F += [q_ for k in range(4) for q_ in [turned([(1e-4, 0), (.05, .0), (.055, .02), (.02, .045), (1e-4, .04)], BARK, (TX+.45+.21*k, TY-.72+.13*(k % 2), .0), 'Z', 8)]]      # shells on the floor
    # how tall is everybody? the marks are by the door
    h_ = [bx((0, -.02, 1.10), (.34, .04, 2.12), CREAM, .008)]+[bx((-.11, -.045, .15+.10*k), (.10 if k % 5 else .15, .012, .012), INK) for k in range(20)]+[q_ for z, (_, m, _, _) in zip((1.80, 1.74, 1.86), THREE) for q_ in (bx((.07, -.045, z), (.19, .012, .018), m),)]
    on('Front', 1.42, 0, h_)
    on('Left', -1.75, 2.05, [q_ for k, (_, m, _, _) in enumerate(THREE) for q_ in scarf(-.42+.42*k, -.08, m)]+hooks(0, 0, 3, 1.05))
    # their settee, and a sea chest for when an adventure comes along
    F += settee(T3((3.80, .35, 0)) @ RZ(-pi/2), CB)
    F += put([bx((0, 0, .24), (1.20, .60, .44), GREEN, .012)]+[cyl((0, 0, .46), .30, 1.20, GREEN, 'X', 18)]+[bx((x, 0, .26), (.07, .63, .50), GOLD) for x in (-.42, .42)]+[cyl((x, 0, .46), .315, .07, GOLD, 'X', 18) for x in (-.42, .42)]+[bx((0, -.31, .44), (.16, .04, .18), BRASS), xform(text('Adventure Things', .105, GILT, .010), T3((0, -.305, .22)))], T3((3.80, -2.15, 0)) @ RZ(-pi/2))
    on('Right', 2.15, 2.0, sign_('Home', 1.0, .36, .25, BLUE))
    f += boards_floor((OAK, PINE, OAK), 16)+mat_(CR, -2.82)
    RX, RY = 1.55, -.10; f += [bx((RX, RY, .007), (2.7, 2.1, .014), CG), rect(RX, RY, 2.60, 2.0, CB, .018), rect(RX, RY, 2.16, 1.56, CC, .022), rect(RX, RY, 2.08, 1.48, CR, .026)]+[q_ for x, m in ((-.62, CB), (0, CN), (.62, CC)) for q_ in (star_(RX+x, RY, .36, .72, 8, CG, .030), star_(RX+x, RY, .29, .70, 8, m, .034), star_(RX+x, RY, .13, .6, 8, CG, .038))]
    c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), CREAM)]+[bx((x, 0, H-.10), (.18, 2*D, .20), OAK) for x in (-2.9, -1.0, 1.0, 2.9)]+hanging(0, .1, 2.68, BLUE)
    LIGHTS = ((0, .1, 2.4), (2.2, 2.4, .8)); CAMS = (('desk', (.8, -1.2, 2.0), (-2.2, 3.2, 1.3)), ('door', (-.6, 1.2, 2.3), (.5, -3.4, .9)))

# ================================================ Howard, who guides everybody and would rather be travelling himself: gray boards, maps, and a trunk that is almost packed
if WHO == 'howard':
    SLATE = mat('HowardBoards', (.27, .28, .30), 0, .8); SLATE2 = mat('HowardBoardsDark', (.15, .155, .17), 0, .8); PALE = mat('HowardPlaster', (.56, .565, .57), 0, .9); TEAL = mat('HowardTeal', (.03, .24, .25), 0, .5); LENS = mat('HowardLens', (.05, .42, .40), 0, .25, .5, 1)
    SEA = mat('MapSea', (.20, .42, .47), 0, .9); LAND = mat('MapLand', (.36, .44, .20), 0, .9); CGY = mat('QuiltGray', (.33, .34, .37), 0, .95); CTL = mat('QuiltTeal', (.05, .25, .26), 0, .95)
    def panels(name, w, gap=0):
        g = [bx((0, .08, H/2), (w+.32, .16, H), PALE)]
        for a, b in ((-w/2, -gap), (gap, w/2)):
            n = max(1, round((b-a)/.42)); q = (b-a)/n; m = (a+b)/2; g += [bx((a+q*(k+.5), -.015, .60), (q-.016, .05, 1.14), SLATE, .006) for k in range(n)]+[bx((m, -.035, .08), (b-a, .08, .16), SLATE2), bx((m, -.04, 1.19), (b-a, .09, .07), SLATE2), bx((m, -.045, 1.235), (b-a, .10, .022), BRASS)]
        on(name, 0, 0, g+[bx((0, -.05, H-.07), (w, .10, .14), SLATE2)])
    panels('Back', 2*W); panels('Front', 2*W, .80); panels('Right', 2*D); panels('Left', 2*D); WAYS = [front_door(TEAL, CREAM)]
    def curtain(w, h, m): return [cyl((0, -.13, h+.10), .018, w+.55, BRASS, 'X', 6)]+[sphere((s*(w/2+.29), -.13, h+.10), .035, BRASS, 1, 6) for s in (1, -1)]+[bx((s*(w/2+.10-.05*k), -.12-.02*(k % 2), h*.5+.02), (.055, .04, h+.12), m, .01) for s in (1, -1) for k in range(4)]
    for w_, x in (('Front', 2.45), ('Front', -2.45), ('Left', -.65), ('Right', .2)): on(w_, x, 1.36, window_(1.0, 1.35)+curtain(1.0, 1.35, CTL))
    # the big map: everywhere he has been, and a dotted line to the one place he has not
    spot = lambda x, z, m, r=.028: cyl((x, -.088, z), r, .012, m, 'Y', 12); blob = lambda x, z, a, b, m, y, s=0: flat([(x+a*(1+.16*sin(3*t+s))*cos(t), z+b*(1+.14*cos(2*t+s))*sin(t)) for t in [2*pi*k/22 for k in range(22)]], m, y)
    road_ = [(-.78, -.18), (-.30, -.12), (-.22, -.36), (.10, -.30), (.34, -.02)]; m_ = [bx((0, -.03, 0), (2.10, .06, 1.34), WALNUT, .012), bx((0, -.058, 0), (1.98, .016, 1.22), PAPER), blob(-.05, -.03, .82, .42, LAND, -.070, 1), blob(-.52, .22, .12, .07, SEA, -.076)]
    m_ += [bar((a[0], -.082, a[1]), (b[0], -.082, b[1]), .014, .010, RED) for a, b in zip(road_, road_[1:])]+[spot(x, z, m) for (x, z), m in zip(road_, (RED, YEL, YEL, BLUE, GREEN))]+[q_ for x, h in ((.42, .28), (.54, .36), (.66, .26)) for q_ in (flat([(x-.10, .0), (x+.10, .0), (x, h)], SLATE, -.080), flat([(x-.036, h*.64), (x+.036, h*.64), (x, h)], CREAM, -.086))]
    m_ += [spot(.44+.085*k, -.06+.012*k*k-.02*k, RED, .012) for k in range(5)]+[xform(text(q_, s_, INK, .006), T3((x, -.080, z))) for q_, s_, x, z in (('The World So Far', .125, 0, .47), ('Home', .075, -.74, -.33), ('Minute City', .070, .10, -.44), ('?', .20, .86, -.05))]
    on('Back', -1.60, 2.12, m_+[sphere((s*.96, -.07, .58), .024, BRASS, 1, 6) for s in (1, -1)])
    # the desk below it: more maps, his second-best goggles and a jar of feathers
    def feather(x, y, z, h, m, a=0): return put([prism([(0, 0), (.030, h*.30), (.038, h*.62), (.012, h), (-.020, h*.90), (-.038, h*.58), (-.030, h*.28)], -.004, .004, m, 0), cyl((0, 0, h*.38), .005, h*.9, CREAM, 'Z', 5)], T3((x, y, z)) @ R3(a, 4, 'Y'))
    B_ = T3((-1.60, 3.0, 0)); F += bench_top(B_, 2.05, .64, .84, OAK, SLATE2)+stool(-1.90, 2.22, TEAL, .50)
    F += put(paper(-.35, -.04, .844, .12, .46, .34, 3)+paper(.12, .08, .846, -.2, .34, .30, 4)+[q_ for k in range(3) for q_ in (cyl((.34+.02*k, .17-.085*k, .885), .036, .52-.05*k, (PAPER, CREAM, PAPER)[k], 'X', 10), cyl((.34+.02*k, .17-.085*k, .885), .038, .05, RED, 'X', 10))]
        +[turned([(.05, 0), (.075, .05), (.065, .13), (.05, .16), (1e-4, .16)], TEAL, (-.84, .10, .84), 'Z', 14)]+feather(-.84, .10, .94, .36, CREAM, -.30)+feather(-.83, .10, .94, .40, PINE, .05)+feather(-.82, .10, .94, .34, SEA, .36)
        +[q_ for s in (1, -1) for q_ in (cyl((-.52+s*.075, -.16, .872), .062, .055, BRASS, 'Z', 16), cyl((-.52+s*.075, -.16, .902), .047, .006, LENS, 'Z', 14))]+candle(.90, .12, .84), B_)
    # a globe on its stand
    F += put([turned([(1e-4, 0), (.24, 0), (.22, .04), (.06, .08), (.045, .40), (.07, .44), (1e-4, .44)], WALNUT, (0, 0, 0), 'Z', 18), sphere((0, 0, .76), .25, SEA, 1, 20), cyl((0, 0, 1.03), .018, .07, BRASS, 'Z', 8)]+put([turned([(.275, -.014), (.300, -.014), (.300, .014), (.275, .014), (.275, -.014)], BRASS, (0, 0, 0), 'Y', 28)], T3((0, 0, .76)) @ R3(.4, 4, 'Y'))
        +[put([sphere((0, 0, 0), r, LAND, .35, 10)], T3((0, 0, .76)) @ RZ(a) @ R3(b, 4, 'X') @ T3((0, 0, .232)))[0] for a, b, r in ((.2, 1.2, .13), (1.9, .9, .11), (3.3, 1.5, .14), (4.6, 1.0, .12), (5.6, 1.8, .10))], T3((-.05, 2.85, 0)))
    # the fire, with a small owl on the mantel, and a compass over it
    Q = hearth(2.2); F += firewood(.88, 2.95)
    def owl_(s): return put([turned([(1e-4, 0), (.085, 0), (.11, .08), (.10, .18), (.085, .23), (.105, .29), (.085, .37), (1e-4, .40)], SLATE, (0, 0, 0), 'Z', 16)]+[q_ for k in (1, -1) for q_ in (turned([(1e-4, 0), (.028, 0), (1e-4, .09)], SLATE, (k*.062, 0, .36), 'Z', 8), cyl((k*.045, -.092, .30), .042, .02, BRASS, 'Y', 14), cyl((k*.045, -.104, .30), .030, .008, LENS, 'Y', 12))]+[turned([(1e-4, -.045), (.016, 0), (1e-4, .012)], BRASS, (0, -.108, .262), 'Z', 8)], Matrix.Scale(s, 4))
    G['Back'] += put(put(owl_(1.0), T3((0, -.58, 0)))+candle(-.74, -.56, 0)+candle(.74, -.56, 0)+mug(-.40, -.56, 0, TEAL), Q)+put([cyl((0, -.02, 0), .40, .06, WALNUT, 'Y', 28), cyl((0, -.055, 0), .35, .02, CREAM, 'Y', 28), prism([((.31 if k % 4 == 0 else .20 if k % 2 == 0 else .075)*sin(pi*k/8), (.31 if k % 4 == 0 else .20 if k % 2 == 0 else .075)*cos(pi*k/8)) for k in range(16)], -.085, -.064, TEAL, 0), cyl((0, -.09, 0), .045, .02, BRASS, 'Y', 12)], T3((2.2, D-.48, 2.42)))
    # a bookcase of guides, one for each road
    s_ = [bx((0, .0, 1.06), (1.66, .04, 2.12), SLATE2)]+[bx((s*.81, -.18, 1.06), (.05, .36, 2.12), SLATE, .008) for s in (1, -1)]+[bx((0, -.18, z), (1.66, .36, .05), SLATE, .008) for z in (.08, .60, 1.12, 1.64, 2.10)]
    for j, z in enumerate((.105, .625, 1.145, 1.665)):
        x = -.74
        while x < (.60 if j != 1 else .10): w = rnd.uniform(.045, .085); h = rnd.uniform(.26, .36); s_.append(bx((x+w/2, -.20, z+h/2), (w-.006, .22, h), rnd.choice((RED, BLUE, GREEN, TEAL, WALNUT, YEL, CREAM)))); x += w
    s_ += put(owl_(.72), T3((.38, -.20, .625)))
    G['Left'] += put(s_, WALL['Left'] @ T3((1.30, -.02, 0)))
    F += bed(T3((-3.62, -2.20, 0)) @ RZ(pi), CGY, [rect((i-2)*.205, -.24+(j-3.5)*.19, .185, .17, (CGY, CTL, CC)[(i+j) % 3], .5245) for i in range(5) for j in range(8)], SLATE, SLATE2)
    F += settee(T3((3.80, .35, 0)) @ RZ(-pi/2), CTL, SLATE2)
    # the trunk: packed and unpacked every time somebody needed his help first
    t_ = [bx((0, 0, .25), (1.16, .62, .46), SLATE, .012), bx((0, 0, .485), (1.06, .52, .02), SLATE2), bx(None, (1.16, .07, .58), SLATE, .012, 0, T3((0, .38, .72)) @ R3(-.22, 4, 'X'))]+[bx((x, 0, .25), (.07, .65, .48), BRASS) for x in (-.40, .40)]+[bx((0, -.325, .40), (.15, .03, .13), BRASS)]
    t_ += [bx((-.34, .02, .55), (.30, .40, .14), RED, .03), bx((-.34, .02, .66), (.28, .36, .10), CREAM, .03), bx((.02, .04, .55), (.30, .36, .13), CTL, .03), cyl((.36, .06, .56), .055, .40, PAPER, 'Y', 10), cyl((.25, .06, .56), .05, .36, CREAM, 'Y', 10), cyl((.02, .02, .68), .11, .12, BRASS, 'Z', 14)]+[bx((0, -.318, .17), (.62, .014, .17), PAPER), xform(text('To: Next Town', .088, INK, .006), T3((0, -.326, .17)))]
    F += put(t_, T3((3.74, -2.20, 0)) @ RZ(-pi/2))
    on('Right', 2.20, 2.02, sign_('Almost Packed', 1.35, .34, .19, TEAL))
    on('Front', 1.32, 2.0, hooks(0, 0, 2, .42)+scarf(-.12, -.08, TEAL))
    f += boards_floor((WALNUT, UMBER, WALNUT), 16)+mat_(CTL, -2.82)
    RX, RY = .55, -.25; f += [bx((RX, RY, .007), (3.0, 2.2, .014), CGY), rect(RX, RY, 2.90, 2.10, CTL, .018), rect(RX, RY, 2.44, 1.64, CC, .022), rect(RX, RY, 2.36, 1.56, CGY, .026)]+[star_(RX, RY, .66, .36, 8, CC, .030), star_(RX, RY, .56, .36, 8, CTL, .034), star_(RX, RY, .20, .6, 8, CC, .038)]
    c += [bx((0, 0, H+.04), (2*W+.3, 2*D+.3, .08), PALE)]+[bx((x, 0, H-.10), (.18, 2*D, .20), SLATE2) for x in (-2.9, -1.0, 1.0, 2.9)]+hanging(-.3, .1, 2.68, TEAL)
    LIGHTS = ((-.3, .1, 2.4), (2.2, 2.4, .8)); CAMS = (('desk', (.6, -1.0, 2.0), (-2.0, 3.2, 1.4)), ('door', (-.8, 1.4, 2.3), (1.0, -3.4, .9)))

# ================================================ the post office and the tower
HIGH = WHO == 'clocktop' or WHO.startswith('nine')
if WHO in ('post', 'shop', 'clockshop', 'market', 'clocktower', 'hickory', 'repair', 'nightshop', 'heather', 'thistle') or WHO.startswith('tower') or HIGH: exec(open(BS+'town_rooms.py', encoding='utf8').read())
if WHO in ('market', 'clocktower', 'hickory', 'repair') or HIGH: exec(open(BS+'city_rooms.py', encoding='utf8').read())
if HIGH: exec(open(BS+'tall_rooms.py', encoding='utf8').read())
if WHO == 'nightshop': exec(open(BS+'night_room.py', encoding='utf8').read())
if WHO == 'dill': exec(open(BS+'dill_room.py', encoding='utf8').read())
if WHO in ('heather', 'thistle'): exec(open(BS+'heather_room.py', encoding='utf8').read())
if WHO == 'thistle': exec(open(BS+'thistle_room.py', encoding='utf8').read())
if WHO.startswith('hut'): exec(open(BS+'hut_rooms.py', encoding='utf8').read())

# ------------------------------------------------ put together, saved, and looked at
root = empty(WHO+'_inside')
for k, g in G.items(): part('Wall'+k, g, root)
bpy.context.view_layer.update()
for n, (w_, x, z, os_) in EXTRA.items(): part(n, put(os_, WALL[w_] @ T3((x, 0, z))), next(o for o in root.children if o.name == 'Wall'+w_))      # parts the games show or hide; they go when their wall does
part('Ceiling', c, root); part('Floor', f, root); part('Furniture', F, root)
for n, os_ in globals().get('LOOSE', {}).items(): part(n, os_, root)      # things the games move about
for r in WAYS+globals().get('WAYS_', []): r.parent = root
if WHO == 'pip':                                           # the floor ends where the eight walls do
    fl = next(o for o in root.children if o.name == 'Floor'); bm = bmesh.new(); bm.from_mesh(fl.data)
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)): n = Vector((x, y, 0)).normalized(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=n*(W+.14), plane_no=n, clear_outer=True)
    bm.to_mesh(fl.data); bm.free()
bpy.context.view_layer.update()
ALL = [root]+list(root.children_recursive)
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
used = {q.image for o in ALL if o.data for m in o.data.materials for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'}
for i in used: i.scale(256, 256); i.pack()
print('INSIDE tris', {o.name: (sum(len(p.vertices)-2 for p in o.data.polygons), len(o.data.materials)) for o in ALL if o.data}, 'images', len(used))
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models'+'\\'+WHO+'_inside.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=62); print('GLB', os.path.getsize(f_)//1024, 'KB')
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (1, .86, .70, 1); b_[1].default_value = .55
for p_ in LIGHTS: l = bpy.data.lights.new('L', 'POINT'); l.energy = 130; l.color = (1, .78, .52); l.shadow_soft_size = .3; q = bpy.data.objects.new('L', l); q.location = p_; q.visible_glossy = False; S.collection.objects.link(q)
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1100, 620; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for n, loc, tgt, *_ in (('over', (3.4, -7.6, 6.4), (-.1, .2, .7)), ('in', (0, -7.0, 2.6), (0, 1, 1.4)))+CAMS:
    out_ = {'WallFront', 'WallFrontLeft', 'WallFrontRight', 'FrontWay'} if n in ('over', 'in') else set()
    if n == 'over': out_ |= {'Ceiling', 'WallRight'} if WHO == 'pip' else {'Ceiling'}
    for o in ALL: o.hide_render = o.name in out_ or o.name == ('ClockUp' if n == 'over' else 'ClockDown') or (o.parent is not None and o.parent.name in out_)
    c_ = bpy.data.cameras.new(n); c_.lens = 26 if n in ('over', 'in') else 19; q = bpy.data.objects.new(n, c_); q.location = loc; q.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(q)
    S.camera = q; S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), WHO+'_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
