class_name StyleSwitcher
extends Node

var current: String = RenderStyle.DEFAULT

var _world_env: WorldEnvironment
var _shaded_env: Environment
var _flat_env: Environment
var _overlay: LineArtOverlay
var _viewport: Viewport

func setup(world_env: WorldEnvironment, camera: Camera3D, viewport: Viewport) -> void:
	_world_env = world_env
	_shaded_env = world_env.environment
	_viewport = viewport
	_flat_env = Environment.new()
	_flat_env.background_mode = Environment.BG_COLOR
	_flat_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_flat_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_flat_env.ambient_light_color = Color.WHITE
	_overlay = LineArtOverlay.new()
	_overlay.visible = false
	camera.add_child(_overlay)
	_overlay.position = Vector3(0.0, 0.0, -1.0)
	apply(CliArgs.get_value("style", RenderStyle.DEFAULT))

func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_L:
		apply(RenderStyle.next_name(current))

func apply(style_name: String) -> void:
	if not RenderStyle.is_valid(style_name):
		push_error("unknown style: " + style_name)
		style_name = RenderStyle.DEFAULT
	current = style_name
	var mode: String = RenderStyle.mode_of(style_name)
	var shaded: bool = mode == RenderStyle.SHADED
	_overlay.visible = mode == RenderStyle.LINES
	_viewport.use_taa = shaded
	_viewport.debug_draw = (
		Viewport.DEBUG_DRAW_WIREFRAME if mode == RenderStyle.WIREFRAME else Viewport.DEBUG_DRAW_DISABLED
	)
	if shaded:
		_world_env.environment = _shaded_env
	else:
		_flat_env.background_color = RenderStyle.paper_of(style_name)
		_world_env.environment = _flat_env
	if mode == RenderStyle.LINES:
		_overlay.configure(RenderStyle.STYLES[style_name])
	print("style: ", style_name)
