from your_package.bl.coded.fine._train_def import TrainDef

GREEN = TrainDef(
    w=2.95, length=20.0, z0=0.95, sh=3.1, top=3.7,
    roof="pearl", body="silver", skirt="steel",
    band="uguisu", band_z=1.3, band_h=0.4, lofted_band=True,
    door="steel", glass="glass_dk",
    doors=(-7.5, -2.5, 2.5, 7.5), bogie_y=7.0,
    ac=(-6.0, 1.0), ac_w=0.7, ac_h=0.3, panto=6.5,
)  # fmt: skip

GREEN_CAB = TrainDef(
    w=2.95, length=20.0, z0=0.95, sh=3.1, top=3.7,
    roof="pearl", body="silver", skirt="steel",
    band="uguisu", band_z=1.3, band_h=0.4, lofted_band=True,
    door="steel", glass="glass_dk",
    doors=(-6.9, -2.5, 2.5, 7.5), bogie_y=7.0,
    ac=(-3.6, 2.0), ac_w=0.7, ac_h=0.3, panto=7.0,
)  # fmt: skip

YELLOW = TrainDef(
    w=2.6, length=16.0, z0=0.85, sh=2.9, top=3.4,
    roof="silver", body="yellow", skirt="steel",
    band="orange", band_z=1.3, band_h=0.14,
    door="steel", glass="glass_dk",
    doors=(-4.8, 0.0, 4.8), bogie_y=5.0,
    ac=(-3.0, 3.0), ac_w=0.6, ac_h=0.2, panto=None,
    win_z=1.62, win_h=1.0, shoulder=0.8,
)  # fmt: skip
