extends SceneTree
# Makes the small pictures for the menus (icons/pic_*.webp) from the Game Guide's pictures in assets/guide. Run game_guide.ps1 first, then
#   Godot --headless --path <any project> --script icons.gd -- toy_train item_sword face_howard ...
func _init():
	var from := "C:/BlenderAndAI/assets/guide/"; var to := "C:/BlenderAndAI/game_versions/v2/godot/icons/"
	for n in OS.get_cmdline_user_args():
		var im := Image.load_from_file(from + n + ".webp"); im.convert(Image.FORMAT_RGBA8)
		if not n.begins_with("face_"):      # trimmed to the thing itself; faces are already cut to size
			var u := im.get_used_rect(); var s: int = max(u.size.x, u.size.y) + 6
			var sq := Image.create(s, s, false, Image.FORMAT_RGBA8); sq.blit_rect(im, u, Vector2i((s - u.size.x) / 2, (s - u.size.y) / 2)); im = sq
		im.fix_alpha_edges(); im.resize(128, 128, Image.INTERPOLATE_LANCZOS); im.save_webp(to + "pic_" + n.substr(n.find("_") + 1) + ".webp", true, 0.85)
	quit()
