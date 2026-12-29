# A way into a dark forest: firs that lean over a path, and behind them layers of darkness, so that the path fades to black. Origin = on the ground where you walk in, front faces -Y, 3.6 m deep.
# Used by ridge.py (both ends of the way behind Clock Repair) and testroom.py; run after station.py's head.
def shade_mat():                                           # black, with soft edges
    n = 256; v, u = (np.mgrid[0:n, 0:n]+.5)/n; a = smoothstep_((1-np.hypot((u-.5)/.5, np.maximum(0, v-.35)/.65))/.55)*.62; i = bpy.data.images.new('shade', n, n, alpha=True); p = np.zeros((n, n, 4)); p[..., 3] = a; i.pixels = p.ravel().tolist(); i.filepath_raw = TEX+'shade.png'; i.file_format = 'PNG'; i.save()
    m = mat('Shade', (0, 0, 0), 0, 1); nt = m.node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Specular IOR Level'].default_value = 0; m.surface_render_method = 'BLENDED'; return m
smoothstep_ = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def forest_gate(name, trees=((-2.85, .55, 1.0, 11), (2.9, .65, 1.05, 11), (-2.5, 1.7, 1.05, 15), (2.5, 1.85, .95, 15), (-1.1, 3.1, 1.15, 4), (1.2, 3.2, 1.1, 5))):
    had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\slim\village_kit.glb'); new = set(bpy.data.objects)-had; fir = next(o for o in new if o.name.split('.')[0] == 'FirMesh'); bpy.context.view_layer.update(); me = fir.data; me.transform(fir.matrix_world)
    for q in new: bpy.data.objects.remove(q)
    root = empty(name)
    for k, (x, y, s, lean) in enumerate(trees):            # they all share one mesh
        q = bpy.data.objects.new('GateFir%d' % k, me); S.collection.objects.link(q); q.parent = root; q.matrix_local = T3((x, y, -.05)) @ Matrix.Rotation(radians(lean)*(-1 if x > 0 else 1), 4, 'Y') @ RZ(k*1.9) @ Matrix.Scale(s, 4)
    soft, black = shade_mat(), mat('Dark', (0, 0, 0), 0, 1); next(q for q in black.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = 0; quads = [(1.9, 3.9, .75+.55*i, soft) for i in range(4)]+[(1.7, 3.6, 3.0, black)]
    bm = bmesh.new(); uv_ = bm.loops.layers.uv.new('UVMap')
    for w, h, y, m_ in quads:
        f = bm.faces.new([bm.verts.new(p) for p in ((-w, y, -.02), (w, y, -.02), (w, y, h), (-w, y, h))]); f.material_index = int(m_ is black)
        for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv_].uv = c
    dm = bpy.data.meshes.new('GateDarkGlass'); bm.to_mesh(dm); bm.free(); dm.materials.append(soft); dm.materials.append(black); q = bpy.data.objects.new('GateDarkGlass', dm); S.collection.objects.link(q); q.parent = root; return root      # ("Glass" in a name = casts no shadow, in both games)
