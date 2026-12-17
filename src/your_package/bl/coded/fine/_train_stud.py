from your_package.bl.coded.prim import Kit

R = 0.063
PTS = [(R, 0, 0), (-R, 0, 0), (0, R, 0), (0, -R, 0), (0, 0, R), (0, 0, -R)]


def stud(k: Kit, x: float, y: float, z: float, color: str) -> None:
    k.hull(PTS, color, color, color, at=(x, y, z))
