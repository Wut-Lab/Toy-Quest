# The two shop symbols on round boards, in the manner of Toy Repair's sign: a full market basket = things to use up are sold here; a shield with a sword = things to wear or hold.
# The colour of the ring tells them apart from afar: red = market, blue = gear (green is Toy Repair's). Where they hang: layout.py (SIGNS). Built in metres, fronts face -Y.
# blender -b --factory-startup --python shop_signs.py          -> assets\models\shop_signs.glb, icons\pic_sign_goods.webp and pic_sign_gear.webp (shop windows, Game Guide). Then town_kit.py
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
glow = lambda m, c, e: (lambda b: (b.inputs['Emission Color'].__setattr__('default_value', (*c, 1)), b.inputs['Emission Strength'].__setattr__('default_value', e), m)[2])(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'))
P = {k: glow(mat('Sign'+k.title(), c, 0, .55), c, .10) for k, c in (('ink', (.035, .028, .045)), ('white', (.92, .89, .80)), ('red', (.62, .030, .025)), ('green', (.06, .33, .07)), ('blue', (.040, .15, .50)), ('straw', (.66, .34, .085)), ('pale', (.84, .55, .19)), ('gold', (.90, .58, .10)), ('steel', (.62, .66, .72)))}      # a touch of light of their own, to be read at dusk
arc = lambda cx, cz, rx, rz, a, b, n: [(cx+rx*cos(a+(b-a)*k/n), cz+rz*sin(a+(b-a)*k/n)) for k in range(n+1)]
turn = lambda ps, a: [(x*cos(a)-z*sin(a), x*sin(a)+z*cos(a)) for x, z in ps]
def band(cx, cz, rx, rz, w, a, b, n):                      # a bent stripe, as convex pieces
    o, i = arc(cx, cz, rx, rz, a, b, n), arc(cx, cz, rx-w, rz-w, a, b, n); return [[o[k], o[k+1], i[k+1], i[k]] for k in range(n)]
def goods():                                               # drawn in a circle of radius 1: [(paint, convex outline (x, z), layer)]
    g = [('ink', p, 0) for p in band(0, -.06, .66, .84, .13, 0, pi, 20)]                                                     # the handle
    g += [('ink', arc(-.25, .17, .285, .285, 0, 2*pi, 24)[:-1], 1), ('red', arc(-.25, .17, .235, .235, 0, 2*pi, 24)[:-1], 2), ('ink', [(-.275, .37), (-.225, .37), (-.195, .52), (-.245, .53)], 3), ('green', [(-.22, .43), (-.12, .40), (-.02, .47), (.02, .55), (-.10, .55), (-.19, .50)], 3)]      # an apple
    g += [('ink', [(.06, -.1), (.46, -.1), (.46, .25), (.36, .36), (.36, .53), (.16, .53), (.16, .36), (.06, .25)], 1), ('blue', [(.105, -.1), (.415, -.1), (.415, .23), (.315, .34), (.205, .34), (.105, .23)], 2), ('gold', [(.20, .385), (.32, .385), (.32, .485), (.20, .485)], 2), ('white', [(.14, .04), (.38, .04), (.38, .16), (.14, .16)], 3)]      # and a bottle
    g += [('ink', [(-.80, .05), (-.62, -.74), (.62, -.74), (.80, .05)], 4), ('straw', [(-.69, -.06), (-.555, -.68), (.555, -.68), (.69, -.06)], 5), ('ink', [(-.86, -.10), (.86, -.10), (.86, .12), (-.86, .12)], 6), ('pale', [(-.805, -.045), (.805, -.045), (.805, .065), (-.805, .065)], 7)]      # the basket and its rim
    for r in range(3):                                     # woven
        z = -.215-.165*r; h = .69-.045-(.135/.62)*(-.06-z)
        for k in range(5): w = 2*h/5; x = -h+w*(k+.5); g.append(('pale' if (k+r) % 2 else 'ink', [(x-w*.42, z-.055), (x+w*.42, z-.055), (x+w*.42, z+.055), (x-w*.42, z+.055)], 6)) if (k+r) % 2 else None
    return g
def gear():                                                # a sword behind a shield
    A = -pi/4; g = [('ink', [(-.125, -.60), (.125, -.60), (.125, .74), (0, 1.02), (-.125, .74)], 0), ('steel', [(-.080, -.60), (.080, -.60), (.080, .72), (0, .90), (-.080, .72)], 1), ('ink', [(-.34, -.68), (.34, -.68), (.34, -.50), (-.34, -.50)], 2), ('gold', [(-.295, -.635), (.295, -.635), (.295, -.545), (-.295, -.545)], 3), ('ink', [(-.09, -.90), (.09, -.90), (.09, -.64), (-.09, -.64)], 1), ('red', [(-.05, -.88), (.05, -.88), (.05, -.68), (-.05, -.68)], 2), ('ink', arc(0, -.93, .125, .125, 0, 2*pi, 16)[:-1], 2), ('gold', arc(0, -.93, .080, .080, 0, 2*pi, 16)[:-1], 3)]
    g = [(k, turn(p, A), l) for k, p, l in g]
    def shield(s, z0=.03): side = [(.56, .50), (.56, .05), (.50, -.20), (.36, -.43), (.17, -.60), (0, -.70)]; return [(x*s, z*s+z0) for x, z in [(0, .58)]+side+[(-x, z) for x, z in side[-2::-1]]]
    g += [('ink', shield(.86), 4), ('gold', shield(.77), 5), ('blue', shield(.63), 6)]
    R = lambda r, k: (r*sin(k*pi/5), r*cos(k*pi/5)+.05)
    return g+[('white', [(0, .05), R(.105, 2*k-1), R(.27, 2*k), R(.105, 2*k+1)], 7) for k in range(5)]                        # a star on it
def symbol(what, r, y, t=.004): return [prism([(q*r, z*r) for q, z in p], y-t*(l+1), y, P[k], 0) for k, p, l in what]
def disc_(r, y0, y1, m, n=56): return prism([(r*cos(2*pi*k/n), r*sin(2*pi*k/n)) for k in range(n)], y0, y1, m, 0)
SIGNS = {'goods': (goods(), P['red']), 'gear': (gear(), P['blue'])}
def board(k, R, back=False):                               # the round board: ring, golden line, white field, symbol; with back = the same on its other side
    what, ring_ = SIGNS[k]; side = lambda: [disc_(R*.885, -.040, -.030, P['gold']), disc_(R*.865, -.043, -.030, P['white'])]+symbol(what, R*.80, -.043)
    return [disc_(R, -.032, .032, ring_)]+side()+([xform(o, RZ(pi)) for o in side()] if back else [])
move = lambda g, x, z: [xform(o, T3((x, 0, z))) for o in g]
def flat(k): root = empty('sign_'+k); part('Sign%sFlat' % k.title(), board(k, .5), root); return root      # to be put on a wall; its middle is at 0, radius .5
def links(x, z0, z1): n = 3; h = (z0-z1)/n; return [rod((x, 0, z0-h*(j+.5)), .012, h*.86, P['gold'], 'Z', 0, 8) for j in range(n)]
def arm():                                                 # out of a corner post to the right (+x), the board hanging from it; 0 = where the arm leaves the wall, its height
    root = empty('sign_goods_arm'); g = [bx((.03, 0, -.12), (.06, .14, .62), IRON, .012), rod((.66, 0, 0), .028, 1.30, IRON, 'X', .004, 12)]+log_((.05, 0, -.36), (.42, 0, -.02))+[rod((1.33, 0, 0), .050, .05, P['gold'], 'X', .01, 12)]
    for x in (.50, 1.06): g += links(x, -.02, -.20)
    part('SignGoodsArm', g+move(board('goods', .48, True), .78, -.64), root); return root
def frame():                                               # both of them over the market stall: two posts and a beam, standing behind the table
    root = empty('sign_stall'); g = []; W = 1.30; H = 2.62
    for s in (1, -1): g += [bx((s*W, 0, H/2), (.11, .11, H), RED, .014), bx((s*W, 0, .09), (.17, .17, .18), CREAM, .014), rod((s*W, 0, H+.022), .075, .05, P['gold'], 'Z', .01, 14), bx((s*W, 0, H-.30), (.14, .14, .05), P['gold'], .006)]
    g += [bx((0, 0, H-.13), (2*W, .085, .11), CREAM, .012)]
    for k, x in (('gear', -.60), ('goods', .60)): g += [q for u in (-.24, .24) for q in links(x+u, H-.185, H-.33)]+move(board(k, .43, True), x, H-.72)
    part('SignStall', g, root); return root
def log_(a, b): a, b = Vector(a), Vector(b); d = b-a; o = rod((0, 0, 0), .022, d.length, IRON, 'Z', .003, 10); return [xform(o, T3((a+b)/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())]
ROOTS = [flat('goods'), flat('gear'), arm(), frame()]
bpy.context.view_layer.update(); ALL = [o for r in ROOTS for o in (r, *r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for i in {n.image for q in ALL if q.data for m in q.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    if i.size[0] > 512: i.scale(512, 512); i.pack()
print('tris', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ALL if o.data})
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\shop_signs.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=82); print('GLB', os.path.getsize(f_)//1024, 'KB')
# ---- the two icons, then a picture of all four pieces
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (1, 1, 1, 1); b_[1].default_value = .9
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 1.6; l.angle = .1; aim(bpy.data.objects.new('Sun', l), (-4, -9, 7), (0, 0, 0))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'Standard'; S.cycles.samples = 32; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; c_ = bpy.data.cameras.new('c'); c_.type = 'ORTHO'; c_.ortho_scale = 1.04; S.camera = aim(bpy.data.objects.new('c', c_), (0, -5, 0), (0, 0, 0)); S.render.film_transparent = True; S.render.image_settings.file_format = 'WEBP'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.quality = 88
for k in range(2):
    for j, r in enumerate(ROOTS): r.location.x = 0 if j == k else 50
    S.render.resolution_x = S.render.resolution_y = 160; S.render.filepath = OUT+r'\game_versions\v2\godot\icons\pic_sign_%s.webp' % ('goods', 'gear')[k]; bpy.ops.render.render(write_still=True)
for r, x, z in zip(ROOTS, (-2.6, -1.4, -.6, 2.6), (1.6, 1.6, 2.2, 0)): r.location = (x, 0, z)
S.render.film_transparent = False; S.render.image_settings.file_format = 'PNG'; c_.type = 'PERSP'; c_.lens = 40; aim_ = (Vector((.5, 0, 1.45))-Vector((-.6, -6.2, 1.9))).to_track_quat('-Z', 'Y').to_euler(); S.camera.location = (-.6, -6.2, 1.9); S.camera.rotation_euler = aim_; b_[0].default_value = (.45, .47, .52, 1)
S.render.resolution_x, S.render.resolution_y = 1200, 620; S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'shop_signs.png'); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
