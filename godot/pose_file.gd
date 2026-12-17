class_name PoseFile
extends RefCounted

class Pose:
	var name: String
	var location: Vector3
	var target: Vector3
	var hfov_deg: float
	var perf: bool = false

static func to_godot(v: Array) -> Vector3:
	return Vector3(float(v[0]), float(v[2]), -float(v[1]))

static func load_poses(path: String) -> Array[Pose]:
	var result: Array[Pose] = []
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		push_error("pose file: invalid JSON: " + path)
		return result
	var entries: Array = (parsed as Dictionary).get("poses", [])
	for entry: Dictionary in entries:
		var pose: Pose = Pose.new()
		pose.name = str(entry["name"])
		pose.location = to_godot(entry["location"])
		pose.target = to_godot(entry["target"])
		pose.hfov_deg = float(entry["hfov_deg"])
		pose.perf = bool(entry.get("perf", false))
		result.append(pose)
	return result

static func make_camera(pose: Pose) -> Camera3D:
	var camera: Camera3D = Camera3D.new()
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.fov = pose.hfov_deg
	camera.far = 2000.0
	return camera

static func place(camera: Camera3D, pose: Pose) -> void:
	camera.global_position = pose.location
	camera.look_at(pose.target, Vector3.UP)
