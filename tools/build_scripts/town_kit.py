# Puts the post office, the tower, the clock tower, the clock bridge, the shop, the castle tower and its barrier, three double houses, the tall house, the house numbers, the market, the clock repair shop, the toy repair shop and its clipped bushes (town_houses.py), what closes the south road (road_kit.py), the shop symbols (shop_signs.py), the pond's pieces (pond_kit.py) and the boulders and snowy firs (mountains.py) into home_kit.glb, and Howard's house with its owl (howard_house.py), next to the players' own house, so that both games fetch one file and paints are shared.
# blender -b --factory-startup --python town_kit.py          (run it after player_house.py or town_houses.py)
import bpy, os, re
M = r'C:\BlenderAndAI\assets\models'+'\\'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def fetch(file, keep):                                     # only that house and what hangs on it
    had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=M+file); new = set(bpy.data.objects)-had
    root = next(o for o in new if o.name.split('.')[0] == keep); mine = {root, *root.children_recursive}
    for o in new-mine: bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True)      # the old kit also holds older pictures of the pieces that are fetched anew
for f_, k in (('home_kit.glb', 'house_player'), ('forest_village_kit.glb', 'tree_birch'), ('forest_village_kit.glb', 'tree_poplar'), ('forest_village_kit.glb', 'house_forest'), ('forest_village_kit.glb', 'house_log'), ('forest_village_kit.glb', 'house_log2'), ('forest_village_kit.glb', 'house_forest2'), ('forest_village_kit.glb', 'house_stump'), ('forest_village_kit.glb', 'house_nightshop'), ('forest_village_kit.glb', 'house_mendshop'), ('farm_kit.glb', 'farm_shelter'), ('farm_kit.glb', 'farm_gate'), ('farm_kit.glb', 'farm_row'), ('farm_kit.glb', 'farm_barrow'), ('farm_kit.glb', 'scarecrow'), ('farm_kit.glb', 'straw_bale'), ('farm_kit.glb', 'crop_wheat'), ('farm_kit.glb', 'crop_cabbage'), ('farm_kit.glb', 'crop_carrot'), ('farm_kit.glb', 'crop_pumpkin'), ('farm_kit.glb', 'wheat_hat'), ('farm_kit.glb', 'yam_hat'), ('farm_kit.glb', 'dill_sign'), ('farm_kit.glb', 'dill_sign_yam'), ('forest_village_kit.glb', 'fence_rail'), ('forest_village_kit.glb', 'fence_rail_post'), ('howard_house.glb', 'house_howard'), ('howard_house.glb', 'owl_statue'), ('post_office.glb', 'house_post'), ('tower.glb', 'house_tower'), ('clock_tower.glb', 'house_clock'), ('clock_bridge.glb', 'house_bridge'), ('shop.glb', 'house_shop'), ('castle_tower.glb', 'house_castle'), ('pass_bar.glb', 'house_bar'), ('pair_house_1.glb', 'house_pair1'), ('pair_house_2.glb', 'house_pair2'), ('pair_house_3.glb', 'house_pair3'), ('repair_shop.glb', 'house_repair'), ('clipped_bush.glb', 'bush_box'), ('shop_signs.glb', 'sign_goods'), ('shop_signs.glb', 'sign_gear'), ('shop_signs.glb', 'sign_goods_arm'), ('shop_signs.glb', 'sign_stall'), ('road_kit.glb', 'road_closed'), ('road_kit.glb', 'fir_stump'), ('road_kit.glb', 'fir_logs'), ('road_kit.glb', 'ridge_end_sign'), ('pond_kit.glb', 'pond_water'), ('pond_kit.glb', 'pond_dock'), ('pond_kit.glb', 'rowboat'), ('pond_kit.glb', 'toy_boat'), ('pond_kit.glb', 'step_stone'), ('pond_kit.glb', 'reeds'), ('pond_kit.glb', 'lily'), ('pond_kit.glb', 'harbour_sign'), ('pond_kit.glb', 'ChestCove'), ('pond_kit.glb', 'ChestGarden'), ('pond_kit.glb', 'ChestMend'), ('tall_house.glb', 'house_tall'), ('house_numbers.glb', 'house_numbers'), ('market.glb', 'house_market'), ('clock_shop.glb', 'house_mender'), ('mountains.glb', 'rock_round'), ('mountains.glb', 'rock_tall'), ('mountains.glb', 'rock_snow'), ('mountains.glb', 'tree_snow')): fetch(f_, k)
# the lamps of the clock bridge: the village's own, without its round foot, as they are built into the posts (LC in layout.py = where it is cut)
import bmesh
from mathutils import Vector
fetch(r'..\..\game_versions\v2\godot\village\village_kit.glb', 'streetlight'); lamp_ = next(o for o in bpy.data.objects if o.name.split('.')[0] == 'streetlight'); lamp_.name = 'bridge_lamp'; LC = .62
for o in lamp_.children_recursive:
    if o.type != 'MESH': continue
    b_ = bmesh.new(); b_.from_mesh(o.data); inv = o.matrix_world.inverted(); at = inv @ Vector((0, 0, LC)); up = (o.matrix_world.to_3x3().transposed() @ Vector((0, 0, 1))).normalized()
    if 'Post' in o.name: bmesh.ops.bisect_plane(b_, geom=b_.verts[:]+b_.edges[:]+b_.faces[:], plane_co=at, plane_no=up, clear_inner=True)
    b_.to_mesh(o.data); b_.free(); o.location.z -= LC
base = lambda n: re.sub(r'\.\d{3}$', '', n)
for o in bpy.data.objects:                                 # the same paint only once
    for s in o.material_slots: s.material = bpy.data.materials.get(base(s.material.name)) or s.material
for i in list(bpy.data.images): b = bpy.data.images.get(base(i.name)); b and b is not i and i.user_remap(b)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=M+'home_kit.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO')
print('GLB', os.path.getsize(M+'home_kit.glb')//1024, 'KB', [o.name for o in bpy.context.scene.objects], len(bpy.data.materials), 'paints', [i.name for i in bpy.data.images])
