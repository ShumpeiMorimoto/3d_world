class_name PlayerSpawner
extends RefCounted

const LIFT: float = 0.05

static func place(player: Player, world: Node3D, space: PhysicsDirectSpaceState3D) -> void:
	var marker: Node = world.find_child("PlayerStart", true, false)
	if marker is Node3D:
		var start: Node3D = marker as Node3D
		player.global_position = start.global_position + Vector3(0.0, LIFT, 0.0)
		var forward: Vector3 = -start.global_basis.z
		player.rotation.y = atan2(-forward.x, -forward.z)
		return
	player.global_position = _ground_below_origin(space)

static func _ground_below_origin(space: PhysicsDirectSpaceState3D) -> Vector3:
	var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(
		Vector3(0.0, 500.0, 0.0), Vector3(0.0, -500.0, 0.0)
	)
	var hit: Dictionary = space.intersect_ray(query)
	if hit.is_empty():
		push_warning("no ground under origin, spawning at y=5")
		return Vector3(0.0, 5.0, 0.0)
	return (hit["position"] as Vector3) + Vector3(0.0, 0.1, 0.0)
