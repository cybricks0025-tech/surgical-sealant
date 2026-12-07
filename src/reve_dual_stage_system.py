"""Rev. E Complete BD 5 mL Dual-Stage Snap-Latch System
(BD 5 mL 市售雙針筒・防呆卡扣快換雙階段系統 — Stage 2 粉劑復溶總成 + Stage 3 同步施膠總成 + 雙階段展示總覽).

Includes:
- `reve_stage2_reconstitution.step`: Cradle E1 + 2x BD 5 mL syringes + Stage 2 Snap Powder Transfer Head E3 + 3rd BD 5 mL Powder Syringe
- `reve_stage3_dispense.step` (with KINEMATICS & ANIMATION): Cradle E1 + 2x BD 5 mL syringes + Plunger Bridge E2 + Stage 3 Snap Micro-Vortex Head E4 + Reused Nozzle Cap E5
- `reve_complete_system_overview.step`: Unobstructed 2-row comparison of Stage 2, Stage 3, and all 5 custom parts (E1..E5) + 3x tip closeup
"""
from __future__ import annotations

import cadgen
from cadgen import build123d as bd
from cadgen import glb, srgb, step

REVE_PITCH = 20.00
REVE_X_A = REVE_PITCH / 2.0   # +10.00 mm
REVE_X_B = -REVE_PITCH / 2.0  # -10.00 mm
REVE_HEAD_Z0 = 61.00          # Luer-Slip seating datum for E3 and E4 inside Cradle E1
REVE_CAP_Z0 = REVE_HEAD_Z0 + 43.50  # 104.50 mm (nozzle cap spans 104.50 .. 111.65 mm)
REVE_BRIDGE_Z0 = -43.90
REVE_PWD_SYR_Z0 = 144.70      # Flipped 180 deg around X -> Male tip @ 76.20 mm inside E3 female Luer (Z=75.80..84.05)

KINEMATICS = {
    "mates": [
        cadgen.slider(
            "dispense_stroke",
            parent="#reve_snap_cradle",
            child="#drive_group",
            origin=(0.0, 0.0, 0.0),
            direction=(0.0, 0.0, 1.0),
            limits=(0.0, 34.0),
        ),
    ],
    "poses": {
        "filled_ready": {"dispense_stroke": 0.0},
        "half_dispensed": {"dispense_stroke": 17.0},
        "end_of_stroke": {"dispense_stroke": 34.0},
    },
}

ANIMATION = r"""
export const clips = {
  bd5_dispense_cycle: {
    label: "BD 5 mL Dual-Syringe Synchronized Snap-Head Dispensing (34 mm Stroke)",
    duration: 6,
    loop: true,
    update(t, m) {
      const phase = t < 3.0 ? t / 3.0 : (6.0 - t) / 3.0;
      const stroke = 34.0 * (0.5 - 0.5 * Math.cos(Math.PI * phase));
      m.get("stopper_a").translate([0, 0, stroke]);
      m.get("plunger_a").translate([0, 0, stroke]);
      m.get("stopper_b").translate([0, 0, stroke]);
      m.get("plunger_b").translate([0, 0, stroke]);
      m.get("reve_plunger_bridge").translate([0, 0, stroke]);
    },
  },
};
"""


def build_bd5_syringe(
    prefix: str = "bd5",
    z_stopper: float = 14.00,
    barrel_color=None,
    stopper_color=None,
) -> tuple[bd.Shape, bd.Shape, bd.Shape]:
    """Calibrated BD 5 mL Luer-Lok (309646 / Plastipak) commercial syringe pointing +Z."""
    flange_2d = bd.fillet(bd.Rectangle(16.00, 26.00).vertices(), radius=3.80)
    flange = bd.extrude(flange_2d, amount=1.90)

    barrel = bd.Cylinder(
        radius=6.90,
        height=58.00,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    shoulder = bd.Pos(0, 0, 58.00) * bd.Cone(
        bottom_radius=6.90,
        top_radius=5.20,
        height=2.50,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    luer_skirt = bd.Pos(0, 0, 59.50) * bd.Cylinder(
        radius=5.20,
        height=6.70,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    skirt_cav = bd.Pos(0, 0, 60.50) * bd.Cylinder(
        radius=4.05,
        height=5.80,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Subtract skirt cavity BEFORE unioning Male cone so cone remains 100% solid!
    lock_skirt = luer_skirt - skirt_cav

    luer_cone = bd.Pos(0, 0, 60.50) * bd.Cone(
        bottom_radius=2.16,
        top_radius=1.92,
        height=8.00,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    bore_main = bd.Pos(0, 0, -0.10) * bd.Cylinder(
        radius=6.035,
        height=58.15,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bore_roof = bd.Pos(0, 0, 58.00) * bd.Cone(
        bottom_radius=6.035,
        top_radius=0.90,
        height=2.50,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    bore_luer = bd.Pos(0, 0, 60.40) * bd.Cylinder(
        radius=0.90,
        height=8.25,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    syr_body = (flange + barrel + shoulder + lock_skirt + luer_cone) - bore_main - bore_roof - bore_luer
    syr_body.label = f"{prefix}_barrel"
    syr_body.color = barrel_color if barrel_color is not None else srgb("#B5D3EE", 0.42)

    stopper = bd.Pos(0, 0, z_stopper) * bd.Cylinder(
        radius=5.99,
        height=6.50,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    stopper.label = f"{prefix}_stopper"
    stopper.color = stopper_color if stopper_color is not None else srgb("#6B4C9A")

    z_stem_bot = z_stopper - 54.00
    ribs = bd.Pos(0, 0, z_stem_bot) * (
        bd.Box(10.80, 1.50, 53.95, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Box(1.50, 10.80, 53.95, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    thumb_disc = bd.Pos(0, 0, z_stem_bot - 1.90) * bd.Cylinder(
        radius=7.30,
        height=1.90,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    rod = ribs + thumb_disc
    rod.label = f"{prefix}_plunger"
    rod.color = srgb("#CFD6DE", 0.72)
    return syr_body, stopper, rod


def build_reve_stage2_reconstitution() -> bd.Compound:
    from reve_powder_transfer_head import build_reve_powder_transfer_head, build_reve_silicone_seals
    from reve_snap_cradle import build_reve_snap_cradle

    cradle = build_reve_snap_cradle()
    cradle.label = "reve_snap_cradle"

    bar_a, stop_a, rod_a = build_bd5_syringe("syr_a", 14.00)
    bar_b, stop_b, rod_b = build_bd5_syringe("syr_b", 14.00)
    syr_a = bd.Compound(
        children=[
            bd.Pos(REVE_X_A, 0, 0) * bar_a,
            bd.Pos(REVE_X_A, 0, 0) * stop_a,
            bd.Pos(REVE_X_A, 0, 0) * rod_a,
        ],
        label="bd5_syringe_a",
    )
    syr_b = bd.Compound(
        children=[
            bd.Pos(REVE_X_B, 0, 0) * bar_b,
            bd.Pos(REVE_X_B, 0, 0) * stop_b,
            bd.Pos(REVE_X_B, 0, 0) * rod_b,
        ],
        label="bd5_syringe_b",
    )

    transfer_head = bd.Pos(0, 0, REVE_HEAD_Z0) * build_reve_powder_transfer_head()
    transfer_head.label = "reve_powder_transfer_head"
    seals = build_reve_silicone_seals(z_offset=REVE_HEAD_Z0)

    # 3rd BD 5 mL Syringe (PEG-SH / PEG-SG Dry Powder) docked upside-down on E3's +X Luer port
    p_bar, p_stop, p_rod = build_bd5_syringe("pwd", 28.00, barrel_color=srgb("#DCEEFB", 0.44))
    pwd_xf = bd.Pos(REVE_X_A, 0, REVE_PWD_SYR_Z0) * bd.Rot(180, 0, 0)
    pwd_syr = bd.Compound(
        children=[
            pwd_xf * p_bar,
            pwd_xf * p_stop,
            pwd_xf * p_rod,
        ],
        label="bd5_powder_syringe",
    )
    for c, nm in zip(pwd_syr.children, ("pwd_barrel", "pwd_stopper", "pwd_plunger")):
        c.label = nm

    return bd.Compound(
        children=[cradle, syr_a, syr_b, transfer_head, seals, pwd_syr],
        label="reve_stage2_reconstitution",
    )


def build_reve_stage3_dispense() -> bd.Compound:
    from reve_plunger_bridge import build_reve_plunger_bridge
    from reve_powder_transfer_head import build_reve_silicone_seals
    from reve_snap_cradle import build_reve_snap_cradle
    from reve_snap_vortex_head import build_reve_snap_vortex_head
    from vortex_part4_nozzle_cap import build_vortex_part4_nozzle_cap

    cradle = build_reve_snap_cradle()
    cradle.label = "reve_snap_cradle"

    bar_a, stop_a, rod_a = build_bd5_syringe("syr_a", 14.00)
    bar_b, stop_b, rod_b = build_bd5_syringe("syr_b", 14.00)

    barrel_a = bd.Pos(REVE_X_A, 0, 0) * bar_a
    barrel_a.label = "bd5_syringe_a_barrel"
    stopper_a = bd.Pos(REVE_X_A, 0, 0) * stop_a
    stopper_a.label = "stopper_a"
    plunger_a = bd.Pos(REVE_X_A, 0, 0) * rod_a
    plunger_a.label = "plunger_a"

    barrel_b = bd.Pos(REVE_X_B, 0, 0) * bar_b
    barrel_b.label = "bd5_syringe_b_barrel"
    stopper_b = bd.Pos(REVE_X_B, 0, 0) * stop_b
    stopper_b.label = "stopper_b"
    plunger_b = bd.Pos(REVE_X_B, 0, 0) * rod_b
    plunger_b.label = "plunger_b"

    bridge = bd.Pos(0, 0, REVE_BRIDGE_Z0) * build_reve_plunger_bridge()
    bridge.label = "reve_plunger_bridge"

    drive_group = bd.Compound(
        children=[stopper_a, plunger_a, stopper_b, plunger_b, bridge],
        label="drive_group",
    )

    vortex_head = bd.Pos(0, 0, REVE_HEAD_Z0) * build_reve_snap_vortex_head()
    vortex_head.label = "reve_snap_vortex_head"
    seals = build_reve_silicone_seals(z_offset=REVE_HEAD_Z0)

    nozzle_cap = bd.Pos(0, 0, REVE_CAP_Z0) * build_vortex_part4_nozzle_cap()
    nozzle_cap.label = "vortex_part4_nozzle_cap"
    nozzle_cap.color = srgb("#87CEEB", 0.62)

    return bd.Compound(
        children=[cradle, barrel_a, barrel_b, drive_group, vortex_head, seals, nozzle_cap],
        label="reve_stage3_dispense",
    )


def _center_z0(shape: bd.Shape, label: str | None = None, color=None) -> bd.Shape:
    bb = shape.bounding_box()
    cx = 0.5 * (bb.min.X + bb.max.X)
    cy = 0.5 * (bb.min.Y + bb.max.Y)
    out = bd.Pos(-cx, -cy, -bb.min.Z) * shape
    if label is not None:
        out.label = label
    if color is not None:
        out.color = color
    return out


def build_reve_complete_system_overview() -> bd.Compound:
    from reve_plunger_bridge import build_reve_plunger_bridge
    from reve_powder_transfer_head import build_reve_powder_transfer_head
    from reve_snap_cradle import build_reve_snap_cradle
    from reve_snap_vortex_head import build_reve_snap_vortex_head
    from vortex_part4_nozzle_cap import build_vortex_part4_nozzle_cap

    # Back Row (Y = +62 mm): Side-by-Side Stage 2 (Powder Reconstitution) & Stage 3 (Dispensing)
    s2 = bd.Pos(-38.0, 62.0, 0.0) * _center_z0(
        build_reve_stage2_reconstitution(), "stage2_powder_reconstitution"
    )
    s3 = bd.Pos(38.0, 62.0, 0.0) * _center_z0(
        build_reve_stage3_dispense(), "stage3_micro_vortex_dispense"
    )
    back_row = bd.Compound(children=[s2, s3], label="row1_stage2_and_stage3_assemblies")

    # Front Row (Y = -44 mm): All 5 Custom Injection-Molded Parts + 3x Distal Swirl Closeup
    p_e1 = bd.Pos(-78.0, -44.0, 0.0) * _center_z0(build_reve_snap_cradle(), "part_e1_snap_cradle")
    p_e2 = bd.Pos(-32.0, -44.0, 0.0) * _center_z0(
        bd.Rotation(35.0, 0.0, 0.0) * build_reve_plunger_bridge(), "part_e2_plunger_bridge"
    )
    # Rotate E3/E4 by 180° around Z so their +Y asymmetric Poka-Yoke keyway faces toward the front (-Y) camera!
    p_e3 = bd.Pos(6.0, -44.0, 0.0) * _center_z0(
        bd.Rot(0, 0, 180) * build_reve_powder_transfer_head(), "part_e3_powder_transfer_head"
    )
    p_e4 = bd.Pos(42.0, -44.0, 0.0) * _center_z0(
        bd.Rot(0, 0, 180) * build_reve_snap_vortex_head(), "part_e4_snap_vortex_head"
    )
    p_e5 = bd.Pos(68.0, -44.0, 0.0) * _center_z0(
        build_vortex_part4_nozzle_cap(), "part_e5_nozzle_cap", srgb("#87CEEB", 0.72)
    )

    keep_tip = bd.Pos(0, 0, 43.50) * bd.Box(
        8.0, 8.0, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tip_3x = bd.Pos(94.0, -44.0, 0.0) * _center_z0(
        bd.scale(build_reve_snap_vortex_head() & keep_tip, 3.0),
        "e4_distal_vortex_tip_3x",
        srgb("#2A7FA8"),
    )
    y_cut = bd.Pos(0, -8.0, -1.0) * bd.Box(
        16.0, 8.0, 12.0, align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN)
    )
    cap_cut_3x = bd.Pos(94.0, -44.0, 18.0) * _center_z0(
        bd.scale(build_vortex_part4_nozzle_cap() - y_cut, 3.0),
        "e5_nozzle_cap_cutaway_3x",
        srgb("#87CEEB", 0.50),
    )

    front_row = bd.Compound(
        children=[p_e1, p_e2, p_e3, p_e4, p_e5, tip_3x, cap_cut_3x],
        label="row2_parts_e1_to_e5_and_3x_detail",
    )
    return bd.Compound(children=[back_row, front_row], label="reve_complete_system_overview")


@step(out="../STEP/reve_stage2_reconstitution.step")
@glb(out="../GLB/reve_stage2_reconstitution.glb")
def reve_stage2_reconstitution():
    return build_reve_stage2_reconstitution()


@step(out="../STEP/reve_stage3_dispense.step", kinematics=KINEMATICS, animation=ANIMATION)
@glb(out="../GLB/reve_stage3_dispense.glb")
def reve_stage3_dispense():
    return build_reve_stage3_dispense()


@step(out="../STEP/reve_complete_system_overview.step")
@glb(out="../GLB/reve_complete_system_overview.glb")
def reve_complete_system_overview():
    return build_reve_complete_system_overview()


if __name__ == "__main__":
    reve_stage2_reconstitution()
    reve_stage3_dispense()
    reve_complete_system_overview()
