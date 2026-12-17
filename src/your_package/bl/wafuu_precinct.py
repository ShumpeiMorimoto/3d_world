from your_package.bl import wafuu_terrain as terrain
from your_package.bl.wafuu_types import Item

PATH_Y = 2.2


def _wall_z(top: float, x: float, y: float) -> float:
    return top - 2.4 - terrain.height(x, y)


def precinct_items() -> list[Item]:
    items = [
        Item("torii", 37.0, 0.0, 90.0),
        Item("ishidan", 42.4, 0.0, 270.0),
        Item("haiden", 72.0, 0.0, 270.0),
        Item("chozuya", 54.0, -9.5, 180.0),
        Item("hokora", 50.0, 12.5, 0.0),
        Item("hokora", 63.0, -13.0, 180.0),
    ]
    for sy, rot in ((1, 0.0), (-1, 180.0)):
        items.append(Item("ishidourou", 33.5, sy * 3.6, rot))
        items += [Item("ishidourou", x, sy * 3.5, rot) for x in (47.0, 51.0, 55.0, 59.0, 63.0)]
        items += [Item("itabei", x, sy * 17.0) for x in range(48, 86, 4)]
        items += [Item("takegaki", x, sy * 5.4) for x in (31.5, 34.5)]
        for y in (3.6, 7.6, 11.6, 15.6):
            items.append(Item("ishigaki", 43.4, sy * y, 270.0, _wall_z(1.4, 43.4, sy * y)))
            items.append(Item("ishigaki", 20.4, sy * y, 90.0, _wall_z(0.0, 20.4, sy * y) - 0.05))
            items.append(Item("ishigaki", 27.6, sy * y, 270.0, _wall_z(0.0, 27.6, sy * y) - 0.05))
    items += [Item("itabei", 86.0, y, 90.0) for y in range(-14, 16, 4)]
    items += [Item("ishidatami", float(x), 0.0, 0.0, 0.02) for x in range(46, 68, 2)]
    for x, y, kind in (
        (50.0, -8.0, "matsu"),
        (58.0, 7.5, "matsu"),
        (64.0, -8.0, "matsu"),
        (77.0, 9.0, "matsu"),
        (80.0, -6.0, "matsu"),
        (47.5, 6.0, "sakura"),
        (68.0, -10.0, "sakura"),
        (60.0, 13.5, "sakura"),
        (30.5, 9.5, "sakura"),
        (30.5, -9.5, "sakura"),
        (36.0, 8.5, "matsu"),
        (36.0, -8.5, "matsu"),
        (40.0, 7.5, "matsu"),
        (40.0, -7.5, "sakura"),
    ):
        items.append(Item(kind, x, y))
    return items
