import bpy


def set_night_sky(
    zenith: tuple[float, float, float],
    horizon: tuple[float, float, float],
    glow_height: float,
    strength: float,
) -> None:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    tree = world.node_tree
    assert tree is not None
    tree.nodes.clear()
    coord = tree.nodes.new("ShaderNodeTexCoord")
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    rng = tree.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = 0.0
    rng.inputs["From Max"].default_value = glow_height
    rng.clamp = True
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*horizon, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (*zenith, 1.0)
    bg = tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    out = tree.nodes.new("ShaderNodeOutputWorld")
    tree.links.new(coord.outputs["Generated"], split.inputs["Vector"])
    tree.links.new(split.outputs["Z"], rng.inputs["Value"])
    tree.links.new(rng.outputs["Result"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    tree.links.new(bg.outputs["Background"], out.inputs["Surface"])
