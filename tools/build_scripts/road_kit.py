# What closes the village's end of Ridge Line Road for a while, and what is left of it later, and the name sign there: a barrier with a sign, the stump of the fir that fell across the road, and the same fir sawn into logs.
# The fallen fir itself is the village's own tree, laid down by the games (shortcut.gd, shortcut.js). Everything is built in metres, fronts face -Y.
# blender -b --factory-startup --python road_kit.py -- kit          -> assets\models\road_kit.glb and the picture road_kit.png. Then town_kit.py, which puts the pieces into home_kit.glb
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
_p = open(BS+'mountain_pass.py', encoding='utf8').read(); exec(_p[_p.index('LOG, LOGD, ENDS = '):_p.index('def snowy(')])      # the same round logs as Brass's cabin
def road_closed():                                         # two striped boards on trestles right across the road, and a sign
    root = empty('road_closed'); g = []; W = 2.45
    for x in (-W+.25, W-.25):
        for s in (1, -1): g += log((x, s*.42, -.05), (x, -s*.05, 1.32), .065, LOGD, 9)
        g += log((x, -.24, .42), (x, .24, .42), .040, LOGD, 8)
    for z in (.62, 1.10):                                  # the boards, their stripes slanting towards the middle
        g.append(bx((0, -.135, z), (2*W, .05, .27), CREAM, .008)); n = 8
        for k in range(n):
            x = -W+.22+(2*W-.44)*k/(n-1); t = .09 if x < 0 else -.09
            for y in (-.172, -.110): g.append(prism([(x-.14-t, z-.128), (x+.14-t, z-.128), (x+.14+t, z+.128), (x-.14+t, z+.128)], y, y+.012, RED, 0))
    g += [bx((0, -.215, .90), (1.92, .06, .80), GREEN, .014), bx((0, -.235, .90), (1.82, .06, .70), OAK, .012)]
    g += [xform(text(t, s, IVORY, .012), T3((0, -.272, z))) for t, s, z in (('Road closed', .245, 1.065), ('A tree fell over. It is fine.', .105, .835), ('The road is not.', .105, .675))]
    part('RoadClosedWood', g, root); return root
_s = open(BS+'station.py', encoding='utf8').read(); exec(_s[_s.index('def sign('):_s.index('\n# wall lamp')])                  # the same name signs as at the station and the city
def fir_stump():                                           # snapped, not sawn: a ring of long splinters round a pale middle
    root = empty('fir_stump'); r = random.Random(4); g = [rod((0, 0, .15), .20, .36, LOGD, 'Z', .01, 14), rod((0, 0, .335), .165, .02, ENDS, 'Z', .002, 14)]
    for k in range(13):
        a = 2*pi*k/13; h = r.uniform(.10, .34)*(1.25 if cos(a) < 0 else .7); o = prism([(-.045, 0), (.045, 0), (r.uniform(-.02, .02), h)], -.02, .02, ENDS if k % 3 else LOGD, 0); g.append(xform(o, T3((.155*cos(a), .155*sin(a), .32)) @ RZ(a+pi/2)))
    for k in range(5): a = 2*pi*k/5+.4; g += log((.12*cos(a), .12*sin(a), .10), (.42*cos(a), .42*sin(a), -.04), .07, LOGD, 8, False)      # roots
    part('StumpWood', g, root); return root
def fir_logs():                                            # the same tree, once the menders are through with it: a neat stack, a chopping block and the axe in it
    root = empty('fir_logs'); g = []; q = random.Random(9); R = .19
    for row, n in enumerate((4, 3, 2)):
        for k in range(n): x = (k-(n-1)/2)*(2*R+.012); y = q.uniform(-.05, .05); g += log((x, y-.72, R+row*R*1.76), (x, y+.72, R+row*R*1.76), R*q.uniform(.95, 1.0), LOGD, 14)
    for s in (1, -1): g += log((s*.93, .45, -.05), (s*.93, .45, .75), .035, LOG, 8)+log((s*.93, -.45, -.05), (s*.93, -.45, .75), .035, LOG, 8)
    g += log((1.62, -.30, -.02), (1.62, -.30, .42), .23, LOGD, 16); M = T3((1.60, -.32, .40)) @ R3(-.62, 4, 'Y'); g += [bx(None, (.035, .045, .72), OAK, .010, 0, M @ T3((0, 0, .36))), bx(None, (.24, .045, .13), IRON, .010, 0, M @ T3((-.06, 0, .02))), bx(None, (.05, .060, .16), RED, .008, 0, M @ T3((.0, 0, .02)))]
    part('LogsWood', g, root); return root
ROOTS = [road_closed(), fir_stump(), fir_logs(), sign('ridge_end_sign', 'Village', RED, GREEN, 'Road', 'Pine Block', 'Ridge Line')]      # for whoever comes in: the village's name; for whoever leaves: the road's
bpy.context.view_layer.update(); ALL = [o for r in ROOTS for o in (r, *r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for i in {n.image for q in ALL if q.data for m in q.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    if i.size[0] > 512: i.scale(512, 512); i.pack()
print('tris', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ALL if o.data})
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\road_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=82); print('GLB', os.path.getsize(f_)//1024, 'KB')
# ---- a picture of the three side by side
ROOTS[1].location = (3.6, 0, 0); ROOTS[2].location = (5.6, 0, 0); ROOTS[3].location = (3.6, 2.5, 0)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.74, .72, .70, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .06; aim(bpy.data.objects.new('Sun', l), (-9, -9, 9), (0, 0, 0)); g_ = bx((2, 0, -.05), (30, 30, .1), GRN, 0)
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1200, 520; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; c_ = bpy.data.cameras.new('c'); c_.lens = 34; S.camera = aim(bpy.data.objects.new('c', c_), (2.2, -8.6, 2.6), (2.5, 0, .7)); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'road_kit.png'); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
