"""Rev. E Part #2 (CSL-REVE-2): BD 5 mL Synchronized Dual-Plunger Bridge
(BD 5 mL 同步推桿連橋 — 側滑扣入兩支 BD 5 mL Ø14.60 x 1.90 mm 拇指圓盤, 中心距 20.00 mm).

Standalone coordinates: Z = 0.00 .. 6.70 mm (overall 40.40 x 19.40 x 6.70 mm).
Mounted at Z_assy = -43.90 .. -37.20 mm to lock both BD 5 mL plunger thumb discs (Z_assy = -41.90 .. -40.00 mm).
"""
from __future__ import annotations

from cadgen import build123d as bd
from cadgen import glb, srgb, step, stl

REVE_PITCH = 20.00
REVE_X_A = REVE_PITCH / 2.0   # +10.00 mm
REVE_X_B = -REVE_PITCH / 2.0  # -10.00 mm


def build_reve_plunger_bridge() -> bd.Shape:
    outer_2d = bd.fillet(bd.Rectangle(40.40, 19.40).vertices(), radius=9.20)
    body = bd.extrude(outer_2d, amount=6.70)

    # Anti-slip tactile ridges on bottom push face (Z = 0.00 mm)
    for gx in (-12.5, -6.25, 0.0, 6.25, 12.5):
        groove = bd.Pos(gx, 0, -0.05) * bd.Box(
            1.10,
            12.00,
            0.55,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        body = body - groove

    for sx in (REVE_X_B, REVE_X_A):
        # Thumb disc capture slot: Z_local = 1.90 .. 4.00 mm (clears Ø14.60 x 1.90 mm BD disc @ 2.00..3.90)
        disc_bore = bd.Pos(sx, 0, 1.90) * bd.Cylinder(
            radius=7.42,
            height=2.10,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        disc_slot = bd.Pos(sx, 0.0, 1.90) * bd.Box(
            14.20,
            12.00,
            2.10,
            align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN),
        )

        # Upper cruciform stem U-slot: Z_local = 3.95 .. 6.85 mm (Ø11.20 mm > 10.80 mm BD stem)
        rod_bore = bd.Pos(sx, 0, 3.95) * bd.Cylinder(
            radius=5.60,
            height=2.90,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        rod_slot = bd.Pos(sx, 0.0, 3.95) * bd.Box(
            11.20,
            12.00,
            2.90,
            align=(bd.Align.CENTER, bd.Align.MAX, bd.Align.MIN),
        )
        body = body - disc_bore - disc_slot - rod_bore - rod_slot

    body.label = "reve_plunger_bridge"
    body.color = srgb("#3A475A")
    return body


@step(out="../STEP/reve_plunger_bridge.step")
@stl(out="../STL/reve_plunger_bridge.stl")
@glb(out="../GLB/reve_plunger_bridge.glb")
def reve_plunger_bridge():
    return build_reve_plunger_bridge()


if __name__ == "__main__":
    reve_plunger_bridge()
