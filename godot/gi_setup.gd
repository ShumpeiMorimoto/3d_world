class_name GiSetup
extends RefCounted

const MODE_SDFGI: String = "sdfgi"

static func apply(env: Environment, mode: String) -> void:
	if mode != MODE_SDFGI:
		return
	env.sdfgi_enabled = true
	env.sdfgi_cascades = 4
	env.sdfgi_min_cell_size = 0.3
	env.sdfgi_use_occlusion = true
	env.sdfgi_bounce_feedback = 0.5
	env.sdfgi_read_sky_light = true
	env.sdfgi_energy = 1.0
