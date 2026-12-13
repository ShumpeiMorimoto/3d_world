from pathlib import Path

import bpy

SCENE = "sky_bake"


def bake_equirect_hdr(path: Path, width: int = 2048, samples: int = 16) -> None:
    source = bpy.context.scene
    scene = bpy.data.scenes.new(SCENE)
    scene.world = source.world
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.resolution_x = width
    scene.render.resolution_y = width // 2
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "HDR"
    scene.render.image_settings.color_depth = "32"
    scene.render.filepath = str(path)
    cam_data = bpy.data.cameras.new(SCENE)
    cam_data.type = "PANO"
    cam_data.panorama_type = "EQUIRECTANGULAR"
    cam = bpy.data.objects.new(SCENE, cam_data)
    cam.rotation_euler = (1.5707963267948966, 0.0, 1.5707963267948966)
    scene.collection.objects.link(cam)
    scene.camera = cam
    bpy.ops.render.render(write_still=True, scene=SCENE)
    bpy.data.objects.remove(cam)
    bpy.data.cameras.remove(cam_data)
    bpy.data.scenes.remove(scene)
