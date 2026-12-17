import math
from typing import TYPE_CHECKING

from your_package.bl.coded.style import (
    BLANK_BAND,
    BLANK_CELL,
    BLANK_RANK,
    BLANK_STEP,
    SIDES,
)

if TYPE_CHECKING:
    from your_package.bl.coded.check import MeshData

Grid = list[list[int | None]]


def side_grid(mesh: "MeshData", axis: int, sign: int) -> tuple[Grid, list[list[float]]]:
    cell = BLANK_CELL
    u_axis = 1 if axis == 0 else 0
    us = [v[u_axis] for v in mesh.verts]
    u0 = min(us)
    height = min(BLANK_BAND, max(v[2] for v in mesh.verts))
    nu = max(1, math.ceil((max(us) - u0) / cell - 1e-9))
    nz = max(1, math.ceil(height / cell - 1e-9))
    colors: Grid = [[None] * nu for _ in range(nz)]
    depth = [[-math.inf] * nu for _ in range(nz)]
    for (a, b, c), color in zip(mesh.tris, mesh.colors, strict=True):
        va, vb, vc = mesh.verts[a], mesh.verts[b], mesh.verts[c]
        e1 = (vb[0] - va[0], vb[1] - va[1], vb[2] - va[2])
        e2 = (vc[0] - va[0], vc[1] - va[1], vc[2] - va[2])
        facing = (
            e1[(axis + 1) % 3] * e2[(axis + 2) % 3] - e1[(axis + 2) % 3] * e2[(axis + 1) % 3]
        ) * sign
        if facing <= 1e-9:
            continue
        pa, pb, pc = (v[u_axis] - u0 for v in (va, vb, vc))
        qa, qb, qc = va[2], vb[2], vc[2]
        det = (pb - pa) * (qc - qa) - (pc - pa) * (qb - qa)
        if abs(det) < 1e-12:
            continue
        j0 = max(0, math.floor(min(pa, pb, pc) / cell - 0.5))
        j1 = min(nu - 1, math.ceil(max(pa, pb, pc) / cell - 0.5))
        i0 = max(0, math.floor(min(qa, qb, qc) / cell - 0.5))
        i1 = min(nz - 1, math.ceil(max(qa, qb, qc) / cell - 0.5))
        da, db, dc = (v[axis] * sign for v in (va, vb, vc))
        for i in range(i0, i1 + 1):
            q = (i + 0.5) * cell
            for j in range(j0, j1 + 1):
                p = (j + 0.5) * cell
                s = ((p - pa) * (qc - qa) - (pc - pa) * (q - qa)) / det
                t = ((pb - pa) * (q - qa) - (p - pa) * (qb - qa)) / det
                if s < -1e-9 or t < -1e-9 or s + t > 1 + 1e-9:
                    continue
                d = da + s * (db - da) + t * (dc - da)
                if d > depth[i][j]:
                    depth[i][j] = d
                    colors[i][j] = color
    return colors, depth


def label_regions(colors: Grid, depth: list[list[float]]) -> Grid:
    nz, nu = len(colors), len(colors[0])
    limit = BLANK_STEP * BLANK_CELL
    labels: Grid = [[None] * nu for _ in range(nz)]
    count = 0
    for i0 in range(nz):
        for j0 in range(nu):
            if colors[i0][j0] is None or labels[i0][j0] is not None:
                continue
            labels[i0][j0] = count
            todo = [(i0, j0)]
            while todo:
                i, j = todo.pop()
                for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if (
                        0 <= ni < nz
                        and 0 <= nj < nu
                        and labels[ni][nj] is None
                        and colors[ni][nj] == colors[i][j]
                        and abs(depth[ni][nj] - depth[i][j]) <= limit
                    ):
                        labels[ni][nj] = count
                        todo.append((ni, nj))
            count += 1
    return labels


def _histogram_max(heights: list[int]) -> int:
    best = 0
    stack: list[tuple[int, int]] = []
    for j, h in enumerate([*heights, 0]):
        start = j
        while stack and stack[-1][1] >= h:
            start, top = stack.pop()
            best = max(best, top * (j - start))
        stack.append((start, h))
    return best


def largest_plain_cells(labels: Grid) -> int:
    nu = len(labels[0])
    heights = [0] * nu
    above: list[int | None] = [None] * nu
    best = 0
    for row in labels:
        for j, label in enumerate(row):
            heights[j] = 0 if label is None else heights[j] + 1 if label == above[j] else 1
            above[j] = label
        j = 0
        while j < nu:
            if row[j] is None:
                j += 1
                continue
            k = j
            while k < nu and row[k] == row[j]:
                k += 1
            best = max(best, _histogram_max(heights[j:k]))
            j = k
    return best


def blank_areas(mesh: "MeshData") -> dict[str, float]:
    out = {}
    for side, (dx, dy) in SIDES.items():
        colors, depth = side_grid(mesh, *((0, dx) if dx else (1, dy)))
        out[side] = largest_plain_cells(label_regions(colors, depth)) * BLANK_CELL**2
    return out


def blank_metric(mesh: "MeshData") -> float:
    return sorted(blank_areas(mesh).values(), reverse=True)[BLANK_RANK - 1]
