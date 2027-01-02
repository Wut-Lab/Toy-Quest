extends Node
## Music and sound effects (autoload "Sound"). Everything in audio\ is made by tools\build_scripts\music.py.
## Each kind of place has its own tune; it fades over as you walk from one to the next, and picks up where it left off
## when you come back. Battles always start theirs from the top. Options sets how loud the music and the sounds are.

const SETTINGS := "user://sound.cfg"
const SONGS: Array[String] = ["town", "station", "path", "battle", "forest"]
const FX: Array[String] = ["step", "step2", "jump", "land", "swing", "bonk", "talk", "click", "gold", "buy", "item", "level", "upgrade", "build", "door", "start",
		"hit", "big", "miss", "brace", "heal", "dizzy", "win", "lose", "flee", "whistle", "cannon", "wind", "splash", "coo", "toot", "crow"]
const MUSIC_LEVEL := 0.5
const STEP := 0.47                    ## metres walked between two footsteps
const STEP_GAP := 0.27                ## and at least this many seconds: running, only some of them are heard, or it rattles

var music_on := true
var sounds_on := true
var music_volume := 1.0               # set in Options
var sounds_volume := 1.0
var full_screen := false
var water_pick := -1                  # what the player chose in Options (-1 = nothing yet)
var water: int:                       # how much detail the water has: low 0, medium 1, high 2 (pond.gd); without a choice, no true reflection on the lowest graphics
	get: return water_pick if water_pick >= 0 else 1 if load("res://quality.gd").level == 3 else 2
var graphics := -1                    # low 0, medium 1, high 2; -1 = not chosen: quality.gd finds out by itself
var menu := false                     # the title screen or main menu is up: it plays the paths' tune
var now := ""                         # the tune for where you are
var hush := false                     # the battle is decided: no music until it is over
var songs := {}                       # name -> {player, level, at}
var fx := {}
var _voices: Array[AudioStreamPlayer] = []
var _voice := 0
var _me: Node3D
var _was := Vector3.ZERO
var _walked := 0.0
var _left := false                    # which foot is next: each has a tone of its own
var _air := 0.0
var _whistle := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS      # the music plays on while the Menu pauses the game
	var c := ConfigFile.new()
	if c.load(SETTINGS) == OK:
		music_on = c.get_value("sound", "music", true)
		sounds_on = c.get_value("sound", "sounds", true)
		music_volume = c.get_value("sound", "music_volume", 1.0)
		sounds_volume = c.get_value("sound", "sounds_volume", 1.0)
		graphics = c.get_value("screen", "graphics", -1)
		water_pick = clampi(int(c.get_value("screen", "water", -1)), -1, 2)
		if c.get_value("screen", "full", false) and DisplayServer.get_name() != "headless":
			_fill_screen.call_deferred(true)
	for s in SONGS:
		var p := AudioStreamPlayer.new()
		var tune: AudioStreamOggVorbis = load("res://audio/%s.ogg" % s)
		tune.loop = true
		p.stream = tune
		add_child(p)
		songs[s] = {"player": p, "level": 0.0, "at": 0.0}
	for n in FX:
		fx[n] = load("res://audio/fx_%s.wav" % n)
	for i in 8:                           # up to eight sounds at once
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)
	Game.levelled_up.connect(func(_lv: int) -> void:
		if not Game.in_battle:
			play("level"))


func play(sound: String) -> void:
	if not sounds_on:
		return
	_voice = (_voice + 1) % _voices.size()
	_voices[_voice].stream = fx[sound]
	_voices[_voice].volume_db = linear_to_db(sounds_volume)
	_voices[_voice].play()


## A battle is won or lost: the music makes room for a short tune of its own.
func finale(sound: String) -> void:
	hush = true
	play(sound)


## 0 to 1. Nothing at all is the same as switched off.
func volume(music: bool) -> float:
	return (music_volume if music_on else 0.0) if music else (sounds_volume if sounds_on else 0.0)


func set_volume(music: bool, to: float) -> void:
	if music:
		music_on = to > 0.0
		music_volume = to if to > 0.0 else music_volume
	else:
		sounds_on = to > 0.0
		sounds_volume = to if to > 0.0 else sounds_volume
	_save()


func set_graphics(to: int) -> void:
	graphics = to
	_save()


func set_water(to: int) -> void:
	water_pick = to
	_save()


func set_full_screen(on: bool) -> void:
	_fill_screen(on)
	_save()


func _fill_screen(on: bool) -> void:
	full_screen = on
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)
	get_window().content_scale_factor = maxf(1.0, DisplayServer.screen_get_size().y / 900.0) if on else 1.0      # words and buttons keep their size


func _save() -> void:
	var c := ConfigFile.new()
	c.set_value("sound", "music", music_on)
	c.set_value("sound", "sounds", sounds_on)
	c.set_value("sound", "music_volume", music_volume)
	c.set_value("sound", "sounds_volume", sounds_volume)
	c.set_value("screen", "full", full_screen)
	c.set_value("screen", "graphics", graphics)
	c.set_value("screen", "water", water_pick)
	c.save(SETTINGS)


func _physics_process(delta: float) -> void:
	var room := get_tree().current_scene
	if room == null or not "players" in room:
		return
	var p: Node3D = room.get_node(room.players[room.active])
	if not Game.in_battle:
		hush = false
	var place := "path" if menu else "battle" if Game.in_battle else _place(p.global_position)
	if place != now:
		if place == "battle":
			play("start")
			songs.battle.at = 0.0
		elif place == "station":
			_whistle = 1.5 if now == "path" else 40.0
		now = place
	if now == "station":
		_whistle -= delta
		if _whistle <= 0.0:
			_whistle = randf_range(45.0, 80.0)
			play("whistle")
	_mix(delta)
	_feet(p, delta)


## Which tune belongs here. The borders have some give, so it doesn't flip back and forth. Every room has one of its own.
func _place(at: Vector3) -> String:
	var map: Dictionary = preload("res://village/village_map.gd").data
	for room: Dictionary in map.rooms:
		if absf(at.x - room.x) < 50.0:
			return room.tune
	var give := 1.5 if now == "path" else -1.5
	var station: float = map.square
	if at.x < map.bridge.wood[1] and at.x > map.bridge.wood[0] and at.z > map.bridge.wood[2] and at.z < map.bridge.wood[3]:
		return "path" if Vector2(at.x - map.wood.at[0], at.z - map.wood.at[1]).length() > map.wood.edge + 1.5 - give else "town"      # the wood around Lantern Village, and the village itself
	if at.x < map.bridge.village[1] + 6.0 + give and at.x > map.bridge.village[0] and at.z < map.bridge.village[3] + 2.0:
		return "town"                     # Lantern Village
	if at.z < -28.0 + give and absf(at.x) < 20.0:
		return "path"                     # the pond north of the village
	if at.z > map.short.reg[2] - give and at.z < map.short.reg[3] and at.x < 15.0:
		return "path"                     # the short cut to the village
	if at.z > map.lanes.woods[2] - 1.0 and at.x < (47.0 if at.z < map.lanes.woods[3] else 36.0) + give:
		return "path"                     # the two paths that lead out of the town
	if at.z > map.town.z0 + 3.0 + give:
		return "town"
	if (at.x > map.end - give and at.x < station + give) or (at.x > station and at.z > map.south.z0 - give):
		return "path"
	return "town" if at.x < station - 10.0 else "station"


func _mix(delta: float) -> void:
	for s in SONGS:
		var k: Dictionary = songs[s]
		var on: bool = music_on and s == now and not hush
		if on and not k.player.playing:
			k.player.play(k.at)
		if k.player.playing:
			k.level = move_toward(k.level, 1.0 if on else 0.0, delta * (3.5 if Game.in_battle else 1.0))
			k.player.volume_db = linear_to_db(maxf(k.level * MUSIC_LEVEL * music_volume, 0.0001))
			if not on and k.level == 0.0:
				k.at = k.player.get_playback_position()
				k.player.stop()


## Footsteps, taking off and landing.
func _feet(p: Node3D, delta: float) -> void:
	var step := Vector2(p.global_position.x - _was.x, p.global_position.z - _was.z).length()
	_was = p.global_position
	if p != _me or Game.in_battle or p.guided or step > 0.5:
		_me = p
		_air = 0.0
		return
	if p.is_on_floor():
		if _air > 0.2:
			play("land")
			_walked = 0.0
		_air = 0.0
		if p.is_moving():
			_walked += step
			if _walked > maxf(STEP, Vector2(p.velocity.x, p.velocity.z).length() * STEP_GAP):
				_walked = 0.0
				_left = not _left
				play("step2" if _left else "step")
		else:
			_walked = STEP * 0.6          # the first step is heard soon after setting off
	else:
		if _air == 0.0 and p.velocity.y > 3.0:
			play("jump")
		_air += delta
