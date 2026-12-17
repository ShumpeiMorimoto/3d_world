class_name WorldLoader
extends RefCounted

static func load_world(world_name: String) -> Node3D:
	var path: String = "res://worlds/%s.glb" % world_name
	var scene: PackedScene = load(path) as PackedScene
	if scene == null:
		push_error("world not found or not imported: " + path)
		return null
	var root: Node3D = scene.instantiate() as Node3D
	if root != null:
		tint_trim_materials(root)
	return root

static func tint_trim_materials(root: Node) -> void:
	var seen: Dictionary = {}
	for node: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = (node as MeshInstance3D).mesh
		if mesh == null:
			continue
		for i: int in mesh.get_surface_count():
			var mat: BaseMaterial3D = mesh.surface_get_material(i) as BaseMaterial3D
			if mat == null or mat.resource_name != "OsmTrim" or seen.has(mat):
				continue
			seen[mat] = true
			mat.vertex_color_use_as_albedo = true
			mat.vertex_color_is_srgb = false
			mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			mat.texture_repeat = true

static func count_collision_bodies(root: Node) -> int:
	var count: int = 0
	for body: Node in root.find_children("*", "StaticBody3D", true, false):
		for shape: Node in body.get_children():
			if shape is CollisionShape3D:
				count += 1
				break
	return count

static func has_directional_light(root: Node) -> bool:
	return not root.find_children("*", "DirectionalLight3D", true, false).is_empty()

static func configure_lights(root: Node, shadow_distance: float) -> void:
	for light: Node in root.find_children("*", "DirectionalLight3D", true, false):
		var sun: DirectionalLight3D = light as DirectionalLight3D
		sun.shadow_enabled = true
		sun.light_angular_distance = 1.2
		sun.shadow_blur = 1.6
		sun.directional_shadow_max_distance = shadow_distance
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
