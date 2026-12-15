"""Deterministic geometry, caliper envelope, topology, and zero-interference check for COSEAL Mixing Head."""
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

from cadgen import read_scene, read_step
from cadgen.geometry import overlap_volume, topology_errors

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import coseal_mixer_specs as S  # noqa: E402


def assert_close(name: str, actual: float, expected: float, tol: float = 0.05) -> None:
    err = abs(actual - expected)
    status = "PASS" if err <= tol else "FAIL"
    print(f"  [{status}] {name:44s}: actual={actual:8.3f} mm, expected={expected:8.3f} mm (err={err:.4f})")
    if err > tol:
        raise AssertionError(f"{name}: {actual:.3f} != {expected:.3f} (tol {tol})")


def check_part(step_rel: str, expected_xyz: tuple[float | None, float | None, float | None]) -> None:
    path = ROOT / step_rel
    print(f"\n=== Checking {step_rel} ===")
    shape = read_step(path)
    solids = list(shape.solids())
    print(f"  Solids count: {len(solids)}")
    assert len(solids) >= 1, f"No solids in {step_rel}"

    for i, s in enumerate(solids):
        assert s.is_valid, f"Solid {i} in {step_rel} failed is_valid"
        assert s.volume > 0.0, f"Solid {i} in {step_rel} has non-positive volume {s.volume}"
        errs = topology_errors(s)
        assert len(errs) == 0, f"Topology errors in {step_rel} solid {i}: {errs}"

    bb = shape.bounding_box()
    spans = (bb.size.X, bb.size.Y, bb.size.Z)
    for axis, actual, exp in zip(("X-span", "Y-span", "Z-span"), spans, expected_xyz):
        if exp is not None:
            assert_close(f"{path.stem} {axis}", actual, exp)
        else:
            print(f"  [INFO] {path.stem} {axis:37s}: {actual:8.3f} mm")


def check_assembly_overlaps(step_rel: str, max_overlap_mm3: float = 1e-4) -> None:
    path = ROOT / step_rel
    scene = read_scene(path)
    bodies = []
    for leaf in scene.leaves():
        for solid in leaf.shape().solids():
            assert solid.is_valid, f"{leaf.label} solid invalid"
            assert solid.volume > 0.0, f"{leaf.label} solid non-positive volume"
            bodies.append((leaf.label or leaf.ref, solid))

    print(f"\n=== Pairwise Interference Check: {step_rel} ({len(bodies)} solids) ===")
    assert len(bodies) == 6, f"Expected 6 solids in assembly, got {len(bodies)}"

    failures = []
    tested = 0
    for (la, sa), (lb, sb) in combinations(bodies, 2):
        ba = sa.bounding_box(optimal=False)
        bb = sb.bounding_box(optimal=False)
        if (
            ba.max.X < bb.min.X or bb.max.X < ba.min.X
            or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y
            or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z
        ):
            tested += 1
            continue
        vol = overlap_volume(sa, sb)
        tested += 1
        print(f"  Pair ({la}, {lb}): overlap = {vol:.6f} mm^3")
        if vol > max_overlap_mm3:
            failures.append((la, lb, round(vol, 5)))
    print(f"  Tested pairs: {tested}/15, limit={max_overlap_mm3} mm^3, failures={failures}")
    if failures:
        raise AssertionError(f"Interference detected in {step_rel}: {failures}")


def main() -> None:
    # 1. Individual parts against Mitutoyo caliper & patent dimensions
    check_part("STEP/coseal_mh_part1_proximal_hub.step", (S.HUB_TOTAL_WIDTH_X, S.HUB_FLANGE_DEPTH_Y, S.BLADE_PROTRUSION + S.PROX_FLANGE_THK + 0.26))
    check_part("STEP/coseal_mh_part2_distal_hub.step", (S.HUB_STADIUM_LEN_X, S.HUB_FLANGE_DEPTH_Y, S.COLLAR_Z1 - S.DIST_FLANGE_Z0))
    check_part("STEP/coseal_mh_part3_4lumen_cannula.step", (S.CANNULA_OD, S.CANNULA_OD, S.CANNULA_TOTAL_LEN))
    check_part("STEP/coseal_mh_part4_shaping_wire.step", (S.WIRE_DIA, S.WIRE_DIA, S.WIRE_LEN))
    check_part("STEP/coseal_mh_part5_triangular_insert.step", (None, None, S.INSERT_Z1 - S.POST_Z0))
    check_part("STEP/coseal_mh_part6_tip_cap.step", (S.TIP_CAP_MAX_OD, S.TIP_CAP_MAX_OD, S.TIP_CAP_LEN))

    # Verify Part 5 fits inside Part 6 bore (<= 4.02 mm)
    p5 = read_step(ROOT / "STEP/coseal_mh_part5_triangular_insert.step")
    p5_bb = p5.bounding_box()
    assert p5_bb.size.X <= 4.02 and p5_bb.size.Y <= 4.02, f"Part 5 XY exceeds 4.02 mm: {p5_bb.size}"
    print(f"  [PASS] Part 5 envelope inside Ø4.04 cap bore  : {p5_bb.size.X:.3f} x {p5_bb.size.Y:.3f} mm <= 4.02 mm")

    # 2. Assembly envelope & 15-pair zero-interference check
    assy_shape = read_step(ROOT / "STEP/coseal_mixer_head_assy.step")
    abb = assy_shape.bounding_box()
    print("\n=== Checking Assembly Envelope ===")
    assert_close("Assembly width X (caliper IMG_3209)", abb.size.X, S.HUB_TOTAL_WIDTH_X)
    assert_close("Assembly depth Y (caliper IMG_3210)", abb.size.Y, S.HUB_FLANGE_DEPTH_Y)
    assert_close("Assembly total Z (blade to tip)", abb.size.Z, S.ASSY_TOTAL_LEN)
    assert_close("Flange Z=0 to distal tip Z", abb.max.Z, S.FLANGE_TO_TIP_LEN)

    check_assembly_overlaps("STEP/coseal_mixer_head_assy.step", max_overlap_mm3=1e-4)
    print("\nALL COSEAL MIXING HEAD CHECKS PASSED.")


if __name__ == "__main__":
    main()
