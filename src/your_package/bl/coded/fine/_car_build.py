from your_package.bl.coded.fine._car_cabin import cabin
from your_package.bl.coded.fine._car_paint import Paint
from your_package.bl.coded.fine._car_shape import Shape, body_ring, body_stations
from your_package.bl.coded.fine._car_trim import (
    bumpers,
    doors,
    grille,
    lamps,
    mirrors,
    plates,
    underbody,
)
from your_package.bl.coded.fine._car_wheels import wheels
from your_package.bl.coded.prim import Kit


def car_body(k: Kit, s: Shape, p: Paint) -> None:
    ys = body_stations(s)
    k.loft([body_ring(s, y) for y in ys], ys, p.mid, tiers=(p.lt, p.mid, p.dk), split=(0.6, 0.55))


def build_car(k: Kit, s: Shape, p: Paint, pillars: tuple[float, ...]) -> None:
    car_body(k, s, p)
    cabin(k, s, p, pillars)
    wheels(k, s, p)
    lamps(k, s)
    bumpers(k, s, p)
    grille(k, s)
    mirrors(k, s, p)
    doors(k, s)
    plates(k, s)
    underbody(k, s)
