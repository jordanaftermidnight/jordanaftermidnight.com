#!/usr/bin/env node
// Eurorack replacement-panel generator. No dependencies.
//
//   node hardware/panels/build.mjs            build every layout in layouts/
//   node hardware/panels/build.mjs skies      build one layout
//
// For each layout it writes, into out/:
//   <id>.fab.svg      outline + every cut, 1:1 in mm, no artwork (laser / CNC / panel services)
//   <id>.dxf          the same geometry as DXF R12 (layers OUTLINE, HOLES), origin bottom-left
//   <id>.preview.svg  1:1 drill template + artwork draft (labels, knob footprints, crosshairs)
// and also out/index.html (gallery + check report) and MEASURE.md (the checklist for your calipers).
//
// The build fails (exit 1) if any geometry check errors. Warnings are printed and listed in the gallery.
// Coordinates in layouts are mm from the panel's top-left corner, y pointing down
// (the DXF flips y so its origin is the bottom-left, as most panel CAD expects).

import { readFileSync, writeFileSync, readdirSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const LAYOUTS = join(HERE, 'layouts');
const OUT = join(HERE, 'out');

// ── Eurorack mechanics (Doepfer A-100 construction details, doepfer.de/a100_man/a100m_e.htm) ──
export const PANEL_H = 128.5;
export const HP_MM = 5.08;
export const DOEPFER_WIDTH = { 1: 5.0, 1.5: 7.5, 2: 9.8, 4: 20.0, 6: 30.0, 8: 40.3, 10: 50.5, 12: 60.6, 14: 70.8, 16: 80.9, 18: 91.3, 20: 101.3, 21: 106.3, 22: 111.4, 28: 141.9, 42: 213.0 };
const MOUNT_X0 = 7.5;        // first hole, from the left edge
const MOUNT_Y = 3.0;         // from top and bottom edges
const MOUNT_D = 3.2;         // M3 clearance
const SCREW_HEAD_R = 2.9;    // M3 oval head (DIN 7985) is ~5.5–6 mm across
// Typical eurorack PCBs are ≤ 108–110 mm tall and centred, so anything mounted on the PCB
// (and therefore any hole for it) should sit between these lines.
const PCB_ZONE = [10.0, 118.5];
const MIN_WEB = 1.2;         // minimum material between two cut-outs (mm)
const MIN_EDGE = 1.5;        // minimum material between a cut-out and the panel edge (mm)
const LABEL_CLEAR = 0.2;     // printed legend ↔ knob/nut footprint clearance (mm)

// ── part library: drill sizes from Mutable Instruments' PCB-panel tech note (jacks 6.5, pots 7.5,
// LEDs 3.1); everything else is a starting value to confirm with calipers (see MEASURE.md). ──
export const PARTS = {
  jack:   { shape: 'circle', d: 6.5, foot: 8.0, lpos: 'a', what: '3.5 mm jack' },
  pot:    { shape: 'circle', d: 7.5, foot: 10, lpos: 'a', what: 'potentiometer (M7 bushing)' },
  led:    { shape: 'circle', d: 3.1, foot: 3.1, lpos: 'n', what: '3 mm LED / light pipe' },
  button: { shape: 'circle', d: 7.0, foot: 7.0, lpos: 'a', what: 'push button' },
  toggle: { shape: 'circle', d: 6.4, foot: 9.0, lpos: 'a', what: 'sub-mini toggle (1/4" bushing)' },
  trim:   { shape: 'circle', d: 4.0, foot: 4.0, lpos: 'n', what: 'trimmer access hole' },
  slider: { shape: 'slot',   w: 3.2, h: 30, lpos: 'a', what: 'slide-pot slot' },
  switch: { shape: 'rrect',  w: 4, h: 8, r: 0.5, lpos: 'a', what: 'slide-switch window' },
  usbc:   { shape: 'slot',   w: 9.4, h: 3.8, lpos: 'n', what: 'USB-C opening' },
};

const r2 = (v) => Math.round(v * 1000) / 1000;
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// Resolve a layout part against the library: returns {shape, d|w,h,r, foot (radius-ish), ...}
function resolve(p) {
  const lib = PARTS[p.type];
  if (!lib) throw new Error(`unknown part type "${p.type}" (${p.id})`);
  const q = { ...lib, ...p };
  if (q.shape === 'circle') q.footR = Math.max(q.d, q.foot ?? q.d) / 2;
  else q.footR = Math.max(q.w, q.h) / 2;
  return q;
}

// Polygon approximation of a cut (used for the clearance checks), y down.
function outlinePts(q, n = 96) {
  const pts = [];
  if (q.shape === 'circle') {
    for (let i = 0; i < n; i++) { const a = (2 * Math.PI * i) / n; pts.push([q.x + (q.d / 2) * Math.cos(a), q.y + (q.d / 2) * Math.sin(a)]); }
    return pts;
  }
  const r = q.shape === 'slot' ? Math.min(q.w, q.h) / 2 : (q.r ?? 0);
  const hw = q.w / 2 - r, hh = q.h / 2 - r;
  const corners = [[hw, hh, 0], [-hw, hh, Math.PI / 2], [-hw, -hh, Math.PI], [hw, -hh, 1.5 * Math.PI]];
  const k = Math.max(2, n / 4);
  for (const [cx, cy, a0] of corners) for (let i = 0; i <= k; i++) {
    const a = a0 + (Math.PI / 2) * (i / k);
    pts.push([q.x + cx + r * Math.cos(a), q.y + cy + r * Math.sin(a)]);
  }
  return pts;
}
function bbox(q) {
  if (q.shape === 'circle') return [q.x - q.d / 2, q.y - q.d / 2, q.x + q.d / 2, q.y + q.d / 2];
  return [q.x - q.w / 2, q.y - q.h / 2, q.x + q.w / 2, q.y + q.h / 2];
}
function insidePoly(pt, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < ((xj - xi) * (pt[1] - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
}
function segDist(p, a, b) {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)));
  return Math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy));
}
// Minimum gap between two cut outlines; negative if they overlap.
function gap(A, B) {
  if (A.some((p) => insidePoly(p, B)) || B.some((p) => insidePoly(p, A))) return -1;
  let m = Infinity;
  for (const p of A) for (let j = 0; j < B.length; j++) m = Math.min(m, segDist(p, B[j], B[(j + 1) % B.length]));
  return m;
}

export function mountHoles(L, width) {
  const spec = L.mount ?? (L.hp <= 10 ? 'left' : 'four');
  if (Array.isArray(spec)) return spec.map(([x, y]) => ({ x, y }));
  const top = MOUNT_Y, bot = PANEL_H - MOUNT_Y;
  const n = Math.floor((width - MOUNT_X0 - MOUNT_X0 + 0.5) / HP_MM); // furthest grid step that keeps the hole ~7.5 mm from the right edge
  const xr = MOUNT_X0 + n * HP_MM;
  if (spec === 'left') return [{ x: MOUNT_X0, y: top }, { x: MOUNT_X0, y: bot }];
  if (spec === 'diagonal') return [{ x: MOUNT_X0, y: top }, { x: xr, y: bot }];
  return [{ x: MOUNT_X0, y: top }, { x: xr, y: top }, { x: MOUNT_X0, y: bot }, { x: xr, y: bot }];
}

export function check(L) {
  const errors = [], warnings = [];
  const width = L.width ?? DOEPFER_WIDTH[L.hp];
  if (width == null) errors.push(`no Doepfer width for ${L.hp} HP: set "width"`);
  else if (L.width != null && Math.abs(L.width - DOEPFER_WIDTH[L.hp]) > 1e-6) warnings.push(`width ${L.width} mm overrides the Doepfer ${L.hp} HP width ${DOEPFER_WIDTH[L.hp]} mm`);
  const parts = L.parts.map(resolve);
  const ids = new Set();
  for (const q of parts) { if (ids.has(q.id)) errors.push(`duplicate id ${q.id}`); ids.add(q.id); }

  // expected inventory (from the manufacturer's quick start guide)
  if (L.expect) for (const [type, n] of Object.entries(L.expect)) {
    const got = parts.filter((q) => q.type === type && !q.mod).length;
    if (got !== n) errors.push(`expected ${n} × ${type}, layout has ${got}`);
  }
  const mounts = mountHoles(L, width).map((m) => ({ ...m, shape: 'circle', d: MOUNT_D, id: `mount@${m.x.toFixed(2)},${m.y}` }));
  for (const m of mounts) if (Math.abs((m.x - MOUNT_X0) / HP_MM - Math.round((m.x - MOUNT_X0) / HP_MM)) > 1e-6) errors.push(`${m.id} is off the 5.08 mm grid`);

  const cuts = [...parts, ...mounts];
  for (const q of parts) {
    const [x0, y0, x1, y1] = bbox(q);
    if (x0 < MIN_EDGE || y0 < MIN_EDGE || x1 > width - MIN_EDGE || y1 > PANEL_H - MIN_EDGE) errors.push(`${q.id}: cut is within ${MIN_EDGE} mm of the panel edge`);
    if (y0 < PCB_ZONE[0] || y1 > PCB_ZONE[1]) warnings.push(`${q.id}: cut reaches outside y ${PCB_ZONE[0]}–${PCB_ZONE[1]} mm (rail / PCB-height zone) — check it clears the rails`);
    for (const m of mounts) {
      const d = Math.hypot(q.x - m.x, q.y - m.y) - q.footR - SCREW_HEAD_R;
      if (d < 0.5) warnings.push(`${q.id}: footprint comes within ${d.toFixed(2)} mm of the screw head at ${m.id}`);
    }
  }
  const polys = cuts.map((q) => outlinePts(q));
  for (let i = 0; i < cuts.length; i++) for (let j = i + 1; j < cuts.length; j++) {
    const g = gap(polys[i], polys[j]);
    if (g < MIN_WEB) errors.push(`${cuts[i].id} ↔ ${cuts[j].id}: only ${g < 0 ? 'overlapping' : g.toFixed(2) + ' mm'} of material between cuts (min ${MIN_WEB})`);
  }
  // knob skirts / nuts colliding (front-of-panel clearance)
  for (let i = 0; i < parts.length; i++) for (let j = i + 1; j < parts.length; j++) {
    const a = parts[i], b = parts[j];
    if (a.shape !== 'circle' || b.shape !== 'circle') continue;
    const g = Math.hypot(a.x - b.x, a.y - b.y) - a.footR - b.footR;
    if (g < 0.3) warnings.push(`${a.id} ↔ ${b.id}: knob/nut footprints are ${g.toFixed(2)} mm apart (fingers / nut wrench)`);
  }
  // printed legends: label boxes must not sit on another part's footprint, a screw head or another legend
  const boxes = [];
  for (const q of parts) { const b = q.label ? labelBox(q) : null; if (b) boxes.push({ ...b, own: q.id, what: `label "${q.label}"` }); }
  for (const t of L.texts ?? []) boxes.push({ ...textBox(t.x, t.y, t.text, t.size ?? 1.8, t.anchor ?? 'middle'), own: null, what: `text "${t.text}"` });
  const solids = [...parts, ...mounts.map((m) => ({ ...m, footR: SCREW_HEAD_R }))];
  for (const b of boxes) {
    if (b.x0 < 0.5 || b.x1 > width - 0.5) warnings.push(`${b.what}: runs off the panel (x ${b.x0.toFixed(1)}–${b.x1.toFixed(1)})`);
    for (const q of solids) {
      if (q.id === b.own) continue;
      const hit = q.shape === 'circle'
        ? Math.hypot(q.x - Math.max(b.x0, Math.min(q.x, b.x1)), q.y - Math.max(b.y0, Math.min(q.y, b.y1))) < q.footR + LABEL_CLEAR
        : (([x0, y0, x1, y1]) => b.x0 < x1 + LABEL_CLEAR && b.x1 > x0 - LABEL_CLEAR && b.y0 < y1 + LABEL_CLEAR && b.y1 > y0 - LABEL_CLEAR)(bbox(q));
      if (hit) warnings.push(`${b.what}${b.own ? ` (${b.own})` : ''} touches the footprint of ${q.id}`);
    }
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], c = boxes[j];
    if (a.x0 < c.x1 && a.x1 > c.x0 && a.y0 < c.y1 && a.y1 > c.y0) warnings.push(`${a.what} overlaps ${c.what}`);
  }
  return { width, parts, mounts, errors, warnings };
}

// Monospace text box (DejaVu Sans Mono / Space Mono advance ≈ 0.6 em; caps ≈ 0.73 em tall).
function textBox(x, y, text, fs, anchor) {
  const w = [...String(text)].length * 0.6 * fs;
  const x0 = anchor === 'middle' ? x - w / 2 : anchor === 'end' ? x - w : x;
  return { x0, x1: x0 + w, y0: y - 0.75 * fs, y1: y + 0.15 * fs };
}
function labelBox(q) {
  const p = labelPos(q);
  return p ? textBox(p.x, p.y, q.label, q.fs ?? 2.1, p.anchor) : null;
}

// ── writers ──────────────────────────────────────────────────────────────────
function svgCut(q, attrs) {
  if (q.shape === 'circle') return `<circle cx="${r2(q.x)}" cy="${r2(q.y)}" r="${r2(q.d / 2)}" ${attrs}/>`;
  const r = q.shape === 'slot' ? Math.min(q.w, q.h) / 2 : (q.r ?? 0);
  return `<rect x="${r2(q.x - q.w / 2)}" y="${r2(q.y - q.h / 2)}" width="${r2(q.w)}" height="${r2(q.h)}" rx="${r2(r)}" ry="${r2(r)}" ${attrs}/>`;
}

function fabSvg(L, R) {
  const W = R.width;
  const cuts = [...R.mounts, ...R.parts].map((q) => '    ' + svgCut(q, `data-id="${esc(q.id)}"`)).join('\n');
  return `<?xml version="1.0" encoding="UTF-8"?>
<!-- ${esc(L.title)} — ${L.hp} HP fabrication outline. Units: mm, 1:1. Generated by hardware/panels/build.mjs from layouts/${L.id}.json -->
<svg xmlns="http://www.w3.org/2000/svg" width="${W}mm" height="${PANEL_H}mm" viewBox="0 0 ${W} ${PANEL_H}">
  <title>${esc(L.title)} ${L.hp}HP panel — cuts</title>
  <g id="outline" fill="none" stroke="#000" stroke-width="0.1">
    <rect x="0" y="0" width="${W}" height="${PANEL_H}"/>
  </g>
  <g id="holes" fill="none" stroke="#000" stroke-width="0.1">
${cuts}
  </g>
</svg>
`;
}

// DXF R12 (AC1009): LINE / CIRCLE / ARC only, which every CAM tool and KiCad's importer reads.
function dxf(L, R) {
  const H = PANEL_H, out = [];
  const g = (code, v) => out.push(String(code), typeof v === 'number' ? (Math.round(v * 10000) / 10000).toString() : v);
  const fy = (y) => H - y; // y-up, origin bottom-left
  const line = (layer, x1, y1, x2, y2) => { g(0, 'LINE'); g(8, layer); g(10, x1); g(20, y1); g(30, 0); g(11, x2); g(21, y2); g(31, 0); };
  const circle = (layer, x, y, r) => { g(0, 'CIRCLE'); g(8, layer); g(10, x); g(20, y); g(30, 0); g(40, r); };
  const arc = (layer, x, y, r, a0, a1) => { g(0, 'ARC'); g(8, layer); g(10, x); g(20, y); g(30, 0); g(40, r); g(50, a0); g(51, a1); };
  const rrect = (layer, cx, cy, w, h, r) => { // cx, cy already y-up
    const x0 = cx - w / 2, x1 = cx + w / 2, y0 = cy - h / 2, y1 = cy + h / 2;
    if (w - 2 * r > 1e-6) { line(layer, x0 + r, y1, x1 - r, y1); line(layer, x0 + r, y0, x1 - r, y0); }
    if (h - 2 * r > 1e-6) { line(layer, x0, y0 + r, x0, y1 - r); line(layer, x1, y0 + r, x1, y1 - r); }
    if (r > 0) {
      arc(layer, x1 - r, y1 - r, r, 0, 90); arc(layer, x0 + r, y1 - r, r, 90, 180);
      arc(layer, x0 + r, y0 + r, r, 180, 270); arc(layer, x1 - r, y0 + r, r, 270, 360);
    }
  };
  g(0, 'SECTION'); g(2, 'HEADER'); g(9, '$ACADVER'); g(1, 'AC1009'); g(9, '$INSUNITS'); g(70, '4'); g(0, 'ENDSEC');
  g(0, 'SECTION'); g(2, 'TABLES'); g(0, 'TABLE'); g(2, 'LAYER'); g(70, '2');
  for (const [name, color] of [['OUTLINE', '7'], ['HOLES', '1']]) { g(0, 'LAYER'); g(2, name); g(70, '0'); g(62, color); g(6, 'CONTINUOUS'); }
  g(0, 'ENDTAB'); g(0, 'ENDSEC');
  g(0, 'SECTION'); g(2, 'ENTITIES');
  rrect('OUTLINE', R.width / 2, H / 2, R.width, H, 0);
  for (const q of [...R.mounts, ...R.parts]) {
    if (q.shape === 'circle') circle('HOLES', q.x, fy(q.y), q.d / 2);
    else rrect('HOLES', q.x, fy(q.y), q.w, q.h, q.shape === 'slot' ? Math.min(q.w, q.h) / 2 : (q.r ?? 0));
  }
  g(0, 'ENDSEC'); g(0, 'EOF');
  return out.join('\n') + '\n';
}

const C = { panel: '#0D1019', edge: '#24455a', ink: '#E6E9F0', dim: '#6d7484', cyan: '#00D4FF', gold: '#C19A6B', warn: '#ff8a3d' };

function labelPos(q) {
  const lp = q.lp ?? PARTS[q.type].lpos;
  const off = (q.shape === 'circle' ? q.footR : q.h / 2) + 1.4 + (q.loff ?? 0);
  switch (lp) {
    case 'b': return { x: q.x, y: q.y + off + 2.0, anchor: 'middle' };
    case 'l': return { x: q.x - ((q.shape === 'circle' ? q.footR : q.w / 2) + 1.2), y: q.y + 0.8, anchor: 'end' };
    case 'r': return { x: q.x + ((q.shape === 'circle' ? q.footR : q.w / 2) + 1.2), y: q.y + 0.8, anchor: 'start' };
    case 'n': return null;
    default: return { x: q.x, y: q.y - off, anchor: 'middle' };
  }
}

function previewSvg(L, R) {
  const M = 12, W = R.width, PW = W + 2 * M;
  // sheet header: id line, then the "fits" description wrapped to the sheet width (mono 0.6 em)
  const wrap = (t, n) => t.split(' ').reduce((ls, w) => { const l = ls[ls.length - 1]; if (l && (l + ' ' + w).length <= n) ls[ls.length - 1] = l + ' ' + w; else ls.push(w); return ls; }, []);
  const head = wrap(L.fits ?? '', Math.floor((PW - 4) / (0.6 * 1.8)));
  const MT = 9 + head.length * 2.4 + 2, PH = PANEL_H + MT + M + 16;
  const font = `font-family="'Space Mono','DejaVu Sans Mono',monospace"`;
  const parts = R.parts.map((q) => {
    const col = q.mod ? C.gold : C.cyan;
    const s = [];
    if (q.shape === 'circle' && q.footR * 2 > q.d + 0.05) s.push(`<circle cx="${r2(q.x)}" cy="${r2(q.y)}" r="${r2(q.footR)}" fill="none" stroke="${C.dim}" stroke-width="0.15" stroke-dasharray="0.6 0.5"/>`);
    s.push(svgCut(q, `fill="#000" stroke="${col}" stroke-width="0.25"`));
    if (q.measure) s.push(svgCut({ ...q, d: (q.d ?? 0) + 1.0, w: (q.w ?? 0) + 1.0, h: (q.h ?? 0) + 1.0, r: (q.r ?? 0) + 0.5 }, `fill="none" stroke="${C.warn}" stroke-width="0.2" stroke-dasharray="0.8 0.6"`));
    // drill crosshair
    s.push(`<path d="M${r2(q.x - 1.2)} ${r2(q.y)}h2.4M${r2(q.x)} ${r2(q.y - 1.2)}v2.4" stroke="${col}" stroke-width="0.12"/>`);
    const lp = q.label ? labelPos(q) : null;
    if (lp) s.push(`<text x="${r2(lp.x)}" y="${r2(lp.y)}" text-anchor="${lp.anchor}" font-size="${q.fs ?? 2.1}" fill="${q.mod ? C.gold : C.ink}" ${font}>${esc(q.label)}</text>`);
    return s.join('');
  }).join('\n    ');
  const mounts = R.mounts.map((m) => `<circle cx="${r2(m.x)}" cy="${r2(m.y)}" r="${MOUNT_D / 2}" fill="#000" stroke="${C.dim}" stroke-width="0.25"/>`).join('');
  const texts = (L.texts ?? []).map((t) => `<text x="${t.x}" y="${t.y}" text-anchor="${t.anchor ?? 'middle'}" font-size="${t.size ?? 1.8}" fill="${t.color === 'gold' ? C.gold : t.color === 'dim' ? C.dim : C.ink}" ${font}>${esc(t.text)}</text>`).join('\n    ');
  const scale = `<g transform="translate(${M},${r2(MT + PANEL_H + 7)})"><path d="M0 0h50M0 -1.2v2.4M10 -0.8v1.6M20 -0.8v1.6M30 -0.8v1.6M40 -0.8v1.6M50 -1.2v2.4" stroke="#333" stroke-width="0.25" fill="none"/><text x="25" y="4.5" text-anchor="middle" font-size="2.2" fill="#333" ${font}>50 mm — print at 100 % and check this bar</text></g>`;
  return `<?xml version="1.0" encoding="UTF-8"?>
<!-- ${esc(L.title)} preview / 1:1 drill template. Generated by hardware/panels/build.mjs from layouts/${L.id}.json -->
<svg xmlns="http://www.w3.org/2000/svg" width="${PW}mm" height="${PH}mm" viewBox="0 0 ${PW} ${PH}">
  <title>${esc(L.title)} — ${L.hp} HP preview</title>
  <rect width="${PW}" height="${PH}" fill="#fff"/>
  <g transform="translate(${M},${r2(MT)})">
    <rect x="0" y="0" width="${W}" height="${PANEL_H}" fill="${C.panel}" stroke="${C.edge}" stroke-width="0.3"/>
    <path d="M0 ${PCB_ZONE[0]}H${W}M0 ${PCB_ZONE[1]}H${W}" stroke="${C.edge}" stroke-width="0.12" stroke-dasharray="1 1"/>
    ${mounts}
    <text x="${r2(W / 2)}" y="${L.titleY ?? 7.2}" text-anchor="middle" font-size="${L.titleSize ?? 3.6}" font-weight="700" fill="${C.ink}" ${font}>${esc(L.title)}</text>
    ${L.footer ? `<text x="${r2(W / 2)}" y="${PANEL_H - 4.2}" text-anchor="middle" font-size="1.7" fill="${C.dim}" ${font}>${esc(L.footer)}</text>` : ''}
    ${parts}
    ${texts}
  </g>
  <text x="2" y="6" font-size="2.6" fill="#222" ${font}>${esc(L.id)} · ${L.hp} HP · ${R.width} × ${PANEL_H} mm</text>
  ${head.map((t, i) => `<text x="2" y="${r2(9 + (i + 1) * 2.4 - 0.4)}" font-size="1.8" fill="#555" ${font}>${esc(t)}</text>`).join('\n  ')}
  ${scale}
</svg>
`;
}

function measureMd(all) {
  const lines = [
    '# Measurement checklist',
    '',
    '_Generated by `build.mjs` from `layouts/*.json` — edit the layouts, not this file._',
    '',
    'Every layout was measured from Behringer\'s orthographic product renders (scale calibrated',
    'from the panel edges; checked against the Doepfer mounting-hole grid). Expect ±0.3 mm.',
    'Before ordering metal, check each row against **your** module with calipers:',
    '',
    '1. Remove the knobs, nuts and the stock panel. Keep the PCB stack assembled.',
    '2. Lay the stock panel face-down on a flatbed scanner next to a steel rule and scan at 600 dpi;',
    '   or measure each centre from the panel\'s **left edge** (x) and **top edge** (y).',
    '3. Print `out/<id>.preview.svg` at 100 % (check the 50 mm bar) and lay it over the stock panel:',
    '   every crosshair should sit in the middle of a stock hole.',
    '4. Rows marked ⚠ have a hole size or shape that could not be read from a render.',
    '   Measure the part body / bushing / actuator travel and update the layout.',
    '',
  ];
  for (const { L, R } of all) {
    lines.push(`## ${L.title} — \`${L.id}\` (${L.hp} HP, ${R.width} mm)`, '', L.fits ? `Fits: ${L.fits}` : '', '');
    lines.push('| id | part | x mm | y mm | cut | measured x | measured y | measured size |', '|---|---|---:|---:|---|---|---|---|');
    for (const q of R.parts) {
      const cut = q.shape === 'circle' ? `Ø${q.d}` : `${q.w}×${q.h}${q.shape === 'slot' ? ' slot' : ''}`;
      lines.push(`| ${q.measure ? '⚠ ' : ''}${q.mod ? '★ ' : ''}${q.id} | ${q.label ? q.label + ' ' : ''}(${PARTS[q.type].what}) | ${q.x.toFixed(2)} | ${q.y.toFixed(2)} | ${cut} | | | |`);
    }
    const notes = R.parts.filter((q) => q.note);
    if (notes.length) { lines.push(''); for (const q of notes) lines.push(`- **${q.id}**: ${q.note}`); }
    if (L.unverified?.length) { lines.push(''); for (const u of L.unverified) lines.push(`- ${u}`); }
    lines.push('');
  }
  lines.push('★ = mod part (not on the stock panel).', '');
  return lines.join('\n');
}

function indexHtml(all) {
  const cards = all.map(({ L, R }) => `
  <section>
    <h2>${esc(L.title)} <small>${esc(L.id)} · ${L.hp} HP · ${R.width} mm</small></h2>
    <p class="fits">${esc(L.fits ?? '')}</p>
    <img src="${L.id}.preview.svg" alt="${esc(L.title)} panel preview" />
    <p class="links"><a href="${L.id}.fab.svg">fab.svg</a> · <a href="${L.id}.dxf">dxf</a> · <a href="${L.id}.preview.svg">preview / template</a></p>
    <p class="${R.errors.length ? 'bad' : 'ok'}">${R.errors.length ? R.errors.length + ' error(s)' : 'geometry checks passed'}${R.warnings.length ? ` · ${R.warnings.length} warning(s)` : ''}</p>
    ${R.warnings.length ? `<ul>${R.warnings.map((w) => `<li>${esc(w)}</li>`).join('')}</ul>` : ''}
  </section>`).join('');
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Eurorack replacement panels</title>
<style>
  body{background:#08080F;color:#E6E9F0;font:14px/1.45 'Space Mono',ui-monospace,monospace;margin:0;padding:28px}
  h1{font-size:20px;margin:0 0 6px} .lede{color:#9aa1b4;margin:0 0 24px;max-width:70ch}
  main{display:flex;flex-wrap:wrap;gap:22px;align-items:flex-start}
  section{background:#0D1019;border:1px solid #1c2230;padding:14px;width:min(100%,380px)}
  h2{font-size:15px;margin:0} h2 small{color:#6d7484;font-weight:400;font-size:11px}
  img{display:block;width:100%;height:auto;margin:10px 0;background:#fff}
  .fits{color:#9aa1b4;font-size:12px;margin:4px 0 0} a{color:#00D4FF} .ok{color:#7bd88f} .bad{color:#ff6b6b}
  ul{color:#C19A6B;font-size:11px;padding-left:18px}
</style></head><body>
<h1>Eurorack replacement panels</h1>
<p class="lede">Generated by <code>hardware/panels/build.mjs</code>. Cyan = stock part position, gold = mod part, orange dashed = size still to be confirmed with calipers, dashed grey = knob/nut footprint, dotted lines = PCB / rail zone.</p>
<main>${cards}
</main></body></html>
`;
}

// A layout may "extends": "<id>" another one: it inherits every field, its own fields win,
// its parts are merged by id (same id = replace, "remove": true = drop) and appended otherwise.
export function loadLayout(id, seen = new Set()) {
  if (seen.has(id)) throw new Error(`layout extends loop at ${id}`);
  seen.add(id);
  const L = JSON.parse(readFileSync(join(LAYOUTS, `${id}.json`), 'utf8'));
  if (!L.extends) return L;
  const base = loadLayout(L.extends, seen);
  const parts = base.parts.map((p) => ({ ...p }));
  for (const p of L.parts ?? []) {
    const i = parts.findIndex((b) => b.id === p.id);
    if (i >= 0) { if (p.remove) parts.splice(i, 1); else parts[i] = { ...parts[i], ...p }; }
    else if (!p.remove) parts.push(p);
  }
  const texts = [...(L.textsReplace ? [] : base.texts ?? []), ...(L.texts ?? [])];
  return { ...base, ...L, parts, texts, unverified: [...(base.unverified ?? []), ...(L.unverified ?? [])] };
}

// ── main ─────────────────────────────────────────────────────────────────────
function main() {
  const only = process.argv.slice(2);
  mkdirSync(OUT, { recursive: true });
  const files = readdirSync(LAYOUTS).filter((f) => f.endsWith('.json')).sort();
  const all = [];
  let failed = false;
  for (const f of files) {
    const L = loadLayout(f.replace(/\.json$/, ''));
    if (only.length && !only.includes(L.id)) continue;
    const R = check(L);
    all.push({ L, R });
    writeFileSync(join(OUT, `${L.id}.fab.svg`), fabSvg(L, R));
    writeFileSync(join(OUT, `${L.id}.dxf`), dxf(L, R));
    writeFileSync(join(OUT, `${L.id}.preview.svg`), previewSvg(L, R));
    const tag = R.errors.length ? 'FAIL' : 'ok  ';
    console.log(`${tag} ${L.id.padEnd(12)} ${String(L.hp).padStart(2)} HP  ${R.width} mm  ${R.parts.length} parts + ${R.mounts.length} mounts`);
    for (const e of R.errors) console.log(`     error: ${e}`);
    for (const w of R.warnings) console.log(`     warn:  ${w}`);
    if (R.errors.length) failed = true;
  }
  if (!only.length) {
    writeFileSync(join(OUT, 'index.html'), indexHtml(all));
    writeFileSync(join(HERE, 'MEASURE.md'), measureMd(all));
  }
  process.exit(failed ? 1 : 0);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) main();
