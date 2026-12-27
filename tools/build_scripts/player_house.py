# The house of the three nutcrackers you play as, dressed like they are: a red coat with gold buttons, epaulettes, a white belt and a black hat for a roof.
# blender -b --factory-startup --python player_house.py -- kit          -> assets\models\home_kit.glb and the pictures player_house_*.png (their rooms inside: homes.py, "ours")
# Built at toy size like the houses in world.py (front faces -Y), then enlarged; it stands on the same plot as a cottage and shares a cottage's doorway.
import sys, os
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(r'C:\BlenderAndAI\tools\build_scripts\world.py', encoding='utf8').read().split('\nONLY_KIT = {}')[0])
W, D, Z0, H = .60, .42, .05, .92; MID = Z0+.56; ANG = radians(43); RIDGE = Z0+H+W*math.tan(ANG)      # half width, half depth, step, wall height, belt line, roof

def slope_roof(g):                                         # charcoal shingles, edged with gold like a hat's brim
    L = (W+.13)/cos(ANG); y1 = D+.11; rows, cols = 7, 8
    for s in (1, -1):
        d = Vector((s*cos(ANG), 0, -sin(ANG))); n = Vector((s*sin(ANG), 0, cos(ANG))); M = T3((0, 0, RIDGE+.012)) @ Matrix((n.cross(-d), n, -d)).transposed().to_4x4(); add = lambda o: g.append(xform(o, M))
        coarse(False); add(box((0, .015, -L/2), (2*y1, .030, L), DARK, .006, 'X'))
        for e in (1, -1): add(box((e*(y1+.004), .010, -L/2), (.034, .078, L+.02), CREAM, .010, 'Z')); add(box((e*(y1+.024), .010, -L/2), (.010, .040, L), GOLD, .003))
        add(box((0, .012, -L-.004), (2*y1+.02, .052, .022), GOLD, .006)); coarse(True)
        for r in range(rows):                              # rounded wooden shingles, bottom row first
            z = -L+.012+r*(L-.09)/(rows-1); cnt = cols-r % 2; w = (2*y1-.03)/cols
            for c in range(cnt):
                hw = w/2-.003; tp = min(.165, -z-.052); pts = [(hw*cos(pi+pi*k/8), .0465*sin(pi+pi*k/8)) for k in range(9)]+[(hw, tp), (-hw, tp)]
                add(xform(prism([(x, q+.045) for x, q in pts], 0, .020, GREY if (c*3+r*2) % 7 == 0 else DARK, .004, 'Z'), T3(((c-(cnt-1)/2)*w, .036, z)) @ R3(.09, 4, 'X')))
    coarse(False); g += [rod((0, 0, RIDGE+.050), .036, 2*y1+.05, CREAM, 'Y', .008, 24)]+[sphere((0, e*(y1+.045), RIDGE+.050), .044, GOLD, 1, 12) for e in (1, -1)]
def star(r, y0, y1, m, n=5, q=.45): return prism([((r if k % 2 == 0 else r*q)*sin(pi*k/n), (r if k % 2 == 0 else r*q)*cos(pi*k/n)) for k in range(2*n)], y0, y1, m, .003)

root = empty('house_player'); g = [box((0, 0, Z0/2), (2*W+.14, 2*D+.14, Z0), GREY, .014)]
for k in range(8): z = Z0+H*(k+.5)/8; g.append(box((0, 0, z), (2*W, 2*D, H/8), RED if z < MID else CREAM, .011, 'X'))      # the coat below, a white collar above
for k in range(round(W*math.tan(ANG)/.112)):
    z0 = Z0+H+k*.112; z1 = min(z0+.112, RIDGE-.004); a, b_ = [(RIDGE-z)/math.tan(ANG) for z in (z0, z1)]; g.append(prism([(-a, z0), (a, z0), (b_, z1), (-b_, z1)], -D, D, RED, .009))
for x in (1, -1):
    for y in (1, -1):                                      # corner posts, with an epaulette on every shoulder
        g += [rod((x*W, y*D, Z0+H/2), .040, H, BLUE, seg=24), rod((x*W, y*D, Z0+.03), .050, .06, GOLD, seg=20), rod((x*W, y*D, MID+.050), .078, .026, GOLD, seg=20)]
        g += [rod((x*W+.066*cos(a), y*D+.066*sin(a), MID+.008), .0125, .062, YEL, seg=6, b=.002) for a in [2*pi*j/12 for j in range(12)]]
g += [box((0, 0, MID), (2*W+.030, 2*D+.030, .062), CREAM, .008, 'X'), box((0, 0, MID+.036), (2*W+.034, 2*D+.034, .012), GOLD, .003), box((0, 0, MID-.036), (2*W+.034, 2*D+.034, .012), GOLD, .003)]      # the belt and its buckle
g += [box((0, -D-.026, MID), (.150, .026, .115), GOLD, .008), box((0, -D-.036, MID), (.100, .020, .066), RED, .005), xform(star(.030, -D-.056, -D-.040, GOLD), T3((0, 0, MID)))]
slope_roof(g)
g += [box((.27, .16, RIDGE-.10), (.15, .15, .42), BLUE, .010, 'Z'), box((.27, .16, RIDGE+.105), (.195, .195, .040), CREAM, .010), rod((.27, .16, RIDGE+.150), .048, .07, GREY, seg=24), rod((.27, .16, RIDGE+.187), .036, .006, HOLE, seg=20)]      # chimney
# a nutcracker's tall hat on the ridge, plume and all
hz = RIDGE+.055; hy = -D+.13; g += [xform(lathe('hat', [(1e-4, 0), (.098, 0), (.102, .012), (.090, .10), (.108, .205), (.104, .215), (1e-4, .222)], DARK, 28), T3((0, hy, hz)))]+[xform(lathe('band', [(r-.012, z-w), (r+.006, z-w), (r+.006, z+w), (r-.012, z+w)], GOLD, 28), T3((0, hy, hz))) for r, z, w in ((.100, .018, .012), (.106, .200, .010))]
g += [xform(star(.052, -.112, -.088, GOLD, 8, .62), T3((0, hy, hz+.110)))]+[xform(lathe('plume', [(1e-4, 0), (.020, .010), (.034, .055), (.026, .110), (1e-4, .150)], m, 14), T3((0, hy-.082, hz+z)) @ R3(.12, 4, 'X')) for m, z in ((RED, .185),)]+[sphere((0, hy-.092, hz+.190), .020, GOLD, 1, 10)]
# front: door between two sentry poles under a small hood, a row of buttons on either side
g += door('PlayerDoor', root, .25, .49, Z0, -D, BLUE); g.append(box((0, -D-.12, .020), (.36, .15, .040), GREY, .012))
for s in (1, -1):
    g += [xform(disc(.0165, -D-.020, -D+.004, GOLD, .005, 16), T3((s*.215, 0, z))) for z in (.135, .225, .315, .405, .495)]
    g += put(window(.15, .19, None, GREEN), T3((s*.385, -D, .33)))
    g += put(window(.22, .22, BLUE), T3((s*W, 0, .33)) @ RZ(s*pi/2))+put(window(.15, .17, (GREEN, RED)[s > 0]), T3((s*W, 0, .80)) @ RZ(s*pi/2))+put(window(.17, .20, BLUE), T3((s*.30, D, .33)) @ RZ(pi))
# upstairs: one window each, in their own color
for x, m in ((-.36, RED), (0, GREEN), (.36, BLUE)): g += put(window(.135, .175, m), T3((x, -D, .80)))
g += [xform(star(.105, -D-.034, -D-.004, GOLD, 8, .60), T3((0, 0, 1.16))), xform(disc(.046, -D-.046, -D-.030, RED, .004, 20), T3((0, 0, 1.16))), xform(star(.030, -D-.056, -D-.044, GOLD), T3((0, 0, 1.16)))]      # the badge on the gable
g += [xform(disc(.0165, -D-.020, -D+.004, GOLD, .005, 16), T3((x, 0, 1.045))) for x in (-.26, -.13, .13, .26)]
part('PlayerBody', g, root)
for o in root.children_recursive: o.location *= K*UP; o.data.transform(Matrix.Scale(K*UP, 4))
bpy.context.view_layer.update(); ALL = [root]+list(root.children_recursive)
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
P = [o.matrix_world @ v.co for o in ALL if o.data for v in o.data.vertices]; print('SIZE', [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)], 'tris', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ALL if o.data})
for i in {q.image for o in ALL if o.data for m in o.data.materials for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'}: i.scale(256, 256); i.pack()
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\home_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=70); print('GLB', os.path.getsize(f_)//1024, 'KB')
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.50, .58, .72, 1); b_[1].default_value = .7
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .06; l.color = (1, .84, .66); aim(bpy.data.objects.new('Sun', l), (-9, -13, 11), (0, 0, 0)); bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(mat('Lawn', (.16, .30, .10), 0, .9))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 900, 760; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for n, loc in (('front', (-4.5, -15, 4.2)), ('back', (9, 13, 6))):
    c_ = bpy.data.cameras.new(n); c_.lens = 42; S.camera = aim(bpy.data.objects.new(n, c_), loc, (0, 0, 3.7)); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'player_house_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
