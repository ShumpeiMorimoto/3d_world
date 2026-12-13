class_name WorldEnv
extends RefCounted

const KNOWN_KEYS: Array[String] = [
	"glow", "glow_intensity", "glow_bloom",
	"fog_density", "fog_color",
	"volumetric_fog", "volumetric_fog_density",
	"ssr", "sky_energy", "ambient_energy", "exposure",
]

static func apply(env: Environment, world_name: String) -> void:
	var path: String = "res://worlds/%s_env.json" % world_name
	if not FileAccess.file_exists(path):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		push_error("world env: invalid JSON, using defaults: " + path)
		return
	var cfg: Dictionary = parsed
	for key: Variant in cfg.keys():
		if not KNOWN_KEYS.has(str(key)):
			push_warning("world env: unknown key ignored: " + str(key))
	_apply_glow(env, cfg)
	_apply_fog(env, cfg)
	if cfg.has("ssr"):
		env.ssr_enabled = _flag(cfg, "ssr")
	_set_float(cfg, "sky_energy", func(v: float) -> void: env.background_energy_multiplier = v)
	_set_float(cfg, "ambient_energy", func(v: float) -> void: env.ambient_light_energy = v)
	_set_float(cfg, "exposure", func(v: float) -> void: env.tonemap_exposure = v)
	print("world env applied: ", path)

static func _apply_glow(env: Environment, cfg: Dictionary) -> void:
	if cfg.has("glow"):
		env.glow_enabled = _flag(cfg, "glow")
	_set_float(cfg, "glow_intensity", func(v: float) -> void: env.glow_intensity = v)
	_set_float(cfg, "glow_bloom", func(v: float) -> void: env.glow_bloom = v)

static func _apply_fog(env: Environment, cfg: Dictionary) -> void:
	if cfg.has("fog_density"):
		_set_float(cfg, "fog_density", func(v: float) -> void:
			env.fog_enabled = v > 0.0
			env.fog_density = v)
	if cfg.has("fog_color"):
		var c: Variant = cfg["fog_color"]
		if c is Array and (c as Array).size() == 3:
			var a: Array = c
			env.fog_light_color = Color(float(a[0]), float(a[1]), float(a[2]))
		else:
			push_error("world env: fog_color must be [r, g, b]")
	if cfg.has("volumetric_fog"):
		env.volumetric_fog_enabled = _flag(cfg, "volumetric_fog")
	_set_float(cfg, "volumetric_fog_density", func(v: float) -> void: env.volumetric_fog_density = v)

static func _flag(cfg: Dictionary, key: String) -> bool:
	return cfg.get(key, false) == true

static func _set_float(cfg: Dictionary, key: String, setter: Callable) -> void:
	if not cfg.has(key):
		return
	var v: Variant = cfg[key]
	if v is float or v is int:
		setter.call(float(v))
	else:
		push_error("world env: %s must be a number" % key)
