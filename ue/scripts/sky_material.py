import unreal
from scene_constants import SKY_MAT

MEL = unreal.MaterialEditingLibrary


def link(a: object, ao: str, b: object, bi: str) -> None:
    if not MEL.connect_material_expressions(a, ao, b, bi):
        raise RuntimeError(f"link failed {a.get_name()}.{ao} -> {b.get_name()}.{bi}")


def import_cubemap(src: str, asset: str) -> unreal.TextureCube:
    task = unreal.AssetImportTask()
    task.set_editor_properties(
        {
            "filename": src,
            "destination_path": asset.rsplit("/", 1)[0],
            "destination_name": asset.rsplit("/", 1)[1],
            "automated": True,
            "replace_existing": True,
            "save": True,
        }
    )
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    cube = unreal.load_asset(asset)
    if not isinstance(cube, unreal.TextureCube):
        raise RuntimeError(f"sky imported as {type(cube)}, not TextureCube")
    return cube


def build_dome_material(cube: unreal.TextureCube) -> unreal.Material:
    mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        SKY_MAT.rsplit("/", 1)[1],
        SKY_MAT.rsplit("/", 1)[0],
        unreal.Material,
        unreal.MaterialFactoryNew(),
    )
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property("two_sided", True)
    pos = MEL.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -900, 0)
    norm = MEL.create_material_expression(mat, unreal.MaterialExpressionNormalize, -700, 0)
    yaw = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -900, 200)
    yaw.set_editor_property("parameter_name", "YawTurns")
    rot = MEL.create_material_expression(mat, unreal.MaterialExpressionRotateAboutAxis, -500, 0)
    axis = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -900, 100)
    axis.set_editor_property("constant", unreal.LinearColor(0, 0, 1, 0))
    center = MEL.create_material_expression(
        mat, unreal.MaterialExpressionConstant3Vector, -900, 300
    )
    center.set_editor_property("constant", unreal.LinearColor(0, 0, 0, 0))
    tex = MEL.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -250, 0)
    tex.set_editor_property("texture", cube)
    unreal.log(f"SKYTEX {tex.get_editor_property('texture')}")
    tex.set_editor_property("mip_value_mode", unreal.TextureMipValueMode.TMVM_MIP_LEVEL)
    tex.set_editor_property("const_mip_value", 0)
    tex.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    gain = MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -250, 250)
    gain.set_editor_property("parameter_name", "Gain")
    gain.set_editor_property("default_value", 1.0)
    add = MEL.create_material_expression(mat, unreal.MaterialExpressionAdd, -400, 0)
    mul = MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, 0, 0)
    link(pos, "", norm, "")
    link(axis, "", rot, "NormalizedRotationAxis")
    link(yaw, "", rot, "RotationAngle")
    link(center, "", rot, "PivotPoint")
    link(norm, "", rot, "Position")
    link(rot, "", add, "A")
    link(norm, "", add, "B")
    link(add, "", tex, "Coordinates")
    link(tex, "RGB", mul, "A")
    link(gain, "", mul, "B")
    if not MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR):
        raise RuntimeError("emissive link failed")
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    return mat
