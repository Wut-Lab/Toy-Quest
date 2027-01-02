extends "res://village/pet.gd"
## The yeti you gave to Dill. He follows Wheat around the farm, and steps out of the way when Wheat turns round. Until you have given
## Dill one he is not there (farm.gd puts him in his place). The web page has the same in farm.js.

const NEAR := 1.15                    ## metres he stops behind his friend
const FAR := 1.45                     ## and from so far on he comes along
const TIGHT := 1.7                    ## closer than this he makes room, if his friend is heading for him

var leader := ""                      ## who he follows
var _coming := false


func _ready() -> void:
	super()
	turn_rate = 4.5
	add_collision_exception_with.call_deferred(get_parent().get_node(leader))


func _physics_process(delta: float) -> void:
	var friend: Node3D = get_parent().get_node(leader)
	var away := friend.global_position - global_position
	away.y = 0.0
	var far := away.length()
	if talk_left <= 0.0 and (look_at_body == null or wait <= 0.3):
		var ahead := Vector3(sin(friend.heading), 0, cos(friend.heading))
		var meets: bool = friend.wait <= 0.0 and far < TIGHT and ahead.dot(away) < -0.4 * far
		_coming = not meets and far > (NEAR if _coming else FAR)
		if _coming:
			target = friend.global_position
			wait = 0.0
			look_at_body = null
		elif meets:                       # to the side of his friend's way that he is already on
			var side := Vector3(cos(friend.heading), 0, -sin(friend.heading))
			target = global_position + side * (-1.0 if side.dot(away) > 0.0 else 1.0)
			wait = 0.0
			look_at_body = null
		elif wait <= 0.0:
			wait = 0.5
			look_at_body = friend
	super(delta)


## Without a friend to go to he stays where he is.
func _pick_target() -> void:
	target = global_position
