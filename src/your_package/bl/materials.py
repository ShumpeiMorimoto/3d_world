from pathlib import Path

import bpy


def _image_node(tree: bpy.types.NodeTree, path: Path, colorspace: str, y: float) -> bpy.types.Node:
    node = tree.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path), check_existing=True)
    node.image.colorspace_settings.name = colorspace
    node.location = (-600, y)
    return node


def pbr_material(
    name: str,
    maps: dict[str, Path],
    tint: tuple[float, float, float] | None = None,
    vertex_color: bool = False,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    assert tree is not None
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    diffuse = _image_node(tree, maps["Diffuse"], "sRGB", 300)
    color_out = diffuse.outputs["Color"]
    if tint is not None:
        mix = tree.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (*tint, 1.0)
        tree.links.new(color_out, mix.inputs["A"])
        color_out = mix.outputs["Result"]
    if vertex_color:
        vc = tree.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Color"
        mix_vc = tree.nodes.new("ShaderNodeMix")
        mix_vc.data_type = "RGBA"
        mix_vc.blend_type = "MULTIPLY"
        mix_vc.inputs["Factor"].default_value = 1.0
        tree.links.new(color_out, mix_vc.inputs["A"])
        tree.links.new(vc.outputs["Color"], mix_vc.inputs["B"])
        color_out = mix_vc.outputs["Result"]
    tree.links.new(color_out, bsdf.inputs["Base Color"])
    if "Rough" in maps:
        rough = _image_node(tree, maps["Rough"], "Non-Color", 0)
        tree.links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    if "Metal" in maps:
        metal = _image_node(tree, maps["Metal"], "Non-Color", -600)
        tree.links.new(metal.outputs["Color"], bsdf.inputs["Metallic"])
    if "nor_gl" in maps:
        normal = _image_node(tree, maps["nor_gl"], "Non-Color", -300)
        nmap = tree.nodes.new("ShaderNodeNormalMap")
        nmap.location = (-250, -300)
        tree.links.new(normal.outputs["Color"], nmap.inputs["Color"])
        tree.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat
