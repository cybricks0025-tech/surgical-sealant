"""Generate a concise, visual-first 8-slide vendor briefing deck for the reverse-engineered COSEAL Mixing Head:
- `PDF/COSEAL混合頭_加工廠逆向說明簡報_RevA.pdf` (16:9 widescreen PDF)
- `PDF/COSEAL混合頭_加工廠逆向說明簡報_RevA.pptx` (editable 16:9 PowerPoint)
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parent.parent
GDRIVE_DIR = Path("/Users/chenyu/.gemini/antigravity/brain/296d9a6f-28d3-4ee5-bf00-757f5e685404/scratch/gdrive_photos")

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


def _prepare_assets() -> dict[str, Path]:
    """Crop clean visual sub-images into tmp/deck_assets/ for both PDF and PPTX."""
    out = ROOT / "tmp" / "deck_assets"
    out.mkdir(parents=True, exist_ok=True)
    assets: dict[str, Path] = {}

    def _crop_rel(src: Path, dst_name: str, box_frac: tuple[float, float, float, float]) -> Path:
        dst = out / dst_name
        if src.exists():
            im = Image.open(src).convert("RGB")
            iw, ih = im.size
            x0, y0, x1, y1 = int(iw * box_frac[0]), int(ih * box_frac[1]), int(iw * box_frac[2]), int(ih * box_frac[3])
            im.crop((x0, y0, x1, y1)).save(dst, quality=92)
        return dst

    def _crop_auto(src: Path, dst_name: str, pad: int = 16) -> Path:
        dst = out / dst_name
        if not src.exists():
            return dst
        im = Image.open(src).convert("RGB")
        arr = np.array(im)
        bg = arr[5, 5].astype(int)
        diff = np.abs(arr.astype(int) - bg).sum(axis=2)
        ys, xs = np.where(diff > 12)
        if len(xs) > 20:
            x0, x1 = max(0, int(xs.min()) - pad), min(im.width, int(xs.max()) + pad)
            y0, y1 = max(0, int(ys.min()) - pad), min(im.height, int(ys.max()) + pad)
            im = im.crop((x0, y0, x1, y1))
        im.save(dst, quality=92)
        return dst

    assets["hero_dark"] = _crop_rel(ROOT / "tmp/viewer_qa/dark_default.png", "hero_dark.png", (0.455, 0.16, 0.61, 0.85))
    assets["tip_cutaway"] = _crop_rel(ROOT / "tmp/viewer_qa/tip_cutaway.png", "tip_cutaway.png", (0.455, 0.17, 0.62, 0.86))
    assets["showcase"] = _crop_auto(ROOT / "tmp/mh_showcase.png", "showcase.png", 20)
    assets["assy_iso"] = _crop_auto(ROOT / "tmp/mh_assy_iso.png", "assy_iso.png", 20)
    assets["part1"] = _crop_auto(ROOT / "tmp/mh_part1_hub.png", "part1.png", 20)
    assets["part2"] = _crop_auto(ROOT / "tmp/mh_part2_hub.png", "part2.png", 20)
    assets["part3"] = _crop_auto(ROOT / "tmp/mh_part3_cannula.png", "part3.png", 20)
    assets["part5"] = _crop_auto(ROOT / "tmp/mh_part5_insert.png", "part5.png", 20)
    assets["part6"] = _crop_auto(ROOT / "tmp/mh_part6_cap.png", "part6.png", 20)

    # Blueprint section crops (clean schematic views)
    assets["hub_sec"] = _crop_rel(ROOT / "assets/mh_sheets/mh_sheet_2.png", "hub_sec.png", (0.02, 0.12, 0.48, 0.88))
    assets["quad_sec"] = _crop_rel(ROOT / "assets/mh_sheets/mh_sheet_3.png", "quad_sec.png", (0.36, 0.12, 0.68, 0.50))
    assets["swirl_sec"] = _crop_rel(ROOT / "assets/mh_sheets/mh_sheet_4.png", "swirl_sec.png", (0.41, 0.12, 0.71, 0.50))
    assets["insert_sec"] = _crop_rel(ROOT / "assets/mh_sheets/mh_sheet_4.png", "insert_sec.png", (0.41, 0.50, 0.71, 0.85))

    # Caliper photos
    for fn, key in [
        ("IMG_3209.JPG", "cal_3553"),
        ("IMG_3210.JPG", "cal_1078"),
        ("IMG_3211.JPG", "cal_398"),
        ("IMG_3212.JPG", "cal_1564"),
        ("IMG_3213.JPG", "cal_586"),
    ]:
        src = GDRIVE_DIR / fn
        dst = out / f"{key}.jpg"
        if src.exists():
            im = Image.open(src).convert("RGB")
            im.thumbnail((900, 900))
            im.save(dst, quality=85)
        assets[key] = dst

    return assets


def _place_img(ax, path: Path, box: tuple[float, float, float, float], bg: str | None = None, border: str | None = None) -> None:
    bx, by, bw, bh = box
    if bg:
        ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.6", facecolor=bg, edgecolor=border or "none", lw=0.8, zorder=1))
    if not path.exists():
        return
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    pad = 2.0
    aw, ah = bw - 2 * pad, bh - 2 * pad
    ia, ba = iw / float(ih), aw / float(ah)
    if ia > ba:
        rw, rh = aw, aw / ia
    else:
        rh, rw = ah, ah * ia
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
    # Header bar
    ax.add_patch(Rectangle((0, H - 24), W, 24, facecolor="#0F172A", edgecolor="none"))
    ax.add_patch(Rectangle((0, H - 25.2), W, 1.2, facecolor="#4F46E5", edgecolor="none"))
    ax.text(14, H - 10.5, title, fontsize=14.5, fontweight="bold", color="#FFFFFF", va="center")
    ax.text(14, H - 19.0, subtitle, fontsize=8.5, color="#94A3B8", va="center")
    ax.text(W - 14, H - 12.5, f"COSEAL 混合頭逆向簡報  |  {slide_no} / {total}", fontsize=8.5, fontweight="bold", color="#CBD5E1", ha="right", va="center")
    # Footer
    ax.plot([14, W - 14], [9.5, 9.5], color="#E2E8F0", lw=0.7)
    ax.text(14, 5.2, "參考基準：Baxter COSEAL 0707000909 實品游標卡尺量測 ＋ US 8,672,237 B2 / US 9,125,633 B2", fontsize=7.2, color="#64748B", va="center")
    ax.text(W - 14, 5.2, "Rev. A  |  2026-12-15", fontsize=7.2, color="#64748B", ha="right", va="center")
    return fig, ax


def _card(ax, x: float, y: float, w: float, h: float, title: str, bullets: list[str], accent: str = "#4F46E5", bg: str = "#FFFFFF") -> None:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=1.0", facecolor=bg, edgecolor="#CBD5E1", lw=0.8, zorder=1))
    ax.add_patch(Rectangle((x, y + h - 10.5), w, 10.5, facecolor=accent, edgecolor="none", zorder=2))
    ax.text(x + 5, y + h - 5.2, title, fontsize=9.8, fontweight="bold", color="#FFFFFF", va="center", zorder=3)
    cy = y + h - 18.0
    for b in bullets:
        is_bold = b.startswith("【") or b.startswith("•")
        ax.text(x + 5.5, cy, b, fontsize=8.2, fontweight="bold" if b.startswith("【") else "normal",
                color="#0F172A" if is_bold else "#334155", va="top", zorder=3)
        cy -= 8.2 if b.startswith("【") else 7.4


def _build_pdf(assets: dict[str, Path], out_pdf: Path) -> None:
    total = 8
    with PdfPages(out_pdf) as pdf:
        # ------------------------------------------------------------------
        # SLIDE 1: COVER
        # ------------------------------------------------------------------
        fig, ax = _new_slide(1, total, "", "", dark_bg=True)
        ax.add_patch(Rectangle((0, 0), 8, H, facecolor="#4F46E5", edgecolor="none"))
        ax.text(24, 146, "COSEAL 標準可塑形混合頭", fontsize=24, fontweight="bold", color="#FFFFFF")
        ax.text(24, 130, "逆向工程結構與加工說明簡報", fontsize=20, fontweight="bold", color="#A5B4FC")
        ax.text(24, 112, "給模具／射出／擠出加工廠商之簡易結構導覽與重點規格", fontsize=11, color="#CBD5E1")
        ax.add_patch(FancyBboxPatch((24, 58), 162, 40, boxstyle="round,pad=1.2", facecolor="#1E293B", edgecolor="#334155", lw=0.8))
        for i, line in enumerate([
            "• 參考型號：Baxter COSEAL 0707000909（6 件式無膠組裝）",
            "• 量測依據：Mitutoyo 游標卡尺實測 ＋ US 8,672,237 B2",
            "• 隨附檔案：3D 線上互動檢視器、STEP 檔與兩套 A3 工程圖",
            "• 版本日期：Rev. A（2026-12-15）",
        ]):
            ax.text(30, 91 - i * 9.0, line, fontsize=9.0, color="#F8FAFC", va="center")
        _place_img(ax, assets["hero_dark"], (200, 18, 124, 154), bg="#0D1526", border="#334155")
        ax.text(262, 12, "實測 1:1 B-Rep 3D 模型（35.53 × 10.78 × 102.24 mm）", fontsize=8.0, color="#94A3B8", ha="center")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 2: 6-PART OVERVIEW
        # ------------------------------------------------------------------
        fig, ax = _new_slide(2, total, "1. 整體結構總覽（6 件式雙液隔離設計）", "雙液自針筒進入後全程分開，直到最末端 Ø1.30 mm 渦流室才混合霧化，防止導管內提前凝固堵膠")
        _place_img(ax, assets["showcase"], (14, 24, 138, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(83, 18.5, "1:1 組裝  ／  縱剖面  ／  6 件爆炸圖  ／  4× 末端特寫", fontsize=7.6, color="#475569", ha="center")

        # 6-Part table
        tx, ty = 158, 158
        cw = [14, 56, 36, 60]
        headers = ["件號", "零件名稱", "建議材質", "主要加工方式"]
        rows = [
            ["①", "近端紫色魯爾母座 (320)", "透紫醫療級 PC", "精密射出成型"],
            ["②", "遠端紫座暨 12 肋套筒 (322)", "透紫醫療級 PC", "射出 ＋ 超音波熔接於 ①"],
            ["③", "四腔可塑形導管 (116)", "Pellethane TPU", "四腔擠出 ＋ 雙端開槽加工"],
            ["④", "退火定型金屬絲 (164)", "304/316L 不鏽鋼", "直絲定長裁切 (Ø0.74×68)"],
            ["⑤", "紫色三角導流內芯 (128)", "透紫醫療級 PC", "多穴精密射出（防呆雙柱）"],
            ["⑥", "透明遠端霧化噴嘴帽 (142)", "高透醫療級 PC", "二板直抽精密射出（微流道）"],
        ]
        cx_t = tx
        for w, h_txt in zip(cw, headers):
            ax.add_patch(Rectangle((cx_t, ty - 10), w, 10, facecolor="#0F172A", edgecolor="#0F172A", lw=0.5))
            ax.text(cx_t + w / 2, ty - 5, h_txt, fontsize=8.2, fontweight="bold", color="#FFFFFF", ha="center", va="center")
            cx_t += w
        cur_y = ty - 10
        for idx, r in enumerate(rows):
            cur_y -= 13.5
            bg = "#F1F5F9" if idx % 2 == 0 else "#FFFFFF"
            cx_t = tx
            for c_i, (w, val) in enumerate(zip(cw, r)):
                ax.add_patch(Rectangle((cx_t, cur_y), w, 13.5, facecolor=bg, edgecolor="#CBD5E1", lw=0.5))
                ax.text(cx_t + (w / 2 if c_i == 0 else 3), cur_y + 6.75, val, fontsize=7.9,
                        fontweight="bold" if c_i == 0 else "normal",
                        color="#4F46E5" if c_i == 0 else "#1E293B",
                        ha="center" if c_i == 0 else "left", va="center")
                cx_t += w

        ax.add_patch(FancyBboxPatch((158, 16), 166, 44, boxstyle="round,pad=1.0", facecolor="#EEF2FF", edgecolor="#4F46E5", lw=0.8))
        ax.text(164, 52, "設計核心原則（與廠商對焦重點）", fontsize=9.5, fontweight="bold", color="#312E81")
        ax.text(164, 41, "• 全程隔離：A/B 雙液走獨立孔道，僅在零件 ⑥ 末端渦流室瞬間混合。", fontsize=8.0, color="#1E293B")
        ax.text(164, 31, "• 方向防呆：從針筒插片 (325) → 導管止轉槽 → 三角內芯 (136/138) 全程單向防呆。", fontsize=8.0, color="#1E293B")
        ax.text(164, 21, "• 零膠水組裝：紫座採超音波熔接，導管與噴嘴帽採精密過渡／微間隙配合。", fontsize=8.0, color="#1E293B")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 3: CALIPER BENCHMARK
        # ------------------------------------------------------------------
        fig, ax = _new_slide(3, total, "2. 實品卡尺量測基準（Mitutoyo 數位卡尺實測）", "所有外部包絡尺寸皆以實品量測值作為 CAD 建模與開模驗收基準（誤差 0.000 mm）")
        _place_img(ax, assets["cal_3553"], (14, 90, 82, 70), bg="#FFFFFF", border="#CBD5E1")
        ax.text(55, 93, "IMG_3209：紫座總寬 35.53 mm", fontsize=7.4, fontweight="bold", color="#0F172A", ha="center")
        _place_img(ax, assets["cal_1078"], (100, 90, 82, 70), bg="#FFFFFF", border="#CBD5E1")
        ax.text(141, 93, "IMG_3210：紫座縱深 10.78 mm", fontsize=7.4, fontweight="bold", color="#0F172A", ha="center")
        _place_img(ax, assets["cal_398"], (14, 15, 82, 70), bg="#FFFFFF", border="#CBD5E1")
        ax.text(55, 18, "IMG_3211：導管外徑 3.98 mm", fontsize=7.4, fontweight="bold", color="#0F172A", ha="center")
        _place_img(ax, assets["cal_1564"], (100, 15, 82, 70), bg="#FFFFFF", border="#CBD5E1")
        ax.text(141, 18, "IMG_3212：噴嘴帽長 15.64 mm", fontsize=7.4, fontweight="bold", color="#0F172A", ha="center")

        _place_img(ax, assets["cal_586"], (188, 102, 136, 58), bg="#FFFFFF", border="#CBD5E1")
        ax.text(256, 105, "IMG_3213：噴嘴帽最大外徑 5.86 mm", fontsize=7.4, fontweight="bold", color="#0F172A", ha="center")

        # Summary table bottom-right
        tx, ty = 188, 94
        cw2 = [58, 38, 40]
        for i, (w, h_t) in enumerate(zip(cw2, ["量測部位", "實測值", "建議公差"])):
            x_c = tx + sum(cw2[:i])
            ax.add_patch(Rectangle((x_c, ty - 9), w, 9, facecolor="#0F172A", edgecolor="#0F172A"))
            ax.text(x_c + w / 2, ty - 4.5, h_t, fontsize=8.0, fontweight="bold", color="#FFFFFF", ha="center", va="center")
        c_rows = [
            ["紫色翼座總寬 (含卡耳 327)", "35.53 mm", "±0.05 mm"],
            ["紫色翼座縱深 (Y 向)", "10.78 mm", "±0.05 mm"],
            ["四腔 TPU 導管外徑", "Ø3.98 mm", "±0.05 mm"],
            ["透明噴嘴帽總長度", "15.64 mm", "±0.05 mm"],
            ["透明噴嘴帽 12 肋最大外徑", "Ø5.86 mm", "±0.05 mm"],
        ]
        cy = ty - 9
        for r_i, r in enumerate(c_rows):
            cy -= 13.0
            bg = "#F1F5F9" if r_i % 2 == 0 else "#FFFFFF"
            for c_i, (w, val) in enumerate(zip(cw2, r)):
                x_c = tx + sum(cw2[:c_i])
                ax.add_patch(Rectangle((x_c, cy), w, 13.0, facecolor=bg, edgecolor="#CBD5E1", lw=0.5))
                ax.text(x_c + (3 if c_i == 0 else w / 2), cy + 6.5, val, fontsize=7.9,
                        fontweight="bold" if c_i == 1 else "normal",
                        color="#B91C1C" if c_i == 1 else "#1E293B",
                        ha="left" if c_i == 0 else "center", va="center")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 4: PART 1 & PART 2 — PURPLE LUER HUB
        # ------------------------------------------------------------------
        fig, ax = _new_slide(4, total, "3. 零件 ① ②：兩件式紫色魯爾母座 (320 + 322)", "功能：對接雙腔針筒、透過會聚溝槽縮窄雙液孔距，並鎖定導管方向")
        _place_img(ax, assets["part1"], (14, 90, 76, 70), bg="#FFFFFF", border="#CBD5E1")
        ax.text(52, 93, "零件 ①：近端魯爾座 320", fontsize=7.6, fontweight="bold", color="#5B21B6", ha="center")
        _place_img(ax, assets["part2"], (14, 16, 76, 70), bg="#FFFFFF", border="#CBD5E1")
        ax.text(52, 19, "零件 ②：遠端座暨 12 肋套筒 322", fontsize=7.6, fontweight="bold", color="#6D28D9", ha="center")
        _place_img(ax, assets["hub_sec"], (94, 16, 98, 144), bg="#FFFFFF", border="#CBD5E1")
        ax.text(143, 19, "組裝縱剖面（雙魯爾 → 會聚槽 → 導管座）", fontsize=7.4, color="#475569", ha="center")

        _card(ax, 198, 16, 126, 144, "結構規格與開模重點", [
            "【關鍵尺寸】",
            "• 翼座總寬 35.53 × 縱深 10.78 mm",
            "• 雙母魯爾中心距：20.36 mm（ISO 6% 錐度）",
            "• 偏心防呆插片 325：偏心 X=+4.60, 長 15.60 mm",
            "• 12 肋導管套筒：外徑 Ø5.85 / 內孔 Ø4.04 mm",
            "【製造與組裝說明】",
            "• 兩件皆採透紫醫療級 PC 射出成型。",
            "• 對接面設有跑道型「超音波熔接筋」",
            "  將兩條 1.27 mm 會聚流道完全封合隔離。",
            "• 內孔底部設有 0.36×2.60 mm 中央止轉片，",
            "  組裝時插入導管近端槽，確保方向不旋轉。",
        ], accent="#5B21B6")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 5: PART 3 & PART 4 — 4-LUMEN CANNULA & WIRE
        # ------------------------------------------------------------------
        fig, ax = _new_slide(5, total, "4. 零件 ③ ④：四腔可塑形導管 (116) ＋ 定型鋼絲 (164)", "功能：全程隔離輸送 A/B 雙液，並藉由單條退火不鏽鋼絲讓醫師自由彎折定型")
        _place_img(ax, assets["part3"], (14, 24, 78, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(53, 18.5, "零件 ③：四腔 TPU 導管 (Ø3.98×72.96)", fontsize=7.4, fontweight="bold", color="#B45309", ha="center")
        _place_img(ax, assets["quad_sec"], (96, 24, 98, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(145, 18.5, "18:1 四象限微流道橫剖面", fontsize=7.4, color="#475569", ha="center")

        _card(ax, 200, 16, 124, 144, "四腔配置與加工重點", [
            "【四象限孔道配置】",
            "• 左右 2× 流體腔：Ø1.17 mm（中心 ±1.12 mm）",
            "• 上方 +Y 鋼絲腔：Ø0.80 mm（含 Ø0.74 鋼絲）",
            "• 下方 -Y 防呆空腔：Ø1.00 mm（故意加大防呆）",
            "• 外露有效長度：54.50 mm（總長 72.96 mm）",
            "【擠出與二次加工重點】",
            "• 材質：透明 Pellethane 80A–90A 聚醚 TPU。",
            "• 近／遠端中心需切開 0.42 mm 止轉定位槽。",
            "• 遠端左右側切 1.00×1.30 mm 流體釋放缺口，",
            "  讓雙液流出進入三角內芯分流。",
            "• 定型鋼絲 Ø0.74×68.00 mm（304/316L 退火）。",
        ], accent="#D97706")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 6: PART 5 — TRIANGULAR TIP INSERT
        # ------------------------------------------------------------------
        fig, ax = _new_slide(6, total, "5. 零件 ⑤：紫色三角導流內芯 (128)", "功能：將兩股雙液分流至噴嘴帽內壁 3 道弧形通道，並提供防呆對位與銷孔定位")
        _place_img(ax, assets["part5"], (14, 24, 92, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(60, 18.5, "零件 ⑤：3D 結構（三角主體＋雙防呆導柱）", fontsize=7.4, fontweight="bold", color="#6D28D9", ha="center")
        _place_img(ax, assets["insert_sec"], (110, 24, 86, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(153, 18.5, "遠端 3 定位盲孔 / 側面防呆柱視圖", fontsize=7.4, color="#475569", ha="center")

        _card(ax, 202, 16, 122, 144, "微精密射出與防呆重點", [
            "【關鍵尺寸】",
            "• 圓角三角外接圓 Ø4.00 mm（主體長 3.80 mm）",
            "• 近端防呆柱：上 Ø0.72 mm / 下 Ø0.92 mm",
            "  （僅能以單一方向插入導管，無法裝反）",
            "• 遠端面：3 個 Ø0.50 mm 盲孔（深 0.74 mm）",
            "【加工與品質要求】",
            "• 建議材質：透紫醫療級 PC（與紫座同色系）。",
            "• 零件極小（體積約 26.4 mm³），建議採多穴",
            "  精密射出搭配針點進膠或潛伏式進膠。",
            "• 三條平面與導管側流道形成 3 區弧形流道，",
            "  三角表面與分流斜槽須保持光滑無毛邊。",
        ], accent="#7C3AED")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 7: PART 6 — CLEAR ATOMIZING TIP CAP
        # ------------------------------------------------------------------
        fig, ax = _new_slide(7, total, "6. 零件 ⑥：透明遠端霧化噴嘴帽 (142)", "功能：最後一刻將 3 股液流經切線槽匯入渦流室高速旋轉混合，由 Ø0.46 mm 噴孔霧化")
        _place_img(ax, assets["part6"], (14, 24, 66, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(47, 18.5, "零件 ⑥ 透明 3D 結構", fontsize=7.4, fontweight="bold", color="#0369A1", ha="center")
        _place_img(ax, assets["tip_cutaway"], (84, 24, 66, 136), bg="#0D1526", border="#334155")
        ax.text(117, 18.5, "組裝剖切（內含內芯與渦流室）", fontsize=7.2, color="#475569", ha="center")
        _place_img(ax, assets["swirl_sec"], (154, 24, 64, 136), bg="#FFFFFF", border="#CBD5E1")
        ax.text(186, 18.5, "18:1 端壁三切線旋流槽", fontsize=7.2, color="#475569", ha="center")

        _card(ax, 222, 16, 102, 144, "微流道與開模重點", [
            "【外部與配合尺寸】",
            "• 總長 15.64 × 12 肋外徑 Ø5.86 mm",
            "• 光滑前端 Ø5.40 / 內孔 Ø4.04 mm",
            "【內部微旋流特徵】",
            "• 3× 楔形切線槽（寬 0.68→0.26）",
            "• 中央渦流室：Ø1.30 mm",
            "• 3× 導銷 Ø0.44 mm 插入零件 ⑤",
            "• 末端凹碗＋凸嘴與 Ø0.46 噴孔",
            "【開模建議】",
            "• 高透 PC 二板直抽模具。",
            "• 微細切線槽與 Ø0.46 噴孔建議",
            "  採鏡面放電加工鑲件。",
        ], accent="#0284C7")
        pdf.savefig(fig); plt.close(fig)

        # ------------------------------------------------------------------
        # SLIDE 8: VENDOR ACTION ITEMS & LINKS
        # ------------------------------------------------------------------
        fig, ax = _new_slide(8, total, "7. 給加工廠的開模確認與打樣建議", "本階段目標：確認各元件加工可行性、關鍵公差與試產打樣排程")
        _card(ax, 14, 88, 152, 72, "一、製程與公差確認項目", [
            "1. 射出零件 (①②⑤⑥)：確認進膠點位置與澆口殘留（避免影響",
            "   超音波熔接面與末端微流道）；一般公差 ISO 2768-m。",
            "2. 精密微流道 (⑥)：切線槽 0.26 mm 與噴孔 Ø0.46 mm 之放電",
            "   加工公差請評估是否可達 ±0.02 mm。",
            "3. 擠出軟管 (③)：確認四腔擠出模頭與二次切槽治具之對位精度。",
        ], accent="#0F172A")
        _card(ax, 172, 88, 152, 72, "二、試樣與驗證建議", [
            "1. 噴霧驗證：建議先以高解析透明樹脂 (SLA) 或 CNC 製作",
            "   零件 ⑤⑥ 原型，實測雙液霧化扇形角度與防堵膠表現。",
            "2. 氣密與耐壓：零件 ①② 超音波熔接後建議測試 ≥ 3 bar",
            "   推液不滲漏，及雙母魯爾與針筒公魯爾之卡扣拉脫力。",
        ], accent="#059669")

        ax.add_patch(FancyBboxPatch((14, 16), 310, 64, boxstyle="round,pad=1.0", facecolor="#EEF2FF", edgecolor="#4F46E5", lw=0.9))
        ax.text(22, 71, "線上檢視與交付資料清單（可直接提供給廠商工程師）", fontsize=10.5, fontweight="bold", color="#312E81")
        links = [
            "• 3D 互動檢視器（可旋轉／爆炸／剖切）：https://cybricks0025-tech.github.io/surgical-sealant/coseal_mixer_head_viewer.html",
            "• 繁中／英文 4 頁工程藍圖 PDF：PDF/COSEAL混合頭_逆向詳細工程設計圖_RevA.pdf（含 BOM 與剖面詳圖）",
            "• ISO 第三角法 7 頁工程圖 PDF：PDF/coseal_mixer_head_iso_drawings.pdf（總成＋6 件獨立零件）",
            "• 3D 原始圖檔：STEP/coseal_mixer_head_assy.step 及 STEP/coseal_mh_part1..6.step（供 CAD/CAM 直接開模使用）",
        ]
        for i, ln in enumerate(links):
            ax.text(22, 58 - i * 11.0, ln, fontsize=8.3, color="#1E293B", va="center")
        pdf.savefig(fig); plt.close(fig)

    print(f"Wrote PDF deck: {out_pdf}")


def _build_pptx(assets: dict[str, Path], out_pptx: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def _add_bg(slide, hex_rgb: tuple[int, int, int]):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(*hex_rgb)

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
        _rect(slide, 0, 0.92, 13.333, 0.05, (79, 70, 229))
        _txt(slide, 0.45, 0.12, 10.2, 0.42, title, sz=20, bold=True, color=(255, 255, 255))
        _txt(slide, 0.45, 0.54, 11.0, 0.32, sub, sz=11.5, color=(148, 163, 184))
        _txt(slide, 10.8, 0.28, 2.1, 0.35, f"COSEAL 簡報 | {no} / 8", sz=11, bold=True, color=(203, 213, 225), align=PP_ALIGN.RIGHT)
        _txt(slide, 0.45, 7.15, 12.4, 0.25, "參考基準：Baxter COSEAL 0707000909 實品卡尺量測 ＋ US 8,672,237 B2 / Rev. A (2026-12-15)", sz=9.5, color=(100, 116, 139))

    def _fit_pic(slide, path: Path, l, t, w, h):
        if not path.exists():
            return
        im = Image.open(path)
        iw, ih = im.size
        ia, ba = iw / float(ih), w / float(h)
        if ia > ba:
            rw, rh = w, w / ia
        else:
            rh, rw = h, h * ia
        slide.shapes.add_picture(str(path), Inches(l + 0.5 * (w - rw)), Inches(t + 0.5 * (h - rh)), Inches(rw), Inches(rh))

    def _bullet_card(slide, l, t, w, h, title, lines, accent=(79, 70, 229)):
        _rect(slide, l, t, w, h, (255, 255, 255), (203, 213, 225))
        _rect(slide, l, t, w, 0.44, accent)
        _txt(slide, l + 0.18, t + 0.06, w - 0.36, 0.32, title, sz=13.5, bold=True, color=(255, 255, 255))
        _txt(slide, l + 0.20, t + 0.56, w - 0.40, h - 0.65, "\n".join(lines), sz=11.5, color=(30, 41, 59))

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank)
    _add_bg(s1, (11, 17, 32))
    _rect(s1, 0, 0, 0.30, 7.5, (79, 70, 229))
    _txt(s1, 0.9, 1.3, 6.8, 0.7, "COSEAL 標準可塑形混合頭", sz=32, bold=True, color=(255, 255, 255))
    _txt(s1, 0.9, 2.0, 6.8, 0.6, "逆向工程結構與加工說明簡報", sz=26, bold=True, color=(165, 180, 252))
    _txt(s1, 0.9, 2.8, 6.8, 0.45, "給模具／射出／擠出加工廠商之簡易結構導覽與重點規格", sz=14, color=(203, 213, 225))
    _bullet_card(s1, 0.9, 3.6, 6.4, 2.3, "簡報摘要", [
        "• 參考型號：Baxter COSEAL 0707000909（6 件式無膠組裝）",
        "• 量測依據：Mitutoyo 游標卡尺實測 ＋ US 8,672,237 B2",
        "• 隨附檔案：3D 互動檢視器、STEP 檔與兩套 A3 工程圖",
        "• 版本日期：Rev. A（2026-12-15）",
    ], accent=(79, 70, 229))
    _rect(s1, 7.8, 0.7, 5.0, 6.1, (13, 21, 38), (51, 65, 85))
    _fit_pic(s1, assets["hero_dark"], 7.9, 0.8, 4.8, 5.9)

    # Slide 2: Overview
    s2 = prs.slides.add_slide(blank)
    _header(s2, 2, "1. 整體結構總覽（6 件式雙液隔離設計）", "雙液自針筒進入後全程分開，直到最末端 Ø1.30 mm 渦流室才混合霧化")
    _rect(s2, 0.45, 1.15, 5.5, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s2, assets["showcase"], 0.55, 1.25, 5.3, 5.6)
    _bullet_card(s2, 6.2, 1.15, 6.65, 3.7, "6 件式零件清單與加工工藝", [
        "① 近端紫色魯爾母座 (320)｜透紫 PC｜精密射出成型",
        "② 遠端紫座暨 12 肋套筒 (322)｜透紫 PC｜射出＋超音波熔接",
        "③ 四腔可塑形導管 (116)｜Pellethane TPU｜四腔擠出＋二次開槽",
        "④ 退火定型金屬絲 (164)｜304/316L SS｜Ø0.74×68.00 mm 直絲",
        "⑤ 紫色三角導流內芯 (128)｜透紫 PC｜多穴精密射出",
        "⑥ 透明遠端霧化噴嘴帽 (142)｜高透 PC｜二板直抽射出",
    ], accent=(15, 23, 42))
    _bullet_card(s2, 6.2, 5.05, 6.65, 1.9, "設計核心原則", [
        "• 全程隔離：A/B 雙液僅在零件 ⑥ 末端渦流室瞬間混合，防止管內堵膠。",
        "• 單向防呆：偏心插片 (325) → 止轉槽 → 三角雙柱 (136/138) 全程防錯裝。",
        "• 零膠水組裝：紫座採超音波熔接，其餘採過渡／微間隙機械配合。",
    ], accent=(79, 70, 229))

    # Slide 3: Caliper
    s3 = prs.slides.add_slide(blank)
    _header(s3, 3, "2. 實品卡尺量測基準（Mitutoyo 數位卡尺實測）", "所有外部包絡尺寸皆以實品量測值作為 CAD 建模與開模驗收基準")
    _fit_pic(s3, assets["cal_3553"], 0.45, 1.15, 3.4, 2.75)
    _fit_pic(s3, assets["cal_1078"], 4.00, 1.15, 3.4, 2.75)
    _fit_pic(s3, assets["cal_398"], 0.45, 4.15, 3.4, 2.75)
    _fit_pic(s3, assets["cal_1564"], 4.00, 4.15, 3.4, 2.75)
    _fit_pic(s3, assets["cal_586"], 7.65, 1.15, 5.2, 2.55)
    _bullet_card(s3, 7.65, 3.90, 5.2, 3.0, "實測尺寸彙整（CAD 誤差 0.000 mm）", [
        "• 紫色翼座總寬（含卡耳 327）：35.53 ±0.05 mm",
        "• 紫色翼座縱深（Y 向）：10.78 ±0.05 mm",
        "• 四腔 TPU 導管外徑：Ø3.98 ±0.05 mm",
        "• 透明噴嘴帽總長度：15.64 ±0.05 mm",
        "• 透明噴嘴帽 12 肋最大外徑：Ø5.86 ±0.05 mm",
    ], accent=(185, 28, 28))

    # Slide 4: Part 1 & 2
    s4 = prs.slides.add_slide(blank)
    _header(s4, 4, "3. 零件 ① ②：兩件式紫色魯爾母座 (320 + 322)", "對接雙腔針筒、會聚縮窄雙液孔距，並鎖定導管方向")
    _rect(s4, 0.45, 1.15, 3.1, 2.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s4, assets["part1"], 0.55, 1.25, 2.9, 2.6)
    _rect(s4, 0.45, 4.15, 3.1, 2.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s4, assets["part2"], 0.55, 4.25, 2.9, 2.6)
    _rect(s4, 3.75, 1.15, 3.9, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s4, assets["hub_sec"], 3.85, 1.25, 3.7, 5.6)
    _bullet_card(s4, 7.85, 1.15, 5.0, 5.8, "結構規格與開模重點", [
        "• 翼座總寬 35.53 × 縱深 10.78 mm",
        "• 雙母魯爾距 20.36 mm（ISO 80369-7 6% 錐度）",
        "• 偏心防呆插片 325：X=+4.60, 長 15.60 mm",
        "• 12 肋套筒外徑 Ø5.85 / 內孔 Ø4.04 mm",
        "• 對接面採超音波熔接筋封合兩條 1.27 mm 會聚槽",
        "• 內孔底部設 0.36×2.60 mm 止轉片鎖定導管角度",
    ], accent=(91, 33, 182))

    # Slide 5: Part 3 & 4
    s5 = prs.slides.add_slide(blank)
    _header(s5, 5, "4. 零件 ③ ④：四腔可塑形導管 (116) ＋ 定型鋼絲 (164)", "隔離輸送雙液，同時透過退火鋼絲讓醫師彎折塑形")
    _rect(s5, 0.45, 1.15, 3.2, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s5, assets["part3"], 0.55, 1.25, 3.0, 5.6)
    _rect(s5, 3.85, 1.15, 3.9, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s5, assets["quad_sec"], 3.95, 1.25, 3.7, 5.6)
    _bullet_card(s5, 7.95, 1.15, 4.9, 5.8, "四腔配置與加工重點", [
        "• 2× 流體腔：Ø1.17 mm（中心 ±1.12 mm）",
        "• 1× +Y 鋼絲腔：Ø0.80 mm（內含 Ø0.74 鋼絲）",
        "• 1× -Y 防呆空腔：Ø1.00 mm（故意加大防錯裝）",
        "• 外露有效長 54.50 mm（總長 72.96 mm）",
        "• 透明 Pellethane TPU 擠出＋雙端開防呆止轉槽",
        "• 遠端兩側開 1.00×1.30 mm 流體釋放缺口",
    ], accent=(217, 119, 6))

    # Slide 6: Part 5
    s6 = prs.slides.add_slide(blank)
    _header(s6, 6, "5. 零件 ⑤：紫色三角導流內芯 (128)", "將兩股流體導流至噴嘴帽內壁 3 道弧形通道並防止裝反")
    _rect(s6, 0.45, 1.15, 3.6, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s6, assets["part5"], 0.55, 1.25, 3.4, 5.6)
    _rect(s6, 4.25, 1.15, 3.5, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s6, assets["insert_sec"], 4.35, 1.25, 3.3, 5.6)
    _bullet_card(s6, 7.95, 1.15, 4.9, 5.8, "微精密射出與防呆重點", [
        "• 圓角三角外接 Ø4.00 mm（主體長 3.80 mm）",
        "• 近端非對稱導柱：Ø0.72 mm / Ø0.92 mm（單向防呆）",
        "• 遠端面設 3 個 Ø0.50 mm 定位盲孔（深 0.74 mm）",
        "• 體積約 26.4 mm³，建議透紫 PC 多穴精密射出",
        "• 肩部導流斜槽與三角側面需光滑無毛邊",
    ], accent=(124, 58, 237))

    # Slide 7: Part 6
    s7 = prs.slides.add_slide(blank)
    _header(s7, 7, "6. 零件 ⑥：透明遠端霧化噴嘴帽 (142)", "三切線旋流槽匯入 Ø1.30 mm 渦流室高速混合，由 Ø0.46 mm 噴孔霧化")
    _rect(s7, 0.45, 1.15, 2.7, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s7, assets["part6"], 0.55, 1.25, 2.5, 5.6)
    _rect(s7, 3.30, 1.15, 2.7, 5.8, (13, 21, 38), (51, 65, 85))
    _fit_pic(s7, assets["tip_cutaway"], 3.40, 1.25, 2.5, 5.6)
    _rect(s7, 6.15, 1.15, 2.7, 5.8, (255, 255, 255), (203, 213, 225))
    _fit_pic(s7, assets["swirl_sec"], 6.25, 1.25, 2.5, 5.6)
    _bullet_card(s7, 9.05, 1.15, 3.8, 5.8, "微流道與開模重點", [
        "• 15.64 × Ø5.86 mm（12 肋握持）",
        "• 前端 Ø5.40 / 內孔 Ø4.04 mm",
        "• 3× 楔形切線槽 (寬 0.68→0.26)",
        "• 中央渦流室 Ø1.30 mm",
        "• 3× 導銷 Ø0.44 插入零件 ⑤",
        "• 末端凹碗＋凸嘴與 Ø0.46 噴孔",
        "• 高透 PC 二板直抽，微流道建議鏡面放電加工",
    ], accent=(2, 132, 199))

    # Slide 8: Vendor Actions
    s8 = prs.slides.add_slide(blank)
    _header(s8, 8, "7. 給加工廠的開模確認與打樣建議", "確認各元件加工可行性、關鍵公差與試產打樣排程")
    _bullet_card(s8, 0.45, 1.15, 6.05, 2.75, "一、製程與公差確認項目", [
        "1. 射出件 (①②⑤⑥)：確認進膠點與澆口殘留位置（避開熔接線與微流道）。",
        "2. 精密微流道 (⑥)：0.26 mm 切線槽與 Ø0.46 mm 噴孔請評估放電公差 ±0.02 mm。",
        "3. 擠出軟管 (③)：確認四腔擠出模頭與雙端二次切槽治具對位精度。",
    ], accent=(15, 23, 42))
    _bullet_card(s8, 6.80, 1.15, 6.05, 2.75, "二、試樣與驗證建議", [
        "1. 噴霧驗證：建議先以透明 SLA 或 CNC 製作零件 ⑤⑥ 原型測試霧化效果。",
        "2. 氣密耐壓：零件 ①② 超音波熔接後建議實測 ≥3 bar 不滲漏與魯爾拉脫力。",
    ], accent=(5, 150, 105))
    _bullet_card(s8, 0.45, 4.15, 12.4, 2.75, "線上檢視與交付資料清單", [
        "• 3D 互動檢視器（可旋轉／爆炸／剖切）：https://cybricks0025-tech.github.io/surgical-sealant/coseal_mixer_head_viewer.html",
        "• 繁中／英文 4 頁詳細藍圖 PDF：PDF/COSEAL混合頭_逆向詳細工程設計圖_RevA.pdf",
        "• ISO 第三角法 7 頁工程圖 PDF：PDF/coseal_mixer_head_iso_drawings.pdf",
        "• 3D 原始 CAD 圖檔：STEP/coseal_mixer_head_assy.step 及 STEP/coseal_mh_part1..6.step",
    ], accent=(79, 70, 229))

    prs.save(str(out_pptx))
    print(f"Wrote PPTX deck: {out_pptx}")


def main() -> None:
    assets = _prepare_assets()
    out_pdf = ROOT / "PDF" / "COSEAL混合頭_加工廠逆向說明簡報_RevA.pdf"
    out_pptx = ROOT / "PDF" / "COSEAL混合頭_加工廠逆向說明簡報_RevA.pptx"
    _build_pdf(assets, out_pdf)
    _build_pptx(assets, out_pptx)


if __name__ == "__main__":
    main()
