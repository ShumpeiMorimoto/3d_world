class_name LineArtOverlay
extends MeshInstance3D

func _init() -> void:
	var quad: QuadMesh = QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	mesh = quad
	extra_cull_margin = 16384.0
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = load("res://line_art.gdshader") as Shader
	material_override = material

func configure(style: Dictionary) -> void:
	var material: ShaderMaterial = material_override as ShaderMaterial
	material.set_shader_parameter("paper_color", style["paper"])
	material.set_shader_parameter("line_color", style["line"])
	material.set_shader_parameter("line_width", style["line_width"])
	material.set_shader_parameter("depth_threshold", style["depth_threshold"])
	material.set_shader_parameter("normal_threshold", style["normal_threshold"])
	material.set_shader_parameter("normal_fade_distance", style["normal_fade_distance"])
