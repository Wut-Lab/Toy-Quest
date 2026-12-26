extends CanvasLayer
## The market stall. Three random things from its stock lie on the counter, just for show: they change
## whenever you come back from the path or from indoors. Next to it the action key (E) opens the shop,
## with a tab for each kind of goods. The stall at the station works the same way and sells keepsakes (_keepsakes). To add a tab: add it to TABS and give it rows in _refresh().

const Kit := preload("res://ui_kit.gd")
const Map := preload("res://village/village_map.gd")
const Switcher := preload("res://character_switcher.gd")
const Orb := preload("res://xp_orb.tscn")

const STALL := Vector3(2.55, 0.8, 6.1)        ## middle of the counter
const HALF := Vector2(0.5, 1.2)               ## half its size
const SLOTS: Array[float] = [-0.8, 0.0, 0.8]  ## where the three things lie, along the counter
const REACH := 1.1                            ## how near the counter you must be
const FAR := 45.0                             ## from here on (path or indoors) the display changes
const ORB_HOVER := 0.45
const ORB_XP := 2                             ## what one orb is worth
const TABS := ["Weapons", "XP Orbs"]

var player: Node3D
var station := false                     # he is at the station's stall, not at the village's
var near := false                     # E opens the shop
var panel: PanelContainer
var list: VBoxContainer
var card: Button
var tab := 0
var shown: Array[String] = ["", "", ""]       # an item's name, "orb" or nothing
var _orbs: Array[Node3D] = [null, null, null]
var _was_far := false


func _ready() -> void:
	layer = 3
	add_to_group(&"talk")                 # E asks this group first, then bonks
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)
	center.offset_top = 72
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = Kit.panel()
	panel.custom_minimum_size.x = 560
	panel.visible = false
	center.add_child(panel)
	list = VBoxContainer.new()
	list.add_theme_constant_override("separation", 10)
	panel.add_child(list)
	card = Switcher.make_card("Shop   E")
	card.pressed.connect(talk)
	card.hide()
	add_child(card)
	Game.changed.connect(_refresh)
	get_parent().switched.connect(func(p: Node3D) -> void: player = p)
	restock.call_deferred(true)


# ---------- the stock and the three things on the counter ----------

## The items that nobody has bought yet, by name.
func items() -> Dictionary:
	var left := {}
	for p in get_tree().get_nodes_in_group(&"pickups"):
		if not p.is_queued_for_deletion():
			left[p.item_name] = p
	return left


func orbs_left() -> int:
	return Map.data.orbs.size() - Game.orbs_taken.size()


## Fill the counter: all three anew, or only the places whose goods are sold out.
func restock(anew: bool) -> void:
	var left := items()
	for i in 3:
		var sold: bool = shown.slice(0, i + 1).count("orb") > orbs_left() if shown[i] == "orb" else not left.has(shown[i])
		if anew or sold:
			shown[i] = ""
	var fresh: Array = left.keys() + (["orb"] if orbs_left() > 0 else [])
	fresh = fresh.filter(func(k): return not k in shown)
	fresh.shuffle()
	for i in 3:
		if shown[i] == "":
			if fresh:
				shown[i] = fresh.pop_back()
			elif shown.count("orb") < orbs_left():
				shown[i] = "orb"              # few kinds left: show more than one orb
	for p in left.values():
		p.visible = false
	for i in 3:
		var at := STALL + Vector3(0, 0, SLOTS[i])
		if shown[i] == "orb":
			if _orbs[i] == null:
				_orbs[i] = Orb.instantiate()
				get_node("../XPOrbs").add_child(_orbs[i])
				_orbs[i].global_position = at + Vector3(0, ORB_HOVER, 0)
			continue
		if _orbs[i]:
			_orbs[i].queue_free()
			_orbs[i] = null
		if shown[i]:
			left[shown[i]].global_position = at
			left[shown[i]].visible = true


# ---------- opening it ----------

func _process(_delta: float) -> void:
	if player == null:
		return
	var p := player.global_position
	var far := p.x > FAR
	if far and not _was_far:
		restock(true)
	_was_far = far
	var other: Dictionary = Map.data.stall2
	station = absf(p.x - other.x) < absf(p.x - STALL.x)
	var mid := Vector3(other.x, other.top, other.z) if station else STALL
	var half := Vector2(other.hx, other.hz) if station else HALF
	var d := Vector2(maxf(absf(p.x - mid.x) - half.x, 0.0), maxf(absf(p.z - mid.z) - half.y, 0.0)).length()
	near = d < REACH and get_node("../Talk").nearby == null and not get_node("../Doors").busy
	if panel.visible and d > REACH:
		toggle()                          # he walked away
	var cam := get_viewport().get_camera_3d()
	var at := mid + Vector3(0, 1.0, 0)
	card.visible = near and not panel.visible and cam != null and not cam.is_position_behind(at)
	if card.visible:
		card.reset_size()
		card.position = (cam.unproject_position(at) - Vector2(card.size.x * 0.5, card.size.y)) \
				.clamp(Vector2(8, 8), get_viewport().get_visible_rect().size - card.size - Vector2(8, 8))


## E, or a click on the card: open the shop, or close it again.
func talk() -> bool:
	if not near:
		return false
	toggle()
	return true


func toggle() -> void:
	panel.visible = not panel.visible
	if panel.visible:
		get_node("../Menu").close()
		for other in ["Inventory", "ToyBox", "Workbench", "Lessons"]:
			get_node("../" + other).panel.visible = false
	_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_ESCAPE and panel.visible:
		toggle()
		get_viewport().set_input_as_handled()


# ---------- the shop window ----------

func _refresh() -> void:
	if not panel.visible:
		return
	for c in list.get_children():
		list.remove_child(c)
		c.queue_free()
	var head := HBoxContainer.new()
	var title := Kit.label("Station Shop" if station else "Market Stall", 24)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := Kit.button("Close", 16)
	close.pressed.connect(toggle)
	head.add_child(close)
	list.add_child(head)
	if station:
		_keepsakes()
		return
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 8)
	for i in TABS.size():
		var b := Kit.button(TABS[i], 18)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if i == tab:
			b.add_theme_stylebox_override("normal", b.get_theme_stylebox("pressed"))
			b.add_theme_stylebox_override("hover", b.get_theme_stylebox("pressed"))
		b.pressed.connect(func() -> void: tab = i; _refresh())
		tabs.add_child(b)
	list.add_child(tabs)
	list.add_child(HSeparator.new())
	if tab == 0:
		var left := items()
		for n: String in Game.WEAPONS:
			if left.has(n):
				_offer(n, Game.WEAPONS[n].note, Game.WEAPONS[n].price, buy_item.bind(n))
			else:
				_row(n, Game.WEAPONS[n].note, "In your bag", false, buy_item.bind(n))
	else:
		var note := "Gives %d XP   -   %d left" % [ORB_XP, orbs_left()]
		if orbs_left() > 0:
			_offer("XP Orb", note, Game.ORB_PRICE, buy_orb)
		else:
			_row("XP Orb", note, "Sold out", false, buy_orb)
	list.add_child(Kit.label("Your gold: %d      Beat opponents on the path to earn more." % Game.gold, 15))
	panel.reset_size()


## The station's stall: things for the nutcrackers to wear.
func _keepsakes() -> void:
	list.add_child(HSeparator.new())
	for n: String in Game.KEEPSAKES:
		var k: Dictionary = Game.KEEPSAKES[n]
		if n in Game.keepsakes:
			_row(n, k.note, "In your bag", false, buy_keepsake.bind(n))
		else:
			_offer(n, k.note, k.price, buy_keepsake.bind(n))
	list.add_child(Kit.label("Your gold: %d      Your nutcrackers can wear one keepsake at a time." % Game.gold, 15))
	panel.reset_size()


## Something you can buy, if you have the gold.
func _offer(title: String, note: String, amount: int, what: Callable) -> void:
	_row(title, note, "Buy: %d gold" % amount if Game.gold >= amount else "%d gold" % amount, Game.gold >= amount, what)


func _row(title: String, note: String, action: String, on: bool, what: Callable) -> void:
	var row := HBoxContainer.new()
	var text := VBoxContainer.new()
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.add_theme_constant_override("separation", 0)
	text.add_child(Kit.label(title, 19))
	text.add_child(Kit.label(note, 15))
	row.add_child(text)
	var b := Kit.button(action, 17)
	b.custom_minimum_size = Vector2(140, 48)
	b.disabled = not on
	b.pressed.connect(what)
	row.add_child(b)
	list.add_child(row)


func buy_item(n: String) -> void:
	var p: Node3D = items().get(n)
	if p == null or not Game.pay(Game.WEAPONS[n].price):
		return
	Sound.play("buy")
	p.queue_free()
	get_node("../Inventory").add_item(n, p.item_scene)      # this also saves
	restock(false)
	_refresh()


func buy_keepsake(n: String) -> void:
	if Game.buy_keepsake(n):              # this also saves
		Sound.play("buy")
		get_node("../Inventory").show_toast("%s added to your bag" % n)


func buy_orb() -> void:
	for i in Map.data.orbs.size():
		if not i in Game.orbs_taken:
			if Game.buy_orb(i):
				Sound.play("buy")
				Game.add_xp(ORB_XP)           # this also saves
				get_node("../XPOrbs").bump()
				restock(false)
				_refresh()
			return
