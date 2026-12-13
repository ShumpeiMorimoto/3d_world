class_name WorldLoader
extends RefCounted

static func load_world(world_name: String) -> Node3D:
	var path: String = "res://worlds/%s.glb" % world_name
	var scene: PackedScene = load(path) as PackedScene
	if scene == null:
		push_error("world not found or not imported: " + path)
		return null
	return scene.instantiate() as Node3D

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
		sun.directional_shadow_max_distance = shadow_distance
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
