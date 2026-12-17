class_name PoseCapture
extends Node

var poses: Array[PoseFile.Pose]
var out_dir: String
var world_name: String
var gi_mode: String

func _ready() -> void:
	_run()

func _run() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	PerfProbe.prepare_window()
	await get_tree().create_timer(0.5).timeout
	var camera: Camera3D = PoseFile.make_camera(poses[0])
	add_child(camera)
	camera.current = true
	var settle: float = 5.0 if gi_mode == GiSetup.MODE_SDFGI else 2.0
	for pose: PoseFile.Pose in poses:
		PerfProbe.prepare_window()
		PoseFile.place(camera, pose)
		await get_tree().create_timer(settle).timeout
		await _shot(pose.name)
	PerfProbe.prepare_window()
	await get_tree().create_timer(1.0).timeout
	for pose: PoseFile.Pose in poses:
		if not pose.perf:
			continue
		PoseFile.place(camera, pose)
		await PerfProbe.measure(get_tree(), pose.name, gi_mode if gi_mode != "" else "off")
	get_tree().quit(0)

func _shot(pose_name: String) -> void:
	await RenderingServer.frame_post_draw
	var image: Image = get_viewport().get_texture().get_image()
	var stem: String = world_name if gi_mode == "" else "%s_%s" % [world_name, gi_mode]
	var path: String = "%s/%s_pose_%s.png" % [out_dir, stem, pose_name]
	image.save_png(path)
	print("saved ", path, " ", image.get_size())
