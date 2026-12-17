class_name FogRule
extends RefCounted

const DENSITY: float = 0.001

static func apply(env: Environment, world_name: String) -> void:
	if FileAccess.file_exists("res://worlds/%s_env.json" % world_name):
		return
	env.fog_density = DENSITY
	print("fog rule: density=%.5f" % env.fog_density)
