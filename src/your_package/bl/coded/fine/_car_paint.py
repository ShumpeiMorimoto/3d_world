from typing import NamedTuple


class Paint(NamedTuple):
    lt: str
    mid: str
    dk: str


TEAL = Paint("paint_lt", "paint", "paint_dk")
SILVER = Paint("car_sv_lt", "car_sv", "car_sv_dk")
WHITE = Paint("car_wh_lt", "car_wh", "car_wh_dk")
DARK = Paint("car_dk_lt", "car_dk", "car_dk_dk")
RED = Paint("car_rd_lt", "car_rd", "car_rd_dk")
BLUE = Paint("car_bl_lt", "car_bl", "car_bl_dk")
NAVY = Paint("car_nv_lt", "car_nv", "car_nv_dk")
SKY = Paint("car_sk_lt", "car_sk", "car_sk_dk")
YELLOW = Paint("car_yl_lt", "car_yl", "car_yl_dk")
