"""Rev. E Part #3 (CSL-REVE-3): Stage 2 Snap-Latch Powder Transfer & Blind-Seal Head
(Stage 2 防呆卡扣式粉劑復溶替換頭 — B 側盲封 + A 側公規 ISO 80369-7 母魯爾復溶轉接埠).

Standalone coordinates: Z = 0.00 .. 23.00 mm (overall 28.40 x 10.40 x 23.00 mm).
Mounted at Z_assy_offset = 61.00 mm (`Z_assy = 61.00 .. 84.00 mm`) directly onto Cradle E1's
front snap-docking bay (`X = ±10.00 mm` BD 5 mL Male Cones @ `Z_assy = 60.50 .. 68.50 mm`).

Key FTO & Ergonomic Features:
- Straight axially pushed ISO 6% Luer-Slip dual sleeves (zero syringe twisting!).
- Snaps positively beneath Cradle E1's `±Y` catch hooks via `Y = ±5.20 mm` catch ledge (`Z_local = 6.00 .. 10.00 mm`)
  and `Y = ±4.35 mm` recessed waist (`Z_local = 10.00 .. 13.00 mm`).
- Asymmetric Poka-Yoke Keyway (`X = +0.40 .. +4.40 mm` on `+Y` face) makes 180° reversed insertion physically impossible!
- NO cantilevered wedge screen (`US 9,220,486 B2` avoided cleanly): smooth screenless Ø2.00 mm transfer throat.
"""
from __future__ import annotations

from cadgen import build123d as bd
from cadgen import glb, srgb, step, stl
from lib import specs as S

REVE_PITCH = 20.00
REVE_X_A = REVE_PITCH / 2.0   # +10.00 mm (Open Transfer Luer Port)
REVE_X_B = -REVE_PITCH / 2.0  # -10.00 mm (Blind-Sealed Buffer Dome)
SLEEVE_OD = 6.20              # Threadless push-in sleeve OD (clears >= Ø6.73 mm ISO BD Luer-Lok thread crest!)


def build_reve_silicone_seals(z_offset: float = 0.0) -> bd.Compound:
    """Twin medical silicone radial seal rings seated inside E3 / E4 proximal Ø6.20 mm sleeves."""
    rings = []
    for sx, lbl in ((REVE_X_A, "silicone_seal_a"), (REVE_X_B, "silicone_seal_b")):
        ring = bd.Pos(sx, 0, z_offset + 2.25) * (
            bd.Cylinder(radius=2.54, height=1.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(radius=2.10, height=1.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        ring.label = lbl
        ring.color = srgb("#F97316")
        rings.append(ring)
    return bd.Compound(children=rings, label="reve_silicone_seals")


def build_reve_powder_transfer_head() -> bd.Shape:
    from revd_luer_vortex_body import _make_helical_luer_lug_upright

    # 1. Proximal Dual Threadless Push-In Sleeves (Z = 0.00 .. 7.80 mm, OD Ø6.20 mm < Ø6.73 mm BD collar thread crest)
    slv_a = bd.Pos(REVE_X_A, 0, 0.00) * bd.Cylinder(
        radius=SLEEVE_OD / 2.0, height=7.80, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    slv_b = bd.Pos(REVE_X_B, 0, 0.00) * bd.Cylinder(
        radius=SLEEVE_OD / 2.0, height=7.80, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )

    # 2. Snap-Docking Catch Block (Z = 6.00 .. 10.00 mm, 28.40 x 10.40 mm, Y = ±5.20 mm)
    dock_2d = bd.fillet(bd.Rectangle(28.40, 10.40).vertices(), radius=4.20)
    dock_block = bd.Pos(0, 0, 6.00) * bd.extrude(dock_2d, amount=4.00)

    # Upper Recessed Waist (Z = 10.00 .. 13.00 mm, 28.40 x 8.70 mm, Y = ±4.35 mm clears ±4.70 hooks)
    waist_2d = bd.fillet(bd.Rectangle(28.40, 8.70).vertices(), radius=3.80)
    waist_block = bd.Pos(0, 0, 10.00) * bd.extrude(waist_2d, amount=3.00)

    # Finger pull-ridge ends at extreme X = ±14.2 mm outside hooks (Z = 10.00 .. 12.60)
    body = slv_a + slv_b + dock_block + waist_block

    # 3. Side-B (-10.00 mm) Blind-Seal Cap Dome + Side-A (+10.00 mm) ISO Female Luer-Lock Boss (Z = 13.00 .. 23.00 mm)
    blind_dome = bd.Pos(REVE_X_B, 0, 13.00) * bd.Cone(
        bottom_radius=4.10, top_radius=2.80, height=2.40,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Shoulder under Luer port (Z = 13.00 .. 15.20 mm, outside X = ±4.50 snap-arm span: X = 10.00 - 4.35 = 5.65 > 4.50!)
    luer_base = bd.Pos(REVE_X_A, 0, 13.00) * bd.Cylinder(
        radius=4.35, height=2.40, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    r_hub = 3.25
    r_crest = 3.90
    luer_hub = bd.Pos(REVE_X_A, 0, 15.20) * bd.Cylinder(
        radius=r_hub, height=7.80, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    lug1 = bd.Pos(REVE_X_A, 0, 0) * _make_helical_luer_lug_upright(
        r_hub, r_crest, S.LUER_THREAD_LEAD, 22.80, -100.0, 125.0
    )
    lug2 = bd.Pos(REVE_X_A, 0, 0) * _make_helical_luer_lug_upright(
        r_hub, r_crest, S.LUER_THREAD_LEAD, 22.80, 80.0, 125.0
    )
    clip = bd.Pos(REVE_X_A, 0, 15.40) * bd.Cylinder(
        radius=r_crest + 0.50, height=7.50, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    luer_port = luer_base + luer_hub + ((lug1 + lug2) & clip)
    body = body + blind_dome + luer_port

    # 4. Cut Asymmetric Poka-Yoke Keyway on +Y face (X = +0.40 .. +4.40 mm, Z = 5.90 .. 10.05 mm)
    poka_notch = bd.Pos(2.40, 4.65, 5.90) * bd.Box(
        4.00,
        1.50,
        4.15,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = body - poka_notch

    # 5. Cut Dual Proximal ISO 6% Female Luer Bores + Recessed Radial Silicone Seal Grooves (Z = 2.20 .. 3.50 mm)
    for sx in (REVE_X_B, REVE_X_A):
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
        body = body - prox_bore - seal_groove

    # 6. Cut Side-A Smooth Screenless Ø2.00 mm Transfer Bore + Distal 8.25 mm ISO 6% Female Luer Cone
    throat_a = bd.Pos(REVE_X_A, 0, 7.60) * bd.Cylinder(
        radius=1.00, height=7.40, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    # Distal female Luer cone: Z = 14.80 (R=1.967) .. 23.05 (R=2.215) -> clears BD 5mL Male cone (Z=15.20..23.20)
    dist_luer = bd.Pos(REVE_X_A, 0, 14.80) * bd.Cone(
        bottom_radius=1.967,
        top_radius=2.215,
        height=8.25,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = body - throat_a - dist_luer

    body.label = "reve_powder_transfer_head"
    body.color = srgb("#7E57C2")
    return body


@step(out="../STEP/reve_powder_transfer_head.step")
@stl(out="../STL/reve_powder_transfer_head.stl")
@glb(out="../GLB/reve_powder_transfer_head.glb")
def reve_powder_transfer_head():
    return build_reve_powder_transfer_head()


if __name__ == "__main__":
    reve_powder_transfer_head()
