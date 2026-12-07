"""Rev. E Part #1 (CSL-REVE-1): BD 5 mL Open-Front Dual Syringe Cradle with COSEAL-Inspired Front Snap-Latch Bay
(BD 5 mL 市售雙針筒開放式前卡扣固定座 — 適用 BD 309646 / Plastipak, 中心距 20.00 mm).

Standalone & Assembly Global Coordinates: Z = -2.40 .. 75.50 mm.
Supports two commercial BD 5 mL Luer-Lok syringes (`OD Ø13.80 mm`, flange `16.00 x 26.00 x 1.90 mm`)
at X = ±10.00 mm inserted straight from the front (`-Y`), and provides an anterior snap-docking collar (`Z = 67.00 .. 75.50`)
with:
- Top/Bottom (`±Y`) squeeze-release snap arms (distinct from COSEAL's left/right ±X arms & purple shroud!)
- Asymmetric offset Poka-Yoke keying lug (`X = +2.40 mm` on `+Y` wall) preventing 180° reversed head installation.
"""
from __future__ import annotations

from cadgen import build123d as bd
from cadgen import glb, srgb, step, stl

REVE_PITCH = 20.00
REVE_X_A = REVE_PITCH / 2.0   # +10.00 mm (Active PEG-SG barrel)
REVE_X_B = -REVE_PITCH / 2.0  # -10.00 mm (Buffer T barrel)

BD5_BARREL_OD = 13.80
BD5_C_ID = 13.96              # 0.08 mm radial clearance around Ø13.80 mm barrel
BD5_C_OD = 17.56              # 1.80 mm wall thickness
BD5_C_MOUTH = 12.80           # Elastic snap mouth facing -Y (0 overlap when seated)


def _build_bd5_c_band(z0: float, height: float) -> bd.Shape:
    ring_a = bd.Pos(REVE_X_A, 0, z0) * bd.Cylinder(
        radius=BD5_C_OD / 2.0,
        height=height,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ring_b = bd.Pos(REVE_X_B, 0, z0) * bd.Cylinder(
        radius=BD5_C_OD / 2.0,
        height=height,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bridge = bd.Pos(0, 4.40, z0) * bd.Box(
        REVE_PITCH,
        5.80,
        height,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    band = ring_a + ring_b + bridge

    for sx in (REVE_X_B, REVE_X_A):
        bore = bd.Pos(sx, 0, z0 - 0.1) * bd.Cylinder(
            radius=BD5_C_ID / 2.0,
            height=height + 0.2,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        mouth = bd.Pos(sx, 0.0, z0 - 0.1) * bd.Box(
            BD5_C_MOUTH,
            BD5_C_OD + 2.0,
            height + 0.2,
            align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN),
        )
        band = band - bore - mouth
    return band


def build_reve_snap_cradle() -> bd.Shape:
    # 1. Rear Ergonomic Finger Wings & Flange Capture Pockets (Z = -2.40 .. +3.90 mm)
    plate_2d = bd.fillet(bd.Rectangle(54.00, 20.00).vertices(), radius=8.00)
    base_block = bd.Pos(0, 5.20, -2.40) * bd.extrude(plate_2d, amount=6.30)

    # Dorsal lightened H-spine connecting rear plate through twin C-clip bands up to Z = 52.00 mm
    spine = bd.Pos(0, 8.70, -2.40) * bd.Box(
        20.00,
        2.60,
        54.40,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spine_win = bd.Pos(0, 8.70, 14.00) * bd.Box(
        8.60,
        4.00,
        28.00,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    spine = spine - spine_win
    for sx in (REVE_X_B, REVE_X_A):
        rib = bd.Pos(sx, 8.20, 3.50) * bd.Box(
            4.20,
            2.40,
            48.50,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        spine = spine + rib

    cradle = base_block + spine

    for sx in (REVE_X_B, REVE_X_A):
        # BD 5 mL flange capture pocket (Z = -0.08 .. +1.98 mm): receives 16.00 x 26.00 x 1.90 flange from -Y
        flange_2d = bd.fillet(bd.Rectangle(16.24, 28.00).vertices(), radius=3.80)
        flange_slot = bd.Pos(sx, -1.00, -0.08) * bd.extrude(flange_2d, amount=2.06)

        top_bore = bd.Pos(sx, 0, 1.90) * bd.Cylinder(
            radius=BD5_C_ID / 2.0,
            height=2.20,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        top_mouth = bd.Pos(sx, 0.0, 1.90) * bd.Box(
            BD5_C_ID,
            16.00,
            2.20,
            align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN),
        )
        # Bottom plunger clearance (Ø11.80 mm > 10.80 mm BD cruciform plunger)
        bot_bore = bd.Pos(sx, 0, -2.50) * bd.Cylinder(
            radius=5.90,
            height=2.50,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bot_mouth = bd.Pos(sx, 0.0, -2.50) * bd.Box(
            11.80,
            16.00,
            2.50,
            align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN),
        )
        cradle = cradle - flange_slot - top_bore - top_mouth - bot_bore - bot_mouth

    # 2. Twin Open-Front C-Clip Retaining Bands (leaving central viewing window Z = 22..39 mm)
    cradle = cradle + _build_bd5_c_band(9.00, 13.00) + _build_bd5_c_band(39.00, 13.00)

    # 3. Front Snap-Latch Docking Bay (Z = 46.00 .. 75.50 mm)
    # Lateral bridge struts outside Ø13.80 mm barrels (inner edge X = ±17.20 > 10.00 + 6.90 = 16.90 mm -> +0.30 mm clear!)
    # Anchors directly onto outer wall of upper C-clip band (R_in = 6.98 .. R_out = 8.78 mm -> X = ±16.98 .. ±18.78 mm) at Z = 46..52 mm.
    for sx in (-1.0, 1.0):
        side_strut = bd.Pos(sx * 18.40, 0.0, 46.00) * bd.Box(
            2.40,
            7.60,
            23.60,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cradle = cradle + side_strut

    # Open Front Docking Frame Collar (Z = 67.00 .. 70.60 mm): surrounds head docking block cleanly
    # Outer span X = -19.60 .. +19.60, Y = -7.60 .. +7.60; inner opening 34.80 x 11.20 mm
    frame_outer = bd.Pos(0, 0, 67.00) * bd.extrude(
        bd.fillet(bd.Rectangle(39.20, 15.20).vertices(), radius=3.50),
        amount=3.60,
    )
    frame_inner = bd.Pos(0, 0, 66.80) * bd.Box(
        34.80,
        11.20,
        4.00,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cradle = cradle + (frame_outer - frame_inner)

    # Asymmetric Poka-Yoke Keying Lug on +Y inner wall at X = +2.40 mm (Z = 67.00 .. 70.60 mm)
    # Mates into Part E3 / E4's +Y slot (X = +0.40..+4.40) and collides >12 mm^3 if head is flipped 180 deg!
    poka_lug = bd.Pos(2.40, 4.90, 67.00) * bd.Box(
        3.60,
        1.60,
        3.60,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cradle = cradle + poka_lug

    # Twin Ergonomic Front/Back (±Y) Seesaw Pinch-to-Release Levers (Z = 58.00 .. 73.60 mm, width X = ±4.80 mm)
    # Pivots about a 1.40 mm fulcrum web tied into the Z = 67.00 .. 70.60 docking collar:
    # squeezing the lower ribbed pinch pads (Z = 58..65.5) inward pivots the upper 45-deg click hooks outward!
    for sy in (-1.0, 1.0):
        lever_pts = [
            (sy * 7.40, 58.00),
            (sy * 10.60, 58.00),
            (sy * 10.60, 65.50),
            (sy * 9.00, 66.20),
            (sy * 9.00, 73.60),
            (sy * 6.20, 73.60),
            (sy * 4.70, 72.60),
            (sy * 4.70, 71.20),
            (sy * 7.40, 71.20),
            (sy * 7.40, 58.00),
        ]
        # Ensure CCW/consistent wire orientation on YZ plane before extruding symmetrically in X
        if sy < 0:
            lever_pts = list(reversed(lever_pts))
        poly = bd.Polygon(lever_pts)
        lever = bd.Pos(-4.80, 0, 0) * bd.extrude(bd.Plane.YZ * poly, amount=9.60)
        # Fulcrum hinge connecting docking frame (Y = ±7.20) cleanly to lever arm (Y = ±7.60)
        fulcrum = bd.Pos(0.0, sy * 7.45, 67.40) * bd.Box(
            9.60,
            1.40,
            3.10,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        # 3 Horizontal tactile grip grooves on lower pinch pad outer face (Y = ±10.60 mm)
        for gz in (59.60, 61.75, 63.90):
            groove = bd.Pos(0.0, sy * 10.50, gz) * bd.Box(
                9.80,
                0.70,
                0.90,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
            )
            lever = lever - groove
        cradle = cradle + lever + fulcrum

    cradle.label = "reve_snap_cradle"
    cradle.color = srgb("#F1F5F9")
    return cradle


@step(out="../STEP/reve_snap_cradle.step")
@stl(out="../STL/reve_snap_cradle.stl")
@glb(out="../GLB/reve_snap_cradle.glb")
def reve_snap_cradle():
    return build_reve_snap_cradle()


if __name__ == "__main__":
    reve_snap_cradle()
