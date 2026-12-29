extends CanvasLayer
## The market stall. Three random things from its stock lie on the counter, just for show: they change
## whenever you come back from the path or from indoors. Next to it the action key (E) opens the shop,
## with a tab for each kind of goods. The counter in the keepsake shop in Minute City works the same way (_keepsakes). To add a tab: add it to TABS and give it rows in _refresh().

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
const TABS := ["Weapons", "Supplies"]

var player: Node3D
var in_keepsakes := false                     # he is at the counter of the keepsake shop, not at the village's stall
var near := false                     # E opens the shop
var panel: PanelContainer
var list: VBoxContainer
var shelf: HBoxContainer              # the goods, side by side
var card: Button
var tab := 0
var shown: Array[String] = ["", "", ""]       # an item's name, "orb" or nothing
var _orbs: Array[Node3D] = [null, null, null]
var _was_far := false
var _greeted := false                 # Gregg says hello once a visit


func _ready() -> void:
	layer = 3
	add_to_group(&"talk")                 # E asks this group first, then bonks
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_TOP_WIDE)
	center.offset_top = 72
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	panel = Kit.toy_board(Kit.RED)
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

## The keepsake shop's keeper. He stands behind the counter, where nobody can come close enough to talk to him with E.
func _gregg(text: String) -> void:
	get_node("../Talk").say(_gregg_node(), "Gregg: " + text, 3.5)


func _gregg_node() -> Node3D:
	return get_node("../Village/Gregg")

func _process(_delta: float) -> void:
	if player == null:
		return
	var p := player.global_position
	var far := p.x > FAR
	if far and not _was_far:
		restock(true)
	_was_far = far
	var other: Dictionary = Map.data.stall2
	in_keepsakes = absf(p.x - other.x) < absf(p.x - STALL.x)
	var mid := Vector3(other.x, other.top, other.z) if in_keepsakes else STALL
	var half := Vector2(other.hx, other.hz) if in_keepsakes else HALF
	var d := Vector2(maxf(absf(p.x - mid.x) - half.x, 0.0), maxf(absf(p.z - mid.z) - half.y, 0.0)).length()
	near = d < REACH and get_node("../Talk").nearby == null and not get_node("../Doors").busy
	if in_keepsakes and near and not _greeted:
		_greeted = true
		_gregg("Welcome, welcome! Every keepsake on this counter has a story. Have a look!")
	elif d > 20.0:
		_greeted = false
	if panel.visible and d > REACH:
		toggle()                          # he walked away
	var cam := get_viewport().get_camera_3d()
	var at := mid + Vector3(0, 1.0, 0)
	card.visible = near and not panel.visible and not (in_keepsakes and _gregg_node().talk_left > 0.0) and cam != null and not cam.is_position_behind(at)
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
	var title := Kit.label("Keepsake Shop" if in_keepsakes else "Market Stall", 24)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	head.add_child(Kit.label("Your gold: %d    " % Game.gold, 18))
	var close := Kit.block("Close", 16, Kit.RED)
	close.pressed.connect(toggle)
	head.add_child(close)
	list.add_child(head)
	shelf = HBoxContainer.new()
	shelf.alignment = BoxContainer.ALIGNMENT_CENTER
	shelf.add_theme_constant_override("separation", 10)
	if in_keepsakes:
		_keepsakes()
		return
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 8)
	for i in TABS.size():
		var b := Kit.block(TABS[i], 18, Kit.BLUE)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if i == tab:
			Kit.paint(b, Kit.BLUE, true)
		b.pressed.connect(func() -> void: tab = i; _refresh())
		tabs.add_child(b)
	list.add_child(tabs)
	list.add_child(shelf)
	if tab == 0:
		var left := items()
		for n: String in Game.WEAPONS:
			if left.has(n):
				_offer(n, Game.WEAPONS[n].note, Game.WEAPONS[n].price, buy_item.bind(n))
			else:
				_row(n, Game.WEAPONS[n].note, "In your bag", false, buy_item.bind(n))
	else:
		var note := "Gives %d XP   -   %d left" % [ORB_XP, orbs_left()]
		if Game.level == Game.LEVEL_MAX:
			_row("XP Orb", note, "Top level", false, buy_orb)
		elif orbs_left() > 0:
			_offer("XP Orb", note, Game.ORB_PRICE, buy_orb)
		else:
			_row("XP Orb", note, "Sold out", false, buy_orb)
		for n: String in Game.CONSUMABLES.keys().filter(func(k: String) -> bool: return Game.CONSUMABLES[k].has("price")):
			var c: Dictionary = Game.CONSUMABLES[n]
			var got: int = Game.consumables.get(n, 0)
			var text := "%s\nYou have %d" % [c.note, got]
			if got < Game.HOLD:
				_offer(n, text, c.price, buy_consumable.bind(n))
			else:
				_row(n, text, "Bag is full", false, buy_consumable.bind(n))
	list.add_child(Kit.label("Beat opponents on the path to earn more gold.", 15))
	panel.reset_size()


## The keepsake shop: things for the nutcrackers to wear.
func _keepsakes() -> void:
	list.add_child(shelf)
	for n: String in Game.KEEPSAKES:
		var k: Dictionary = Game.KEEPSAKES[n]
		if n in Game.keepsakes:
			_row(n, k.note, "In your bag", false, buy_keepsake.bind(n))
		else:
			_offer(n, k.note, k.price, buy_keepsake.bind(n))
	list.add_child(Kit.label("You can wear one keepsake at a time.", 15))
	panel.reset_size()


## Something you can buy, if you have the gold.
func _offer(title: String, note: String, amount: int, what: Callable) -> void:
	_row(title, note, "Buy: %d gold" % amount if Game.gold >= amount else "%d gold" % amount, Game.gold >= amount, what)


func _row(title: String, note: String, action: String, on: bool, what: Callable) -> void:
	var strip := PanelContainer.new()
	strip.custom_minimum_size.x = 146 if in_keepsakes else 172
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.35, 0.22, 0.08, 0.09)
	sb.set_corner_radius_all(10)
	sb.set_content_margin_all(9)
	sb.content_margin_bottom = 13
	strip.add_theme_stylebox_override("panel", sb)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 3)
	strip.add_child(col)
	var pic := Kit.picture(Kit.item(title), 92)
	pic.modulate.a = 1.0 if on or action.contains("gold") else 0.55      # yours already, or sold out
	col.add_child(pic)
	for part in [[title, 18], [note, 14]]:
		var l := Kit.label(part[0], part[1])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = strip.custom_minimum_size.x - 20      # so that its height is right at once
		col.add_child(l)
	var room := Control.new()             # keeps the buttons in one line
	room.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(room)
	var b := Kit.block(action, 16, Kit.GREEN)
	b.custom_minimum_size.y = 44
	b.disabled = not on
	b.pressed.connect(what)
	col.add_child(b)
	shelf.add_child(strip)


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
		_gregg("Good choice! It suits you.")


func buy_consumable(n: String) -> void:
	if Game.buy_consumable(n):            # this also saves, and shows the shop anew
		Sound.play("buy")


func buy_orb() -> void:
	if Game.level == Game.LEVEL_MAX:      # it would be wasted
		return
	for i in Map.data.orbs.size():
		if not i in Game.orbs_taken:
			if Game.buy_orb(i):
				Sound.play("buy")
				Game.add_xp(ORB_XP)           # this also saves
				get_node("../XPOrbs").bump()
				restock(false)
				_refresh()
			return
