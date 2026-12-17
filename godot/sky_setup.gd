class_name SkySetup
extends RefCounted

static func build_environment(world_name: String) -> Environment:
	var env: Environment = Environment.new()
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.ssao_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.25
	env.glow_hdr_threshold = 1.6
	env.glow_bloom = 0.0
	env.tonemap_exposure = 0.8
	_apply_shared_look(env)
	var hdr_path: String = "res://worlds/%s_sky.hdr" % world_name
	if ResourceLoader.exists(hdr_path):
		var sky_material: PanoramaSkyMaterial = PanoramaSkyMaterial.new()
		sky_material.panorama = load(hdr_path) as Texture2D
		env.background_energy_multiplier = 0.7
		env.ambient_light_energy = 0.6
		var sky: Sky = Sky.new()
		sky.sky_material = sky_material
		env.sky = sky
		env.background_mode = Environment.BG_SKY
		env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
		env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	else:
		env.background_mode = Environment.BG_COLOR
		env.background_color = Color(0.02, 0.02, 0.025)
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color = Color(0.25, 0.25, 0.3)
		env.ambient_light_energy = 0.6
	WorldEnv.apply(env, world_name)
	return env

static func _apply_shared_look(env: Environment) -> void:
	env.ssao_radius = 1.6
	env.ssao_intensity = 2.4
	env.ssao_power = 1.6
	env.ssao_detail = 0.6
	env.fog_enabled = true
	env.fog_light_color = Color(0.80, 0.87, 0.96)
	env.fog_density = 0.003
	env.fog_sky_affect = 0.0
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.1
	env.adjustment_saturation = 1.12

static func make_fallback_sun() -> DirectionalLight3D:
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50.0, 30.0, 0.0)
	sun.light_energy = 1.3
	return sun
