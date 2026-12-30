extends CharacterBody3D
## Playable nutcracker.
## W / Up: walk forward (hold Shift to run).  S / Down: walk backward.  A D / Left Right: turn.
## Jump: Space.   Action: E - bonks whatever is in front with the thing in his hand, or talks to a mini nutcracker next to him.   Chomp only: Enter.   F: take over the nutcracker you're standing next to.   Tab or Q: cycle nutcrackers.   (The camera follows behind; drag to orbit.)
## Walk/Idle blend automatically; Jump plays over the whole body;
## Bonk swings the right arm on top of whatever he is doing.
## Chomp plays on top of everything (jaw + beard only), so he can chomp while walking or jumping.

@export var walk_speed := 0.94        ## m/s - matches the stride at the 4.7x scale used in the scene
@export var run_speed := 2.4         ## m/s while holding Shift (the walk cycle plays faster to match)
@export var back_speed := 0.59        ## m/s walking backwards
@export var turn_rate := 2.4         ## radians per second when turning with A/D
@export var jump_velocity := 4.1     ## m/s upward -> about 0.86 m high
@export var model_path: NodePath = ^"Model"
@export var controlled := true       ## only the controlled nutcracker reads the keyboard (Tab swaps)
@export var start_heading_deg := 0.0
@export var display_name := "Goldfinch"
@export_enum("Green", "Red", "Blue") var gem_color := "Green"  ## colour of the gem / sphere on what he holds

# Timing of the Jump clip (from Blender, 24 fps): crouch peaks at frame 4, feet touch down at frame 17.
const JUMP_CROUCH_T := 3.0 / 24.0
const JUMP_LAND_T := 16.0 / 24.0

var heading := 0.0                   # radians; he faces (sin, 0, cos) of this
var _heading_was := 0.0              # the same, one physics step ago
var jump_windup := 0.12              # set from jump_velocity so the clip matches the air time
var jump_anim_speed := 1.0
var _moving := false
var _refire := false
var _air_t := -1.0                   # seconds since leaving the floor (-1 = not jumping)
var _jump_air_time := 1.0
var _stride := 1.0                  # walk-cycle playback speed (1 = walk, higher = run)

# Bonk swing: [seconds, upper arm, forearm] - radians about the sideways axis, added to the playing animation.
const SWING := [[0.0, 0.0, 0.0], [0.13, -1.3, -0.35], [0.24, -0.35, 1.15], [0.34, -0.35, 1.15], [0.6, 0.0, 0.0]]
const SWING_HIT_T := 0.22

var guided := false                  # on his way through a door (doors.gd moves him)
var seat := {}                       # the place on a bench he sits on (benches.gd)
var sit := 0.0                       # 0 = standing, 1 = legs straight out
var puppet_walk := false             # a battle is moving him: play the walk
var _bonk_t := -1.0                  # seconds into the swing (-1 = not swinging)
var _bonk_hit := false
var _knock := Vector3.ZERO           # push from being bonked, fades out
var _wobble_t := -1.0
var _wobble_dir := Vector3.ZERO
var _skel: Skeleton3D
var _arm_clean := {}                 # bone -> animated rotation without the swing
var _arm_set := {}                   # bone -> rotation we last wrote

var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var anim: AnimationPlayer
var tree: AnimationTree
var move_blend := 0.0
const SmoothLoop := preload("res://smooth_loop.gd")
var walk_name: StringName
var idle_name: StringName
var jump_timer := -1.0               # >= 0 while winding up for a jump

var held: Node3D                     # the item in his right hand (null = the birdhouse)

@onready var model: Node3D = get_node_or_null(model_path)


func _ready() -> void:
	add_to_group(&"nutcrackers")      # everyone you can play as
	heading = deg_to_rad(start_heading_deg)
	_heading_was = heading
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_ON      # moves smoothly on fast screens too
	if model:
		for c in model.get_children():
			c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF     # animated every frame already
	if model == null:
		push_error("Nutcracker: the model did not load. Open the project in the Godot editor once so it imports the .glb.")
		return
	anim = _find_anim_player(model)
	if anim == null:
		push_error("Nutcracker: no AnimationPlayer found in the imported model.")
		return
	# Godot strips the "_loop" suffix on import ("Walk_loop" -> "Walk"); accept either name.
	walk_name = _clip(&"Walk")
	idle_name = _clip(&"Idle")
	for n in [walk_name, idle_name]:
		if anim.has_animation(n):
			SmoothLoop.apply(anim.get_animation(n), n == walk_name)
	_build_tree()
	Game.changed.connect(show_keepsake)
	show_keepsake()
	Game.changed.connect(show_skates)
	show_skates()


func _clip(base: StringName) -> StringName:
	for n in [base, StringName(base + "_loop"), StringName(base + "-loop")]:
		if anim.has_animation(n):
			return n
	push_warning("Nutcracker: animation '%s' not found" % base)
	return base


func _find_anim_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n
	for c in n.get_children():
		var found := _find_anim_player(c)
		if found:
			return found
	return null


func _build_tree() -> void:
	var bt := AnimationNodeBlendTree.new()

	var idle := AnimationNodeAnimation.new()
	idle.animation = idle_name
	var walk := AnimationNodeAnimation.new()
	walk.animation = walk_name
	var jump := AnimationNodeAnimation.new()
	jump.animation = &"Jump"
	# Stretch the jump clip so its airborne part lasts exactly as long as he's in the air.
	var air_time := 2.0 * jump_velocity / gravity
	_jump_air_time = air_time
	jump_anim_speed = (JUMP_LAND_T - JUMP_CROUCH_T) / air_time
	jump_windup = JUMP_CROUCH_T / jump_anim_speed
	var jump_speed := AnimationNodeTimeScale.new()
	var chomp := AnimationNodeAnimation.new()
	chomp.animation = &"Chomp"

	var move := AnimationNodeBlend2.new()          # 0 = idle, 1 = walk

	var jump_shot := AnimationNodeOneShot.new()    # whole-body jump over idle/walk
	jump_shot.fadein_time = 0.05
	jump_shot.fadeout_time = 0.12

	var chomp_shot := AnimationNodeOneShot.new()   # jaw + beard only, on top of everything
	chomp_shot.fadein_time = 0.04
	chomp_shot.fadeout_time = 0.08
	chomp_shot.filter_enabled = true
	var chomp_anim := anim.get_animation(&"Chomp")
	for i in chomp_anim.get_track_count():
		var p := chomp_anim.track_get_path(i)
		var s := String(p)
		if s.ends_with(":Jaw") or s.ends_with(":Beard"):
			chomp_shot.set_filter_path(p, true)

	bt.add_node(&"idle", idle)
	bt.add_node(&"walk", walk)
	bt.add_node(&"jump", jump)
	bt.add_node(&"chomp", chomp)
	bt.add_node(&"move", move)
	bt.add_node(&"jump_shot", jump_shot)
	bt.add_node(&"jump_speed", jump_speed)
	bt.add_node(&"chomp_shot", chomp_shot)
	bt.connect_node(&"move", 0, &"idle")
	bt.add_node(&"stride", AnimationNodeTimeScale.new())   # speeds the walk cycle up when running
	bt.connect_node(&"stride", 0, &"walk")
	bt.connect_node(&"move", 1, &"stride")
	bt.connect_node(&"jump_shot", 0, &"move")
	bt.connect_node(&"jump_speed", 0, &"jump")
	bt.connect_node(&"jump_shot", 1, &"jump_speed")
	bt.connect_node(&"chomp_shot", 0, &"jump_shot")
	bt.connect_node(&"chomp_shot", 1, &"chomp")
	bt.connect_node(&"output", 0, &"chomp_shot")

	tree = AnimationTree.new()
	add_child(tree)
	tree.tree_root = bt
	tree.anim_player = tree.get_path_to(anim)
	tree.root_node = tree.get_path_to(anim.get_node(anim.root_node))
	tree.active = true
	tree.set("parameters/jump_speed/scale", jump_anim_speed)
	var skels := model.find_children("*", "Skeleton3D", true, false)
	if not skels.is_empty():
		_skel = skels[0]
		tree.mixer_applied.connect(_apply_swing)
		tree.mixer_applied.connect(_apply_sit)


## Which way he faces on the screen right now. Read by the camera.
func shown_heading() -> float:
	return lerp_angle(_heading_was, heading, Engine.get_physics_interpolation_fraction())


func _physics_process(delta: float) -> void:
	_heading_was = heading
	if model:
		model.position.y = SKATE_LIFT * (1.0 - sit) if _skates else 0.0      # up on his wheels, but not higher on a bench
	if tree:                              # nobody sees him move from far away
		var cam := get_viewport().get_camera_3d()
		var seen: bool = controlled or guided or cam == null or cam.global_position.distance_to(global_position) < 30.0
		if tree.active != seen:
			tree.active = seen
	if guided:
		velocity = Vector3.ZERO
		jump_timer = -1.0
		_stride = 1.0
		_moving = puppet_walk
		move_blend = move_toward(move_blend, 1.0 if puppet_walk else 0.0, delta * 6.0)
		if tree:
			tree.set("parameters/stride/scale", 1.0)
			tree.set("parameters/move/blend_amount", move_blend)
		_update_bonk(delta)
		model.rotation.y = heading
		return
	if not is_on_floor():
		velocity.y -= gravity * delta

	if _refire and tree:
		tree.set("parameters/jump_shot/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
		_refire = false

	# leave the floor after the crouch at the start of the jump animation
	if jump_timer >= 0.0:
		jump_timer += delta
		if jump_timer >= jump_windup:
			velocity.y = jump_velocity
			jump_timer = -1.0
			_air_t = 0.0

	var turn := 0.0
	var fwd := 0.0
	if controlled:
		turn = float(Input.is_physical_key_pressed(KEY_A) or Input.is_action_pressed("ui_left")) \
				- float(Input.is_physical_key_pressed(KEY_D) or Input.is_action_pressed("ui_right"))
		fwd = float(Input.is_physical_key_pressed(KEY_W) or Input.is_action_pressed("ui_up")) \
				- float(Input.is_physical_key_pressed(KEY_S) or Input.is_action_pressed("ui_down"))

	heading = wrapf(heading + turn * turn_rate * delta, -PI, PI)
	if model:
		model.rotation.y = heading      # the model's front is +Z, so heading 0 faces +Z
	var facing := Vector3(sin(heading), 0.0, cos(heading))
	var running := fwd > 0.0 and Input.is_physical_key_pressed(KEY_SHIFT)
	var speed := ((run_speed if running else walk_speed) if fwd > 0.0 else back_speed) * Game.pace()      # on skates he glides: faster, with the same steps
	_stride = move_toward(_stride, run_speed / walk_speed if running else 1.0, delta * 6.0)
	if tree:
		tree.set("parameters/stride/scale", _stride)
	velocity.x = facing.x * fwd * speed + _knock.x
	velocity.z = facing.z * fwd * speed + _knock.z
	_knock = _knock.move_toward(Vector3.ZERO, delta * 5.0)
	move_and_slide()
	_update_bonk(delta)

	# landed earlier than a floor-to-floor jump (on top of a box): end the jump pose now
	if _air_t >= 0.0:
		_air_t += delta
		if is_on_floor() and _air_t > 0.1:
			if _air_t < _jump_air_time * 0.9 and tree and tree.get("parameters/jump_shot/active"):
				tree.set("parameters/jump_shot/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT)
			_air_t = -1.0

	_moving = absf(fwd) > 0.01 or absf(turn) > 0.01 or puppet_walk
	move_blend = move_toward(move_blend, 1.0 if _moving else 0.0, delta * 6.0)
	if tree:
		tree.set("parameters/move/blend_amount", move_blend)


func is_moving() -> bool:
	return _moving


func jump() -> void:
	if guided:
		return
	if tree == null or not is_on_floor() or jump_timer >= 0.0:
		return
	jump_timer = 0.0
	if tree.get("parameters/jump_shot/active"):
		# still finishing the last jump (e.g. landed early on a box): stop it, restart next frame
		tree.set("parameters/jump_shot/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_ABORT)
		_refire = true
	else:
		tree.set("parameters/jump_shot/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)


func chomp() -> void:
	if tree:
		tree.set("parameters/chomp_shot/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)


## Swing whatever is in his hand (birdhouse, sword or scepter) at what is in front of him.
func bonk() -> void:
	if tree == null or _bonk_t >= 0.0:
		return
	_bonk_t = 0.0
	_bonk_hit = false
	Sound.play("swing")
	chomp()


## The same swing without touching anything: battles work out the hit themselves.
func swing() -> void:
	bonk()
	_bonk_hit = true


## Rock on his heels without being pushed (used in battles).
func wobble(dir: Vector3) -> void:
	_wobble_t = 0.0
	_wobble_dir = dir
	chomp()


## Called on a nutcracker that has been hit. dir points away from whoever did it.
func get_bonked(dir: Vector3) -> void:
	_knock = dir * 1.9
	velocity.y = 1.6
	_wobble_t = 0.0
	_wobble_dir = dir
	chomp()


func _update_bonk(delta: float) -> void:
	if _bonk_t >= 0.0:
		_bonk_t += delta
		if not _bonk_hit and _bonk_t >= SWING_HIT_T:
			_bonk_hit = true
			_hit_things()
		if _bonk_t >= SWING[-1][0]:
			_bonk_t = -1.0
	if _wobble_t >= 0.0 and model:       # rock on his heels like a wooden toy
		_wobble_t += delta
		var lean := 0.0
		if _wobble_t < 1.0:
			lean = 0.32 * exp(-4.0 * _wobble_t) * sin(_wobble_t * 14.0)
		else:
			_wobble_t = -1.0
		var d := _wobble_dir.rotated(Vector3.UP, -heading)
		model.rotation.x = lean * d.z
		model.rotation.z = -lean * d.x


func _hit_things() -> void:
	var facing := Vector3(sin(heading), 0.0, cos(heading))
	var ball := SphereShape3D.new()
	ball.radius = 0.25
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.transform.origin = global_position + facing * (0.75 if held else 0.5) + Vector3(0, 0.65, 0)
	q.exclude = [get_rid()]
	var thing: Node3D = null
	for hit in get_world_3d().direct_space_state.intersect_shape(q):
		var body := hit.collider as Node3D
		if body.is_in_group(&"minis"):
			continue                      # nobody bonks the little ones
		if body.has_method("get_bonked"):
			var away := body.global_position - global_position
			away.y = 0.0
			body.get_bonked(away.normalized() if away.length() > 0.01 else facing)
			_pop_text(body.global_position + Vector3(0, 2.35, 0))
			return
		thing = body
	if thing == null:
		return                            # swung at thin air
	_pop_text(q.transform.origin + Vector3(0, 0.6, 0))
	var mesh := thing.get_node_or_null("Mesh") as Node3D
	if mesh:                              # boxes jolt a little
		var tw := create_tween()
		tw.tween_property(mesh, "position", facing * 0.06, 0.04)
		tw.tween_property(mesh, "position", Vector3.ZERO, 0.35).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


func _pop_text(at: Vector3) -> void:
	Sound.play("bonk")
	var l := Label3D.new()
	l.text = "Bonk!"
	l.font_size = 96
	l.outline_size = 28
	l.pixel_size = 0.0028
	l.modulate = Color(1.0, 0.82, 0.25)
	l.outline_modulate = Color(0.04, 0.15, 0.2)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	get_parent().add_child(l)
	l.global_position = at
	l.scale = Vector3.ONE * 0.4
	var tw := l.create_tween()
	tw.tween_property(l, "scale", Vector3.ONE, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(l, "global_position", at + Vector3(0, 0.25, 0), 0.7)
	tw.tween_callback(l.queue_free)


## Runs right after the animations are applied each frame and adds the swing to the right arm.
func _apply_swing() -> void:
	if _bonk_t < 0.0:
		if _arm_set.has(_skel.find_bone("UpperArm_R")):      # swing over: leave the arm as the animation wants it
			_add_turn("UpperArm_R", 0.0)
			_add_turn("ForeArm_R", 0.0)
			_arm_set.erase(_skel.find_bone("UpperArm_R"))
			_arm_set.erase(_skel.find_bone("ForeArm_R"))
		return
	for i in range(1, SWING.size()):
		if _bonk_t <= SWING[i][0]:
			var k := smoothstep(SWING[i - 1][0], SWING[i][0], _bonk_t)
			_add_turn("UpperArm_R", lerpf(SWING[i - 1][1], SWING[i][1], k))
			_add_turn("ForeArm_R", lerpf(SWING[i - 1][2], SWING[i][2], k))
			return


## His wooden legs have no knees: on a bench they stick straight out, like a toy's.
func _apply_sit() -> void:
	for n in ["Leg_L", "Leg_R"]:
		if sit > 0.0:
			_add_turn(n, -1.5 * sit)
		elif _arm_set.has(_skel.find_bone(n)):
			_add_turn(n, 0.0)
			_arm_set.erase(_skel.find_bone(n))


func _add_turn(bone_name: String, angle: float) -> void:
	var b := _skel.find_bone(bone_name)
	if b < 0:
		return
	# The animation does not rewrite the bone every frame, so never add the swing to an already swung arm.
	var now := _skel.get_bone_pose_rotation(b)
	if not (_arm_set.has(b) and now.is_equal_approx(_arm_set[b])):
		_arm_clean[b] = now
	_skel.set_bone_pose_rotation(b, _arm_clean[b] * Quaternion(Vector3.RIGHT, angle))
	_arm_set[b] = _skel.get_bone_pose_rotation(b)


func _unhandled_input(event: InputEvent) -> void:
	if not controlled:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_SPACE:
				jump()
			KEY_E:
				for t in get_tree().get_nodes_in_group(&"talk"):
					if t.talk():
						return
				bonk()
			KEY_ENTER, KEY_KP_ENTER:
				chomp()


## Put an item in his right hand in place of the birdhouse.
func equip(scene: PackedScene) -> void:
	unequip()
	var hand := model.find_child("NC2_Hand_R", true, false) as Node3D
	_show_birdhouse(hand, false)
	held = scene.instantiate()
	hand.add_child(held)
	held.set_gem(gem_color)
	# the hand's own axes lie on their side: stand the item up, then lean it forward and a little outward
	var turn := Quaternion(Vector3.RIGHT, PI / 2) * Quaternion(Vector3.RIGHT, 0.35) * Quaternion(Vector3.BACK, 0.18)
	held.transform = Transform3D(Basis(turn).scaled(Vector3.ONE / 4.0), Vector3.ZERO)


const KEEPSAKES := preload("res://keepsakes.glb")

var _keepsake: Node3D
var _worn := ""

## Shows the worn keepsake on him. Each model is already in place, so it only has to hang on the right part.
func show_keepsake() -> void:
	if Game.worn == _worn:
		return
	_worn = Game.worn
	if _keepsake:
		_keepsake.queue_free()
		_keepsake = null
	if _worn:
		var all := KEEPSAKES.instantiate()
		_keepsake = all.get_node(_worn.replace(" ", ""))
		_keepsake.owner = null
		all.remove_child(_keepsake)
		all.free()
		model.find_child("Head" if _worn == "Old Ribbon" else "Spine", true, false).add_child(_keepsake)


const SKATES := preload("res://roller_skates.glb")
const SKATE_LIFT := 0.014 * 4.7       ## how high the wheels are (HEIGHT in skates.py), at his size

var _skates: Array[Node] = []

## Puts the roller skates under his boots once you own them.
func show_skates() -> void:
	if ("Roller Skates" in Game.upgrades) == not _skates.is_empty():
		return
	for s in _skates:
		s.queue_free()
	_skates.clear()
	if "Roller Skates" in Game.upgrades:
		var pair := SKATES.instantiate()
		for side in ["L", "R"]:
			var s := pair.get_node("Skate" + side)
			s.owner = null
			pair.remove_child(s)
			model.find_child("Leg_" + side, true, false).add_child(s)
			_skates.append(s)
		pair.free()


## Empty his hand and give the birdhouse back.
func unequip() -> void:
	if held:
		held.queue_free()
		held = null
	_show_birdhouse(model.find_child("NC2_Hand_R", true, false), true)


func _show_birdhouse(hand: Node3D, on: bool) -> void:
	for n in ["NC2_Birdhouse", "NC2_HandTinsel", "NC2_HandOrnaments"]:   # the house and what hangs below it
		var part := hand.get_node_or_null(n) as Node3D
		if part:
			part.visible = on
