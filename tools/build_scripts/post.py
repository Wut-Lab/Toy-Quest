# Post's things: the post office box on the platform (game metres, front faces -Y) and the envelope on his hat (in the space of his Head, already in place).
# blender -b --factory-startup --python post.py            -> assets\models\post_kit.glb and the picture post.png
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
r_ = open(SP+r'\rats.py').read(); T3 = Matrix.Translation; R3 = Matrix.Rotation
def uv(o, *a, **k): return o                         # plain paints only: no pictures to load
exec(r_[r_.index('def bev('):r_.index("def empty(")])
BLUE = mat('PostBlue', (.030, .115, .43), 0, .28, 0, .6); IVO = mat('PostIvory', (.93, .84, .64), 0, .5); FLAP = mat('PostFlap', (.98, .94, .82), 0, .5); SEALR = mat('PostSeal', (.68, .035, .05), 0, .3, 0, .5); BRS = mat('PostBrass', (.82, .54, .17), 1, .3); DARK = mat('PostDark', (.010, .016, .035), 0, .7); REDP = mat('PostRed', (.55, .030, .035), 0, .32, 0, .5)
def prism_x(pts, x0, x1, m, angle=30): return obj('prism', rings([[Vector((x, y, z)) for y, z in pts] for x in (x0, x1)]), m, angle)      # outline in (y, z), stretched along x
def slab(pts, y0, y1, m): return obj('slab', rings([[Vector((x, y, z)) for x, z in pts] for y in (y0, y1)]), m, 25)                    # flat shape in (x, z), front at y1
def envelope(w, h, t):                               # front faces -Y, centred
    k = [box((0, 0, 0), (w, t, h), IVO, t*.25), slab([(-w*.47, h*.47), (w*.47, h*.47), (w*.05, -h*.10), (-w*.05, -h*.10)], -t*.4, -t*.78, FLAP)]
    for s in (1, -1): k.append(slab([(s*w*.47, -h*.47), (s*w*.40, -h*.47), (s*w*.10, -h*.02), (s*w*.14, h*.02)][::s], -t*.4, -t*.62, FLAP))
    r = h*.20; k.append(slab([(r*sin(a)**3, r*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16-h*.06) for a in [2*pi*j/24 for j in range(24)]], -t*.7, -t*1.15, SEALR)); return k
def text(s, h, m, depth):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = s; c.size = h; c.extrude = depth/2; c.resolution_u = 2; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.font = bpy.data.fonts.load(r'C:\Windows\Fonts\georgiab.ttf', check_existing=True)
    t = bpy.data.objects.new('txt', c); S.collection.objects.link(t); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); me.materials.clear(); me.materials.append(m)
    o = bpy.data.objects.new('txt', me); S.collection.objects.link(o); return xform(o, R3(pi/2, 4, 'X'))

def post_box():
    W, D, Z0, Z1 = .37, .27, .20, .95                # half width, half depth, bottom and where the round top starts
    out = lambda g: [(-D-g, Z0), (D+g, Z0)]+[((D+g)*cos(a), Z1+(D+g)*sin(a)) for a in [pi*j/14 for j in range(15)]]
    k = [prism_x(out(0), -W, W, BLUE)]+[prism_x(out(.022), *sorted((s*(W-.045), s*(W+.012))), BRS) for s in (1, -1)]
    k += [box((s*(W-.06), q*(D-.05), .10), (.085, .085, .20), REDP, .012) for s in (1, -1) for q in (1, -1)]+[box((0, 0, Z0+.02), (W*2+.07, D*2+.07, .05), REDP, .012)]
    M = T3((0, -D*cos(.82), Z1+D*sin(.82))) @ R3(-.82, 4, 'X')                                    # the letter slot, on the slope of the top
    k += [xform(o, M) for o in (box((0, -.006, 0), (.50, .030, .135), IVO, .010), box((0, -.018, .005), (.42, .020, .050), DARK), box((0, -.034, .045), (.46, .050, .020), BRS, .006))]
    l = envelope(.24, .16, .012)                     # one letter is still sticking out
    for o in l: xform(o, M @ T3((.05, -.052, .012)) @ R3(-1.18, 4, 'X') @ R3(.10, 4, 'Y'))
    k += l+[box((0, -D-.004, .53), (.56, .020, .50), REDP, .010), box((0, -D-.010, .53), (.51, .022, .45), BLUE, .010)]      # its door
    for o in envelope(.36, .235, .026): k.append(xform(o, T3((0, -D-.030, .475))))
    k += [xform(text('POST', .135, IVO, .014), T3((0, -D-.024, .675))), xform(lathe('knob', ball(.020, 0, 8), BRS, 14), T3((.215, -D-.038, .53)))]
    return join('PostBoxMesh', k)
bx_ = post_box()
# a small signpost for the square: its board is an arrow (towards its own +x), with the same words on both sides
def office_arrow():
    k = [lathe('post', [(.0001, 0), (.10, 0), (.10, .05), (.055, .12), (.040, .14), (.040, 1.66), (.0001, 1.66)], REDP, 12), lathe('cap', [(.0001, 1.655), (.056, 1.655), (.056, 1.685), (.0001, 1.685)], IVO, 12), xform(lathe('ball', ball(.045, 0, 8), BRS, 12), T3((0, 0, 1.72)))]
    arrow = lambda g: [(-.50-g, .14+g), (.50+g*.4, .14+g), (.70+g*1.5, 0), (.50+g*.4, -.14-g), (-.50-g, -.14-g)]
    k += [xform(slab(arrow(g), y, -y, m), T3((.06, 0, 1.45))) for g, y, m in ((.022, .046, IVO), (0, .054, BLUE))]
    return join('PostArrowMesh', k+[xform(text('Post Office', .20, IVO, .012), M @ T3((s*.10, -.056, 1.452))) for M, s in ((Matrix(), 1), (R3(pi, 4, 'Z'), -1))])
ar_ = office_arrow()

# ---- the envelope on his hat
before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\slim\nutcracker_mini_blue.glb'); him = [o for o in bpy.data.objects if o not in before]
for o in him:
    if o.animation_data: o.animation_data_clear()
    if o.rotation_mode == 'QUATERNION' and o.type == 'EMPTY' and o.name in ('Hips', 'Spine', 'Head', 'Jaw'): o.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); h = bpy.data.objects.get('Head')
if h: HEAD = h.matrix_world.translation.copy()
else: a_ = next(o for o in him if o.type == 'ARMATURE'); HEAD = a_.matrix_world @ a_.data.bones['Head'].head_local
def front(x, z):
    ok, p, n, i, o, m = S.ray_cast(dg, Vector((x, -.4, z)), Vector((0, 1, 0))); return p.y if ok and o in him else None
bx_.hide_set(True); ar_.hide_set(True); print('HEAD', [round(v, 4) for v in HEAD], 'front of the head by height', [(q, None if front(0, HEAD.z+q/1000) is None else round(front(0, HEAD.z+q/1000), 4)) for q in range(20, 116, 5)], 'half width', [(q, max([x for x in range(0, 60) if front(x/1000, HEAD.z+q/1000) is not None], default=0)) for q in range(50, 116, 10)])
zc = HEAD.z+float(next((a[2:] for a in sys.argv if a.startswith('z=')), .0685)); w, ht, t = .046, .032, .0042
y = min(front(x*w*.42, zc+q*ht*.42) or 0 for x in (-1, 0, 1) for q in (-1, 0, 1)); print('hat front there', y)
letter = join('PostLetterMesh', envelope(w, ht, t)); xform(letter, T3((0, y-t*.30, zc))); xform(letter, T3(-HEAD)); bx_.hide_set(False); ar_.hide_set(False)

# ---- the letter itself, seen from its addressed side: it floats over whoever comes next in the story (front faces -Y, centred)
w, h = .66, .42; k = [box((0, 0, 0), (w, .030, h), FLAP, .008), box((0, .002, 0), (w+.030, .022, h+.030), REDP, .008)]
k += [xform(text('To:', .125, DARK, .006), T3((-.19, -.017, .105))), xform(text('Rat Soldiers', .122, DARK, .006), T3((0, -.017, -.045)))]
r = .040; k.append(slab([(.245+r*sin(a)**3, .120+r*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16) for a in [2*pi*j/24 for j in range(24)]], -.012, -.022, SEALR))
addressed = join('RatLetterMesh', k)

# ---- the parcel the rat soldiers leave behind (its label faces -Y, it stands on the ground): the roller skates are in it
KRAFT = mat('ParcelPaper', (.50, .27, .10), 0, .42, 0, .3); w, d, h = .50, .36, .30; k = [box((0, 0, h/2), (w, d, h), KRAFT, .022)]
k += [box((0, 0, h/2), (.030, d+.016, h+.016), REDP, .006), box((0, 0, h/2), (w+.016, .030, h+.016), REDP, .006)]
for s in (1, -1): k += [xform(lathe('bow', [(.040, -.013), (.052, -.013), (.052, .013), (.040, .013), (.040, -.013)], REDP, 18), T3((s*.058, 0, h+.040)) @ R3(s*.35, 4, 'Y') @ R3(pi/2, 4, 'X')), xform(box((0, 0, 0), (.095, .024, .008), REDP, .002), T3((s*.060, -.040, h+.012)) @ R3(-s*.6, 4, 'Z'))]
k += [xform(lathe('knot', ball(.022, 0, 8), REDP, 12), T3((0, 0, h+.022))), box((0, -d/2-.012, h*.48), (.36, .012, .17), FLAP, .004)]
k += [xform(text(s_, z_, DARK, .004), T3((0, -d/2-.0195, h*.48+q_))) for s_, z_, q_ in (('To:', .050, .042), ('Post Office', .060, -.026))]
parcel = join('ParcelMesh', k)

# ---- a game of marbles on the ground (for Marbles, friend.py): a chalk ring, six glass marbles and a big shooter
CHALK = mat('Chalk', (.86, .84, .78), 0, .95); GL = [mat('RingMarble'+n, c, 0, .08, .12, 1) for n, c in (('Blue', (.02, .20, .75)), ('Green', (.03, .50, .16)), ('Red', (.75, .03, .06)), ('Amber', (.95, .42, .03)))]
k = [obj('chalk', rings([[(r*cos(2*pi*j/40), r*sin(2*pi*j/40), .006) for j in range(40)] for r in (.60, .565)], False), CHALK, 80)]
if k[0].data.polygons[0].normal.z < 0: k[0].data.flip_normals()
for i, (a, r, big) in enumerate(((.3, .10, 0), (1.5, .17, 0), (2.6, .08, 0), (3.7, .21, 0), (4.6, .13, 0), (5.7, .33, 0), (3.3, .66, 1))): R_ = .062 if big else .042; k.append(xform(lathe('m', ball(R_, 0, 8), GL[3 if big else i % 3], 12), T3((r*cos(a), r*sin(a), R_+.004))))
ring_ = join('MarbleRingMesh', k)

roots = []
for n, o in (('marble_ring', ring_), ('post_box', bx_), ('post_arrow', ar_), ('post_letter', letter), ('rat_letter', addressed), ('parcel', parcel)):
    e = bpy.data.objects.new(n, None); S.collection.objects.link(e); o.parent = e; roots += [e, o]; print('SIZE', n, 'tris', sum(len(p.vertices)-2 for p in o.data.polygons), 'paints', len(o.data.materials), [round(v, 3) for v in o.dimensions])
for o in S.objects: o.select_set(o in roots)
bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\post_kit.glb', use_selection=True, export_format='GLB', export_animations=False)
ring_.matrix_world = T3((0, -9, 0)); ar_.matrix_world = T3((2.0, -.1, 0)); addressed.matrix_world = T3((-.05, -.3, 1.62)); parcel.matrix_world = T3((1.62, -.75, 0)) @ R3(-.35, 4, 'Z')      # (only for the picture)
# ---- picture: him beside the box, at the size he has in the game
K = 7.6*.96; letter.matrix_world = Matrix.Scale(K, 4) @ T3(HEAD); top = [o for o in him if o.parent is None]
for o in top: o.matrix_world = Matrix.Scale(K, 4) @ o.matrix_world
T = T3((.95, .1, 0)) @ R3(-.25, 4, 'Z')
for o in top+[letter]: o.matrix_world = T @ o.matrix_world
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.42, .48, .55, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = 2; l.energy = 160; aim(bpy.data.objects.new('L', l), (-2, -3.4, 3.4), (.4, 0, .7)); c = bpy.data.cameras.new('c'); c.lens = 58; S.camera = aim(bpy.data.objects.new('c', c), (-.1, -5.6, 1.9), (1.0, 0, .95))
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 40; S.cycles.use_denoising = True; S.render.resolution_x = 1100; S.render.resolution_y = 850; S.render.filepath = SP+r'\post.png'; bpy.ops.render.render(write_still=True); print('ALLDONE')
