# Goddard, who keeps watch at the tower in Lantern Village: a denizen in painted tin armour, with a kettle hat, a tabard in the town's purple and green, and a spear. He nods off on duty: that is baked into his Idle clip.
# blender -b --factory-startup --python goddard.py            -> assets\models\goddard.glb; set NC_OUT to a folder for pictures
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'; read = lambda f: open(BS+f, encoding='utf8').read()
_g = read('gregg.py'); exec(_g[_g.index('import sys'):_g.index('# ---- off with the badge')])
_v = read('viola.py'); exec(_v[_v.index('def tube('):_v.index('new = []')])
_b = read('brass.py'); exec(_b[_b.index('def paint('):_b.index("for n, c in (('NC2_JacketRed'")].replace("'Brass_'", "'Goddard_'"))
for n, c, m_, r_ in (('NC2_JacketRed', (.125, .135, .165), .2, .55), ('NC2_RedLacquer', (.125, .135, .165), .2, .55), ('NC2_BootBrown', (.46, .50, .57), .30, .36), ('GAME_NC2_Wood', (.135, .060, .026), 0, .6), ('NC2_BandBrown', (.055, .025, .012), 0, .6), ('NC2_Cream', (.125, .135, .165), .2, .55)): paint(n, c, m_, r_)      # mail shirt and hose, steel boots, leather gloves
for n, c in (('NC2_Silk', (.215, .098, .036)), ('NC2_MustachePaint', (.180, .078, .028))): paint(n, c)
STEEL, GOLD_, PURPLE, GREEN_ = mat('ArmourSteel', (.52, .56, .63), .30, .36), mat('ArmourGold', (.86, .55, .13), .5, .34), mat('TabardPurple', (.190, .030, .330), 0, .65), mat('TabardGreen', (.030, .200, .060), 0, .65)
SHAFT, LEATHER = mat('SpearShaft', (.200, .085, .032), 0, .5), mat('ArmourStrap', (.085, .036, .015), 0, .6)
# ---- off with the tall hat and the gold epaulettes
def cut(part, gone):
    o = P[part]; W = o.matrix_world; names = [m.name for m in o.data.materials]; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if gone(names[f.material_index], W @ f.calc_center_median())], context='FACES'); bm.to_mesh(o.data); bm.free()
cut('Head', lambda n, p: n in ('NC2_HatBlack', 'NC2_VisorGloss', 'NC2_Plume') or n.startswith('NC2_Gold') and p.z > .131)
cut('Spine', lambda n, p: n.startswith('NC2_Gold'))
# ---- the kettle hat: a steel dome with a ridge, a wide brim, a gold band with rivets, and a plume in the town's colours
H_ = T3((0, -.0045, .1335)) @ R3(radians(-4), 4, 'X')
dome = [(.0362*cos(a)**.70 if a < pi/2 else 1e-5, .0060+.0330*sin(a)) for a in [pi/2*k/12 for k in range(13)]]
hat = [lathe('dome', [(.0350, -.0010), (.0362, .0010)]+dome, STEEL, 48), lathe('brim', [(.0340, .0010), (.0400, .0004), (.0450, -.0022), (.0478, -.0048), (.0484, -.0044), (.0482, -.0030), (.0455, .0000), (.0405, .0026), (.0345, .0032)], STEEL, 48),
  lathe('rim', [(.0474, -.0052), (.0490, -.0046), (.0486, -.0026), (.0470, -.0032)], GOLD_, 48), lathe('band', [(.0360, .0026), (.0376, .0030), (.0374, .0086), (.0358, .0090)], GOLD_, 48)]
hat += [egg((.0380*cos(b), .0380*sin(b), .0058), (.0014, .0014, .0014), STEEL, None, 5, 8) for b in [2*pi*k/12 for k in range(12)]]
hat.append(tube([(0, -.0372*cos(a)**.70 if a < pi/2 else 0, .0066+.0330*sin(a)) for a in [pi/2*k/9 for k in range(1, 9)]]+[(0, 0, .0400)]+[(0, .0372*cos(a)**.70, .0066+.0330*sin(a)) for a in [pi/2*k/9 for k in range(8, 0, -1)]], .0017, GOLD_, 8))
hat.append(lathe('socket', [(.0001, .0380), (.0042, .0380), (.0036, .0440), (.0028, .0470), (.0001, .0470)], GOLD_, 16))
for m, dx, far, r in ((PURPLE, -.0018, .0300, .0066), (GREEN_, .0020, .0235, .0056)):      # two feathers that fall back over the dome
    w = smooth([(dx, 0, .0450), (dx*1.4, .0030, .0590), (dx*2.0, .0140, .0660), (dx*2.6, .0140+far*.55, .0610), (dx*3.0, .0140+far, .0470)], 7); n_ = len(w)
    hat.append(tube(w, [.0010+r*sin(pi*min(1, i/(n_-1)*.95+.03))**.7*(1+.12*(i % 2)) for i in range(n_)], m, 12, .62))
onto('Head', [xform(o, H_) for o in hat])
# ---- breastplate: it follows the chest from side to side, with a ridge down the middle; straps go round the back
def plate(prof, a0, out, m, n=30, rows=12, t=.0012):       # prof(z 0..1) = (half width, depth, z); a0 = how far round it reaches
    def at(u, k, e): x_, y_, z = prof(u); a = a0*(2*k/n-1); ridge = .0018*math.exp(-(a/.13)**2); return Vector(((x_+out+e)*sin(a), -(y_+out+e+ridge)*cos(a), z))
    bm = bmesh.new(); F = [[bm.verts.new(at(j/rows, k, t)) for k in range(n+1)] for j in range(rows+1)]; I = [[bm.verts.new(at(j/rows, k, 0)) for k in range(n+1)] for j in range(rows+1)]
    for j in range(rows):
        for k in range(n): bm.faces.new((F[j][k], F[j][k+1], F[j+1][k+1], F[j+1][k])); bm.faces.new((I[j][k], I[j+1][k], I[j+1][k+1], I[j][k+1]))
    for j in range(rows):
        for k in (0, n): bm.faces.new((F[j][k], F[j+1][k], I[j+1][k], I[j][k]) if k == 0 else (F[j][k], I[j][k], I[j+1][k], F[j+1][k]))
    for k in range(n):
        for j in (0, rows): bm.faces.new((F[j][k], I[j][k], I[j][k+1], F[j][k+1]) if j == 0 else (F[j][k], F[j][k+1], I[j][k+1], I[j][k]))
    return obj('plate', bm, m, 50), [[at(j/rows, k, t*.6) for k in range(n+1)] for j in (0, rows)]
chest = lambda u: ((.0236+.0036*sin(pi*min(1, u*1.05))**.8, .0252+.0022*sin(pi*u)**.8, .0590+.0345*u) if u < .8 else (.0265-.0040*(u-.8)/.2, .0262-.0040*(u-.8)/.2, .0590+.0345*u))
p_, edges = plate(chest, 1.75, .0012, STEEL); spine = [p_]+[tube(e, .0011, GOLD_, 8) for e in edges]
for z, x_, y_ in ((.0640, .0262, .0258), (.0780, .0285, .0258)): spine.append(tube([Vector((x_*sin(a), -y_*cos(a), z)) for a in [1.55+(2*pi-3.10)*k/20 for k in range(21)]], [.0012]*21, LEATHER, 6))
for s in (1, -1):                                          # a round plate over each shoulder, two smaller ones under it
    for k, (dz, r, rz) in enumerate(((.0000, .0142, .0098), (-.0052, .0130, .0080), (-.0098, .0116, .0066))):
        M = T3((s*(.0338+.0006*k), 0, .0868+dz)) @ R3(s*.30, 4, 'Y'); spine.append(xform(lathe('cap', [(r*cos(a), rz*sin(a)) if a < pi/2 else (1e-5, rz) for a in [pi/2*q/8 for q in range(9)]]+[(1e-5, rz-.001), (r*.90, -.0004)], STEEL, 28), M))
        spine.append(tube([M @ Vector((r*cos(b), r*sin(b), .0003)) for b in [2*pi*q/24 for q in range(25)]], .0009, GOLD_ if k == 0 else STEEL, 6))
onto('Spine', spine)
def slab(pts, y0, y1, m): return obj('slab', rings([[Vector((x, y, z)) for x, z in pts] for y in (y0, y1)]), m, 25)
# ---- hips: a belt, two rings of plates, and the tabard, purple on one side and green on the other
hips = [lathe('belt', [(.0276, .0560), (.0290, .0562), (.0290, .0598), (.0276, .0600)], LEATHER, 40), slab([(-.0040, .0550), (.0040, .0550), (.0040, .0610), (-.0040, .0610)], -.0305, -.0283, GOLD_)]
for z0, z1, r0, r1 in ((.0560, .0490, .0284, .0316), (.0500, .0428, .0300, .0334)):
    hips += [lathe('faulds', [(r0, z0), (r0+.0012, z0), (r1+.0012, z1), (r1, z1)], STEEL, 40), lathe('edge', [(r1-.0004, z1-.0008), (r1+.0020, z1-.0006), (r1+.0018, z1+.0010), (r1, z1+.0010)], GOLD_, 40)]
for s, m in ((1, GREEN_), (-1, PURPLE)):
    rows = [(.0556, .0092, -.0305), (.0480, .0098, -.0345), (.0400, .0104, -.0368), (.0320, .0108, -.0372)]
    hips.append(obj('tabard', rings([[Vector((s*.0002, y, z)), Vector((s*w, y+.0016, z)), Vector((s*w, y+.0026, z)), Vector((s*.0002, y+.0010, z))][::s] for z, w, y in rows]+[[Vector((s*.0002, -.0370, .0262)), Vector((s*.0100, -.0354, .0318)), Vector((s*.0100, -.0344, .0318)), Vector((s*.0002, -.0360, .0262))][::s]]), m, 30))
LN = [(-.0028, .0385), (.0028, .0385), (.0034, .0455), (0, .0490), (-.0034, .0455)]; hips.append(slab([(x, z-.001) for x, z in LN], -.0382, -.0366, GOLD_))      # the lantern of the village
onto('Hips', hips)
# ---- arms and legs
for s, k in ((1, 'L'), (-1, 'R')):
    onto('ForeArm_'+k, [xform(lathe('vambrace', [(.0092, 0), (.0104, .0002), (.0090, .0125), (.0080, .0125)], STEEL, 24), T3((s*.0350, 0, .0570)))]+[xform(lathe('ring', [(.0096, 0), (.0112, .0002), (.0110, .0018), (.0094, .0018)], GOLD_, 24), T3((s*.0350, 0, z))) for z in (.0565,)])
    onto('Leg_'+k, [egg((s*.0143, -.0138, .0300), (.0072, .0040, .0062), STEEL), egg((s*.0143, -.0172, .0300), (.0020, .0014, .0020), GOLD_)])
# ---- the spear: upright beside him, its foot on the ground, his right hand round it; the arm is held out a little for that
OUT_ = 18; sh = Vector((-.0304, 0, .0883)); HOLD = T3(sh) @ R3(radians(OUT_), 4, 'Y') @ T3(-sh); X, Y_ = -.0508, -.0040
leaf = [(0, .2460), (.0052, .2290), (.0058, .2220), (.0030, .2140), (0, .2125), (-.0030, .2140), (-.0058, .2220), (-.0052, .2290)]
spear = [tube([(0, 0, .0012), (0, 0, .1), (0, 0, .2130)], .0019, SHAFT, 10), lathe('foot', [(.0001, 0), (.0022, .0004), (.0027, .0070), (.0020, .0085), (.0001, .0085)], STEEL, 14), lathe('collar', [(.0001, .2050), (.0030, .2050), (.0034, .2080), (.0026, .2140), (.0001, .2140)], GOLD_, 14)]
bm = bmesh.new(); rim_ = [bm.verts.new((x, 0, z)) for x, z in leaf]; mid = [bm.verts.new((0, e*.0021, .2230)) for e in (1, -1)]      # a blade with a ridge on both sides
for i in range(len(leaf)): bm.faces.new((rim_[i], rim_[(i+1) % len(leaf)], mid[0])); bm.faces.new((rim_[(i+1) % len(leaf)], rim_[i], mid[1]))
spear.append(obj('blade', bm, STEEL, 20))
for m, z0, l, h in ((PURPLE, .2030, .0300, .0062), (GREEN_, .1965, .0240, .0062)):       # a pennant of two ribbons
    rs = [[Vector((.0010+l*u, .0022*sin(u*6), z0-.0015*u+q)) for q in (-h/2*(1-.75*u), h/2*(1-.75*u))] for u in [k/10 for k in range(11)]]; rs = [[a+Vector((0, .0004, 0)), b+Vector((0, .0004, 0)), b-Vector((0, .0004, 0)), a-Vector((0, .0004, 0))] for a, b in rs]; spear.append(xform(obj('ribbon', rings(rs), m, 40), R3(pi*.80, 4, 'Z')))
onto('ForeArm_R', [xform(o, HOLD.inverted() @ T3((X, Y_, 0))) for o in spear])
# ---- clips: he stands still, his head sinks lower and lower, up it jerks again, and he looks left and right as if nothing had happened
c_ = read('friend.py').split('# ---- clips')[1].split('# (x > 0 leans')[0]; J = P['Jaw'].name
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Chomp'
arm.data.pose_position = 'POSE'; jaw = []
for f in range(1, 14): S.frame_set(f); m = arm.pose.bones['Jaw'].matrix_basis.to_quaternion(); jaw.append(math.degrees(m.angle)*(1 if m.axis.x > 0 else -1)*(-1 if (arm.data.bones['Jaw'].matrix_local.to_quaternion() @ Vector((1, 0, 0))).x < 0 else 1))
exec('#'+c_)
for t in list(ad.nla_tracks):
    if t.name.startswith(('Idle', 'Chomp')): ad.nla_tracks.remove(t)
so = lambda **k: {'UpperArm_R': (0, OUT_, 0), 'UpperArm_L': (-4, -6, 0), **k}
clip('Idle_loop', [(0, so()), (1.5, so(Head=(4, 0, 0))), (2.6, so(Head=(10, 0, 2))), (3.1, so(Head=(8, 0, 2))), (4.6, so(Head=(19, 0, 5))), (5.4, so(Head=(21, 0, 6))), (5.55, so(Head=(-7, 0, 0))), (6.0, so(Head=(-3, 0, 0))), (6.5, so(Head=(0, 0, 26))), (7.2, so(Head=(0, 0, 26))), (7.7, so(Head=(0, 0, -24))), (8.4, so(Head=(0, 0, -24))), (9.0, so()), (10.0, so())])
clip('Chomp', [(f/24, {**so(Head=(-abs(j)*.10, 0, 0)), 'Jaw': (j, 0, 0)}) for f, j in enumerate(jaw)])
for b in B: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
for t in ad.nla_tracks: t.mute = False
_s = _g[_g.index('# ---- saved'):].replace('Gregg_', 'Goddard_').replace('gregg', 'goddard').replace('GREGG', 'GODDARD').replace("('3walk', -.7, 'Walk', 7)", "('3side', -1.1, 'Idle_loop', 1), ('4nod', .35, 'Idle_loop', 128), ('5talk', .2, 'Chomp', 5)").replace("None, 1)", "'Idle_loop', 1)").replace('c.lens = 85', 'c.lens = 70').replace('(0, 0, .102)', '(0, 0, .118)')
exec(_s)
