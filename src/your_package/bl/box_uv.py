import bmesh


def apply_box_uv(
    bm: bmesh.types.BMesh,
    tile_m: dict[int, float],
    offset: tuple[float, float] = (0.0, 0.0),
    tile_v: dict[int, float] | None = None,
) -> None:
    layer = bm.loops.layers.uv.verify()
    bm.normal_update()
    for face in bm.faces:
        n = face.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        tile = tile_m.get(face.material_index, 1.0)
        tile_up = (tile_v or {}).get(face.material_index, tile) if ax != 2 else tile
        for loop in face.loops:
            c = loop.vert.co
            u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]
            loop[layer].uv = ((u + offset[0]) / tile, (v + offset[1]) / tile_up)
