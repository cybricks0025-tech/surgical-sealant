"""Parametric B-Rep 3D CAD Model of Baxter COSEAL Standard Malleable Mixing Head (0707000909).

Derived from:
- Physical Mitutoyo caliper measurements (`IMG_3209` - `IMG_3213`) & multi-angle macro photos
- US 8,672,237 B2 & US 9,125,633 B2 (`FIGS. 4, 10-16, 33-39`)

Exports:
- `STEP/coseal_mixer_head_assy.step`, `STL/coseal_mixer_head_assy.stl`, `GLB/coseal_mixer_head_assy.glb`
- `STEP/coseal_mixer_head_showcase.step`, `GLB/coseal_mixer_head_showcase.glb`
- Standalone 1:1 component STEP & STL files (`STEP/coseal_mh_part1..6.step`, `STL/coseal_mh_part1..6.stl`)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from cadgen import build123d as bd
from cadgen import glb, srgb, step, stl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import coseal_mixer_specs as S  # noqa: E402


def _make_stadium_solid(
    length_x: float,
    depth_y: float,
    z0: float,
    z1: float,
) -> bd.Shape:
    """Extrude a rounded-end stadium flange centered at XY=(0,0) from z0 to z1."""
    r = depth_y / 2.0
    cx = (length_x - depth_y) / 2.0
    h = z1 - z0
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            with bd.Locations((-cx, 0.0), (cx, 0.0)):
                bd.Circle(r)
            bd.Rectangle(2.0 * cx, depth_y)
        bd.extrude(amount=h)
    return bp.part


def _make_stadium_ring(
    center_r: float,
    half_span_x: float,
    wall_w: float,
    z0: float,
    z1: float,
) -> bd.Shape:
    """Create a stadium perimeter loop (for ultrasonic weld ridge / mating pocket)."""
    outer = _make_stadium_solid(
        2.0 * half_span_x + 2.0 * (center_r + wall_w / 2.0),
        2.0 * (center_r + wall_w / 2.0),
        z0,
        z1,
    )
    inner = _make_stadium_solid(
        2.0 * half_span_x + 2.0 * (center_r - wall_w / 2.0),
        2.0 * (center_r - wall_w / 2.0),
        z0 - 0.05,
        z1 + 0.05,
    )
    return outer - inner


def _make_fluted_cylinder(
    base_od: float,
    flute_od: float,
    num_flutes: int,
    z0: float,
    z1: float,
) -> bd.Shape:
    """Build a solid cylinder with longitudinal rounded external flutes in a single sketch extrude."""
    r_base = base_od / 2.0
    r_max = flute_od / 2.0
    r_rib = max(0.18, (r_max - r_base) * 1.45)
    r_center = r_max - r_rib
    pts = [
        (
            r_center * math.cos(2.0 * math.pi * i / num_flutes),
            r_center * math.sin(2.0 * math.pi * i / num_flutes),
        )
        for i in range(num_flutes)
    ]
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            bd.Circle(r_base)
            with bd.Locations(*pts):
                bd.Circle(r_rib)
        bd.extrude(amount=z1 - z0)
    return bp.part


def build_part1_proximal_hub() -> bd.Shape:
    """Part 1 (`320`): Proximal translucent purple Luer hub with blade `325` and tabs `327`."""
    flange = _make_stadium_solid(
        S.HUB_STADIUM_LEN_X,
        S.HUB_FLANGE_DEPTH_Y,
        0.0,
        S.PROX_FLANGE_THK,
    )

    # Side latching tabs `327` spanning exact caliper width 35.53 mm
    x_outer = S.HUB_TOTAL_WIDTH_X / 2.0  # 17.765 mm
    x_inner = S.HUB_STADIUM_LEN_X / 2.0 - 1.20  # overlap smoothly into stadium ends
    for sx in (-1.0, 1.0):
        # Tapered ramp profile in XZ plane extruded along Y (`TAB_WIDTH_Y`)
        pts_xz = [
            (sx * x_inner, S.TAB_Z0),
            (sx * (x_outer - 0.55), S.TAB_Z0),
            (sx * x_outer, S.TAB_Z0 + 0.55),
            (sx * x_outer, S.TAB_Z1 - 0.25),
            (sx * (x_outer - 0.35), S.TAB_Z1),
            (sx * x_inner, S.TAB_Z1),
        ]
        with bd.BuildPart() as tab_bp:
            with bd.BuildSketch(bd.Plane.XZ):
                bd.Polygon(*pts_xz)
            bd.extrude(amount=S.TAB_WIDTH_Y / 2.0, both=True)
        flange = flange + tab_bp.part

    # Double-rim ultrasonic weld ridge on distal mating face (Z = 2.40 .. 2.66)
    weld_ridge = _make_stadium_ring(
        center_r=4.25,
        half_span_x=S.HUB_END_CENTER_X,
        wall_w=S.WELD_RIDGE_W,
        z0=S.PROX_FLANGE_THK - 0.02,
        z1=S.PROX_FLANGE_THK + 0.26,
    )
    flange = flange + weld_ridge

    # Dual female ISO 80369-7 6% Luer sockets (`324, 326`) at X = ±10.18 mm
    for sx in (-1.0, 1.0):
        cx = sx * S.LUER_X
        luer_ext = bd.Pos(cx, 0.0, -S.LUER_PROTRUSION) * bd.Cone(
            bottom_radius=S.LUER_OD_RIM / 2.0,
            top_radius=S.LUER_OD_BASE / 2.0,
            height=S.LUER_PROTRUSION + 0.05,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        flange = flange + luer_ext

    # Eccentric flat keying blade `325` at X = +4.60 mm (Z = -15.60 .. +0.05), straight linear draft
    with bd.BuildPart() as blade_shaft_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(-S.BLADE_PROTRUSION + 0.55)):
            bd.RectangleRounded(S.BLADE_THK_TIP, S.BLADE_Y_TIP, S.BLADE_TIP_R * 0.85)
        with bd.BuildSketch(bd.Plane.XY.offset(0.05)):
            bd.RectangleRounded(S.BLADE_THK_BASE, S.BLADE_Y_BASE, S.BLADE_TIP_R)
        bd.loft(ruled=True)
    with bd.BuildPart() as blade_tip_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(-S.BLADE_PROTRUSION)):
            bd.RectangleRounded(0.84, 3.00, 0.40)
        with bd.BuildSketch(bd.Plane.XY.offset(-S.BLADE_PROTRUSION + 0.60)):
            bd.RectangleRounded(S.BLADE_THK_TIP, S.BLADE_Y_TIP, S.BLADE_TIP_R * 0.85)
        bd.loft(ruled=True)
    blade = bd.Pos(S.BLADE_X, 0.0, 0.0) * (blade_shaft_bp.part + blade_tip_bp.part)
    flange = flange + blade

    # Subtract internal 6% Luer taper bores + pass-through bores (`Ø1.27`)
    for sx in (-1.0, 1.0):
        cx = sx * S.LUER_X
        luer_bore = bd.Pos(cx, 0.0, -S.LUER_PROTRUSION - 0.05) * bd.Cone(
            bottom_radius=S.LUER_ID_RIM / 2.0,
            top_radius=S.LUER_ID_BASE / 2.0,
            height=S.LUER_PROTRUSION + 0.10,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        pass_bore = bd.Pos(cx, 0.0, -0.10) * bd.Cylinder(
            radius=S.LUER_PASS_DIA / 2.0,
            height=S.PROX_FLANGE_THK + 0.25,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        flange = flange - luer_bore - pass_bore

    flange.label = "part1_proximal_hub_320"
    flange.color = srgb("#6D5ACF", 0.58)
    return flange


def build_part2_distal_hub() -> bd.Shape:
    """Part 2 (`322`): Distal translucent purple hub with converging grooves and fluted collar."""
    # Main stadium flange (Z = 2.42 .. 4.35) + slight step bevel to Z = 5.00
    base_flange = _make_stadium_solid(
        S.HUB_STADIUM_LEN_X,
        S.HUB_FLANGE_DEPTH_Y,
        S.DIST_FLANGE_Z0,
        4.45,
    )
    top_step = _make_stadium_solid(
        S.HUB_STADIUM_LEN_X - 1.20,
        S.HUB_FLANGE_DEPTH_Y - 1.20,
        4.40,
        S.DIST_FLANGE_Z1,
    )
    dhub = base_flange + top_step

    # Central fluted cannula collar (Z = 5.00 .. 15.00) + conical distal taper (Z = 15.00 .. 16.50)
    collar_core = bd.Pos(0.0, 0.0, S.COLLAR_Z0 - 0.05) * bd.Cylinder(
        radius=S.COLLAR_BASE_OD / 2.0,
        height=(S.COLLAR_FLUTE_Z1 - S.COLLAR_Z0) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    fluted_collar = _make_fluted_cylinder(
        base_od=S.COLLAR_BASE_OD,
        flute_od=S.COLLAR_FLUTE_OD,
        num_flutes=S.COLLAR_NUM_FLUTES,
        z0=S.COLLAR_Z0 - 0.05,
        z1=S.COLLAR_FLUTE_Z1 - 0.25,
    )
    collar_cone = bd.Pos(0.0, 0.0, S.COLLAR_FLUTE_Z1 - 0.05) * bd.Cone(
        bottom_radius=S.COLLAR_BASE_OD / 2.0,
        top_radius=S.COLLAR_TIP_OD / 2.0,
        height=S.COLLAR_Z1 - (S.COLLAR_FLUTE_Z1 - 0.05),
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    dhub = dhub + collar_core + fluted_collar + collar_cone

    # Matching ultrasonic weld clearance groove on Z = 2.42 face
    weld_pocket = _make_stadium_ring(
        center_r=4.25,
        half_span_x=S.HUB_END_CENTER_X,
        wall_w=S.WELD_RIDGE_W + 0.24,
        z0=S.DIST_FLANGE_Z0 - 0.05,
        z1=S.DIST_FLANGE_Z0 + 0.30,
    )
    dhub = dhub - weld_pocket

    # Converging open fluid grooves `146, 148` (Z = 2.42 .. 3.72) + vertical holes `147, 149`
    for sx in (-1.0, 1.0):
        g_out = bd.Pos(sx * S.LUER_X, 0.0, S.GROOVE_Z0 - 0.05) * bd.Cylinder(
            radius=S.GROOVE_WIDTH / 2.0,
            height=(S.GROOVE_Z1 - S.GROOVE_Z0) + 0.05,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        g_in = bd.Pos(sx * S.FLUID_LUMEN_X, 0.0, S.GROOVE_Z0 - 0.05) * bd.Cylinder(
            radius=S.GROOVE_WIDTH / 2.0,
            height=(S.GROOVE_Z1 - S.GROOVE_Z0) + 0.05,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        bar_len = S.LUER_X - S.FLUID_LUMEN_X
        g_bar = bd.Pos(sx * 0.5 * (S.LUER_X + S.FLUID_LUMEN_X), 0.0, S.GROOVE_Z0 - 0.05) * bd.Box(
            bar_len,
            S.GROOVE_WIDTH,
            (S.GROOVE_Z1 - S.GROOVE_Z0) + 0.05,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        v_hole = bd.Pos(sx * S.FLUID_LUMEN_X, 0.0, S.VERT_PORT_Z0) * bd.Cylinder(
            radius=S.FLUID_LUMEN_DIA / 2.0,
            height=(S.VERT_PORT_Z1 - S.VERT_PORT_Z0) + 0.05,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        dhub = dhub - g_out - g_in - g_bar - v_hole

    # Cannula socket bore (`Ø4.04`, Z = 6.50 .. 16.55)
    socket = bd.Pos(0.0, 0.0, S.SOCKET_Z0) * bd.Cylinder(
        radius=S.SOCKET_ID / 2.0,
        height=S.SOCKET_Z1 - S.SOCKET_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    dhub = dhub - socket

    # Central anti-rotation webbing `160` inside cannula socket base (Z = 6.45 .. 8.95)
    web160 = bd.Pos(0.0, 0.0, S.WEBBING_160_Z0 - 0.05) * bd.Box(
        S.WEBBING_160_W_X,
        S.WEBBING_160_L_Y,
        (S.WEBBING_160_Z1 - S.WEBBING_160_Z0) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    dhub = dhub + web160

    dhub.label = "part2_distal_hub_322"
    dhub.color = srgb("#A5B4FC", 0.44)
    return dhub


def build_part3_4lumen_cannula() -> bd.Shape:
    """Part 3 (`116`): 4-lumen malleable Pellethane TPU cannula (OD 3.98 mm)."""
    z0, z1 = S.CANNULA_Z0, S.CANNULA_Z1
    h = z1 - z0
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY.offset(z0)):
            bd.Circle(S.CANNULA_R)
            with bd.Locations((-S.FLUID_LUMEN_X, 0.0), (S.FLUID_LUMEN_X, 0.0)):
                bd.Circle(S.FLUID_LUMEN_DIA / 2.0, mode=bd.Mode.SUBTRACT)
            with bd.Locations((0.0, S.WIRE_LUMEN_Y)):
                bd.Circle(S.WIRE_LUMEN_DIA / 2.0, mode=bd.Mode.SUBTRACT)
            with bd.Locations((0.0, S.VACANT_LUMEN_Y)):
                bd.Circle(S.VACANT_LUMEN_DIA / 2.0, mode=bd.Mode.SUBTRACT)
        bd.extrude(amount=h)
    shaft = bp.part

    # Proximal anti-rotation slot `158` (receives webbing `160`)
    prox_slot = bd.Pos(0.0, 0.0, S.PROX_SLOT_Z0 - 0.05) * bd.Box(
        S.PROX_SLOT_W_X,
        S.PROX_SLOT_L_Y,
        (S.PROX_SLOT_Z1 - S.PROX_SLOT_Z0) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    shaft = shaft - prox_slot

    # Distal anti-rotation slot `170` (receives webbing `168`)
    dist_slot = bd.Pos(0.0, 0.0, S.DIST_SLOT_Z0) * bd.Box(
        S.DIST_SLOT_W_X,
        S.DIST_SLOT_L_Y,
        (S.DIST_SLOT_Z1 - S.DIST_SLOT_Z0) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    shaft = shaft - dist_slot

    # Distal lateral fluid transfer notches (FIG. 16)
    for sx in (-1.0, 1.0):
        notch = bd.Pos(sx * S.DIST_NOTCH_X, 0.0, S.DIST_NOTCH_Z0) * bd.Box(
            S.DIST_NOTCH_W_X,
            S.DIST_NOTCH_W_Y,
            S.DIST_NOTCH_Z1 - S.DIST_NOTCH_Z0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        shaft = shaft - notch

    shaft.label = "part3_4lumen_cannula_116"
    shaft.color = srgb("#FDE68A", 0.34)
    return shaft


def build_part4_shaping_wire() -> bd.Shape:
    """Part 4 (`164`): Single annealed stainless-steel shaping wire (Ø0.74 × 68.00 mm)."""
    wire = bd.Pos(0.0, S.WIRE_LUMEN_Y, S.WIRE_Z0) * bd.Cylinder(
        radius=S.WIRE_DIA / 2.0,
        height=S.WIRE_LEN,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    wire.label = "part4_shaping_wire_164"
    wire.color = srgb("#334155")
    return wire


def build_part5_triangular_insert() -> bd.Shape:
    """Part 5 (`128`): Translucent purple triangular tip insert with asymmetric posts & reliefs."""
    # Exact tangent rounded equilateral triangle (vertices at 30, 150, 270 deg)
    r_sharp = S.INSERT_CORNER_R_C + 2.0 * S.INSERT_CORNER_FILLET  # 2.28 mm
    pts_sharp = [
        (r_sharp * math.cos(math.radians(a)), r_sharp * math.sin(math.radians(a)))
        for a in S.INSERT_VERTEX_ANGLES_DEG
    ]
    with bd.BuildPart() as tri_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(S.INSERT_Z0)) as sk:
            bd.Polygon(*pts_sharp)
            bd.fillet(sk.vertices(), radius=S.INSERT_CORNER_FILLET)
        bd.extrude(amount=S.INSERT_BODY_LEN)
    ins = tri_bp.part

    # Angled proximal flow-splitting reliefs `176, 178` on ±X shoulders
    for sx in (-1.0, 1.0):
        rel = bd.Pos(sx * 1.40, 0.36, S.RELIEF_Z0) * (
            bd.Rotation(0.0, 0.0, -sx * 30.0)
            * bd.Box(
                1.05,
                0.85,
                S.RELIEF_Z1 - S.RELIEF_Z0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        ins = ins - rel

    # Asymmetric proximal alignment posts `136` (wire lumen) & `138` (vacant lumen)
    post_wire = bd.Pos(0.0, S.WIRE_LUMEN_Y, S.POST_Z0) * bd.Cylinder(
        radius=S.POST_WIRE_DIA / 2.0,
        height=S.POST_Z1 - S.POST_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    post_vacant = bd.Pos(0.0, S.VACANT_LUMEN_Y, S.POST_Z0) * bd.Cylinder(
        radius=S.POST_VACANT_DIA / 2.0,
        height=S.POST_Z1 - S.POST_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    web168 = bd.Pos(0.0, 0.0, S.WEBBING_168_Z0) * bd.Box(
        S.WEBBING_168_W_X,
        S.WEBBING_168_L_Y,
        S.WEBBING_168_Z1 - S.WEBBING_168_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    ins = ins + post_wire + post_vacant + web168

    # 3 blind guide-pin receiving holes `188, 190, 192` on distal face
    for deg in S.GUIDE_ANGLES_DEG:
        gx = S.GUIDE_HOLE_R * math.cos(math.radians(deg))
        gy = S.GUIDE_HOLE_R * math.sin(math.radians(deg))
        hole = bd.Pos(gx, gy, S.GUIDE_HOLE_Z0) * bd.Cylinder(
            radius=S.GUIDE_HOLE_DIA / 2.0,
            height=S.GUIDE_HOLE_Z1 - S.GUIDE_HOLE_Z0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        ins = ins - hole

    ins.label = "part5_triangular_insert_128"
    ins.color = srgb("#7C3AED", 0.72)
    return ins


def build_part6_tip_cap() -> bd.Shape:
    """Part 6 (`142`): Clear distal tip cap with 12-flute skirt, 3 swirl feeders, spinner & nipple."""
    # 1. Proximal fluted grip skirt (Z = 71.00 .. 80.50, exact caliper OD 5.86 mm)
    skirt_core = bd.Pos(0.0, 0.0, S.TIP_CAP_Z0) * bd.Cylinder(
        radius=S.TIP_CAP_SKIRT_BASE_OD / 2.0,
        height=S.TIP_CAP_SKIRT_Z1 - S.TIP_CAP_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    skirt = _make_fluted_cylinder(
        base_od=S.TIP_CAP_SKIRT_BASE_OD,
        flute_od=S.TIP_CAP_MAX_OD,
        num_flutes=S.TIP_CAP_NUM_FLUTES,
        z0=S.TIP_CAP_Z0,
        z1=S.TIP_CAP_SKIRT_Z1 - 0.20,
    )
    # 2. Transition bevel (Z = 80.50 .. 81.10)
    bevel = bd.Pos(0.0, 0.0, S.TIP_CAP_SKIRT_Z1 - 0.05) * bd.Cone(
        bottom_radius=S.TIP_CAP_SKIRT_BASE_OD / 2.0,
        top_radius=S.TIP_CAP_NOSE_OD / 2.0,
        height=(S.TIP_CAP_BEVEL_Z1 - S.TIP_CAP_SKIRT_Z1) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # 3. Smooth clear distal nose cylinder (Z = 81.10 .. 85.50)
    nose = bd.Pos(0.0, 0.0, S.TIP_CAP_BEVEL_Z1 - 0.05) * bd.Cylinder(
        radius=S.TIP_CAP_NOSE_OD / 2.0,
        height=(S.TIP_CAP_NOSE_Z1 - S.TIP_CAP_BEVEL_Z1) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # 4. Chamfered/domed distal end shoulder (Z = 85.50 .. 86.64)
    end_cone = bd.Pos(0.0, 0.0, S.TIP_CAP_NOSE_Z1 - 0.05) * bd.Cone(
        bottom_radius=S.TIP_CAP_NOSE_OD / 2.0,
        top_radius=S.TIP_CAP_TOP_OD / 2.0,
        height=(S.TIP_CAP_Z1 - S.TIP_CAP_NOSE_Z1) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cap = skirt_core + skirt + bevel + nose + end_cone

    # Recessed circular annular dish on distal end face (`Ø2.60`, floor at Z = 86.14)
    dish = bd.Pos(0.0, 0.0, S.DISH_FLOOR_Z) * bd.Cylinder(
        radius=S.DISH_DIA / 2.0,
        height=(S.TIP_CAP_Z1 - S.DISH_FLOOR_Z) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cap = cap - dish

    # Raised central atomization nipple `145` (Z = 86.10 .. 86.64)
    nipple = bd.Pos(0.0, 0.0, S.DISH_FLOOR_Z - 0.05) * bd.Cone(
        bottom_radius=S.NIPPLE_BASE_DIA / 2.0,
        top_radius=S.NIPPLE_TOP_DIA / 2.0,
        height=(S.NIPPLE_Z1 - S.DISH_FLOOR_Z) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cap = cap + nipple

    # Main inner bore (`Ø4.04`, Z = 70.98 .. 83.40) + proximal lead-in chamfer
    bore = bd.Pos(0.0, 0.0, S.TIP_CAP_BORE_Z0) * bd.Cylinder(
        radius=S.TIP_CAP_BORE_ID / 2.0,
        height=S.TIP_CAP_BORE_Z1 - S.TIP_CAP_BORE_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    lead_in = bd.Pos(0.0, 0.0, S.TIP_CAP_Z0 - 0.02) * bd.Cone(
        bottom_radius=S.TIP_CAP_BORE_ID / 2.0 + 0.30,
        top_radius=S.TIP_CAP_BORE_ID / 2.0,
        height=0.32,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cap = cap - bore - lead_in

    # Central recessed `spinner region 180` (`Ø1.30`, Z = 83.38 .. 83.92)
    spinner = bd.Pos(0.0, 0.0, S.SPINNER_Z0) * bd.Cylinder(
        radius=S.SPINNER_DIA / 2.0,
        height=S.SPINNER_Z1 - S.SPINNER_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cap = cap - spinner

    # 3 wedge-tapered tangential swirl feeders `194, 196, 198` (120 deg apart)
    # Verified: ≥ 0.22 mm wall clearance from all 3 guide pins at 30, 150, 270 deg
    feeder_pts = [
        (-0.42, 1.88),
        (0.26, 1.88),
        (0.52, 0.20),
        (0.28, 0.34),
    ]
    with bd.BuildPart() as f_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(S.SPINNER_Z0)):
            bd.Polygon(*feeder_pts)
        bd.extrude(amount=S.SPINNER_Z1 - S.SPINNER_Z0)
    base_feeder = f_bp.part
    for deg in S.FEEDER_ANGLES_DEG:
        cap = cap - (bd.Rotation(0.0, 0.0, deg) * base_feeder)

    # Acceleration throat cone + circular delivery orifice `144` (`Ø0.46`)
    throat = bd.Pos(0.0, 0.0, S.THROAT_Z0) * bd.Cone(
        bottom_radius=S.SPINNER_DIA / 2.0,
        top_radius=S.ORIFICE_DIA / 2.0,
        height=S.THROAT_Z1 - S.THROAT_Z0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    orifice = bd.Pos(0.0, 0.0, S.ORIFICE_Z0 - 0.05) * bd.Cylinder(
        radius=S.ORIFICE_DIA / 2.0,
        height=(S.ORIFICE_Z1 - S.ORIFICE_Z0) + 0.05,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    cap = cap - throat - orifice

    # 3 cylindrical guide pins `182, 184, 186` (`Ø0.44`, Z = 82.70 .. 83.42)
    for deg in S.GUIDE_ANGLES_DEG:
        gx = S.GUIDE_HOLE_R * math.cos(math.radians(deg))
        gy = S.GUIDE_HOLE_R * math.sin(math.radians(deg))
        pin = bd.Pos(gx, gy, S.GUIDE_PIN_Z0) * bd.Cylinder(
            radius=S.GUIDE_PIN_DIA / 2.0,
            height=S.GUIDE_PIN_Z1 - S.GUIDE_PIN_Z0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cap = cap + pin

    cap.label = "part6_tip_cap_142"
    cap.color = srgb("#E0F2FE", 0.34)
    return cap


def _center_xy_z0(shape: bd.Shape, label: str, color) -> bd.Shape:
    bb = shape.bounding_box()
    cx = 0.5 * (bb.min.X + bb.max.X)
    cy = 0.5 * (bb.min.Y + bb.max.Y)
    out = bd.Pos(-cx, -cy, -bb.min.Z) * shape
    out.label = label
    out.color = color
    return out


def _cut_y_neg(shape: bd.Shape) -> bd.Shape:
    cutter = bd.Pos(0.0, -25.0, -30.0) * bd.Box(
        60.0,
        25.0,
        140.0,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
    )
    return shape - cutter


def build_all_parts() -> list[bd.Shape]:
    return [
        build_part1_proximal_hub(),
        build_part2_distal_hub(),
        build_part3_4lumen_cannula(),
        build_part4_shaping_wire(),
        build_part5_triangular_insert(),
        build_part6_tip_cap(),
    ]


@step(out="../STEP/coseal_mixer_head_assy.step")
@stl(out="../STL/coseal_mixer_head_assy.stl")
@glb(out="../GLB/coseal_mixer_head_assy.glb")
def coseal_mixer_head_assy():
    """Full 1:1 6-part assembled COSEAL mixing head (`0707000909`)."""
    return bd.Compound(children=build_all_parts(), label="coseal_mixer_head_assy")


@step(out="../STEP/coseal_mixer_head_showcase.step")
@glb(out="../GLB/coseal_mixer_head_showcase.glb")
def coseal_mixer_head_showcase():
    """4-view showcase: Assembled, Full Cutaway, Axial Exploded, and 4x Distal Detail."""
    p1, p2, p3, p4, p5, p6 = build_all_parts()

    # View 1 (X = -58): 1:1 Assembled
    v_assy = bd.Pos(-58.0, 0.0, 0.0) * bd.Compound(
        children=[p1, p2, p3, p4, p5, p6],
        label="view1_1x_assembled",
    )

    # View 2 (X = -18): 1:1 Full Longitudinal Cutaway (Y < 0 removed)
    v_cut = bd.Pos(-18.0, 0.0, 0.0) * bd.Compound(
        children=[_cut_y_neg(p) for p in (p1, p2, p3, p4, p5, p6)],
        label="view2_1x_cutaway",
    )

    # View 3 (X = +22): 1:1 Axial Exploded View
    v_exp = bd.Pos(22.0, 0.0, 0.0) * bd.Compound(
        children=[
            bd.Pos(0.0, 0.0, -18.0) * p1,
            bd.Pos(0.0, 0.0, -4.0) * p2,
            bd.Pos(0.0, 0.0, 12.0) * p3,
            bd.Pos(10.0, 0.0, 12.0) * p4,
            bd.Pos(0.0, 0.0, 26.0) * p5,
            bd.Pos(0.0, 0.0, 42.0) * p6,
        ],
        label="view3_1x_exploded",
    )

    # View 4 (X = +62): 4x Magnified Distal Micro-Mixing Cutaway + Exploded
    keep_distal = bd.Pos(0.0, 0.0, 70.0) * bd.Box(
        10.0,
        10.0,
        18.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    z0_4x = 70.0 * 4.0

    def _scale_4x(shp: bd.Shape, z_target: float, cut: bool = True) -> bd.Shape:
        s = _cut_y_neg(shp) if cut else shp
        scaled = bd.Pos(0.0, 0.0, -z0_4x) * bd.scale(s, 4.0)
        bb = scaled.bounding_box()
        out = bd.Pos(0.0, 0.0, z_target - bb.min.Z) * scaled
        out.label = f"{shp.label}_4x"
        out.color = shp.color
        return out

    s_4x = _scale_4x(p3 & keep_distal, 0.0, cut=False)
    w_4x = _scale_4x(p4 & keep_distal, 0.0, cut=False)
    i_4x = _scale_4x(p5, 44.0, cut=False)
    c_4x = _scale_4x(p6, 68.0, cut=True)
    v_4x = bd.Pos(62.0, 0.0, 0.0) * bd.Compound(
        children=[s_4x, w_4x, i_4x, c_4x],
        label="view4_4x_distal_exploded",
    )

    return bd.Compound(
        children=[v_assy, v_cut, v_exp, v_4x],
        label="coseal_mixer_head_showcase",
    )


def export_individual_part_steps() -> list[Path]:
    """Write 6 standalone 1:1 STEP + STL files centered at XY=(0,0), min.Z=0."""
    step_dir = ROOT / "STEP"
    stl_dir = ROOT / "STL"
    step_dir.mkdir(parents=True, exist_ok=True)
    stl_dir.mkdir(parents=True, exist_ok=True)

    stems = [
        "coseal_mh_part1_proximal_hub",
        "coseal_mh_part2_distal_hub",
        "coseal_mh_part3_4lumen_cannula",
        "coseal_mh_part4_shaping_wire",
        "coseal_mh_part5_triangular_insert",
        "coseal_mh_part6_tip_cap",
    ]
    written: list[Path] = []
    for stem, shp in zip(stems, build_all_parts()):
        centered = _center_xy_z0(shp, stem, shp.color)
        assy = bd.Compound(children=[centered], label=stem)
        step_path = step_dir / f"{stem}.step"
        stl_path = stl_dir / f"{stem}.stl"
        bd.export_step(assy, str(step_path))
        bd.export_stl(centered, str(stl_path), tolerance=0.005, angular_tolerance=0.1)
        written.append(step_path)
    return written


if __name__ == "__main__":
    export_individual_part_steps()
    coseal_mixer_head_assy()
    coseal_mixer_head_showcase()
    print("Built COSEAL mixing head assembly, showcase, and 6 individual STEP/STL parts.")
