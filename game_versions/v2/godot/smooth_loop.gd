extends RefCounted
## Makes a clip loop without a hitch (same as smoothLoop in the web version).
## The models' clips have their first picture one frame after the start, so at every turn they jumped to it. The start now
## gets the same picture as the end. The body's bounce in a walk also turned round very sharply, which shook at a run: it is rounded off.

const STEPS := 24


static func apply(clip: Animation, walk := false) -> void:
	clip.loop_mode = Animation.LOOP_LINEAR
	if clip.has_meta(&"smooth"):
		return                            # everybody with this model shares the clip
	clip.set_meta(&"smooth", true)
	for t in clip.get_track_count():
		var last := clip.track_get_key_count(t) - 1
		if last > 0 and clip.track_get_key_time(t, 0) > 0.001:
			clip.track_insert_key(t, 0.0, clip.track_get_key_value(t, last))
		if walk and last > 0 and clip.track_get_type(t) == Animation.TYPE_POSITION_3D:
			_round_off(clip, t)


static func _round_off(clip: Animation, t: int) -> void:
	var at := range(STEPS).map(func(i: int) -> Vector3: return clip.position_track_interpolate(t, clip.length * i / STEPS))
	for again in 2:
		at = range(STEPS).map(func(i: int) -> Vector3: return (at[i - 1] + at[i] * 2.0 + at[(i + 1) % STEPS]) / 4.0)
	while clip.track_get_key_count(t) > 0:
		clip.track_remove_key(t, 0)
	for i in STEPS + 1:
		clip.position_track_insert_key(t, clip.length * i / STEPS, at[i % STEPS])
