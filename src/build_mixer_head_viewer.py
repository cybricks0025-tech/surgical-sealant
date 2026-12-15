"""Build a zero-CDN standalone interactive WebGL 3D HTML viewer (`coseal_mixer_head_viewer.html`)
directly from the exact OCCT B-Rep solids and feature edges in `STEP/coseal_mixer_head_assy.step`.
"""
from __future__ import annotations

import base64
import json
import math
import struct
from pathlib import Path

from cadgen import read_scene

ROOT = Path(__file__).resolve().parent.parent

PART_META = {
    "part4_shaping_wire_164": {
        "order": 0,
        "zh": "④ 退火定型鋼絲 164",
        "color": [0.78, 0.84, 0.92, 1.0],
        "edge": [0.95, 0.98, 1.00, 0.65],
        "explode": [14.0, 0.0, 4.0],
        "desc": "Ø0.74 × 68.00 mm (304/316L SS)",
    },
    "part5_triangular_insert_128": {
        "order": 1,
        "zh": "⑤ 紫色三角內芯 128",
        "color": [0.74, 0.32, 0.98, 1.0],
        "edge": [0.95, 0.78, 1.00, 0.60],
        "explode": [0.0, 0.0, 24.0],
        "desc": "Ø4.00 三角體 / 雙防呆柱 136,138 / 3 盲孔",
    },
    "part1_proximal_hub_320": {
        "order": 2,
        "zh": "① 近端紫色魯爾座 320",
        "color": [0.52, 0.39, 0.94, 0.92],
        "edge": [0.84, 0.78, 1.00, 0.55],
        "explode": [0.0, 0.0, -22.0],
        "desc": "35.53 × 10.78 / ISO 6% 雙母魯爾 + 偏心插片 325",
    },
    "part2_distal_hub_322": {
        "order": 3,
        "zh": "② 遠端紫座與12肋套筒 322",
        "color": [0.64, 0.56, 0.98, 0.88],
        "edge": [0.86, 0.84, 1.00, 0.52],
        "explode": [0.0, 0.0, -8.0],
        "desc": "會聚流道槽 146/148 + 12肋 Ø5.85 套筒",
    },
    "part3_4lumen_cannula_116": {
        "order": 4,
        "zh": "③ 四腔 TPU 導管 116",
        "color": [0.96, 0.78, 0.28, 0.62],
        "edge": [1.00, 0.90, 0.55, 0.50],
        "explode": [0.0, 0.0, 4.0],
        "desc": "Ø3.98 × 72.96 mm (2流體+1絲+1防呆空腔)",
    },
    "part6_tip_cap_142": {
        "order": 5,
        "zh": "⑥ 透明霧化噴嘴帽 142",
        "color": [0.46, 0.82, 0.98, 0.44],
        "edge": [0.78, 0.95, 1.00, 0.62],
        "explode": [0.0, 0.0, 42.0],
        "desc": "15.64 × Ø5.86 / 3 切線槽 + Ø1.30 渦流室 + Ø0.46 噴孔",
    },
}


def _pack_shape_mesh(shp) -> tuple[str, str, int]:
    """Tessellate a B-Rep shape into flat-shaded quantized int16 positions & int8 normals."""
    verts, tris = shp.tessellate(tolerance=0.04, angular_tolerance=0.25)
    pos_bytes = bytearray()
    nrm_bytes = bytearray()
    tri_count = 0

    for i0, i1, i2 in tris:
        v0, v1, v2 = verts[i0], verts[i1], verts[i2]
        ux, uy, uz = v1.X - v0.X, v1.Y - v0.Y, v1.Z - v0.Z
        vx, vy, vz = v2.X - v0.X, v2.Y - v0.Y, v2.Z - v0.Z
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        mag = math.sqrt(nx * nx + ny * ny + nz * nz)
        if mag < 1e-10:
            continue
        nx, ny, nz = nx / mag, ny / mag, nz / mag
        inx = max(-127, min(127, int(round(nx * 127.0))))
        iny = max(-127, min(127, int(round(ny * 127.0))))
        inz = max(-127, min(127, int(round(nz * 127.0))))

        for v in (v0, v1, v2):
            px = max(-32767, min(32767, int(round(v.X * 100.0))))
            py = max(-32767, min(32767, int(round(v.Y * 100.0))))
            pz = max(-32767, min(32767, int(round(v.Z * 100.0))))
            pos_bytes += struct.pack("<hhh", px, py, pz)
            nrm_bytes += struct.pack("<bbb", inx, iny, inz)
        tri_count += 1

    return (
        base64.b64encode(bytes(pos_bytes)).decode("ascii"),
        base64.b64encode(bytes(nrm_bytes)).decode("ascii"),
        tri_count * 3,
    )


def _pack_shape_edges(shp) -> tuple[str, int]:
    """Sample OCCT B-Rep feature edges into quantized int16 GL_LINES pairs."""
    edge_bytes = bytearray()
    seg_count = 0
    for edge in shp.edges():
        gt = str(edge.geom_type)
        n = 1 if gt.endswith("LINE") else 14
        pts = [edge.position_at(k / float(n)) for k in range(n + 1)]
        for k in range(n):
            p0, p1 = pts[k], pts[k + 1]
            for p in (p0, p1):
                px = max(-32767, min(32767, int(round(p.X * 100.0))))
                py = max(-32767, min(32767, int(round(p.Y * 100.0))))
                pz = max(-32767, min(32767, int(round(p.Z * 100.0))))
                edge_bytes += struct.pack("<hhh", px, py, pz)
            seg_count += 1
    return base64.b64encode(bytes(edge_bytes)).decode("ascii"), seg_count * 2


def build_viewer() -> Path:
    scene = read_scene(ROOT / "STEP/coseal_mixer_head_assy.step")
    parts_data = []
    for leaf in scene.leaves():
        lbl = leaf.label or ""
        meta = PART_META.get(lbl)
        if meta is None:
            continue
        shp = leaf.shape()
        p_b64, n_b64, v_count = _pack_shape_mesh(shp)
        e_b64, e_count = _pack_shape_edges(shp)
        parts_data.append({
            "id": lbl,
            "order": meta["order"],
            "zh": meta["zh"],
            "desc": meta["desc"],
            "color": meta["color"],
            "edgeColor": meta["edge"],
            "explode": meta["explode"],
            "verts": v_count,
            "edgeVerts": e_count,
            "p": p_b64,
            "n": n_b64,
            "e": e_b64,
        })

    parts_data.sort(key=lambda item: item["order"])
    parts_json = json.dumps(parts_data, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="zh-TW" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>COSEAL 標準可塑形混合頭 0707000909｜6 件式 3D B-Rep 結構展示</title>
  <style>
    :root {{
      --bg: #070c18; --panel: rgba(15, 23, 42, 0.94); --card: #1e293b;
      --text: #f8fafc; --muted: #94a3b8; --border: #334155;
      --primary: #818cf8; --primary-fg: #0f172a; --shadow: rgba(0, 0, 0, 0.50);
    }}
    html[data-theme="light"] {{
      --bg: #e2e8f0; --panel: rgba(255, 255, 255, 0.96); --card: #f8fafc;
      --text: #0f172a; --muted: #475569; --border: #cbd5e1;
      --primary: #4f46e5; --primary-fg: #ffffff; --shadow: rgba(15, 23, 42, 0.14);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "PingFang TC", "Noto Sans TC", sans-serif; }}
    html, body {{ height: 100%; width: 100%; background: var(--bg); color: var(--text); overflow: hidden; }}
    .app {{ display: flex; flex-direction: column; height: 100vh; width: 100vw; padding: 10px 14px; gap: 8px; }}
    .topbar, .bottombar {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px;
      padding: 8px 12px; box-shadow: 0 4px 16px var(--shadow);
    }}
    .brand {{ display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }}
    .brand h1 {{ font-size: 14.5px; font-weight: 800; }}
    .badge {{ font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px; background: #4f46e5; color: #fff; }}
    .nav-a {{
      font-size: 11px; font-weight: 700; text-decoration: none; color: var(--primary);
      border: 1px solid var(--border); padding: 3px 9px; border-radius: 999px; background: var(--card);
    }}
    .nav-a:hover {{ background: var(--primary); color: var(--primary-fg); }}
    .btn-row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 5px; }}
    .btn {{
      font-size: 11.5px; font-weight: 600; padding: 4px 9px; border-radius: 8px;
      border: 1px solid var(--border); background: var(--card); color: var(--text); cursor: pointer;
    }}
    .btn:hover {{ opacity: 0.88; }}
    .btn.active {{ background: var(--primary); color: var(--primary-fg); border-color: var(--primary); }}
    .viewport {{
      position: relative; flex: 1; min-height: 260px; border-radius: 12px; overflow: hidden;
      border: 1px solid var(--border); box-shadow: 0 8px 24px var(--shadow); background: #0b1122;
    }}
    #glcanvas {{ width: 100%; height: 100%; display: block; cursor: grab; }}
    #glcanvas:active {{ cursor: grabbing; }}
    .hud {{
      position: absolute; top: 10px; left: 12px; max-width: 590px; pointer-events: none;
      background: var(--panel); color: var(--text); border: 1px solid var(--border);
      border-radius: 10px; padding: 7px 12px; backdrop-filter: blur(8px);
    }}
    .hud-title {{ font-size: 12.5px; font-weight: 700; color: var(--text); }}
    .hud-sub {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
    .hint {{
      position: absolute; bottom: 10px; right: 12px; pointer-events: none;
      background: var(--panel); color: var(--muted); border: 1px solid var(--border);
      border-radius: 8px; padding: 3px 9px; font-size: 11px;
    }}
    .slider-wrap {{ display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--muted); flex: 1; min-width: 180px; }}
    .slider-wrap input {{ flex: 1; max-width: 220px; accent-color: var(--primary); cursor: pointer; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: var(--text); width: 38px; text-align: right; }}
    .specs {{ display: flex; flex-wrap: wrap; gap: 6px; font-size: 11px; color: var(--muted); }}
    .spec-pill {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 3px 8px; }}
    .spec-pill b {{ color: var(--text); }}
  </style>
</head>
<body>
  <div class="app">
    <div class="topbar">
      <div class="brand">
        <h1>COSEAL 混合頭 (0707000909)｜6 件式 3D B-Rep 結構</h1>
        <span class="badge">深色高對比・實測卡尺＋US 8,672,237 B2</span>
        <a class="nav-a" href="index.html">← 返回主目錄</a>
        <a class="nav-a" href="PDF/COSEAL混合頭_逆向詳細工程設計圖_RevA.pdf" target="_blank">📐 繁中藍圖 (4頁)</a>
        <a class="nav-a" href="PDF/coseal_mixer_head_iso_drawings.pdf" target="_blank">📄 ISO 工程圖 (7頁)</a>
        <a class="nav-a" href="assets/mh_sheets/mh_sheet_4.png" target="_blank">🌀 末端旋流剖面圖</a>
      </div>
      <div class="btn-row" id="preset-row">
        <button data-preset="all" class="btn active">全覽總成</button>
        <button data-preset="hub" class="btn">雙件紫座 (320+322)</button>
        <button data-preset="shaft" class="btn">四腔管＋鋼絲</button>
        <button data-preset="tip" class="btn">末端微旋流 (128+142)</button>
      </div>
      <div class="btn-row" id="part-toggles"></div>
    </div>

    <div class="viewport">
      <canvas id="glcanvas"></canvas>
      <div class="hud">
        <div id="hud-title" class="hud-title">全覽總成｜35.53 × 10.78 × 102.24 mm（6 件零干涉 B-Rep 模型）</div>
        <div id="hud-sub" class="hud-sub">高對比深色視窗＋B-Rep 特徵邊線；切換「Y=0 / X=0 剖切」與「爆炸拆解」檢視雙液流道與三切線旋流槽。</div>
      </div>
      <div class="hint">左鍵旋轉 · 右鍵/Shift+拖曳平移 · 滾輪縮放</div>
    </div>

    <div class="bottombar">
      <label class="slider-wrap">
        <span>爆炸拆解</span>
        <input id="explode-slider" type="range" min="0" max="100" value="0" />
        <span id="explode-val" class="mono">0%</span>
      </label>
      <div class="btn-row">
        <button id="btn-edges" class="btn active">邊緣輪廓線: 開</button>
        <button id="btn-xray" class="btn">透明透視: 關</button>
        <button id="btn-cut-y" class="btn">Y=0 剖切: 關</button>
        <button id="btn-cut-x" class="btn">X=0 剖切: 關</button>
        <button id="btn-rot" class="btn active">自動旋轉: 開</button>
        <button id="btn-theme" class="btn active">🌙 深色模式</button>
      </div>
      <div class="specs">
        <div class="spec-pill">翼座: <b>35.53 × 10.78 mm</b></div>
        <div class="spec-pill">導管: <b>Ø3.98 mm (4腔)</b></div>
        <div class="spec-pill">噴嘴帽: <b>15.64 × Ø5.86</b></div>
        <div class="spec-pill">噴孔: <b>Ø0.46 mm</b></div>
      </div>
    </div>
  </div>

<script>
const PARTS = {parts_json};

(function() {{
  const canvas = document.getElementById('glcanvas');
  const gl = canvas.getContext('webgl', {{ antialias: true, alpha: false }});
  if (!gl) return;

  function decodeB64(b64, TypedArr) {{
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new TypedArr(bytes.buffer);
  }}

  const vsSolid = `
    attribute vec3 aPos;
    attribute vec3 aNorm;
    uniform mat4 uProj;
    uniform mat4 uView;
    uniform vec3 uOffset;
    varying vec3 vWorld;
    varying vec3 vLocal;
    varying vec3 vNorm;
    void main() {{
      vLocal = aPos;
      vec3 wp = aPos + uOffset;
      vWorld = wp;
      vNorm = aNorm;
      gl_Position = uProj * uView * vec4(wp, 1.0);
    }}
  `;
  const fsSolid = `
    precision mediump float;
    varying vec3 vWorld;
    varying vec3 vLocal;
    varying vec3 vNorm;
    uniform vec4 uColor;
    uniform vec3 uEye;
    uniform float uCutY;
    uniform float uCutX;
    void main() {{
      if (uCutY > 0.5 && vLocal.y < 0.0) discard;
      if (uCutX > 0.5 && vLocal.x < 0.0) discard;
      vec3 N = normalize(vNorm);
      if (!gl_FrontFacing) N = -N;
      vec3 L1 = normalize(vec3(0.55, -0.65, 0.72));
      vec3 L2 = normalize(vec3(-0.65, 0.55, -0.35));
      vec3 V = normalize(uEye - vWorld);
      float d1 = max(dot(N, L1), 0.0);
      float d2 = max(dot(N, L2), 0.0);
      vec3 H = normalize(L1 + V);
      float spec = pow(max(dot(N, H), 0.0), 42.0) * 0.42;
      float fres = pow(1.0 - max(dot(N, V), 0.0), 2.1) * 0.30;
      float hemi = 0.44 + 0.14 * N.z;
      vec3 col = uColor.rgb * (hemi + 0.56 * d1 + 0.30 * d2) + vec3(spec + fres);
      if (!gl_FrontFacing) col *= 0.80;
      gl_FragColor = vec4(clamp(col, 0.0, 1.0), uColor.a);
    }}
  `;

  const vsEdge = `
    attribute vec3 aPos;
    uniform mat4 uProj;
    uniform mat4 uView;
    uniform vec3 uOffset;
    varying vec3 vLocal;
    void main() {{
      vLocal = aPos;
      gl_Position = uProj * uView * vec4(aPos + uOffset, 1.0);
    }}
  `;
  const fsEdge = `
    precision mediump float;
    varying vec3 vLocal;
    uniform vec4 uColor;
    uniform float uCutY;
    uniform float uCutX;
    void main() {{
      if (uCutY > 0.5 && vLocal.y < 0.0) discard;
      if (uCutX > 0.5 && vLocal.x < 0.0) discard;
      gl_FragColor = uColor;
    }}
  `;

  function buildProg(vSrc, fSrc, label) {{
    const s1 = gl.createShader(gl.VERTEX_SHADER); gl.shaderSource(s1, vSrc); gl.compileShader(s1);
    if (!gl.getShaderParameter(s1, gl.COMPILE_STATUS)) {{
      console.error(label, 'VS compile error:', gl.getShaderInfoLog(s1));
    }}
    const s2 = gl.createShader(gl.FRAGMENT_SHADER); gl.shaderSource(s2, fSrc); gl.compileShader(s2);
    if (!gl.getShaderParameter(s2, gl.COMPILE_STATUS)) {{
      console.error(label, 'FS compile error:', gl.getShaderInfoLog(s2));
    }}
    const p = gl.createProgram(); gl.attachShader(p, s1); gl.attachShader(p, s2); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {{
      console.error(label, 'Program link error:', gl.getProgramInfoLog(p));
    }}
    return p;
  }}

  const progSolid = buildProg(vsSolid, fsSolid, 'solid');
  const locS = {{
    aPos: gl.getAttribLocation(progSolid, 'aPos'),
    aNorm: gl.getAttribLocation(progSolid, 'aNorm'),
    uProj: gl.getUniformLocation(progSolid, 'uProj'),
    uView: gl.getUniformLocation(progSolid, 'uView'),
    uOffset: gl.getUniformLocation(progSolid, 'uOffset'),
    uColor: gl.getUniformLocation(progSolid, 'uColor'),
    uEye: gl.getUniformLocation(progSolid, 'uEye'),
    uCutY: gl.getUniformLocation(progSolid, 'uCutY'),
    uCutX: gl.getUniformLocation(progSolid, 'uCutX'),
  }};

  const progEdge = buildProg(vsEdge, fsEdge, 'edge');
  const locE = {{
    aPos: gl.getAttribLocation(progEdge, 'aPos'),
    uProj: gl.getUniformLocation(progEdge, 'uProj'),
    uView: gl.getUniformLocation(progEdge, 'uView'),
    uOffset: gl.getUniformLocation(progEdge, 'uOffset'),
    uColor: gl.getUniformLocation(progEdge, 'uColor'),
    uCutY: gl.getUniformLocation(progEdge, 'uCutY'),
    uCutX: gl.getUniformLocation(progEdge, 'uCutX'),
  }};

  const meshes = PARTS.map(p => {{
    const pArr = decodeB64(p.p, Int16Array);
    const nArr = decodeB64(p.n, Int8Array);
    const eArr = decodeB64(p.e, Int16Array);
    const pos = new Float32Array(pArr.length);
    const nrm = new Float32Array(nArr.length);
    const edg = new Float32Array(eArr.length);
    for (let i = 0; i < pArr.length; i++) pos[i] = pArr[i] * 0.01;
    for (let i = 0; i < nArr.length; i++) nrm[i] = nArr[i] / 127.0;
    for (let i = 0; i < eArr.length; i++) edg[i] = eArr[i] * 0.01;

    const pBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, pBuf); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.STATIC_DRAW);
    const nBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, nBuf); gl.bufferData(gl.ARRAY_BUFFER, nrm, gl.STATIC_DRAW);
    const eBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, eBuf); gl.bufferData(gl.ARRAY_BUFFER, edg, gl.STATIC_DRAW);

    return {{ ...p, visible: true, pBuf, nBuf, eBuf }};
  }});

  const toggleBox = document.getElementById('part-toggles');
  meshes.forEach(m => {{
    const btn = document.createElement('button');
    btn.className = 'btn active';
    btn.textContent = m.zh;
    btn.title = m.desc;
    btn.onclick = () => {{
      m.visible = !m.visible;
      btn.classList.toggle('active', m.visible);
    }};
    toggleBox.appendChild(btn);
  }});

  let yaw = 0.65, pitch = 0.35, dist = 185.0;
  let target = [0, 0, 35.5];
  let explode = 0.0, showEdges = true, xray = false, cutY = false, cutX = false, autoRot = true, darkTheme = true;

  const PRESETS = {{
    all:   {{ target: [0, 0, 35.5], dist: 185, yaw: 0.65, pitch: 0.35, title: '全覽總成｜35.53 × 10.78 × 102.24 mm（6 件零干涉 B-Rep 模型）' }},
    hub:   {{ target: [0, 0, 1.0],  dist: 50,  yaw: 0.55, pitch: 0.42, title: '雙件紫色魯爾座 (320+322)｜ISO 6% 母魯爾＋偏心插片 325＋1.27mm 會聚槽' }},
    shaft: {{ target: [0, 0, 44.0], dist: 72,  yaw: 0.90, pitch: 0.25, title: '四腔可塑形導管 (116) ＋ 定型鋼絲 (164)｜Ø3.98 mm（2流體 + 1絲 + 1空腔）' }},
    tip:   {{ target: [0, 0, 79.5], dist: 24,  yaw: 0.72, pitch: 0.48, title: '末端微旋流霧化組件 (128+142)｜三角內芯＋3 切線旋流槽＋Ø1.30 渦流室＋Ø0.46 噴孔' }},
  }};

  document.querySelectorAll('#preset-row .btn').forEach(b => {{
    b.onclick = () => {{
      document.querySelectorAll('#preset-row .btn').forEach(x => x.classList.remove('active'));
      b.classList.add('active');
      const pr = PRESETS[b.dataset.preset];
      target = [...pr.target]; dist = pr.dist; yaw = pr.yaw; pitch = pr.pitch;
      document.getElementById('hud-title').textContent = pr.title;
    }};
  }});

  const expSlider = document.getElementById('explode-slider');
  expSlider.oninput = () => {{
    explode = parseFloat(expSlider.value) / 100.0;
    document.getElementById('explode-val').textContent = expSlider.value + '%';
  }};
  document.getElementById('btn-edges').onclick = (e) => {{
    showEdges = !showEdges; e.target.classList.toggle('active', showEdges);
    e.target.textContent = '邊緣輪廓線: ' + (showEdges ? '開' : '關');
  }};
  document.getElementById('btn-xray').onclick = (e) => {{
    xray = !xray; e.target.classList.toggle('active', xray);
    e.target.textContent = '透明透視: ' + (xray ? '開' : '關');
  }};
  document.getElementById('btn-cut-y').onclick = (e) => {{
    cutY = !cutY; e.target.classList.toggle('active', cutY);
    e.target.textContent = 'Y=0 剖切: ' + (cutY ? '開' : '關');
  }};
  document.getElementById('btn-cut-x').onclick = (e) => {{
    cutX = !cutX; e.target.classList.toggle('active', cutX);
    e.target.textContent = 'X=0 剖切: ' + (cutX ? '開' : '關');
  }};
  document.getElementById('btn-rot').onclick = (e) => {{
    autoRot = !autoRot; e.target.classList.toggle('active', autoRot);
    e.target.textContent = '自動旋轉: ' + (autoRot ? '開' : '關');
  }};
  document.getElementById('btn-theme').onclick = (e) => {{
    darkTheme = !darkTheme;
    document.documentElement.setAttribute('data-theme', darkTheme ? 'dark' : 'light');
    e.target.classList.toggle('active', darkTheme);
    e.target.textContent = darkTheme ? '🌙 深色模式' : '☀️ 淺色模式';
  }};

  let dragging = false, panning = false, lx = 0, ly = 0;
  canvas.oncontextmenu = e => e.preventDefault();
  canvas.onmousedown = e => {{ dragging = true; panning = (e.button === 2 || e.shiftKey); lx = e.clientX; ly = e.clientY; }};
  window.onmouseup = () => {{ dragging = false; }};
  window.onmousemove = e => {{
    if (!dragging) return;
    const dx = e.clientX - lx, dy = e.clientY - ly;
    lx = e.clientX; ly = e.clientY;
    if (panning) target[2] += dy * dist * 0.002;
    else {{
      yaw += dx * 0.008;
      pitch = Math.max(-1.45, Math.min(1.45, pitch + dy * 0.008));
    }}
  }};
  canvas.onwheel = e => {{
    e.preventDefault();
    dist = Math.max(8, Math.min(260, dist * (1 + e.deltaY * 0.001)));
  }};

  function mat4Perspective(fov, asp, n, f) {{
    const t = 1.0 / Math.tan(fov * 0.5);
    return new Float32Array([t/asp,0,0,0, 0,t,0,0, 0,0,(f+n)/(n-f),-1, 0,0,(2*f*n)/(n-f),0]);
  }}
  function mat4LookAt(eye, ctr, up) {{
    let zx = eye[0]-ctr[0], zy = eye[1]-ctr[1], zz = eye[2]-ctr[2];
    let l = Math.hypot(zx, zy, zz); zx/=l; zy/=l; zz/=l;
    let xx = up[1]*zz - up[2]*zy, xy = up[2]*zx - up[0]*zz, xz = up[0]*zy - up[1]*zx;
    l = Math.hypot(xx, xy, xz); xx/=l; xy/=l; xz/=l;
    let yx = zy*xz - zz*xy, yy = zz*xx - zx*xz, yz = zx*xy - zy*xx;
    return new Float32Array([
      xx, yx, zx, 0, xy, yy, zy, 0, xz, yz, zz, 0,
      -(xx*eye[0]+xy*eye[1]+xz*eye[2]), -(yx*eye[0]+yy*eye[1]+yz*eye[2]), -(zx*eye[0]+zy*eye[1]+zz*eye[2]), 1
    ]);
  }}

  function frame() {{
    const dpr = window.devicePixelRatio || 1;
    const w = Math.floor(canvas.clientWidth * dpr);
    const h = Math.floor(canvas.clientHeight * dpr);
    if (canvas.width !== w || canvas.height !== h) {{ canvas.width = w; canvas.height = h; }}
    gl.viewport(0, 0, w, h);

    if (autoRot && !dragging) yaw += 0.004;

    if (darkTheme) gl.clearColor(0.043, 0.067, 0.133, 1.0);
    else gl.clearColor(0.796, 0.835, 0.882, 1.0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);

    const ex = target[0] + dist * Math.cos(pitch) * Math.cos(yaw);
    const ey = target[1] + dist * Math.cos(pitch) * Math.sin(yaw);
    const ez = target[2] + dist * Math.sin(pitch);
    const eye = [ex, ey, ez];
    const proj = mat4Perspective(0.62, w / Math.max(1, h), 0.5, 600.0);
    const view = mat4LookAt(eye, target, [0, 0, 1]);

    // 1. Draw shaded B-Rep solids
    gl.useProgram(progSolid);
    gl.uniformMatrix4fv(locS.uProj, false, proj);
    gl.uniformMatrix4fv(locS.uView, false, view);
    gl.uniform3fv(locS.uEye, eye);
    gl.uniform1f(locS.uCutY, cutY ? 1.0 : 0.0);
    gl.uniform1f(locS.uCutX, cutX ? 1.0 : 0.0);
    gl.enableVertexAttribArray(locS.aPos);
    gl.enableVertexAttribArray(locS.aNorm);

    for (const m of meshes) {{
      if (!m.visible) continue;
      let alpha = m.color[3];
      const isHubOrCap = (m.id.includes('part1') || m.id.includes('part2') || m.id.includes('part3') || m.id.includes('part6'));
      if (xray && isHubOrCap) alpha = Math.min(alpha, 0.44);
      const isGlass = (alpha < 0.80);
      gl.depthMask(!isGlass);
      gl.uniform3f(locS.uOffset, m.explode[0]*explode, m.explode[1]*explode, m.explode[2]*explode);
      gl.uniform4f(locS.uColor, m.color[0], m.color[1], m.color[2], alpha);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.pBuf);
      gl.vertexAttribPointer(locS.aPos, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.nBuf);
      gl.vertexAttribPointer(locS.aNorm, 3, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, m.verts);
    }}

    // 2. Draw crisp OCCT B-Rep feature edges
    if (showEdges) {{
      gl.useProgram(progEdge);
      if (locS.aNorm >= 0) gl.disableVertexAttribArray(locS.aNorm);
      gl.uniformMatrix4fv(locE.uProj, false, proj);
      gl.uniformMatrix4fv(locE.uView, false, view);
      gl.uniform1f(locE.uCutY, cutY ? 1.0 : 0.0);
      gl.uniform1f(locE.uCutX, cutX ? 1.0 : 0.0);
      gl.enableVertexAttribArray(locE.aPos);
      gl.depthMask(false);
      for (const m of meshes) {{
        if (!m.visible) continue;
        gl.uniform3f(locE.uOffset, m.explode[0]*explode, m.explode[1]*explode, m.explode[2]*explode);
        if (darkTheme) gl.uniform4fv(locE.uColor, m.edgeColor);
        else gl.uniform4f(locE.uColor, 0.12, 0.16, 0.24, 0.55);
        gl.bindBuffer(gl.ARRAY_BUFFER, m.eBuf);
        gl.vertexAttribPointer(locE.aPos, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.LINES, 0, m.edgeVerts);
      }}
    }}

    gl.depthMask(true);
    requestAnimationFrame(frame);
  }}
  requestAnimationFrame(frame);
}})();
</script>
</body>
</html>
"""
    out = ROOT / "coseal_mixer_head_viewer.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size / 1024:.1f} KB, {sum(p['verts']//3 for p in parts_data)} tris, {sum(p['edgeVerts']//2 for p in parts_data)} edge segments)")
    return out


if __name__ == "__main__":
    build_viewer()
