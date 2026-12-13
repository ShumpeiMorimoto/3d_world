extends Node3D

const SHADOW_DISTANCE: float = 120.0

var _world: Node3D
var _player: Player

func _ready() -> void:
	RenderingServer.set_debug_generate_wireframes(true)
	var world_name: String = CliArgs.get_value("world", "forest")
	_world = WorldLoader.load_world(world_name)
	if _world == null:
		get_tree().quit(1)
		return
	add_child(_world)
	print("collision bodies: ", WorldLoader.count_collision_bodies(_world))
	var env_node: WorldEnvironment = WorldEnvironment.new()
	env_node.environment = SkySetup.build_environment(world_name)
	var gi_mode: String = CliArgs.get_value("gi", "")
	GiSetup.apply(env_node.environment, gi_mode)
	add_child(env_node)
	print("panel lights: ", PanelLights.configure(_world))
	if WorldLoader.has_directional_light(_world):
		WorldLoader.configure_lights(_world, SHADOW_DISTANCE)
	else:
		var sun: DirectionalLight3D = SkySetup.make_fallback_sun()
		sun.shadow_enabled = true
		sun.directional_shadow_max_distance = SHADOW_DISTANCE
		add_child(sun)
	var poses_path: String = CliArgs.get_value("poses", "")
	if not poses_path.is_empty():
		var pose_capture: PoseCapture = PoseCapture.new()
		pose_capture.poses = PoseFile.load_poses(poses_path)
		pose_capture.out_dir = CliArgs.get_value("capture", ".")
		pose_capture.world_name = world_name
		pose_capture.gi_mode = gi_mode
		add_child(pose_capture)
		return
	await get_tree().physics_frame
	await get_tree().physics_frame
	_player = Player.new()
	add_child(_player)
	PlayerSpawner.place(_player, _world, get_world_3d().direct_space_state)
	print("spawn: ", _player.global_position)
	var switcher: StyleSwitcher = StyleSwitcher.new()
	add_child(switcher)
	switcher.setup(env_node, _player.camera, get_viewport())
	var capture_dir: String = CliArgs.get_value("capture", "")
	if not capture_dir.is_empty():
		var capture: Capture = Capture.new()
		capture.player = _player
		capture.out_dir = capture_dir
		capture.world_name = world_name
		capture.style_name = switcher.current
		add_child(capture)
