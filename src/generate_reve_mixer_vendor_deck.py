"""Generate a concise, visual-first 8-slide vendor briefing deck for the Rev. E
Patent-Avoiding Zero-Twist Micro-Vortex Mixing Head (E4 + 2x Silicone Seals + E5):
- `PDF/RevE避開專利微旋流混合頭_加工廠說明簡報_RevA.pdf` (16:9 widescreen PDF)
- `PDF/RevE避開專利微旋流混合頭_加工廠說明簡報_RevA.pptx` (editable 16:9 PowerPoint)
"""
from __future__ import annotations

import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = ROOT / "tmp" / "reve_deck_assets"

_FONT_CANDIDATES = [
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    "/System/Library/Fonts/STHeiti Medium.ttc",
]
_FONT_NAME = "PingFang TC"
for _fp in _FONT_CANDIDATES:
    if Path(_fp).exists():
        font_manager.fontManager.addfont(_fp)
        _prop = font_manager.FontProperties(fname=_fp)
        _FONT_NAME = _prop.get_name()
        plt.rcParams["font.family"] = _FONT_NAME
        break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["pdf.fonttype"] = 42

# 16:9 Widescreen coordinate system (mm-like units: 338.67 x 190.50 = 13.333" x 7.5")
W, H = 338.67, 190.50


def _crop_auto(src: Path, dst: Path, pad: int = 16, thresh: int = 12) -> Path:
    if not src.exists():
        return dst
    im = Image.open(src).convert("RGB")
    arr = np.array(im)
    bg = arr[5, 5].astype(int)
    diff = np.abs(arr.astype(int) - bg).sum(axis=2)
    ys, xs = np.where(diff > thresh)
    if len(xs) > 20:
        x0, x1 = max(0, int(xs.min()) - pad), min(im.width, int(xs.max()) + pad)
        y0, y1 = max(0, int(ys.min()) - pad), min(im.height, int(ys.max()) + pad)
        im = im.crop((x0, y0, x1, y1))
    im.save(dst, quality=92)
    return dst


def _build_showcase_panel(assets: dict[str, Path]) -> Path:
    """Create a crisp 4-column horizontal panel (Assembled | Exploded | XZ Section | 3x Tip)."""
    out_path = ASSET_DIR / "reve_showcase.png"
    sec_full = Image.open(ASSET_DIR / "reve_sec_xz_hi.png").convert("RGB")
    # Crop upper half of XZ section: E4 + E5 + syringe tips (Z = 56 .. 113 mm)
    sec_upper_path = ASSET_DIR / "_tmp_sec_upper.png"
    sec_full.crop((955, 185, 1445, 905)).save(sec_upper_path, quality=95)

    panels = [
        ("1:1 組裝", assets["assy_iso"]),
        ("爆炸拆解", assets["assy_exploded"]),
        ("XZ 縱剖面", sec_upper_path),
        ("3× 末端微旋流", assets["e4_tip"]),
    ]

    fig = plt.figure(figsize=(8.2, 6.8), dpi=240)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 82)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 100, 82, facecolor="#FFFFFF", edgecolor="none"))

    col_w = 23.2
    gap = 1.6
    start_x = 1.2
    for idx, (lbl, pth) in enumerate(panels):
        bx = start_x + idx * (col_w + gap)
        by, bh = 8.5, 70.5
        ax.add_patch(FancyBboxPatch((bx, by), col_w, bh, boxstyle="round,pad=0.35",
                                    facecolor="#F8FAFC", edgecolor="#E2E8F0", lw=0.8, zorder=1))
        if pth.exists():
            im = Image.open(pth).convert("RGB")
            iw, ih = im.size
            pad = 1.0
            aw, ah = col_w - 2 * pad, bh - 2 * pad
            ia, ba = iw / float(ih), aw / float(ah)
            rw, rh = (aw, aw / ia) if ia > ba else (ah * ia, ah)
            ox, oy = bx + pad + 0.5 * (aw - rw), by + pad + 0.5 * (ah - rh)
            ax.imshow(im, extent=(ox, ox + rw, oy, oy + rh), zorder=2)
        ax.add_patch(FancyBboxPatch((bx + 2.0, 2.0), col_w - 4.0, 4.8, boxstyle="round,pad=0.2",
                                    facecolor="#E0F2FE", edgecolor="#7DD3FC", lw=0.6, zorder=3))
        ax.text(bx + col_w / 2.0, 4.4, lbl, fontsize=8.8, fontweight="bold",
                color="#0369A1", ha="center", va="center", zorder=4)

    fig.savefig(out_path, dpi=240)
    plt.close(fig)
    return out_path


def _build_prox_seal_annotated() -> Path:
    """Create zoomed proximal BD 5 mL + E4 Ø6.20 sleeve + silicone seal XZ callout diagram."""
    out_path = ASSET_DIR / "reve_prox_seal_annotated.png"
    im = Image.open(ASSET_DIR / "reve_sec_xz_hi.png").convert("RGB")
    # Crop around proximal Luer-Slip coupling (X=-18..+18 -> 945..1455, Z=52..77.5 -> 630..948)
    crop = im.crop((945, 628, 1455, 950))
    cw, ch = crop.size  # 510 x 322 px

    # Pixel coordinates inside this crop:
    # Global X=0 was 1200 -> local x_center = 1200 - 945 = 255 px (~12.28 px/mm)
    # Global Z=111.65 was 214 -> Z=63.85 (seal mid) was y=801 -> local y = 801 - 628 = 173 px
    fig = plt.figure(figsize=(6.8, 5.2), dpi=250)
    ax = fig.add_axes([0.02, 0.04, 0.96, 0.92])
    ax.imshow(crop, extent=(0, cw, ch, 0), zorder=1)
    ax.set_xlim(-55, cw + 68)
    ax.set_ylim(ch + 48, -58)
    ax.axis("off")

    scale = 12.28
    cx = 255.0
    xa = cx + 10.0 * scale   # ~377.8 (Side A)
    xb = cx - 10.0 * scale   # ~132.2 (Side B)
    y_seal = 173.0           # Z=63.85

    # Highlight left & right silicone seal rings in bright translucent orange
    for sx in (xb, xa):
        for side_sign in (-1.0, +1.0):
            rx0 = sx + side_sign * 2.10 * scale - (5.5 if side_sign < 0 else 0.0)
            ax.add_patch(Rectangle((rx0, y_seal - 7.5), 5.5, 15.0,
                                   facecolor="#F97316", edgecolor="#C2410C", alpha=0.82, lw=0.9, zorder=4))

    # Pitch arrow (top)
    ax.annotate("", xy=(xb, 52), xytext=(xa, 52),
                arrowprops=dict(arrowstyle="<->", color="#0284C7", lw=1.4), zorder=5)
    ax.plot([xb, xb], [52, 86], color="#0284C7", lw=0.8, ls="--", zorder=4)
    ax.plot([xa, xa], [52, 86], color="#0284C7", lw=0.8, ls="--", zorder=4)
    ax.text(cx, 35, "雙套筒中心距 20.00 ±0.05 mm", fontsize=9.2, fontweight="bold",
            color="#0369A1", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.25", fc="#E0F2FE", ec="#38BDF8", lw=0.8), zorder=6)

    # Callout 1: Silicone Seal Ring
    ax.annotate("內嵌矽膠密封環 ×2\n(Ø5.08 × Ø4.20 × 1.20 mm)",
                xy=(xa + 2.35 * scale, y_seal), xytext=(cw + 2, y_seal - 44),
                fontsize=8.0, fontweight="bold", color="#9A3412", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.28", fc="#FFEDD5", ec="#F97316", lw=0.9),
                arrowprops=dict(arrowstyle="->", color="#EA580C", lw=1.3), zorder=6)

    # Callout 2: Threadless Ø6.20 mm sleeve + clearance
    ax.annotate("Ø6.20 無牙套筒\n閃過 BD 外環牙 (+0.53 mm)",
                xy=(xb - 3.10 * scale, 188), xytext=(15, 114),
                fontsize=7.8, fontweight="bold", color="#0F766E", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.26", fc="#CCFBF1", ec="#14B8A6", lw=0.9),
                arrowprops=dict(arrowstyle="->", color="#0F766E", lw=1.3), zorder=6)

    # Callout 3: BD 5 mL fixed male Luer tip (bottom)
    ax.annotate("BD 5 mL 6% 公魯爾錐頭（免旋轉直插，徑向壓緊矽膠環）",
                xy=(xa, 222), xytext=(cx, ch + 22),
                fontsize=8.4, fontweight="bold", color="#1E293B", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.28", fc="#F1F5F9", ec="#64748B", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#334155", lw=1.2), zorder=6)

    fig.savefig(out_path, dpi=250)
    plt.close(fig)
    return out_path


def _build_swirl_2d() -> Path:
    """Draw exact 2D engineering schematic of E4 distal asymmetric micro-vortex end-face."""
    out_path = ASSET_DIR / "reve_swirl_2d.png"
    fig = plt.figure(figsize=(6.4, 5.1), dpi=260)
    ax = fig.add_axes([0.03, 0.04, 0.94, 0.90])
    ax.set_xlim(-2.50, 2.50)
    ax.set_ylim(-1.90, 2.15)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(0, 1.98, "E4 末端非對稱切線微旋流端面詳圖（單位：mm）", fontsize=10.2,
            fontweight="bold", color="#0F172A", ha="center", va="center")

    # Outer spigot Ø3.60 mm (R=1.80)
    ax.add_patch(Circle((0, 0), 1.80, facecolor="#E0F2FE", edgecolor="#0284C7", lw=2.0, zorder=1))

    # Tangential Slot A (X=0..1.14, Y=0.20..0.60, w=0.40) and Slot B (X=-1.14..0, Y=-0.60..-0.34, w=0.26)
    ax.add_patch(Rectangle((0.0, 0.20), 1.14, 0.40, facecolor="#FEF3C7", edgecolor="#D97706", lw=1.2, zorder=2))
    ax.add_patch(Rectangle((-1.14, -0.60), 1.14, 0.26, facecolor="#D1FAE5", edgecolor="#059669", lw=1.2, zorder=2))

    # Central Swirl Chamber Ø1.20 mm (R=0.60)
    ax.add_patch(Circle((0, 0), 0.60, facecolor="#FFFFFF", edgecolor="#0284C7", lw=1.6, zorder=3))

    # Lumen A Ø0.68 @ (+1.14, +0.34) & Lumen B Ø0.56 @ (-1.14, -0.40)
    ax.add_patch(Circle((1.14, 0.34), 0.34, facecolor="#FDE68A", edgecolor="#B45309", lw=1.5, zorder=4))
    ax.add_patch(Circle((-1.14, -0.40), 0.28, facecolor="#A7F3D0", edgecolor="#047857", lw=1.5, zorder=4))

    # Central tapered stabilizer pin Ø0.42 base / Ø0.20 tip
    ax.add_patch(Circle((0, 0), 0.21, facecolor="#0284C7", edgecolor="#0F172A", lw=1.0, zorder=5))
    ax.add_patch(Circle((0, 0), 0.10, facecolor="#7DD3FC", edgecolor="#0F172A", lw=0.6, zorder=6))

    # Centerlines
    ax.plot([-1.92, 1.92], [0, 0], color="#94A3B8", lw=0.6, ls="-.", zorder=2)
    ax.plot([0, 0], [-1.78, 1.62], color="#94A3B8", lw=0.6, ls="-.", zorder=2)

    # Tangential flow arrows
    ax.annotate("", xy=(0.15, 0.40), xytext=(0.98, 0.40),
                arrowprops=dict(arrowstyle="->", color="#B45309", lw=2.0), zorder=7)
    ax.annotate("", xy=(-0.15, -0.47), xytext=(-0.98, -0.47),
                arrowprops=dict(arrowstyle="->", color="#047857", lw=2.0), zorder=7)
    # Swirl arc arrows
    ax.add_patch(FancyArrowPatch((0.36, 0.18), (-0.18, 0.36), connectionstyle="arc3,rad=0.45",
                                 arrowstyle="->", mutation_scale=11, color="#0284C7", lw=1.5, zorder=7))
    ax.add_patch(FancyArrowPatch((-0.36, -0.18), (0.18, -0.36), connectionstyle="arc3,rad=0.45",
                                 arrowstyle="->", mutation_scale=11, color="#0284C7", lw=1.5, zorder=7))

    # Labels
    ax.annotate("A 腔末梢 Ø0.68\n(+1.14, +0.34)\n切線槽寬 0.40 mm\n（高黏 PEG-SG）",
                xy=(1.22, 0.48), xytext=(1.55, 1.25),
                fontsize=7.6, fontweight="bold", color="#92400E", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#FEF3C7", ec="#D97706", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.1), zorder=8)

    ax.annotate("B 腔末梢 Ø0.56\n(-1.14, -0.40)\n切線槽寬 0.26 mm\n（低黏 Buffer）",
                xy=(-1.22, -0.52), xytext=(-1.55, -1.25),
                fontsize=7.6, fontweight="bold", color="#065F46", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#D1FAE5", ec="#059669", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#047857", lw=1.1), zorder=8)

    ax.annotate("中心穩流針\nØ0.42 → Ø0.20\n高 1.15 mm",
                xy=(0.0, -0.16), xytext=(1.42, -1.22),
                fontsize=7.6, fontweight="bold", color="#0F172A", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#F1F5F9", ec="#475569", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#334155", lw=1.1), zorder=8)

    ax.annotate("外徑 Ø3.60 mm 軸頭\n渦流室 Ø1.20 × 深 0.65 mm",
                xy=(-0.45, 0.45), xytext=(-1.42, 1.25),
                fontsize=7.6, fontweight="bold", color="#0369A1", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#E0F2FE", ec="#0284C7", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#0284C7", lw=1.1), zorder=8)

    fig.savefig(out_path, dpi=260)
    plt.close(fig)
    return out_path


def _build_e5_pair(assets: dict[str, Path]) -> Path:
    out_path = ASSET_DIR / "reve_e5_pair.png"
    fig = plt.figure(figsize=(6.4, 3.6), dpi=240)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 100, 56, facecolor="#FFFFFF", edgecolor="none"))

    items = [("外觀：8 道防滑微直槽", assets["e5_whole"]), ("3D 剖面：內部加速度漏斗", assets["e5_cut"])]
    for idx, (lbl, pth) in enumerate(items):
        bx = 2.0 + idx * 49.0
        by, bw, bh = 8.0, 47.0, 45.5
        ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.3",
                                    facecolor="#F8FAFC", edgecolor="#E2E8F0", lw=0.8, zorder=1))
        if pth.exists():
            im = Image.open(pth).convert("RGB")
            iw, ih = im.size
            aw, ah = bw - 2.0, bh - 2.0
            ia, ba = iw / float(ih), aw / float(ah)
            rw, rh = (aw, aw / ia) if ia > ba else (ah * ia, ah)
            ox, oy = bx + 1.0 + 0.5 * (aw - rw), by + 1.0 + 0.5 * (ah - rh)
            ax.imshow(im, extent=(ox, ox + rw, oy, oy + rh), zorder=2)
        ax.text(bx + bw / 2.0, 4.0, lbl, fontsize=8.8, fontweight="bold", color="#0369A1", ha="center", va="center")

    fig.savefig(out_path, dpi=240)
    plt.close(fig)
    return out_path


def _build_e5_sec_2d() -> Path:
    """Draw exact 2D longitudinal section schematic of E5 nozzle cap (vortex_part4_nozzle_cap.py)."""
    out_path = ASSET_DIR / "reve_e5_sec_2d.png"
    fig = plt.figure(figsize=(6.4, 4.4), dpi=260)
    ax = fig.add_axes([0.03, 0.05, 0.94, 0.88])
    ax.set_xlim(-5.2, 5.8)
    ax.set_ylim(-1.1, 8.2)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(0.3, 7.80, "E5 微旋流噴嘴帽 2D 縱剖面（單位：mm，死體積 ~1.8 µL）",
            fontsize=9.5, fontweight="bold", color="#0F172A", ha="center", va="center")

    # Right & left wall polygons (X from inner bore to outer wall, Z=0..7.15)
    # Outer: (2.40, 0) -> (2.40, 4.65) -> (0.80, 7.15)
    # Inner: (1.82, 0) -> (1.82, 4.38) -> (0.60, 4.38) -> (0.275, 5.20) -> (0.275, 6.45) -> (0.45, 7.15)
    pts_r = [
        (1.82, 0.00), (2.40, 0.00), (2.40, 4.65), (0.80, 7.15),
        (0.45, 7.15), (0.275, 6.45), (0.275, 5.20), (0.60, 4.38), (1.82, 4.38),
    ]
    pts_l = [(-x, z) for (x, z) in pts_r]
    for pts in (pts_r, pts_l):
        ax.add_patch(Polygon(pts, closed=True, facecolor="#BAE6FD", edgecolor="#0284C7", lw=1.6, hatch="///", zorder=2))

    # Inner fluid path tint
    fluid = [
        (-1.82, 0.0), (1.82, 0.0), (1.82, 4.38), (0.60, 4.38),
        (0.275, 5.20), (0.275, 6.45), (0.45, 7.15),
        (-0.45, 7.15), (-0.275, 6.45), (-0.275, 5.20), (-0.60, 4.38), (-1.82, 4.38),
    ]
    ax.add_patch(Polygon(fluid, closed=True, facecolor="#F0F9FF", edgecolor="none", zorder=1))

    # Centerline
    ax.plot([0, 0], [-0.4, 7.45], color="#94A3B8", lw=0.8, ls="-.", zorder=3)

    # Total height arrow on left
    ax.annotate("", xy=(-3.05, 0.0), xytext=(-3.05, 7.15),
                arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.1), zorder=4)
    ax.plot([-3.2, -1.85], [0, 0], color="#64748B", lw=0.6, ls="--")
    ax.plot([-3.2, -0.82], [7.15, 7.15], color="#64748B", lw=0.6, ls="--")
    ax.text(-3.25, 3.55, "總長\n7.15", fontsize=8.0, fontweight="bold", color="#0F172A", ha="right", va="center")

    # Outer diameter bottom arrow
    ax.annotate("", xy=(-2.40, -0.55), xytext=(2.40, -0.55),
                arrowprops=dict(arrowstyle="<->", color="#0369A1", lw=1.1), zorder=4)
    ax.text(0.0, -0.78, "外徑 Ø4.80（承口內孔 Ø3.64 × 深 4.38）", fontsize=8.0,
            fontweight="bold", color="#0369A1", ha="center", va="top")

    # Right callouts
    ax.annotate("防滴喇叭口 Ø0.55→Ø0.90\n末梢外徑 Ø1.60", xy=(0.62, 6.80), xytext=(3.85, 6.75),
                fontsize=7.6, fontweight="bold", color="#0F766E", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#CCFBF1", ec="#14B8A6", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#0F766E", lw=1.1), zorder=5)

    ax.annotate("高速剪流噴孔 Ø0.55 × 1.30", xy=(0.30, 5.80), xytext=(3.85, 5.25),
                fontsize=7.6, fontweight="bold", color="#B45309", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#FEF3C7", ec="#D97706", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.1), zorder=5)

    ax.annotate("旋流加速漏斗\nØ1.20 → Ø0.55 × 0.85", xy=(0.50, 4.75), xytext=(3.85, 3.45),
                fontsize=7.6, fontweight="bold", color="#0369A1", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#E0F2FE", ec="#0284C7", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#0284C7", lw=1.1), zorder=5)

    ax.annotate("對接 E4 軸頭 (Ø3.60)\n建議端肩加 0.08–0.10 mm\n環形壓潰密封筋", xy=(1.82, 4.38), xytext=(3.85, 1.35),
                fontsize=7.5, fontweight="bold", color="#334155", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.22", fc="#F1F5F9", ec="#64748B", lw=0.8),
                arrowprops=dict(arrowstyle="->", color="#475569", lw=1.1), zorder=5)

    fig.savefig(out_path, dpi=260)
    plt.close(fig)
    return out_path


def _prepare_assets() -> dict[str, Path]:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    assets: dict[str, Path] = {}

    assets["hero_dark"] = _crop_auto(ASSET_DIR / "reve_assy_dark.png", ASSET_DIR / "_crop_hero_dark.png", 24)
    assets["assy_iso"] = _crop_auto(ASSET_DIR / "reve_assy_iso.png", ASSET_DIR / "_crop_assy_iso.png", 20)
    assets["assy_exploded"] = _crop_auto(ASSET_DIR / "reve_assy_exploded.png", ASSET_DIR / "_crop_exploded.png", 20)
    assets["e4_iso"] = _crop_auto(ASSET_DIR / "reve_e4_iso.png", ASSET_DIR / "_crop_e4_iso.png", 20)
    assets["e4_tip"] = _crop_auto(ASSET_DIR / "reve_e4_tip_zoom.png", ASSET_DIR / "_crop_e4_tip.png", 18)
    assets["e5_whole"] = _crop_auto(ASSET_DIR / "reve_e5_whole.png", ASSET_DIR / "_crop_e5_whole.png", 18)
    assets["e5_cut"] = _crop_auto(ASSET_DIR / "reve_e5_cut3x.png", ASSET_DIR / "_crop_e5_cut.png", 18)

    # COSEAL comparison image (from previous COSEAL deck assets)
    coseal_iso = ROOT / "tmp" / "deck_assets" / "assy_iso.png"
    assets["coseal_iso"] = coseal_iso if coseal_iso.exists() else assets["assy_iso"]

    # Stage 3 context thumbnail from 2x3 system sheet Panel 2 (top-middle image only, zero caption clutter)
    sheet_src = ROOT / "assets" / "reve_bd5_snap_system_sheet.png"
    ctx_dst = ASSET_DIR / "reve_stage3_context.png"
    if sheet_src.exists():
        sim = Image.open(sheet_src).convert("RGB")
        sw, sh = sim.size  # 2280 x 1480
        ctx_crop = sim.crop((int(sw * 0.365), int(sh * 0.145), int(sw * 0.635), int(sh * 0.435)))
        ctx_crop.save(ctx_dst, quality=92)
        _crop_auto(ctx_dst, ctx_dst, pad=14)
    assets["stage3_context"] = ctx_dst

    # Programmatic composites & engineering vector diagrams
    assets["showcase"] = _build_showcase_panel(assets)
    assets["prox_seal"] = _build_prox_seal_annotated()
    assets["swirl_2d"] = _build_swirl_2d()
    assets["e5_pair"] = _build_e5_pair(assets)
    assets["e5_sec_2d"] = _build_e5_sec_2d()
    return assets


def _place_img(ax, path: Path, box: tuple[float, float, float, float], bg: str | None = None, border: str | None = None) -> None:
    bx, by, bw, bh = box
    if bg:
        ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.6",
                                    facecolor=bg, edgecolor=border or "none", lw=0.8, zorder=1))
    if not path.exists():
        return
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    pad = 1.8
    aw, ah = bw - 2 * pad, bh - 2 * pad
    ia, ba = iw / float(ih), aw / float(ah)
    rw, rh = (aw, aw / ia) if ia > ba else (ah * ia, ah)
    ox, oy = bx + pad + 0.5 * (aw - rw), by + pad + 0.5 * (ah - rh)
    ax.imshow(im, extent=(ox, ox + rw, oy, oy + rh), zorder=2)


def _new_slide(slide_no: int, total: int, title: str, subtitle: str, dark_bg: bool = False):
    fig = plt.figure(figsize=(13.333, 7.5), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")

    if dark_bg:
        ax.add_patch(Rectangle((0, 0), W, H, facecolor="#0B1120", edgecolor="none"))
        return fig, ax

    ax.add_patch(Rectangle((0, 0), W, H, facecolor="#F8FAFC", edgecolor="none"))
    ax.add_patch(Rectangle((0, H - 24), W, 24, facecolor="#0F172A", edgecolor="none"))
    ax.add_patch(Rectangle((0, H - 25.2), W, 1.2, facecolor="#0284C7", edgecolor="none"))
    ax.text(14, H - 10.5, title, fontsize=14.2, fontweight="bold", color="#FFFFFF", va="center")
    ax.text(14, H - 19.0, subtitle, fontsize=8.4, color="#94A3B8", va="center")
    ax.text(W - 14, H - 12.5, f"Rev. E 微旋流混合頭簡報  |  {slide_no} / {total}",
            fontsize=8.4, fontweight="bold", color="#CBD5E1", ha="right", va="center")
    ax.plot([14, W - 14], [9.5, 9.5], color="#E2E8F0", lw=0.7)
    ax.text(14, 5.2, "設計定案：Rev. E 專利迴避零旋轉快換系統（E4 + 2× 矽膠密封環 + E5）｜對接市售 BD 5 mL 針筒",
            fontsize=7.2, color="#64748B", va="center")
    ax.text(W - 14, 5.2, "Rev. A  |  2026-12-16", fontsize=7.2, color="#64748B", ha="right", va="center")
    return fig, ax


def _card(ax, x: float, y: float, w: float, h: float, title: str, bullets: list[str],
          accent: str = "#0284C7", bg: str = "#FFFFFF") -> None:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.9", facecolor=bg, edgecolor="#CBD5E1", lw=0.8, zorder=1))
    ax.add_patch(Rectangle((x, y + h - 10.2), w, 10.2, facecolor=accent, edgecolor="none", zorder=2))
    ax.text(x + 5, y + h - 5.1, title, fontsize=9.6, fontweight="bold", color="#FFFFFF", va="center", zorder=3)
    cy = y + h - 16.5
    for b in bullets:
        is_hdr = b.startswith("【")
        is_b = b.startswith("•") or is_hdr
        ax.text(x + 5.2, cy, b, fontsize=8.1, fontweight="bold" if is_hdr else "normal",
                color="#0F172A" if is_b else "#334155", va="top", zorder=3)
        cy -= 8.0 if is_hdr else 7.2


def _build_pdf(assets: dict[str, Path], out_pdf: Path) -> None:
    total = 8
    with PdfPages(out_pdf) as pdf:
        # ------------------------------------------------------------------
        # SLIDE 1: COVER
        # ------------------------------------------------------------------
        fig, ax = _new_slide(1, total, "", "", dark_bg=True)
        ax.add_patch(Rectangle((0, 0), 8, H, facecolor="#0EA5E9", edgecolor="none"))
        ax.text(24, 146, "Rev. E 專利迴避微旋流混合頭", fontsize=24, fontweight="bold", color="#FFFFFF")
        ax.text(24, 130, "結構拆解與加工開模說明簡報", fontsize=20, fontweight="bold", color="#38BDF8")
        ax.text(24, 112, "給模具／射出／矽膠加工廠商之簡易結構導覽與重點規格", fontsize=11, color="#CBD5E1")
        ax.add_patch(FancyBboxPatch((24, 56), 166, 42, boxstyle="round,pad=1.2", facecolor="#1E293B", edgecolor="#334155", lw=0.8))
        for i, line in enumerate([
            "• 設計定位：避開 Baxter COSEAL 專利（US 8,672,237 / 9,125,633）定案版",
            "• 零件組成：僅 2 件射出塑膠（E4 主體＋E5 噴嘴帽）＋ 2 顆矽膠密封環",
            "• 針筒接口：直插市售 BD 5 mL 針筒（中心距 20.00 mm，免旋轉 1 秒快換）",
            "• 版本日期：Rev. E / 加工簡報 Rev. A（2026-12-16）",
        ]):
            ax.text(30, 91 - i * 9.2, line, fontsize=8.8, color="#F8FAFC", va="center")
        _place_img(ax, assets["hero_dark"], (202, 20, 122, 152), bg="#282828", border="#334155")
        ax.text(263, 13, "Rev. E 混合頭 1:1 B-Rep 模型（28.40 × 10.40 × 50.65 mm）", fontsize=8.0, color="#94A3B8", ha="center")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 2: OVERVIEW
        # ------------------------------------------------------------------
        fig, ax = _new_slide(2, total, "1. 整體結構總覽（2 件射出塑膠 ＋ 2 顆矽膠密封環）",
                             "零軟管、零金屬絲、零獨立內芯、零超音波熔接——大幅簡化模具數與組裝工序")
        _place_img(ax, assets["showcase"], (14, 24, 148, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(88, 18.5, "1:1 組裝  ／  爆炸拆解  ／  XZ 縱剖面  ／  末端微旋流 3× 特寫", fontsize=7.6, color="#475569", ha="center")

        tx, ty = 168, 158
        cw = [14, 52, 34, 56]
        headers = ["件號", "零件名稱", "建議材質", "主要加工方式"]
        rows = [
            ["E4", "一體式微旋流混合主體", "醫療級透明 PC/COC", "精密射出（長雙腔芯針評估）"],
            ["S", "內嵌徑向矽膠密封環 ×2", "醫療級 LSR 50-60A", "液態矽膠射出／標準 O-Ring"],
            ["E5", "可快換透明噴嘴帽", "高透醫療級 PC/PP", "二板模直抽精密射出"],
        ]
        cx_t = tx
        for w, h_txt in zip(cw, headers):
            ax.add_patch(Rectangle((cx_t, ty - 10), w, 10, facecolor="#0F172A", edgecolor="#0F172A", lw=0.5))
            ax.text(cx_t + w / 2, ty - 5, h_txt, fontsize=8.2, fontweight="bold", color="#FFFFFF", ha="center", va="center")
            cx_t += w
        cur_y = ty - 10
        for idx, r in enumerate(rows):
            cur_y -= 16.0
            bg = "#F1F5F9" if idx % 2 == 0 else "#FFFFFF"
            cx_t = tx
            for c_i, (w, val) in enumerate(zip(cw, r)):
                ax.add_patch(Rectangle((cx_t, cur_y), w, 16.0, facecolor=bg, edgecolor="#CBD5E1", lw=0.5))
                ax.text(cx_t + (w / 2 if c_i == 0 else 3), cur_y + 8.0, val, fontsize=7.9,
                        fontweight="bold" if c_i == 0 else "normal",
                        color="#0284C7" if c_i == 0 else "#1E293B",
                        ha="center" if c_i == 0 else "left", va="center")
                cx_t += w

        _card(ax, 168, 24, 156, 72, "給加工廠的一句話摘要（極簡製程）", [
            "【模具精簡】全組只需開 2 套塑膠射出模（外加 2 顆同規格小型矽膠環）。",
            "【零焊接組裝】免去多腔軟管擠出、不鏽鋼絲裁切、超音波熔接與三角內芯組裝。",
            "【核心難點集中】工藝難度主要集中在 E4 的「雙微孔長芯針」與「末端微槽」。",
            "【雙液隔離】A / B 兩液自針筒至最末梢才進入 Ø1.20 mm 旋流室瞬間混合。",
        ], accent="#0284C7")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 3: COMPARISON VS COSEAL
        # ------------------------------------------------------------------
        fig, ax = _new_slide(3, total, "2. 結構簡化與專利迴避對照（COSEAL 原廠 6 件 vs Rev. E）",
                             "保留「雙液全程隔離＋末端高效混合」優點，同時避開原廠專利並大幅減少零件與工站")

        # Left stacked comparison photos with dedicated non-overlapping header strips
        ax.add_patch(FancyBboxPatch((14, 93), 98, 67, boxstyle="round,pad=0.6", facecolor="#FFFFFF", edgecolor="#CBD5E1", lw=0.8, zorder=1))
        ax.add_patch(Rectangle((14, 150.5), 98, 9.5, facecolor="#4F46E5", edgecolor="none", zorder=2))
        ax.text(63, 155.25, "COSEAL 原廠逆向版（6 件）", fontsize=8.2, fontweight="bold", color="#FFFFFF", ha="center", va="center", zorder=3)
        _place_img(ax, assets["coseal_iso"], (15, 94, 96, 55.5))

        ax.add_patch(FancyBboxPatch((14, 22), 98, 67, boxstyle="round,pad=0.6", facecolor="#FFFFFF", edgecolor="#0284C7", lw=0.9, zorder=1))
        ax.add_patch(Rectangle((14, 79.5), 98, 9.5, facecolor="#0284C7", edgecolor="none", zorder=2))
        ax.text(63, 84.25, "Rev. E 專利迴避版（2 件 + 2 矽膠環）", fontsize=8.2, fontweight="bold", color="#FFFFFF", ha="center", va="center", zorder=3)
        _place_img(ax, assets["assy_iso"], (15, 23, 96, 55.5))

        # Right comparison table
        tx, ty = 118, 160
        cw = [36, 84, 86]
        headers = ["比較項目", "COSEAL 原廠逆向版", "Rev. E 專利迴避定案版"]
        rows = [
            ["零件數與製程", "6 件（射出+四腔擠出+鋼絲+熔接）", "2 件射出 + 2 矽膠環（零熔接）"],
            ["針筒對接方式", "雙凸耳旋轉卡鎖（需客製針筒座）", "Ø6.20 無牙直插 + 矽膠環（BD 5 mL）"],
            ["防呆與快拆", "±X 雙側卡耳外罩", "±Y 翹翹板卡扣 + +Y 偏心鍵槽"],
            ["導管與定型絲", "4 腔 TPU 軟管 + Ø0.74 不鏽鋼絲", "一體剛性 Y 型雙腔（無第4腔／無鋼絲）"],
            ["末端混合元件", "獨立三角內芯 (128) + 軟管雙槽", "E4 端面一體切線微槽 + 中心穩流針"],
            ["堵膠應變對策", "整支混合頭報廢更換", "2 秒單換 E5 噴帽（死體積 ~1.8 µL）"],
        ]
        cx_t = tx
        for c_i, (w, h_txt) in enumerate(zip(cw, headers)):
            hdr_bg = "#0F172A" if c_i == 0 else ("#3730A3" if c_i == 1 else "#0369A1")
            ax.add_patch(Rectangle((cx_t, ty - 11), w, 11, facecolor=hdr_bg, edgecolor="#FFFFFF", lw=0.6))
            ax.text(cx_t + w / 2, ty - 5.5, h_txt, fontsize=8.3, fontweight="bold", color="#FFFFFF", ha="center", va="center")
            cx_t += w
        cur_y = ty - 11
        for idx, r in enumerate(rows):
            rh = 20.5
            cur_y -= rh
            bg = "#F8FAFC" if idx % 2 == 0 else "#FFFFFF"
            cx_t = tx
            for c_i, (w, val) in enumerate(zip(cw, r)):
                cell_bg = "#EFF6FF" if c_i == 2 else bg
                ax.add_patch(Rectangle((cx_t, cur_y), w, rh, facecolor=cell_bg, edgecolor="#CBD5E1", lw=0.6))
                ax.text(cx_t + 3.2, cur_y + rh / 2, val, fontsize=7.8,
                        fontweight="bold" if c_i != 1 else "normal",
                        color="#0369A1" if c_i == 2 else ("#0F172A" if c_i == 0 else "#334155"),
                        ha="left", va="center")
                cx_t += w
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 4: E4 PROXIMAL BASE & POKA-YOKE
        # ------------------------------------------------------------------
        fig, ax = _new_slide(4, total, "3. 部件詳解：E4 近端直插底座與防呆卡扣結構",
                             "一體底座同時整合「無牙直插套筒」、「卡扣收腰」與「偏心防呆鍵槽」，確保 1 秒裝卸不裝反")
        _place_img(ax, assets["e4_iso"], (14, 24, 134, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(81, 18.5, "E4 主體 3D 模型（正面朝向 +Y 偏心防呆鍵槽 X=+0.40~+4.40）", fontsize=7.5, color="#475569", ha="center")

        _card(ax, 156, 86, 168, 74, "底座幾何與防呆規格（CSL-REVE-4）", [
            "• 總外觀包絡尺寸：28.40 × 10.40 × 48.20 mm",
            "• 雙無牙直插套筒：中心距 20.00 ±0.05 mm，外徑 Ø6.20 × 長 7.80 mm",
            "• 閃避 BD 螺牙：外徑小於 BD 內牙底徑 (≥Ø6.73 mm)，單邊閃避 +0.26 mm",
            "• 卡扣下塊／收腰：底座寬 10.40×高 4.00 mm；上方收腰 8.70 mm 供 E1 咬合",
            "• +Y 偏心防呆鍵槽：位於 X=+0.40~+4.40 mm（4.00×1.50×4.15 mm）",
            "• 單向防呆機制：即使底座對稱寬 28.40 mm，180° 裝反時會被 E1 凸塊擋住",
        ], accent="#0284C7")
        _card(ax, 156, 24, 168, 54, "近端 Y 型收斂流道與加工討論點", [
            "• ISO 6% 錐孔：Ø4.43 → Ø3.96 mm 平滑接收 BD 公魯爾錐頭（無鎖牙）。",
            "• Y 型平滑收斂：雙料自 X=±10.00 mm 沿斜臂收斂進中心雙孔，無滯留死角。",
            "• 模具討論：斜孔與長直孔交會處，需評估「對插芯針交接密合」或「包射」。",
        ], accent="#0F766E")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 5: SILICONE SEALS & ZERO-TWIST COUPLING
        # ------------------------------------------------------------------
        fig, ax = _new_slide(5, total, "4. 部件詳解：內嵌矽膠密封環 (×2) 與免旋轉密封原理",
                             "BD 5 mL 針筒完全固定不旋轉！靠無牙套筒閃牙＋內嵌矽膠環徑向壓合公魯爾錐頭實現高壓止漏")
        _place_img(ax, assets["prox_seal"], (14, 24, 110, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(69, 18.5, "BD 5 mL 雙針筒直插 E4 無牙套筒與矽膠環剖面標註圖", fontsize=7.5, color="#475569", ha="center")

        # Middle-right top: Stage 3 Context thumbnail + small caption
        _place_img(ax, assets["stage3_context"], (130, 96, 62, 64), bg="#FFFFFF", border="#CBD5E1")
        ax.text(161, 91.5, "Stage 3 上機安裝位置示意", fontsize=7.2, color="#475569", ha="center")

        # Right / bottom cards
        _card(ax, 198, 96, 126, 64, "矽膠密封環規格（每組 2 顆）", [
            "• 環體尺寸：外徑 Ø5.08 × 內徑 Ø4.20 × 高 1.20 mm",
            "• E4 內溝槽：槽徑 Ø5.16 × 槽高 1.30 mm（Z=2.20）",
            "• 徑向壓縮密封：BD 公錐 (Ø4.32→3.84) 直插擠壓密封",
            "• 建議材質：醫療級 LSR（USP Class VI，Shore A 50–60）",
        ], accent="#EA580C")
        _card(ax, 130, 24, 194, 62, "內溝槽脫模與降本討論重點（請模具廠評估）", [
            "• 倒扣強脫評估：E4 套筒內側矽膠槽單邊倒扣 0.40 mm，確認 PC/COC 能否強制脫模。",
            "• 替代工藝方案：若強脫風險高，可改為「底端壓入式小壓蓋」或「雙色射出 TPE 密封唇」。",
            "• 標準 O-Ring 驗證：建議優先挑選市售相近尺寸醫療 O-Ring 進行耐壓測試，可省一套矽膠模。",
        ], accent="#0284C7")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 6: E4 DUAL LUMENS & MICRO-VORTEX FACE
        # ------------------------------------------------------------------
        fig, ax = _new_slide(6, total, "5. 部件詳解：E4 剛性雙腔管身與末端非對稱微旋流面",
                             "全件最精密核心：以端面一體成型「非對稱切線槽＋中心穩流針」取代原廠獨立三角內芯")
        _place_img(ax, assets["e4_tip"], (14, 93, 94, 67), bg="#FFFFFF", border="#CBD5E1")
        _place_img(ax, assets["swirl_2d"], (14, 24, 94, 65), bg="#FFFFFF", border="#CBD5E1")
        ax.text(61, 18.5, "3× 末端微旋流 3D 實體  ／  2D 端面尺寸配置圖", fontsize=7.5, color="#475569", ha="center")

        _card(ax, 114, 92, 210, 68, "剛性雙腔管身與非對稱微旋流幾何", [
            "• 外管尺寸：外徑 Ø4.00 × 長 22.95 mm；遠端軸頭 Ø3.60 × 長 4.40 mm（含 0.70 mm 卡環槽）",
            "• A 腔（高黏 PEG-SG）：主段 Ø0.90 → 末梢 Ø0.68 mm → 匯入 寬 0.40 × 深 0.65 mm 切線槽",
            "• B 腔（低黏 Buffer）：主段 Ø0.70 → 末梢 Ø0.56 mm → 匯入 寬 0.26 × 深 0.65 mm 切線槽",
            "• 非對稱設計目的：針對 A/B 雙液黏度與流速差異平衡動量，促成旋流均勻混合",
            "• 中心穩流針：Ø0.42 → Ø0.20 mm（高 1.15 mm），穩定渦流核心並減少混合區 dead-zone",
        ], accent="#0284C7")
        _card(ax, 114, 24, 210, 60, "全件最高加工難度與射出對策討論", [
            "• 細長雙孔 L/D ≈ 30–35：長約 22 mm 之 Ø0.90 / Ø0.70 mm 細長芯針極易受射壓衝彎偏擺。",
            "• 請廠商評估兩方案：(A) 硬質合金雙端定位頂針一體射出；(B) 雙腔硬質導管＋底座／末梢包射。",
            "• 末端微流道：0.26 / 0.40 mm 微槽與 Ø0.20 mm 針尖建議採精密鏡面 EDM 放電鑲件，方便修模微調。",
        ], accent="#D97706")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 7: E5 NOZZLE CAP
        # ------------------------------------------------------------------
        fig, ax = _new_slide(7, total, "6. 部件詳解：E5 可快換透明微旋流噴嘴帽 (CSL-VTX-201-4)",
                             "標準二板模直抽脫模、無側抽芯；混合死體積僅 ~1.8 µL，遇堵塞時 2 秒徒手抽換")
        _place_img(ax, assets["e5_pair"], (14, 95, 114, 65), bg="#FFFFFF", border="#CBD5E1")
        _place_img(ax, assets["e5_sec_2d"], (14, 24, 114, 67), bg="#FFFFFF", border="#CBD5E1")
        ax.text(71, 18.5, "E5 3D 外觀／剖面對比  ＆  內部加速漏斗尺寸圖", fontsize=7.5, color="#475569", ha="center")

        _card(ax, 134, 92, 190, 68, "E5 幾何尺寸與旋流加速原理", [
            "• 外觀包絡：外徑 Ø4.80 mm（8 道防滑微直槽）× 總長 7.15 mm；錐端 Ø1.60 mm",
            "• 承口配合：內徑 Ø3.64 × 深 4.38 mm，與 E4 遠端 Ø3.60 軸頭＋卡環槽扣合",
            "• 旋流加速漏斗：Ø1.20 → Ø0.55 mm（高 0.85 mm），依角動量守恆大幅提升旋轉剪流",
            "• 噴孔與防滴口：Ø0.55 × 長 1.30 mm 出口孔 ＋ Ø0.55 → Ø0.90 mm 防滴喇叭口",
            "• 超低死體積：僅 ~1.8 µL；停頓成膠堵塞只需抽換新帽，E4 內雙液不交叉污染",
        ], accent="#0284C7")
        _card(ax, 134, 24, 190, 60, "二板模射出成型與密封建議", [
            "• 成型性極佳：內孔由承口至 Ø0.55 mm 單調收斂，二板模垂直抽芯即可量產（無滑塊）。",
            "• 端面高壓密封：建議在 E5 內肩（Z=4.38 mm 處）或 E4 端面外緣加 0.08–0.10 mm 環形壓潰筋。",
            "• 高透光材質：建議採用高透醫療級 PC 或透明 PP（透光率 ≥88%），鏡面拋光以利目視膠體混合。",
        ], accent="#0F766E")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 8: VENDOR CHECKLIST & DELIVERABLES
        # ------------------------------------------------------------------
        fig, ax = _new_slide(8, total, "7. 加工廠討論重點與打樣評估清單",
                             "建議依「關鍵模具可行性確認 → 透明光固化試流驗證 → 鋼模與交期報價」三步驟展開合作")
        _card(ax, 14, 26, 98, 134, "一、模具與工藝待確認事項", [
            "【1. E4 細長雙腔成型方案】",
            "• Ø0.90 / Ø0.70 深約 22 mm 雙孔：",
            "  評估硬質合金一體芯針 vs 雙腔管包射",
            "【2. E4 內矽膠溝槽脫模】",
            "• 單邊 0.40 mm 內倒扣：",
            "  評估強脫 vs 壓蓋卡入／雙色 TPE",
            "【3. 末端微槽 EDM 鑲件】",
            "• 0.26 / 0.40 mm 槽寬與 Ø0.20 針尖：",
            "  建議採可換式放電鑲件便於微調",
            "【4. 端面密封筋與卡扣力】",
            "• E4/E5 卡槽拔插手感與 0.08 mm 密封筋",
        ], accent="#0284C7")

        _card(ax, 120, 26, 98, 134, "二、關鍵公差與試作打樣建議", [
            "【關鍵配合尺寸公差目標】",
            "• 雙套筒中心距：20.00 ±0.05 mm",
            "• 無牙套筒外徑：Ø6.20 ±0.05 mm",
            "• E4/E5 末梢切線槽寬：±0.02 mm",
            "• E5 霧化噴孔內徑：Ø0.55 ±0.02 mm",
            "【分階段驗證策略】",
            "• 第一階段 (Prototype)：先以 25 µm 高精",
            "  度透明 SLA 光敏樹脂製作 E4/E5 樣品，",
            "  裝配市售 O-Ring 與 BD 5 mL 測試混合",
            "  均勻度與壓注背壓。",
            "• 第二階段：實測氣密 ≥3 bar 再開鋼模。",
        ], accent="#0F766E")

        _card(ax, 226, 26, 98, 134, "三、隨附 3D 檔案與線上檢視", [
            "【線上 3D 互動檢視器（推薦分享）】",
            "• 包含 Stage 2/3 與 1 秒快換動畫：",
            "  cybricks0025-tech.github.io/",
            "  surgical-sealant/reve_viewer.html",
            "【單件 3D STEP 原始檔】",
            "• E4 微旋流混合主體：",
            "  STEP/reve_snap_vortex_head.step",
            "• E5 可快換微噴嘴帽：",
            "  STEP/vortex_part4_nozzle_cap.step",
            "【總成與工程對照圖】",
            "• STEP/reve_stage3_dispense.step",
            "• assets/reve_bd5_snap_system_sheet.png",
        ], accent="#4F46E5")
        pdf.savefig(fig); plt.close(fig)

    print(f"Wrote PDF deck: {out_pdf}")


def _build_pptx(assets: dict[str, Path], out_pptx: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def _add_bg(slide, rgb: tuple[int, int, int]):
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(*rgb)

    def _rect(slide, l, t, w, h, fill_rgb, border_rgb=None):
        shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
        shp.fill.solid()
        shp.fill.fore_color.rgb = RGBColor(*fill_rgb)
        if border_rgb:
            shp.line.color.rgb = RGBColor(*border_rgb)
            shp.line.width = Pt(1)
        else:
            shp.line.fill.background()
        return shp

    def _txt(slide, l, t, w, h, text, sz=12, bold=False, color=(15, 23, 42), align=PP_ALIGN.LEFT):
        tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.name = _FONT_NAME
        r.font.size = Pt(sz)
        r.font.bold = bold
        r.font.color.rgb = RGBColor(*color)
        return tb

    def _header(slide, no: int, title: str, sub: str):
        _add_bg(slide, (248, 250, 252))
        _rect(slide, 0, 0, 13.333, 0.92, (15, 23, 42))
        _rect(slide, 0, 0.92, 13.333, 0.05, (2, 132, 199))
        _txt(slide, 0.45, 0.12, 10.0, 0.42, title, sz=20, bold=True, color=(255, 255, 255))
        _txt(slide, 0.45, 0.54, 10.8, 0.32, sub, sz=11.5, color=(148, 163, 184))
        _txt(slide, 10.6, 0.28, 2.3, 0.35, f"Rev. E 簡報 | {no} / 8", sz=11, bold=True, color=(203, 213, 225), align=PP_ALIGN.RIGHT)
        _txt(slide, 0.45, 7.15, 12.4, 0.25, "設計定案：Rev. E 專利迴避零旋轉快換系統（E4 + 2× 矽膠密封環 + E5）/ Rev. A (2026-12-16)", sz=9.5, color=(100, 116, 139))

    def _fit_pic(slide, path: Path, l, t, w, h):
        if not path.exists():
            return
        im = Image.open(path).convert("RGB")
        iw, ih = im.size
        embed_path = path
        if path.suffix.lower() == ".png" and path.stat().st_size > 180_000:
            jpg_dir = ASSET_DIR / "_pptx_jpg"
            jpg_dir.mkdir(parents=True, exist_ok=True)
            embed_path = jpg_dir / f"{path.stem}.jpg"
            im_opt = im.copy()
            im_opt.thumbnail((1500, 1500))
            im_opt.save(embed_path, format="JPEG", quality=90, optimize=True)
        ia, ba = iw / float(ih), w / float(h)
        rw, rh = (w, w / ia) if ia > ba else (h * ia, h)
        slide.shapes.add_picture(str(embed_path), Inches(l + 0.5 * (w - rw)), Inches(t + 0.5 * (h - rh)), Inches(rw), Inches(rh))

    def _bullet_card(slide, l, t, w, h, title, lines, accent=(2, 132, 199)):
        _rect(slide, l, t, w, h, (255, 255, 255), (203, 213, 225))
        _rect(slide, l, t, w, 0.44, accent)
        _txt(slide, l + 0.18, t + 0.06, w - 0.36, 0.32, title, sz=13.5, bold=True, color=(255, 255, 255))
        _txt(slide, l + 0.20, t + 0.54, w - 0.40, h - 0.62, "\n".join(lines), sz=11.2, color=(30, 41, 59))

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank)
    _add_bg(s1, (11, 17, 32))
    _rect(s1, 0, 0, 0.30, 7.5, (14, 165, 233))
    _txt(s1, 0.9, 1.3, 6.8, 0.7, "Rev. E 專利迴避微旋流混合頭", sz=31, bold=True, color=(255, 255, 255))
    _txt(s1, 0.9, 2.0, 6.8, 0.6, "結構拆解與加工開模說明簡報", sz=25, bold=True, color=(56, 189, 248))
    _txt(s1, 0.9, 2.8, 6.8, 0.45, "給模具／射出／矽膠加工廠商之簡易結構導覽與重點規格", sz=14, color=(203, 213, 225))
    _bullet_card(s1, 0.9, 3.6, 6.5, 2.35, "簡報摘要", [
        "• 設計定位：避開 Baxter COSEAL 專利（US 8,672,237 / 9,125,633）定案版",
        "• 零件組成：僅 2 件射出塑膠（E4 主體＋E5 噴嘴帽）＋ 2 顆矽膠密封環",
        "• 針筒接口：直插市售 BD 5 mL 針筒（中心距 20.00 mm，免旋轉 1 秒快換）",
        "• 版本日期：Rev. E / 加工簡報 Rev. A（2026-12-16）",
    ], accent=(2, 132, 199))
    _rect(s1, 7.9, 0.75, 4.9, 5.95, (40, 40, 40), (51, 65, 85))
    _fit_pic(s1, assets["hero_dark"], 8.0, 0.85, 4.7, 5.75)

    # Slide 2: Overview
    s2 = prs.slides.add_slide(blank)
    _header(s2, 2, "1. 整體結構總覽（2 件射出塑膠 ＋ 2 顆矽膠密封環）", "零軟管、零金屬絲、零獨立內芯、零超音波熔接——大幅簡化模具數與組裝工序")
    _rect(s2, 0.45, 1.15, 5.9, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s2, assets["showcase"], 0.55, 1.25, 5.7, 5.6)
    _bullet_card(s2, 6.55, 1.15, 6.3, 3.1, "零件清單與主要加工工藝", [
        "E4｜一體式微旋流混合主體｜醫療級 PC/COC｜精密射出（長雙腔芯針）",
        "S｜內嵌徑向矽膠密封環 ×2｜醫療級 LSR 50-60A｜液態矽膠／O-Ring",
        "E5｜可快換透明微旋流噴嘴帽｜高透 PC/PP｜二板模直抽精密射出",
    ], accent=(15, 23, 42))
    _bullet_card(s2, 6.55, 4.45, 6.3, 2.5, "給加工廠的一句話摘要", [
        "• 全組只需開 2 套塑膠射出模（外加 2 顆同規格小型矽膠環）。",
        "• 免去四腔軟管擠出、不鏽鋼絲裁切、超音波熔接與三角內芯組裝。",
        "• 工藝難點集中在 E4 細長雙孔芯針與末端 0.26/0.40 mm 微槽。",
    ], accent=(2, 132, 199))

    # Slide 3: Comparison
    s3 = prs.slides.add_slide(blank)
    _header(s3, 3, "2. 結構簡化與專利迴避對照（COSEAL 原廠 6 件 vs Rev. E）", "保留「雙液全程隔離＋末端混合」優點，避開專利並顯著降低零件數")
    _rect(s3, 0.45, 1.15, 3.9, 2.75, (255, 255, 255), (203, 213, 225))
    _fit_pic(s3, assets["coseal_iso"], 0.55, 1.25, 3.7, 2.55)
    _rect(s3, 0.45, 4.10, 3.9, 2.85, (255, 255, 255), (2, 132, 199))
    _fit_pic(s3, assets["assy_iso"], 0.55, 4.20, 3.7, 2.65)
    _bullet_card(s3, 4.55, 1.15, 8.3, 5.8, "COSEAL 6 件 vs Rev. E（2 件塑膠 + 2 矽膠環）關鍵差異", [
        "• 零件與製程：6 件多製程熔接 → 2 件射出 + 2 矽膠環（零熔接）",
        "• 針筒接口：雙耳旋轉鎖 → Ø6.20 無牙直插 + 矽膠環（適用 BD 5 mL）",
        "• 防呆快拆：±X 卡耳外罩 → ±Y 翹翹板卡扣 + +Y 偏心鍵槽 (X=+2.40)",
        "• 導管定型絲：4 腔 TPU 軟管 + Ø0.74 鋼絲 → 一體剛性 Y 型雙腔",
        "• 末端混合：獨立三角內芯 (128) → E4 端面一體切線微槽 + 中心穩流針",
        "• 堵膠處理：整支報廢更換 → 2 秒單換 E5 噴帽（死體積僅 ~1.8 µL）",
    ], accent=(3, 105, 161))

    # Slide 4: E4 Base
    s4 = prs.slides.add_slide(blank)
    _header(s4, 4, "3. 部件詳解：E4 近端直插底座與防呆卡扣結構", "整合「無牙直插套筒」、「卡扣收腰」與「偏心防呆鍵槽」，確保 1 秒裝卸不裝反")
    _rect(s4, 0.45, 1.15, 5.3, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s4, assets["e4_iso"], 0.55, 1.25, 5.1, 5.6)
    _bullet_card(s4, 5.95, 1.15, 6.9, 3.4, "底座幾何與防呆規格（CSL-REVE-4）", [
        "• 總外觀尺寸：28.40 × 10.40 × 48.20 mm",
        "• 雙無牙套筒：中心距 20.00 ±0.05 mm，外徑 Ø6.20 × 長 7.80 mm",
        "• 閃避 BD 螺牙：外徑 < Ø6.73 mm 內牙，單邊閃避 +0.26 mm",
        "• 卡扣收腰：底座寬 10.40×高 4.00 mm；收腰 8.70 mm 供 E1 卡鉤咬合",
        "• +Y 偏心鍵槽：X=+0.40~+4.40 mm（4.00×1.50×4.15），杜絕 180° 裝反",
    ], accent=(2, 132, 199))
    _bullet_card(s4, 5.95, 4.75, 6.9, 2.2, "近端 Y 型收斂流道與加工討論點", [
        "• ISO 6% 錐孔（Ø4.43 → Ø3.96 mm）平滑接收 BD 公錐。",
        "• Y 型平滑斜道自 ±10.00 mm 收斂至中心雙腔，無銳角死區。",
        "• 模具討論：評估斜道與細長孔交會採「對插芯針」或「包射」。",
    ], accent=(15, 118, 110))

    # Slide 5: Silicone Seals
    s5 = prs.slides.add_slide(blank)
    _header(s5, 5, "4. 部件詳解：內嵌矽膠密封環 (×2) 與免旋轉密封原理", "BD 5 mL 針筒固定不轉，靠 Ø6.20 套筒閃牙＋矽膠環徑向壓合公魯爾錐止漏")
    _rect(s5, 0.45, 1.15, 4.4, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s5, assets["prox_seal"], 0.55, 1.25, 4.2, 5.6)
    _rect(s5, 5.05, 1.15, 2.5, 2.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s5, assets["stage3_context"], 5.15, 1.25, 2.3, 2.6)
    _bullet_card(s5, 7.75, 1.15, 5.1, 2.8, "矽膠密封環規格（×2）", [
        "• 環體：外徑 Ø5.08 × 內徑 Ø4.20 × 高 1.20 mm",
        "• E4 內溝槽：槽徑 Ø5.16 × 槽高 1.30 mm",
        "• 徑向過盈壓緊 BD 6% 公魯爾錐體",
        "• 建議材質：醫療級 LSR（Shore A 50–60）",
    ], accent=(234, 88, 12))
    _bullet_card(s5, 5.05, 4.15, 7.8, 2.8, "內溝槽脫模與降本討論重點", [
        "• 倒扣強脫評估：套筒內溝槽單邊深 0.40 mm，確認 PC/COC 強脫可行性。",
        "• 替代工藝：若不便強脫，可改「底端小壓蓋卡入」或「雙色射出 TPE」。",
        "• 標準 O-Ring 驗證：優先試用市售醫療微尺寸 O-Ring，省下客製矽膠模。",
    ], accent=(2, 132, 199))

    # Slide 6: E4 Shaft & Micro-Vortex
    s6 = prs.slides.add_slide(blank)
    _header(s6, 6, "5. 部件詳解：E4 剛性雙腔管身與末端非對稱微旋流面", "全件精密核心：以一體切線微槽＋中心穩流針取代獨立三角內芯")
    _rect(s6, 0.45, 1.15, 3.8, 2.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s6, assets["e4_tip"], 0.55, 1.25, 3.6, 2.6)
    _rect(s6, 0.45, 4.10, 3.8, 2.85, (255, 255, 255), (203, 213, 225))
    _fit_pic(s6, assets["swirl_2d"], 0.55, 4.20, 3.6, 2.65)
    _bullet_card(s6, 4.45, 1.15, 8.4, 3.1, "剛性雙腔與非對稱切線規格", [
        "• 外管：Ø4.00 × 22.95 mm；遠端軸頭 Ø3.60 × 4.40 mm（含 0.70 mm 卡環槽）",
        "• A 腔（PEG-SG）：Ø0.90 → Ø0.68 mm → 切線槽寬 0.40 × 深 0.65 mm",
        "• B 腔（Buffer）：Ø0.70 → Ø0.56 mm → 切線槽寬 0.26 × 深 0.65 mm",
        "• 中心穩流針：Ø0.42 → Ø0.20 mm（高 1.15 mm），穩定旋流防回流",
    ], accent=(2, 132, 199))
    _bullet_card(s6, 4.45, 4.45, 8.4, 2.5, "全件最高加工難度與對策", [
        "• 細長雙孔 L/D ≈ 30–35：長約 22 mm 之 Ø0.90 / Ø0.70 mm 細芯針易偏擺。",
        "• 請評估兩方案：(A) 硬質合金雙端定位芯針一體射出；(B) 雙腔管＋包射。",
        "• 末端 0.26/0.40 mm 微槽與 Ø0.20 mm 針尖建議採鏡面 EDM 放電鑲件。",
    ], accent=(217, 119, 6))

    # Slide 7: E5 Nozzle Cap
    s7 = prs.slides.add_slide(blank)
    _header(s7, 7, "6. 部件詳解：E5 可快換透明微旋流噴嘴帽 (CSL-VTX-201-4)", "標準二板模直抽脫模、無側抽芯；混合死體積僅 ~1.8 µL，堵膠 2 秒快換")
    _rect(s7, 0.45, 1.15, 4.5, 2.75, (255, 255, 255), (203, 213, 225))
    _fit_pic(s7, assets["e5_pair"], 0.55, 1.25, 4.3, 2.55)
    _rect(s7, 0.45, 4.05, 4.5, 2.9, (255, 255, 255), (203, 213, 225))
    _fit_pic(s7, assets["e5_sec_2d"], 0.55, 4.15, 4.3, 2.7)
    _bullet_card(s7, 5.15, 1.15, 7.7, 3.1, "E5 幾何尺寸與旋流加速規格", [
        "• 外觀：外徑 Ø4.80（8 道防滑槽）× 長 7.15 mm，錐端 Ø1.60 mm",
        "• 承口配合：Ø3.64 × 4.38 mm，與 E4 遠端 Ø3.60 mm 軸頭卡環槽扣合",
        "• 加速漏斗：Ø1.20 → Ø0.55 × 0.85 mm（角動量加速混膠）",
        "• 出口與防滴：Ø0.55 × 1.30 mm 噴孔 ＋ Ø0.55 → Ø0.90 mm 防滴喇叭口",
        "• 死體積僅 ~1.8 µL，堵膠時只換噴帽，E4 雙腔完全不受污染",
    ], accent=(2, 132, 199))
    _bullet_card(s7, 5.15, 4.45, 7.7, 2.5, "二板模射出成型與密封建議", [
        "• 成型性極佳：內孔單調收斂至 Ø0.55 mm，二板模直抽無側抽芯。",
        "• 端面密封筋：建議於內肩或 E4 端面增設 0.08–0.10 mm 環形壓潰筋防滲漏。",
        "• 材質透光度：高透醫療級 PC 或 PP（≥88%），內外拋光便於確認混膠。",
    ], accent=(15, 118, 110))

    # Slide 8: Vendor Checklist
    s8 = prs.slides.add_slide(blank)
    _header(s8, 8, "7. 加工廠討論重點與打樣評估清單", "建議依「模具可行性確認 → 透明原型試流驗證 → 鋼模報價」三步驟展開合作")
    _bullet_card(s8, 0.45, 1.15, 3.9, 5.8, "一、模具與工藝確認", [
        "1. E4 細長雙腔 (Ø0.90/0.70)：一體雙端芯針 vs 雙腔硬管包射。",
        "2. E4 內矽膠槽 (0.40 mm 倒扣)：強脫可行性 vs 壓蓋／雙色 TPE。",
        "3. 末端微槽 (0.26/0.40 mm)：精密 EDM 鑲件精度與拔模。",
        "4. E4/E5 拔插力與 0.08 mm 端面壓潰密封筋微調。",
    ], accent=(2, 132, 199))
    _bullet_card(s8, 4.70, 1.15, 3.9, 5.8, "二、關鍵公差與試作", [
        "• 雙套筒中心距：20.00 ±0.05 mm",
        "• 無牙套筒外徑：Ø6.20 ±0.05 mm",
        "• 切線微槽寬度：±0.02 mm",
        "• E5 噴孔內徑：Ø0.55 ±0.02 mm",
        "• 建議先以 25 µm 透明 SLA 試流驗證混膠，再開鋼模。",
    ], accent=(15, 118, 110))
    _bullet_card(s8, 8.95, 1.15, 3.9, 5.8, "三、隨附 3D 與工程圖", [
        "• 線上 3D 互動檢視（含快換動畫）：",
        "  https://cybricks0025-tech.github.io/surgical-sealant/reve_viewer.html",
        "• 單件 STEP 檔：",
        "  STEP/reve_snap_vortex_head.step (E4)",
        "  STEP/vortex_part4_nozzle_cap.step (E5)",
        "• 系統圖：assets/reve_bd5_snap_system_sheet.png",
    ], accent=(79, 70, 229))

    prs.save(str(out_pptx))
    print(f"Wrote PPTX deck: {out_pptx}")


def main() -> None:
    assets = _prepare_assets()
    out_pdf = ROOT / "PDF" / "RevE避開專利微旋流混合頭_加工廠說明簡報_RevA.pdf"
    out_pptx = ROOT / "PDF" / "RevE避開專利微旋流混合頭_加工廠說明簡報_RevA.pptx"
    _build_pdf(assets, out_pdf)
    _build_pptx(assets, out_pptx)


if __name__ == "__main__":
    main()
