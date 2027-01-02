extends "res://village/pet.gd"
## Toot, Bertram's Trumpet Fairy. It never fights. Talk to it and it makes a faint sound on its trumpet, bends down to you and tilts its
## head this way and that, worried about how you are. The web page has the same in bertram.js.

const voice := "toot"                 # what talk.gd asks for
const WORRY := 2.6                    ## seconds

var _worry := 0.0                     # seconds left, and how far it bends down
var _bent := 0.0
var _t := 0.0


func talk(to: Node3D) -> void:
	look_at_body = to
	talk_left = WORRY
	wait = WORRY + 0.4
	_worry = WORRY
	_t = 0.0


func _physics_process(delta: float) -> void:
	_worry = maxf(0.0, _worry - delta)
	_bent = move_toward(_bent, 1.0 if _worry > 0.0 else 0.0, delta * 4.0)
	_t += delta
	super(delta)


func _animate() -> void:
	super()
	model.rotation.x = 0.16 * _bent
	model.rotation.z = 0.26 * _bent * cos(_t * 2.6)
