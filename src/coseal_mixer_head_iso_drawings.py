"""7-Sheet ISO A3 Third-Angle Engineering Drawings derived directly from COSEAL Mixing Head STEP models."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadgen
from cadgen.eng_drawing import Sheet, eng_drawing

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
import coseal_mixer_specs as S  # noqa: E402

_STEP = _HERE / ".." / "STEP"
_REVS = [
    ("A", "2026-12-15", "REVERSE-ENGINEERED FROM PHYSICAL SAMPLE & US8672237B2/US9125633B2"),
]


@eng_drawing(out="../PDF/coseal_mixer_head_iso_drawings.pdf")
def coseal_mixer_head_iso_drawings():
    # ==========================================================================
    # SHEET 1: FULL 6-PART MIXING HEAD ASSEMBLY
    # ==========================================================================
    assy = cadgen.read_step(_STEP / "coseal_mixer_head_assy.step")
    s1 = Sheet(
        "A3",
        scale=1.1,
        title="COSEAL STANDARD MALLEABLE MIXING HEAD - 6-PART ASSEMBLY (0707000909)",
        part_number="CSL-MH-ASSY",
        material="PC (PURPLE/CLEAR) / PELLETHANE TPU / 304 SS",
        revision="A",
        author="ANTIGRAVITY CAD",
        general_tolerance="ISO 2768-m",
        revisions=_REVS,
        notes=[
            "CALIPER REF: 35.53 W x 10.78 D | CANNULA OD 3.98 | TIP CAP 15.64 x 5.86.",
            "PATENT REF: US 8,672,237 B2 & US 9,125,633 B2 (6 ISOLATED PARTS).",
            "DUAL FLUID PATHS ISOLATED UNTIL DISTAL 3-FEEDER SWIRL SPINNER.",
        ],
    )
    top1, front1, right1 = s1.three_views(assy, gap=32, iso=False)
    _iso1 = s1.view(assy, "iso", at=(335, 165), scale=1.0, label="ISOMETRIC (1:1)")
    top1.dim((-S.HUB_TOTAL_WIDTH_X / 2, 0.0, 1.4), (S.HUB_TOTAL_WIDTH_X / 2, 0.0, 1.4), orientation="h", tol=0.05)
    top1.dim((0.0, -S.HUB_FLANGE_DEPTH_Y / 2, 1.4), (0.0, S.HUB_FLANGE_DEPTH_Y / 2, 1.4), orientation="v", tol=0.05)
    front1.dim((-S.HUB_TOTAL_WIDTH_X / 2, 0.0, S.ASSY_TOTAL_Z0), (-S.TIP_CAP_TOP_OD / 2, 0.0, S.ASSY_TOTAL_Z1), orientation="v")
    front1.dim((S.HUB_TOTAL_WIDTH_X / 2, 0.0, 0.0), (S.TIP_CAP_TOP_OD / 2, 0.0, S.FLANGE_TO_TIP_LEN), orientation="v")
    right1.dim((0.0, S.TIP_CAP_MAX_R, S.TIP_CAP_Z0), (0.0, S.TIP_CAP_TOP_OD / 2, S.TIP_CAP_Z1), orientation="v", tol=0.05)
    right1.dim((0.0, S.COLLAR_TIP_OD / 2, S.COLLAR_Z1), (0.0, S.TIP_CAP_MAX_R, S.TIP_CAP_Z0), orientation="v")

    # ==========================================================================
    # SHEET 2: PART 1 — PROXIMAL LUER HUB (320)
    # ==========================================================================
    p1 = cadgen.read_step(_STEP / "coseal_mh_part1_proximal_hub.step")
    p1_bb = p1.bounding_box()
    p1_z_flange = -S.ASSY_TOTAL_Z0  # Z=0 of flange sits at +15.60 in centered STEP
    s2 = Sheet(
        "A3",
        scale=3.0,
        title="PART 1 - PROXIMAL PURPLE LUER HUB WITH ECCENTRIC BLADE (320)",
        part_number="CSL-MH-001",
        material="TRANSLUCENT PURPLE PC (MEDICAL GRADE)",
        revision="A",
        author="ANTIGRAVITY CAD",
        general_tolerance="ISO 2768-m",
        revisions=_REVS,
        notes=[
            "FEMALE LUER SOCKETS PER ISO 80369-7 (6% TAPER, PITCH 20.36 MM).",
            "ECCENTRIC KEYING BLADE (325) AT X = +4.60 MM PREVENTS 180-DEG MISFIT.",
            "ULTRASONIC WELD RIDGE ON DISTAL FACE MATES TO PART 2 (322).",
        ],
    )
    top2, front2, right2, _iso2 = s2.three_views(p1, gap=28, iso=True)
    top2.dim((-S.HUB_TOTAL_WIDTH_X / 2, 0.0, p1_z_flange + 1.4), (S.HUB_TOTAL_WIDTH_X / 2, 0.0, p1_z_flange + 1.4), orientation="h", tol=0.05)
    top2.dim((-S.LUER_X, 0.0, p1_z_flange), (S.LUER_X, 0.0, p1_z_flange), orientation="h")
    top2.dim((0.0, -S.HUB_FLANGE_DEPTH_Y / 2, p1_z_flange), (0.0, S.HUB_FLANGE_DEPTH_Y / 2, p1_z_flange), orientation="v", tol=0.05)
    front2.dim((-S.HUB_TOTAL_WIDTH_X / 2, 0.0, p1_bb.min.Z), (0.0, 0.0, p1_bb.max.Z), orientation="v")
    front2.dim((-S.LUER_X, 0.0, p1_z_flange - S.LUER_PROTRUSION), (-S.LUER_X, 0.0, p1_z_flange), orientation="v", offset=-12)
    front2.dim((0.0, 0.0, p1_bb.min.Z), (S.BLADE_X, 0.0, p1_bb.min.Z + 0.5), orientation="h", offset=-10)

    # ==========================================================================
    # SHEET 3: PART 2 — DISTAL HUB & FLUTED COLLAR (322)
    # ==========================================================================
    p2 = cadgen.read_step(_STEP / "coseal_mh_part2_distal_hub.step")
    p2_bb = p2.bounding_box()
    s3 = Sheet(
        "A3",
        scale=3.2,
        title="PART 2 - DISTAL HUB, CONVERGING GROOVES & FLUTED COLLAR (322)",
        part_number="CSL-MH-002",
        material="TRANSLUCENT PURPLE PC (MEDICAL GRADE)",
        revision="A",
        author="ANTIGRAVITY CAD",
        general_tolerance="ISO 2768-m",
        revisions=_REVS,
        notes=[
            "OPEN CONVERGING GROOVES 146/148 (WIDTH 1.27 MM) ON PROXIMAL FACE.",
            "12-FLUTE CANNULA COLLAR (OD 5.85 MM) WITH 4.04 MM SOCKET BORE.",
            "INTERNAL WEBBING 160 (0.36 x 2.60 MM) KEYS 4-LUMEN CANNULA.",
        ],
    )
    top3, front3, right3, _iso3 = s3.three_views(p2, gap=28, iso=True)
    top3.dim((-S.HUB_STADIUM_LEN_X / 2, 0.0, 1.0), (S.HUB_STADIUM_LEN_X / 2, 0.0, 1.0), orientation="h")
    top3.dim((0.0, -S.HUB_FLANGE_DEPTH_Y / 2, 1.0), (0.0, S.HUB_FLANGE_DEPTH_Y / 2, 1.0), orientation="v", tol=0.05)
    top3.diameter((0.0, 0.0, p2_bb.max.Z), S.COLLAR_FLUTE_OD / 2.0, angle=45)
    front3.dim((-S.HUB_STADIUM_LEN_X / 2, 0.0, p2_bb.min.Z), (0.0, 0.0, p2_bb.max.Z), orientation="v")
    front3.dim((-S.COLLAR_FLUTE_OD / 2, 0.0, p2_bb.max.Z - 2.0), (S.COLLAR_FLUTE_OD / 2, 0.0, p2_bb.max.Z - 2.0), orientation="h")

    # ==========================================================================
    # SHEET 4: PART 3 — 4-LUMEN MALLEABLE TPU CANNULA (116)
    # ==========================================================================
    p3 = cadgen.read_step(_STEP / "coseal_mh_part3_4lumen_cannula.step")
    p3_bb = p3.bounding_box()
    s4 = Sheet(
        "A3",
        scale=1.8,
        title="PART 3 - 4-LUMEN MALLEABLE PELLETHANE TPU CANNULA (116)",
        part_number="CSL-MH-003",
        material="CLEAR PELLETHANE TPU (80A-90A)",
        revision="A",
        author="ANTIGRAVITY CAD",
        general_tolerance="ISO 2768-m",
        revisions=_REVS,
        notes=[
            "CALIPER OD: 3.98 +-0.05 MM | TOTAL EXTRUDED LENGTH: 72.96 MM.",
            "QUADRANT LUMENS: 2x FLUID Ø1.17, 1x WIRE Ø0.80, 1x VACANT Ø1.00.",
            "PROXIMAL SLOT 158 (0.42 x 2.51), DISTAL SLOT 170 & LATERAL NOTCHES.",
        ],
    )
    top4, front4, right4 = s4.three_views(p3, gap=30, iso=False)
    front4.dim((-S.CANNULA_R, 0.0, p3_bb.min.Z), (S.CANNULA_R, 0.0, p3_bb.max.Z), orientation="v")
    front4.dim((-S.CANNULA_R, 0.0, p3_bb.min.Z), (S.CANNULA_R, 0.0, p3_bb.min.Z), orientation="h")
    # Large 12:1 detail view of the 4-lumen cross-section
    detail4 = s4.view(p3, "top", at=(295, 195), scale=12.0, label="4-LUMEN CROSS-SECTION (12:1)")
    detail4.diameter((0.0, 0.0, p3_bb.max.Z), S.CANNULA_R, angle=35)
    detail4.hole((S.FLUID_LUMEN_X, 0.0, p3_bb.max.Z), S.FLUID_LUMEN_DIA, thru=True, count=2, angle=20, label="FLUID")
    detail4.hole((0.0, S.WIRE_LUMEN_Y, p3_bb.max.Z), S.WIRE_LUMEN_DIA, thru=True, angle=65, label="WIRE")
    detail4.hole((0.0, S.VACANT_LUMEN_Y, p3_bb.max.Z), S.VACANT_LUMEN_DIA, thru=True, angle=-65, label="VACANT")

    # ==========================================================================
    # SHEET 5: PART 4 — ANNEALED SHAPING WIRE (164)
    # ==========================================================================
    p4 = cadgen.read_step(_STEP / "coseal_mh_part4_shaping_wire.step")
    p4_bb = p4.bounding_box()
    s5 = Sheet(
        "A3",
        scale=1.8,
        title="PART 4 - SINGLE ANNEALED METAL SHAPING WIRE (164)",
        part_number="CSL-MH-004",
        material="ANNEALED 304/316L STAINLESS STEEL WIRE",
        revision="A",
        author="ANTIGRAVITY CAD",
        general_tolerance="ISO 2768-m",
        revisions=_REVS,
        notes=[
            "DIAMETER Ø0.74 +-0.02 MM (0.03 MM RADIAL CLEARANCE IN Ø0.80 LUMEN).",
            "LENGTH 68.00 MM CLEAR OF PROXIMAL WEBBING 160 & DISTAL POST 136.",
        ],
    )
    _top5, front5, _right5 = s5.three_views(p4, gap=30, iso=False)
    front5.dim((-S.WIRE_DIA / 2, 0.0, p4_bb.min.Z), (S.WIRE_DIA / 2, 0.0, p4_bb.max.Z), orientation="v")
    detail5 = s5.view(p4, "top", at=(315, 195), scale=20.0, label="WIRE SECTION (20:1)")
    detail5.diameter((0.0, 0.0, p4_bb.max.Z), S.WIRE_DIA / 2.0, angle=45)

    # ==========================================================================
    # SHEET 6: PART 5 — TRIANGULAR TIP INSERT (128)
    # ==========================================================================
    p5 = cadgen.read_step(_STEP / "coseal_mh_part5_triangular_insert.step")
    p5_bb = p5.bounding_box()
    p5_cy = 0.5 * (
        (S.INSERT_CORNER_R_C * math.sin(math.radians(30)) + S.INSERT_CORNER_FILLET)
        + (-S.INSERT_CORNER_R_C - S.INSERT_CORNER_FILLET)
    )
    # Retrieve exact post XY offsets in centered Part 5 coordinates
    p5_wire_y = S.WIRE_LUMEN_Y - p5_cy
    p5_vac_y = S.VACANT_LUMEN_Y - p5_cy
    s6 = Sheet(
        "A3",
        scale=11.0,
        title="PART 5 - TRANSLUCENT PURPLE TRIANGULAR TIP INSERT (128)",
        part_number="CSL-MH-005",
        material="TRANSLUCENT PURPLE PC (MEDICAL GRADE)",
        revision="A",
        author="ANTIGRAVITY CAD",
        general_tolerance="ISO 2768-m",
        revisions=_REVS,
        notes=[
            "ROUNDED TRIANGULAR PRISM (Ø4.00 MM ENVELOPE, 3.80 MM BODY LENGTH).",
            "ASYMMETRIC POSTS: Ø0.72 (WIRE) / Ø0.92 (VACANT) + WEBBING 168.",
            "3x BLIND GUIDE HOLES Ø0.50 x 0.74 MM AT R=1.05 MM (30/150/270 DEG).",
        ],
    )
    top6, front6, right6, _iso6 = s6.three_views(p5, gap=28, iso=True)
    top6.dim((p5_bb.min.X, 0.0, p5_bb.max.Z), (p5_bb.max.X, 0.0, p5_bb.max.Z), orientation="h")
    top6.dim((0.0, p5_bb.min.Y, p5_bb.max.Z), (0.0, p5_bb.max.Y, p5_bb.max.Z), orientation="v")
    # Callout 1 blind guide hole at 30 deg
    gh_x = S.GUIDE_HOLE_R * math.cos(math.radians(30))
    gh_y = S.GUIDE_HOLE_R * math.sin(math.radians(30)) - p5_cy
    top6.hole((gh_x, gh_y, p5_bb.max.Z), S.GUIDE_HOLE_DIA, depth=0.74, count=3, angle=30)
    front6.dim((p5_bb.min.X, 0.0, p5_bb.min.Z), (p5_bb.max.X, 0.0, p5_bb.max.Z), orientation="v")
    front6.dim((0.0, 0.0, S.INSERT_Z0 - S.POST_Z0), (p5_bb.max.X, 0.0, p5_bb.max.Z), orientation="v")
    right6.dim((0.0, p5_vac_y, 0.0), (0.0, p5_wire_y, 0.0), orientation="h", offset=-12)

    # ==========================================================================
    # SHEET 7: PART 6 — CLEAR DISTAL TIP CAP (142)
    # ==========================================================================
    p6 = cadgen.read_step(_STEP / "coseal_mh_part6_tip_cap.step")
    p6_bb = p6.bounding_box()
    s7 = Sheet(
        "A3",
        scale=6.5,
        title="PART 6 - CLEAR DISTAL ATOMIZING TIP CAP (142)",
        part_number="CSL-MH-006",
        material="CLEAR MEDICAL GRADE POLYCARBONATE (PC)",
        revision="A",
        author="ANTIGRAVITY CAD",
        general_tolerance="ISO 2768-m",
        revisions=_REVS,
        notes=[
            "CALIPER REF: LENGTH 15.64 +-0.05 MM | FLUTED GRIP OD 5.86 +-0.05 MM.",
            "INTERNAL BORE Ø4.04 MM | SPINNER Ø1.30 MM | 3x TANGENTIAL FEEDERS.",
            "3x GUIDE PINS Ø0.44 MM | ATOMIZING NIPPLE 145 WITH Ø0.46 MM ORIFICE.",
        ],
    )
    top7, front7, right7, _iso7 = s7.three_views(p6, gap=28, iso=True)
    top7.diameter((0.0, 0.0, 2.0), S.TIP_CAP_MAX_R, angle=35)
    top7.hole((0.0, 0.0, p6_bb.max.Z), S.ORIFICE_DIA, depth=0.53, angle=-45, label="ORIFICE")
    front7.dim((-S.TIP_CAP_MAX_R, 0.0, 0.0), (-S.NIPPLE_TOP_DIA / 2, 0.0, p6_bb.max.Z), orientation="v", tol=0.05)
    front7.dim((-S.TIP_CAP_MAX_R, 0.0, 0.0), (S.TIP_CAP_MAX_R, 0.0, 0.0), orientation="h", offset=-10, tol=0.05)
    front7.dim((-S.TIP_CAP_NOSE_OD / 2, 0.0, S.TIP_CAP_NOSE_Z1 - S.TIP_CAP_Z0 - 1.0), (S.TIP_CAP_NOSE_OD / 2, 0.0, S.TIP_CAP_NOSE_Z1 - S.TIP_CAP_Z0 - 1.0), orientation="h")
    right7.dim((0.0, -S.TIP_CAP_TOP_OD / 2, p6_bb.max.Z), (0.0, S.TIP_CAP_TOP_OD / 2, p6_bb.max.Z), orientation="h", offset=10)

    return [s1, s2, s3, s4, s5, s6, s7]


if __name__ == "__main__":
    coseal_mixer_head_iso_drawings()
