# The Mini-Zeppelin: what the rat soldiers could not finish and you can. The permanent upgrade for fast travel; also a picture in the menu (hideout.gd, zeppelin.gd).
# blender -b --factory-startup --python mini_zeppelin.py -- kit          -> assets\models\mini_zeppelin.glb and a picture. About 1 m long, nose towards -Y, its middle at 0, 0, 0
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
CR, TE, RE, WO = mat('ZepCream', (.80, .68, .46), 0, .5), mat('ZepTeal', (.045, .25, .27), 0, .45), mat('ZepRed', (.52, .045, .035), 0, .45), mat('ZepWood', (.36, .185, .085), 0, .6); QU = [mat('ZepQuilt%d' % i, c, 0, .85) for i, c in enumerate(((.80, .52, .14), (.14, .28, .48), (.34, .42, .15), (.52, .22, .28)))]; GL = mat('ZepGlass', (.95, .62, .22), 0, .3, .9, 1)
L_, R_ = .56, .215; girth = lambda y: R_*max(0, 1-abs(y/L_)**(2.3 if y < 0 else 1.9))**.62
def skin(y, a, e=0): r = girth(y)+e; return Vector((r*cos(a), y, r*math.sin(a)))
bm = bmesh.new(); na, ny = 32, 28; ys = [-L_*cos(pi*j/ny) for j in range(ny+1)]; g_ = [[bm.verts.new(skin(y, 2*pi*i/na)) for i in range(na)] for y in ys]
for j in range(ny):
    for i in range(na): f = bm.faces.new((g_[j][i], g_[j][(i+1) % na], g_[j+1][(i+1) % na], g_[j+1][i])); f.smooth = True; f.material_index = (i//4) % 2
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); hull = obj('hull', bm, CR, 60); hull.data.materials.append(TE); g = [hull]
g += [tube([tuple(skin(y, 2*pi*k/32, .002)) for k in range(33)], lambda t: .008, BRASS, 7) for y in (-.40, -.16, .14, .36)]+[sphere((0, -L_-.005, 0), .032, BRASS, 1, 12)]
def lay(y, a, w, h, m, e=.008, n=4):
    bm = bmesh.new(); r = girth(y); q = [[bm.verts.new(skin(y+(i/n-.5)*w, a+(j/n-.5)*h/r, e)) for i in range(n+1)] for j in range(n+1)]
    for j in range(n):
        for i in range(n): bm.faces.new((q[j][i], q[j][i+1], q[j+1][i+1], q[j+1][i])).smooth = True
    o = obj('p', bm, m, 60); d = skin(y, a); d.y = 0; sum(p.normal.dot(d) for p in o.data.polygons) < 0 and o.data.flip_normals(); return uv(o, 'Y')
for y, a, k in ((-.26, .35, 0), (.02, 2.75, 1), (.24, .15, 2), (-.05, 1.0, 3), (-.30, 2.5, 3), (.25, 2.9, 0)):
    g.append(lay(y, a, .13, .12, QU[k])); r = girth(y)
    for s in (1, -1): g += [bar(skin(y+q*.13, a+s*(.06-.010)/r, .012), skin(y+q*.13, a+s*(.06+.014)/r, .012), .006, .004, IVORY) for q in (-.35, 0, .35)]+[bar(skin(y+s*(.065-.010), a+q*.12/r, .012), skin(y+s*(.065+.014), a+q*.12/r, .012), .006, .004, IVORY) for q in (-.35, 0, .35)]
for k in range(4):                                         # fins, and the propeller behind them
    M = R3(pi*k/2, 4, 'Y'); f_ = [(.30, .135), (.50, .06), (.60, .09), (.60, .25), (.50, .27)]; g += [xform(pr(f_, -.010, .010, (RE, TE)[k % 2], .004), M)]+[xform(bar((0, *a), (0, *b), .020, .018, BRASS), M) for a, b in zip(f_[2:], f_[3:]+[f_[0]])]
# the cabin below, hung on ropes: a walnut shell of a boat with round windows, a lantern in front
g += [xform(prism([(-.20, .05), (.20, .05), (.17, -.03), (.10, -.075), (-.12, -.075), (-.19, -.02)], -.075, .075, WO, .012), T3((0, -.02, -.335)) @ RZ(pi/2)), bx((0, -.02, -.283), (.175, .43, .016), RE, .004), bx((0, .05, -.235), (.12, .20, .085), CR, .008), bx((0, .05, -.187), (.15, .24, .014), TE, .004)]
g += [q for s in (1, -1) for y in (-.01, .05, .11) for q in (cyl((s*.062, y, -.232), .022, .010, BRASS, 'X', 12), cyl((s*.066, y, -.232), .015, .010, GL, 'X', 12))]+[q for s in (1, -1) for y in (-.10, .02) for q in (cyl((s*.082, y, -.325), .024, .012, BRASS, 'X', 12), cyl((s*.087, y, -.325), .016, .010, GL, 'X', 12))]
g += [bar((s*.07, y, -.28), skin(y*1.25, -pi/2+s*.55, -.005), .009, .009, WO) for s in (1, -1) for y in (-.20, -.07, .17)]+[cyl((0, -.255, -.262), .022, .045, GL, 'Z', 10), cyl((0, -.255, -.236), .027, .010, BRASS, 'Z', 10), cyl((0, -.255, -.288), .027, .010, BRASS, 'Z', 10)]
g += [q for s in (1, -1) for q in (sphere((s*.088, -.10, -.375), .030, SACKM, 1.25, 10),)] if 'SACKM' in globals() else []
root = empty('mini_zeppelin'); part('ZepBody', g, root)
K = [cyl((0, .625, 0), .030, .07, BRASS, 'Y', 14), sphere((0, .665, 0), .026, RE, 1, 10)]+[xform(prism([(-.018, 0), (.018, 0), (.045, .10), (.036, .19), (0, .215), (-.036, .19), (-.045, .10)], -.005, .005, IVORY, .003), T3((0, .635, 0)) @ R3(2*pi*k/3, 4, 'Y') @ RZ(.45)) for k in range(3)]; part('ZepProp', K, root, (0, .635, 0))
W = [cyl((0, 0, .03), .030, .05, BRASS, 'Z', 14), cyl((0, 0, .09), .010, .12, BRASS, 'Z', 8)]+[xform(tube([(s*(.055+.045*cos(t)), 0, .175+.040*math.sin(t)) for t in [2*pi*q/16 for q in range(17)]], lambda t: .011, BRASS, 7), Matrix()) for s in (1, -1)]+[bx((0, 0, .165), (.035, .018, .05), BRASS, .003)]; part('ZepKey', put(W, T3((0, .05, girth(.05)-.012))), root, (0, .05, .22))
bpy.context.view_layer.update(); ALL = [root, *root.children_recursive]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for i in {n.image for q in ALL if q.data for m in q.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}: i.scale(256, 256); i.pack()
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\mini_zeppelin.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=70); print('GLB', os.path.getsize(f_)//1024, 'KB', 'tris', sum(len(p.vertices)-2 for o in ALL if o.data for p in o.data.polygons))
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.7, .75, .85, 1); b_[1].default_value = .9
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .1; aim(bpy.data.objects.new('Sun', l), (-5, -6, 7), (0, 0, 0)); c_ = bpy.data.cameras.new('c'); c_.lens = 60; S.camera = aim(bpy.data.objects.new('c', c_), (-2.0, -2.1, .55), (0, .02, -.04))
S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 900, 640; S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'mini_zeppelin.png'); bpy.ops.render.render(write_still=True); print('ALLDONE'); sys.stdout.flush(); os._exit(0)
