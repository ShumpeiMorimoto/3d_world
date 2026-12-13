class_name Capture
extends Node

var player: Player
var out_dir: String
var world_name: String
var style_name: String

func _ready() -> void:
	_run()

func _run() -> void:
	DirAccess.make_dir_recursive_absolute(out_dir)
	await _wait(4.0)
	_report("settled")
	await _shot(1)
	Input.action_press("move_forward")
	await _wait(CliArgs.get_value("walk", "3.0").to_float())
	Input.action_release("move_forward")
	await _shot(2)
	player.look(deg_to_rad(120.0), deg_to_rad(5.0))
	await _wait(1.5)
	await _shot(3)
	var fps: Array[float] = []
	for i: int in 3:
		await _wait(2.0)
		fps.append(Performance.get_monitor(Performance.TIME_FPS))
	print("fps samples: ", fps)
	_report("final")
	get_tree().quit(0)

func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout

func _shot(index: int) -> void:
	await RenderingServer.frame_post_draw
	var image: Image = get_viewport().get_texture().get_image()
	var stem: String = world_name if style_name == RenderStyle.DEFAULT else "%s_%s" % [world_name, style_name]
	var path: String = "%s/%s_%d.png" % [out_dir, stem, index]
	image.save_png(path)
	print("saved ", path)

func _report(label: String) -> void:
	print(
		"[%s] pos=%s on_floor=%s fps=%s prims=%s draws=%s vram_mb=%.0f"
		% [
			label,
			player.global_position,
			player.is_on_floor(),
			Performance.get_monitor(Performance.TIME_FPS),
			Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		]
	)
