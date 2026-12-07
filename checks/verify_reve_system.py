"""Deterministic verification for Rev. E (BD 5 mL Dual-Stage Snap-Latch System):
- All standalone & assembly STEP files valid (`is_valid=True`)
- Pairwise 3D overlap on Stage 2 Reconstitution Assembly (`0.000000 mm^3`)
- Pairwise 3D overlap on Stage 3 Dispense Assembly (`0.000000 mm^3`)
- Mechanical Poka-Yoke Keying Proof: `0°` overlap == `0.000000 mm^3` vs `180°` reversed insertion hard collision (`> 5.0 mm^3`)
- Part E4 Y-manifold internal lumen containment across Z slices (`closed_lumen_holes == 2`)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from cadgen import build123d as bd
from cadgen import read_step

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from reve_dual_stage_system import (  # noqa: E402
    REVE_HEAD_Z0,
    build_reve_stage2_reconstitution,
    build_reve_stage3_dispense,
)
from reve_powder_transfer_head import SLEEVE_OD as E3_SLEEVE_OD, build_reve_powder_transfer_head  # noqa: E402
from reve_snap_cradle import build_reve_snap_cradle  # noqa: E402
from reve_snap_vortex_head import (  # noqa: E402
    LUMEN_A_XY,
    LUMEN_B_XY,
    SLEEVE_OD as E4_SLEEVE_OD,
    build_reve_snap_vortex_head,
)


def _collect_solids(shape) -> list:
    if hasattr(shape, "solids"):
        s = list(shape.solids())
        if s:
            return s
    return [shape]


def _flatten_leaves(comp) -> list[tuple[str, object]]:
    out = []
    for child in comp.children:
        if hasattr(child, "children") and child.children:
            out.extend(_flatten_leaves(child))
        else:
            out.append((child.label or "solid", child))
    return out


def _check_pairwise(comp, title: str, failures: list[str]) -> None:
    leaves = _flatten_leaves(comp)
    max_ov = 0.0
    for i in range(len(leaves)):
        for j in range(i + 1, len(leaves)):
            n1, s1 = leaves[i]
            n2, s2 = leaves[j]
            inter = s1 & s2
            vol = inter.volume if inter is not None else 0.0
            if vol > max_ov:
                max_ov = vol
            if vol > 1e-4:
                print(f"  OVERLAP {title} {n1} <-> {n2}: {vol:.6f} mm^3")
                failures.append(f"{title} overlap {n1} <-> {n2}: {vol:.6f} mm^3")
    print(f"  {title}: checked {len(leaves)} solids ({len(leaves)*(len(leaves)-1)//2} pairs), max overlap = {max_ov:.6f} mm^3")


def main() -> int:
    failures: list[str] = []

    print("=== 1. REV. E STEP FILES VALIDATION ===")
    steps = [
        ("STEP/reve_snap_cradle.step", None),
        ("STEP/reve_plunger_bridge.step", None),
        ("STEP/reve_powder_transfer_head.step", 23.00),
        ("STEP/reve_snap_vortex_head.step", 48.20),
        ("STEP/vortex_part4_nozzle_cap.step", 7.15),
        ("STEP/reve_stage2_reconstitution.step", None),
        ("STEP/reve_stage3_dispense.step", None),
        ("STEP/reve_complete_system_overview.step", None),
    ]
    for rel, exp_z in steps:
        p = ROOT / rel
        if not p.exists():
            failures.append(f"Missing {rel}")
            continue
        shp = read_step(str(p))
        sols = _collect_solids(shp)
        ok = bool(sols) and all(s.is_valid for s in sols)
        bb = shp.bounding_box()
        print(
            f"  [OK={ok}] {rel:40s} | solids={len(sols):2d} | size=({bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f})"
        )
        if not ok:
            failures.append(f"Invalid solids in {rel}")
        if exp_z is not None and abs(bb.size.Z - exp_z) > 0.05:
            failures.append(f"{rel} height Z={bb.size.Z:.2f} != {exp_z:.2f}")

    print("\n=== 2. STAGE 2 & STAGE 3 PAIRWISE INTERFERENCE ===")
    _check_pairwise(build_reve_stage2_reconstitution(), "Stage2_Reconstitution", failures)
    _check_pairwise(build_reve_stage3_dispense(), "Stage3_Dispense", failures)

    print("\n=== 3. POKA-YOKE 180-DEG ANTI-REVERSAL PROOF ===")
    cradle = build_reve_snap_cradle()
    for name, head in (
        ("E3 Powder Transfer Head", build_reve_powder_transfer_head()),
        ("E4 Snap Vortex Head", build_reve_snap_vortex_head()),
    ):
        ok_fit = cradle & (bd.Pos(0, 0, REVE_HEAD_Z0) * head)
        ok_vol = ok_fit.volume if ok_fit is not None else 0.0
        rev_fit = cradle & (bd.Pos(0, 0, REVE_HEAD_Z0) * bd.Rot(0, 0, 180.0) * head)
        rev_vol = rev_fit.volume if rev_fit is not None else 0.0
        print(f"  {name:26s}: 0-deg overlap = {ok_vol:.6f} mm^3 | 180-deg reversed BLOCKING collision = {rev_vol:.3f} mm^3")
        if ok_vol > 1e-4:
            failures.append(f"{name} overlaps cradle at 0-deg: {ok_vol:.6f}")
        if rev_vol < 5.0:
            failures.append(f"{name} Poka-Yoke failed to collide at 180-deg: {rev_vol:.3f}")

    print("\n=== 4. PART E4 Y-MANIFOLD DUCT CONTAINMENT CHECK ===")
    e4 = build_reve_snap_vortex_head()
    for z_chk in (9.0, 12.0, 15.0, 18.0, 22.0, 45.0):
        plane = bd.Plane.XY.offset(z_chk)
        sec = e4.intersect(plane)
        faces = list(sec.faces()) if sec is not None and hasattr(sec, "faces") else list(sec) if sec else []
        area = sum(f.area for f in faces)
        holes = sum(len(f.inner_wires()) for f in faces)
        print(f"  Slice Z={z_chk:4.1f} mm: faces={len(faces)}, closed_lumen_holes={holes}, area={area:.2f} mm^2")
        if not faces or area <= 0 or holes < 2:
            failures.append(f"E4 slice Z={z_chk} broken or unsealed: faces={len(faces)}, holes={holes}")

    for name, (lx, ly), rad in (("Lumen A", LUMEN_A_XY, 0.45), ("Lumen B", LUMEN_B_XY, 0.35)):
        wall = 2.00 - (math.hypot(lx, ly) + rad)
        print(f"  {name} minimum shaft wall = {wall:.3f} mm")
        if wall < 0.35:
            failures.append(f"Thin wall {name}: {wall:.3f}")

    print("\n=== 5. ZERO-TWIST SLEEVE THREAD CLEARANCE CHECK (ISO 80369-7 COLLAR ID >= 6.73 mm) ===")
    for nm, od in (("Part E3", E3_SLEEVE_OD), ("Part E4", E4_SLEEVE_OD)):
        gap = 6.73 - od
        print(f"  {nm} threadless push-in sleeve OD = {od:.2f} mm -> diametral clearance to BD collar threads >= +{gap:.2f} mm")
        if od > 6.30:
            failures.append(f"{nm} sleeve OD {od:.2f} too wide to clear BD Luer-Lok collar threads")

    if failures:
        print("\nFAILURES:", failures)
        return 1
    print("\nALL REV. E VERIFICATIONS PASSED CLEANLY.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
