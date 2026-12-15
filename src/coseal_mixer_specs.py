"""Master Parametric Specifications for Baxter COSEAL Standard Malleable Mixing Head (0707000909).

Calibrated from:
1. Direct Mitutoyo digital caliper measurements (`IMG_3209` - `IMG_3213`):
   - `HUB_TOTAL_WIDTH_X = 35.53 mm` (across outer latching tabs `327`)
   - `HUB_FLANGE_DEPTH_Y = 10.78 mm` (stadium hub flange depth)
   - `CANNULA_OD = 3.98 mm` (4-lumen malleable TPU cannula `116`)
   - `TIP_CAP_LEN = 15.64 mm` (clear distal tip cap `142`)
   - `TIP_CAP_MAX_OD = 5.86 mm` (fluted grip skirt max OD)
2. Calibrated photographic proportions (`S__24076295`, `S__24076297`, `S__24125446` - `53`)
3. US 8,672,237 B2 & US 9,125,633 B2 internal micro-fluidics & ISO 80369-7 Luer taper specs.

Coordinate Datum:
- `Z = 0.00 mm`: Proximal flat face of the stadium hub flange (`+Z` toward distal nozzle tip)
- `X`: Along hub width (`±X` dual fluid channels)
- `Y`: Along hub depth (`+Y` wire lumen, `-Y` vacant poka-yoke lumen)
"""
from __future__ import annotations

# ==============================================================================
# 0. Direct Mitutoyo Caliper Measurements (mm)
# ==============================================================================
HUB_TOTAL_WIDTH_X = 35.53
HUB_FLANGE_DEPTH_Y = 10.78
HUB_END_R = HUB_FLANGE_DEPTH_Y / 2.0  # 5.39 mm
CANNULA_OD = 3.98
CANNULA_R = CANNULA_OD / 2.0  # 1.99 mm
TIP_CAP_LEN = 15.64
TIP_CAP_MAX_OD = 5.86
TIP_CAP_MAX_R = TIP_CAP_MAX_OD / 2.0  # 2.93 mm

# ==============================================================================
# 1. Part 1 — Proximal Purple Luer Hub (`320`, US 8,672,237 FIGS. 33-34)
# ==============================================================================
HUB_STADIUM_LEN_X = 31.20
HUB_END_CENTER_X = (HUB_STADIUM_LEN_X - HUB_FLANGE_DEPTH_Y) / 2.0  # 10.21 mm
PROX_FLANGE_THK = 2.40  # Z = 0.00 .. 2.40

TAB_PROTRUSION = (HUB_TOTAL_WIDTH_X - HUB_STADIUM_LEN_X) / 2.0  # 2.165 mm each side
TAB_WIDTH_Y = 4.40
TAB_Z0 = 0.40
TAB_Z1 = PROX_FLANGE_THK  # 2.40

LUER_PITCH_X = 20.36  # X = ±10.18 mm
LUER_X = LUER_PITCH_X / 2.0  # 10.18 mm
LUER_PROTRUSION = 7.60  # Z = -7.60 .. 0.00
LUER_OD_BASE = 6.25
LUER_OD_RIM = 5.90
LUER_ID_RIM = 4.31
LUER_ID_BASE = 3.854  # ISO 80369-7 6% female luer taper over 7.60 mm
LUER_PASS_DIA = 1.27  # 0.05" pass-through bore (Z = 0.00 .. 2.40)

BLADE_X = 4.60  # Eccentric flat keying blade `325`
BLADE_PROTRUSION = 15.60  # Z = -15.60 .. 0.00
BLADE_THK_BASE = 1.60
BLADE_THK_TIP = 1.20
BLADE_Y_BASE = 4.40
BLADE_Y_TIP = 3.60
BLADE_TIP_R = 0.60

# Ultrasonic weld ridge (sits in mating pocket with radial/axial clearance)
WELD_RIDGE_H = 0.30
WELD_RIDGE_W = 0.50

# ==============================================================================
# 2. Part 2 — Distal Hub & Fluted Cannula Collar (`322`, FIGS. 35-39)
# ==============================================================================
ASSEMBLY_CLEARANCE_Z = 0.02
DIST_FLANGE_Z0 = PROX_FLANGE_THK + ASSEMBLY_CLEARANCE_Z  # 2.42 mm
DIST_FLANGE_Z1 = 5.00  # Total hub flange stack = 5.00 mm

GROOVE_Z0 = DIST_FLANGE_Z0  # 2.42 mm
GROOVE_Z1 = 3.72  # Depth 1.30 mm
GROOVE_WIDTH = 1.27  # 0.05" open converging grooves `146, 148`
CENTRAL_RIB_W = 1.00  # Dividing rib `163`

FLUID_LUMEN_X = 1.12
FLUID_LUMEN_DIA = 1.17  # 0.046" (US 8,672,237)
VERT_PORT_Z0 = 3.60
VERT_PORT_Z1 = 6.50  # Arched ports `321, 323` up to cannula seat

COLLAR_Z0 = DIST_FLANGE_Z1  # 5.00 mm
COLLAR_FLUTE_Z1 = 15.00
COLLAR_Z1 = 16.50  # 11.50 mm protrusion from distal flange
COLLAR_BASE_OD = 5.55
COLLAR_FLUTE_OD = 5.85
COLLAR_TIP_OD = 4.50
COLLAR_NUM_FLUTES = 12

SOCKET_ID = 4.04  # 0.03 mm radial clearance over 3.98 mm cannula
SOCKET_Z0 = 6.50
SOCKET_Z1 = 16.55

WEBBING_160_W_X = 0.36
WEBBING_160_L_Y = 2.60
WEBBING_160_Z0 = 6.50
WEBBING_160_Z1 = 8.95

# ==============================================================================
# 3. Part 3 — 4-Lumen Malleable Pellethane TPU Cannula (`116`, FIGS. 4, 16)
# ==============================================================================
CANNULA_Z0 = 6.54  # 0.04 mm clearance above socket floor Z=6.50
CANNULA_Z1 = 79.50
CANNULA_TOTAL_LEN = CANNULA_Z1 - CANNULA_Z0  # 72.96 mm

WIRE_LUMEN_Y = 1.12
WIRE_LUMEN_DIA = 0.80  # ~0.031"
VACANT_LUMEN_Y = -1.08
VACANT_LUMEN_DIA = 1.00  # 0.039" (0.030"-0.050" patent spec, poka-yoke asymmetric)

PROX_SLOT_W_X = 0.42
PROX_SLOT_L_Y = 4.10
PROX_SLOT_Z0 = CANNULA_Z0  # 6.54 mm
PROX_SLOT_Z1 = 9.05  # Clears webbing 160 (Z=8.95)

DIST_SLOT_W_X = 0.42
DIST_SLOT_L_Y = 2.40
DIST_SLOT_Z0 = 78.25
DIST_SLOT_Z1 = CANNULA_Z1  # 79.50 mm

DIST_NOTCH_X = 1.70
DIST_NOTCH_W_X = 1.00
DIST_NOTCH_W_Y = 1.30
DIST_NOTCH_Z0 = 77.20
DIST_NOTCH_Z1 = 79.55

# ==============================================================================
# 4. Part 4 — Single Annealed Metal Shaping Wire (`164`)
# ==============================================================================
WIRE_DIA = 0.74  # 0.03 mm radial clearance inside 0.80 mm lumen
WIRE_Z0 = 9.20
WIRE_Z1 = 77.20
WIRE_LEN = WIRE_Z1 - WIRE_Z0  # 68.00 mm

# ==============================================================================
# 5. Part 5 — Translucent Purple Triangular Tip Insert (`128`, FIGS. 9-15A)
# ==============================================================================
INSERT_Z0 = 79.54  # 0.04 mm axial clearance above cannula end Z=79.50
INSERT_Z1 = 83.34
INSERT_BODY_LEN = INSERT_Z1 - INSERT_Z0  # 3.80 mm

INSERT_CORNER_R_C = 1.72  # Vertex circle centers at 30, 150, 270 deg
INSERT_CORNER_FILLET = 0.28  # 1.72 + 0.28 = 2.00 mm (OD 4.00 mm -> 0.02 mm radial clearance)
INSERT_VERTEX_ANGLES_DEG = (30.0, 150.0, 270.0)

POST_Z0 = 77.45
POST_Z1 = 79.56
POST_WIRE_DIA = 0.72  # Upper post `136` at (0, +1.12)
POST_VACANT_DIA = 0.92  # Lower post `138` at (0, -1.08)

WEBBING_168_W_X = 0.36
WEBBING_168_L_Y = 2.20
WEBBING_168_Z0 = 78.35
WEBBING_168_Z1 = 79.56

RELIEF_Z0 = 79.50
RELIEF_Z1 = 80.50

GUIDE_HOLE_DIA = 0.50  # `188, 190, 192`
GUIDE_HOLE_R = 1.05
GUIDE_HOLE_Z0 = 82.60
GUIDE_HOLE_Z1 = 83.36
GUIDE_ANGLES_DEG = (30.0, 150.0, 270.0)

# ==============================================================================
# 6. Part 6 — Clear Distal Tip Cap (`142`, FIGS. 10-13)
# ==============================================================================
TIP_CAP_Z0 = 71.00
TIP_CAP_Z1 = TIP_CAP_Z0 + TIP_CAP_LEN  # 86.64 mm (exact caliper 15.64 mm)
EXPOSED_SHAFT_LEN = TIP_CAP_Z0 - COLLAR_Z1  # 54.50 mm

TIP_CAP_SKIRT_Z1 = 80.50
TIP_CAP_BEVEL_Z1 = 81.10
TIP_CAP_NOSE_Z1 = 85.50
TIP_CAP_SKIRT_BASE_OD = 5.56
TIP_CAP_NOSE_OD = 5.40
TIP_CAP_TOP_OD = 4.00
TIP_CAP_NUM_FLUTES = 12

TIP_CAP_BORE_ID = 4.04  # 0.02 mm radial clearance over insert & cannula
TIP_CAP_BORE_Z0 = 70.98
TIP_CAP_BORE_Z1 = 83.40

DISH_DIA = 2.60
DISH_FLOOR_Z = 86.14
NIPPLE_BASE_DIA = 1.25
NIPPLE_TOP_DIA = 1.05
NIPPLE_Z1 = TIP_CAP_Z1  # 86.64 mm

SPINNER_DIA = 1.30  # `180`
SPINNER_Z0 = 83.38
SPINNER_Z1 = 83.92

FEEDER_ANGLES_DEG = (0.0, 120.0, 240.0)  # Arcuate channel zones (90, 210, 330 deg)
FEEDER_OUTER_W = 0.68
FEEDER_INNER_W = 0.26

GUIDE_PIN_DIA = 0.44  # `182, 184, 186` (0.03 mm radial clearance in 0.50 mm holes)
GUIDE_PIN_Z0 = 82.70
GUIDE_PIN_Z1 = 83.42

THROAT_Z0 = 83.90
THROAT_Z1 = 86.13
ORIFICE_DIA = 0.46  # `144` (0.018")
ORIFICE_Z0 = 86.13
ORIFICE_Z1 = 86.66  # Passes cleanly through Z=86.64 end face

# ==============================================================================
# 7. Overall Assembly Envelope Summary
# ==============================================================================
ASSY_TOTAL_Z0 = -BLADE_PROTRUSION  # -15.60 mm
ASSY_TOTAL_Z1 = TIP_CAP_Z1  # 86.64 mm
ASSY_TOTAL_LEN = ASSY_TOTAL_Z1 - ASSY_TOTAL_Z0  # 102.24 mm
FLANGE_TO_TIP_LEN = TIP_CAP_Z1  # 86.64 mm
