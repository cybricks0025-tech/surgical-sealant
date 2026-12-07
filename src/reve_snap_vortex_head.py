"""Rev. E Part #4 (CSL-REVE-4): Stage 3 Snap-Latch Monolithic Y-Manifold & Micro-Vortex Body
(Stage 3 防呆卡扣式一體微旋流混合主體 — 相同防呆前卡扣底座 + 剛性雙腔微旋流末梢).

Standalone coordinates: Z = 0.00 .. 48.20 mm (overall 28.40 x 10.40 x 48.20 mm).
Mounted at Z_assy_offset = 61.00 mm (`Z_assy = 61.00 .. 109.20 mm`) directly onto Cradle E1's
front snap-docking bay in place of `Part E3` after Stage 2 reconstitution finishes.
Mates distally with reused `Part #4 / E5` (`CSL-VTX-201-4`, `vortex_part4_nozzle_cap.py`) at Z_local = 43.50 mm.
"""
from __future__ import annotations

from cadgen import build123d as bd
from cadgen import glb, srgb, step, stl

REVE_PITCH = 20.00
REVE_X_A = REVE_PITCH / 2.0   # +10.00 mm
REVE_X_B = -REVE_PITCH / 2.0  # -10.00 mm
SLEEVE_OD = 6.20              # Threadless push-in sleeve OD (clears >= Ø6.73 mm ISO BD Luer-Lok thread crest!)

LUMEN_A_XY = (1.14, 0.34)
LUMEN_B_XY = (-1.14, -0.40)

SHAFT_Z0 = 20.50
SPIGOT_Z0 = 43.45
TIP_Z1 = 47.85


def build_reve_snap_vortex_head() -> bd.Shape:
    # 1. Proximal Dual Threadless Push-In Sleeves (OD Ø6.20 mm) & Snap-Docking Waist (matches Part E3 1:1!)
    slv_a = bd.Pos(REVE_X_A, 0, 0.00) * bd.Cylinder(
        radius=SLEEVE_OD / 2.0, height=7.80, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    slv_b = bd.Pos(REVE_X_B, 0, 0.00) * bd.Cylinder(
        radius=SLEEVE_OD / 2.0, height=7.80, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    dock_2d = bd.fillet(bd.Rectangle(28.40, 10.40).vertices(), radius=4.20)
    dock_block = bd.Pos(0, 0, 6.00) * bd.extrude(dock_2d, amount=4.00)

    waist_2d = bd.fillet(bd.Rectangle(28.40, 8.70).vertices(), radius=3.80)
    waist_block = bd.Pos(0, 0, 10.00) * bd.extrude(waist_2d, amount=2.80)

    # 2. Monolithic Straight-Lofted Y-Manifold Arms + Tapered Strain Collar (Z = 10.50 .. 22.70 mm)
    # Note at Z = 10.00..11.60 around X = ±4.50, arms stay well inside Y = ±4.35 mm waist width!
    arm_a = bd.loft(
        [
            bd.Pos(REVE_X_A, 0.0, 10.50) * bd.Circle(4.20),
            bd.Pos(5.70, 0.16, 15.50) * bd.Circle(3.25),
            bd.Pos(0.0, 0.0, SHAFT_Z0) * bd.Circle(2.35),
        ],
        ruled=True,
    )
    arm_b = bd.loft(
        [
            bd.Pos(REVE_X_B, 0.0, 10.50) * bd.Circle(4.20),
            bd.Pos(-5.70, -0.18, 15.50) * bd.Circle(3.25),
            bd.Pos(0.0, 0.0, SHAFT_Z0) * bd.Circle(2.35),
        ],
        ruled=True,
    )
    gusset = bd.loft(
        [
            bd.Pos(0, 0, 12.20) * bd.fillet(bd.Rectangle(14.00, 4.20).vertices(), radius=1.10),
            bd.Pos(0, 0, SHAFT_Z0) * bd.Circle(2.15),
        ],
        ruled=True,
    )
    strain_collar = bd.Pos(0, 0, SHAFT_Z0) * bd.Cone(
        bottom_radius=2.35,
        top_radius=2.00,
        height=2.20,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    body = slv_a + slv_b + dock_block + waist_block + arm_a + arm_b + gusset + strain_collar

    # 3. Rigid Dual-Lumen Micro-Vortex Shaft & Distal Spigot (Z = 20.50 .. 47.85 mm)
    shaft = bd.Pos(0, 0, SHAFT_Z0) * bd.Cylinder(
        radius=2.00,
        height=SPIGOT_Z0 - SHAFT_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spigot = bd.Pos(0, 0, SPIGOT_Z0) * bd.Cylinder(
        radius=1.80,
        height=TIP_Z1 - SPIGOT_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = body + shaft + spigot

    snap_groove = bd.Pos(0, 0, 44.60) * (
        bd.Cylinder(radius=1.90, height=0.70, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        - bd.Cylinder(radius=1.73, height=0.70, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    body = body - snap_groove

    # 4. Asymmetric Poka-Yoke Keyway Notch (X = +0.40 .. +4.40 mm, +Y face, Z = 5.90 .. 10.05 mm)
    poka_notch = bd.Pos(2.40, 4.65, 5.90) * bd.Box(
        4.00,
        1.50,
        4.15,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = body - poka_notch

    # 5. Cut Dual ISO 6% Luer-Slip Bores, Y-Converging Ducts & Stepped Parallel Lumens
    for sx, (lx, ly), d_low, d_high in (
        (REVE_X_A, LUMEN_A_XY, 0.90, 0.68),
        (REVE_X_B, LUMEN_B_XY, 0.70, 0.56),
    ):
        prox_bore = bd.Pos(sx, 0, -0.10) * bd.Cone(
            bottom_radius=2.215,
            top_radius=1.981,
            height=7.80,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        seal_groove = bd.Pos(sx, 0, 2.20) * bd.Cylinder(
            radius=2.58,
            height=1.30,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        duct_conv = bd.loft(
            [
                bd.Pos(sx, 0, 7.60) * bd.Circle(0.65),
                bd.Pos(sx * 0.55, ly * 0.45, 15.00) * bd.Circle((0.65 + d_low * 0.5) * 0.5),
                bd.Pos(lx, ly, SHAFT_Z0) * bd.Circle(d_low / 2.0),
            ],
            ruled=False,
        )
        bore_low = bd.Pos(lx, ly, SHAFT_Z0 - 0.05) * bd.Cylinder(
            radius=d_low / 2.0,
            height=41.00 - (SHAFT_Z0 - 0.05),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bore_trans = bd.Pos(lx, ly, 40.95) * bd.Cone(
            bottom_radius=d_low / 2.0,
            top_radius=d_high / 2.0,
            height=1.35,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bore_high = bd.Pos(lx, ly, 42.25) * bd.Cylinder(
            radius=d_high / 2.0,
            height=TIP_Z1 - 42.25 + 0.10,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        body = body - prox_bore - seal_groove - duct_conv - bore_low - bore_trans - bore_high

    # 6. Distal Asymmetric Micro-Vortex Swirl Chamber & Tangential Slots (Z = 47.20 .. 47.85 mm)
    swirl_z0 = 47.20
    swirl_cut = bd.Pos(0, 0, swirl_z0) * bd.Cylinder(
        radius=0.60,
        height=TIP_Z1 - swirl_z0 + 0.10,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    slot_a = bd.Pos(0.00, 0.20, swirl_z0) * bd.Box(
        1.14,
        0.40,
        TIP_Z1 - swirl_z0 + 0.10,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    )
    slot_b = bd.Pos(-1.14, -0.60, swirl_z0) * bd.Box(
        1.14,
        0.26,
        TIP_Z1 - swirl_z0 + 0.10,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    )
    body = body - swirl_cut - slot_a - slot_b

    # 7. Central Tapered Vortex Stabilizer Pin (Z = 47.05 .. 48.20 mm)
    stabilizer_pin = bd.Pos(0, 0, 47.05) * bd.Cone(
        bottom_radius=0.21,
        top_radius=0.10,
        height=48.20 - 47.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = body + stabilizer_pin

    body.label = "reve_snap_vortex_head"
    body.color = srgb("#2A7FA8")
    return body


@step(out="../STEP/reve_snap_vortex_head.step")
@stl(out="../STL/reve_snap_vortex_head.stl")
@glb(out="../GLB/reve_snap_vortex_head.glb")
def reve_snap_vortex_head():
    return build_reve_snap_vortex_head()


if __name__ == "__main__":
    reve_snap_vortex_head()
