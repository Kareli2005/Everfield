class_name SpriteSheet

const FRAME_ORDER := ["idle", "walk"]


static func add_animation(frames: SpriteFrames, anim: String, texture: Texture2D, frame_size: Vector2i, frame_ms: Array) -> void:
	frames.add_animation(anim)
	frames.set_animation_loop(anim, true)
	frames.set_animation_speed(anim, 1000.0 / frame_ms[0])
	for i in texture.get_width() / frame_size.x:
		var atlas := AtlasTexture.new()
		atlas.atlas = texture
		atlas.region = Rect2(Vector2(i * frame_size.x, 0), frame_size)
		frames.add_frame(anim, atlas, float(frame_ms[i % frame_ms.size()]) / frame_ms[0])
