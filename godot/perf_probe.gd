class_name PerfProbe
extends RefCounted

const WARMUP_SEC: float = 5.0
const MEASURE_SEC: float = 10.0
const SIZE: Vector2i = Vector2i(1920, 1080)

static func prepare_window() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
	DisplayServer.window_set_size(SIZE)
	DisplayServer.window_set_position(Vector2i.ZERO)

static func measure(tree: SceneTree, label: String, gi: String) -> void:
	var start: int = Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < int(WARMUP_SEC * 1000.0):
		await tree.process_frame
	var frames: int = 0
	var gpu_ms: float = 0.0
	var vp: RID = tree.root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var begin: int = Time.get_ticks_usec()
	while Time.get_ticks_usec() - begin < int(MEASURE_SEC * 1000000.0):
		await tree.process_frame
		frames += 1
		gpu_ms += RenderingServer.viewport_get_measured_render_time_gpu(vp)
	var elapsed: float = (Time.get_ticks_usec() - begin) / 1000000.0
	print(
		"perf pose=%s gi=%s size=%s gpu_ms=%.3f frame_ms=%.3f fps=%.1f draws=%d prims=%d vram_mb=%.0f"
		% [
			label, gi, DisplayServer.window_get_size(), gpu_ms / frames,
			elapsed * 1000.0 / frames, frames / elapsed,
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		]
	)
