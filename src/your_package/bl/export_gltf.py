import bpy


def export_glb(path: str, hidden_collections: tuple[str, ...] = (), lights: bool = False) -> None:
    layer = bpy.context.view_layer.layer_collection
    for name in hidden_collections:
        child = layer.children.get(name)
        if child is not None:
            child.exclude = True
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        use_visible=True,
        export_apply=False,
        export_cameras=False,
        export_lights=lights,
        export_import_convert_lighting_mode="COMPAT",
    )
    for name in hidden_collections:
        child = layer.children.get(name)
        if child is not None:
            child.exclude = False
