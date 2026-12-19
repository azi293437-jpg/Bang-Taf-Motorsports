// EP03 Settle Loan Awal — "Pit Stop Checklist" redesign.
// Pure function of time: window.seek(t) paints frame t. beats.json is a 1 s grid, so u == seconds.
// The voice-over is the original track, untouched; every cue below is a word start from assets/words.json.
import * as M from './lib/motion.js';

const { W, H, E, prog, lerp, clamp, springU, SPRING, wobble, font, layout, glyph, text, fill, rrect } = M;

// ------------------------------------------------------------------ tokens
const C = {
  bg: '#0B0E15', bg2: '#121725', card: '#171D2B', line: '#262E40',
  ink: '#F3F5FA', mute: '#8C95A9', dim: '#4A5368',
  Y: '#FFC72C', Ydk: '#C99400', R: '#FF4A3D', paper: '#FBFAF6', paperInk: '#121725',
};
const D = 'Display', UI = 'UI';
const fD = (s) => font(s, 400, D);
const fU = (s, w = 800) => font(s, w, UI);

// Scene cuts (word starts) and the wipe length around each.
const CUT = { s2: 2.96, c1: 6.08, c2: 12.44, c3: 18.10, em: 23.76, cta: 29.02 };
const WIPE = 0.42;

const POSES = [[0, 'confused'], [2.96, 'clipboard'], [6.08, 'thinking'], [12.44, 'idea'],
  [18.10, 'clipboard'], [20.96, 'facepalm'], [23.76, 'thinking'], [27.20, 'facepalm']];

let PHRASES = [];

// ------------------------------------------------------------------ helpers
const sp = (t, t0, cfg = SPRING.bouncy) => springU(t, t0, cfg);
const sn = (t, t0) => springU(t, t0, SPRING.snappy);
const ease = (t, a, b, e = E.outCubic) => e(prog(t, a, b));

function withAlpha(ctx, a, fn) { if (a <= 0.001) return; ctx.save(); ctx.globalAlpha *= clamp(a); fn(); ctx.restore(); }
function scaleAt(ctx, s, x, y) { ctx.translate(x, y); ctx.scale(s, s); ctx.translate(-x, -y); }

function para(ctx, x, y, w, h, sk) { // parallelogram, top edge shifted right by sk
  ctx.beginPath(); ctx.moveTo(x + sk, y); ctx.lineTo(x + w + sk, y); ctx.lineTo(x + w, y + h); ctx.lineTo(x, y + h); ctx.closePath();
}

function sticker(ctx, img, cx, bottom, h, s = 1, rot = 0) {
  if (!img || s <= 0.001) return;
  const w = (img.width / img.height) * h;
  ctx.save(); ctx.translate(cx, bottom); ctx.rotate(rot); ctx.scale(s, s);
  ctx.drawImage(img, -w / 2, -h, w, h); ctx.restore();
}

// Glyph-staggered rise inside a mask: the house type entrance.
function rise(ctx, str, x, base, f, color, t, t0, { stagger = 0.018, align = 'left', track = 0, maskH = 400 } = {}) {
  const L = layout(ctx, str, f, track);
  const x0 = align === 'center' ? x - L.width / 2 : align === 'right' ? x - L.width : x;
  ctx.save(); ctx.beginPath(); ctx.rect(0, base - maskH, W, maskH + L.desc + 14); ctx.clip();
  L.glyphs.forEach((g, i) => {
    const k = springU(t, t0 + i * stagger, SPRING.snappy);
    if (k <= 0) return;
    glyph(ctx, g.ch, x0 + g.cx, base + (1 - k) * (L.asc + 30), f, color);
  });
  ctx.restore();
  return L;
}

// ------------------------------------------------------------------ background
function background(ctx, t, tone = 'dark') {
  if (tone === 'yellow') {
    fill(ctx, C.Y);
    // chequered flag band, drifting
    ctx.save(); ctx.translate(W / 2, 250); ctx.rotate(-0.12);
    const sq = 46, off = (t * 40) % (sq * 2);
    ctx.fillStyle = '#111';
    for (let r = 0; r < 3; r++) for (let c = -16; c < 16; c++) {
      if ((r + c) % 2 === 0) ctx.fillRect(c * sq - off, -sq * 1.5 + r * sq, sq, sq);
    }
    ctx.restore();
    ctx.globalAlpha = 0.08; ctx.fillStyle = '#000';
    for (let i = 0; i < 9; i++) { para(ctx, -300 + i * 190 + ((t * 30) % 190), 0, 40, H, -300); ctx.fill(); }
    ctx.globalAlpha = 1;
    return;
  }
  fill(ctx, C.bg);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#111727'); g.addColorStop(0.55, C.bg); g.addColorStop(1, '#07090E');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // livery stripes, top right
  ctx.save(); ctx.globalAlpha = 0.07; ctx.fillStyle = C.Y;
  para(ctx, 640, 0, 120, 1100, -560); ctx.fill(); para(ctx, 800, 0, 40, 1100, -560); ctx.fill();
  ctx.restore();
  // speed lines
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.035)'; ctx.lineWidth = 2;
  for (let i = 0; i < 16; i++) {
    const y = ((i * 137 + t * 90) % (H + 200)) - 100, x = (i * 263) % W;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 160, y + 420); ctx.stroke();
  }
  ctx.restore();
  // fine carbon dots
  ctx.save(); ctx.fillStyle = 'rgba(255,255,255,0.025)';
  for (let y = 0; y < H; y += 24) for (let x = (y / 24) % 2 ? 12 : 0; x < W; x += 24) ctx.fillRect(x, y, 3, 3);
  ctx.restore();
}

// ------------------------------------------------------------------ title block
// kicker (small, yellow), line 1 (white, Anton), line 2 (dark on a yellow slanted block)
function title(ctx, t, { kick, kickT, l1, l1T, l2, l2T, size1 = 124, size2 = 112, num }) {
  const x = 64;
  if (num) { // ghost check number behind the title
    const k = sp(t, l1T - 0.1, SPRING.gentle);
    withAlpha(ctx, 0.9 * k, () => {
      ctx.save(); ctx.font = fD(420); ctx.textAlign = 'right'; ctx.lineWidth = 4;
      ctx.strokeStyle = 'rgba(255,199,44,0.22)'; ctx.strokeText(num, W - 40 + (1 - k) * 120, 560); ctx.restore();
    });
  }
  if (kick) {
    const k = sn(t, kickT);
    withAlpha(ctx, k, () => {
      ctx.fillStyle = C.Y; ctx.fillRect(x, 236, 10 + 26 * k, 8);
      text(ctx, kick, x + 50 - (1 - k) * 30, 250, fU(30, 800), C.Y, 'left', 5);
    });
  }
  if (l1) rise(ctx, l1, x, 400, fD(size1), C.ink, t, l1T);
  if (l2) {
    const L = layout(ctx, l2, fD(size2), 0);
    const k = sn(t, l2T);
    if (k > 0) {
      const bw = (L.width + 56) * Math.min(1, k), by = 420, bh = size2 * 1.12;
      ctx.fillStyle = C.Y; para(ctx, x - 8, by, bw, bh, 22); ctx.fill();
      rise(ctx, l2, x + 22, by + bh - size2 * 0.13, fD(size2), C.paperInk, t, l2T + 0.06);
    }
  }
}

// ------------------------------------------------------------------ HUD (persistent)
function hud(ctx, t, IMG) {
  const out = ease(t, CUT.cta - 0.2, CUT.cta + 0.15, E.inCubic);
  // run progress (to the CTA)
  ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.fillRect(0, 0, W, 10);
  ctx.fillStyle = C.Y; ctx.fillRect(0, 0, W * clamp(t / CUT.cta), 10);
  withAlpha(ctx, 1 - out, () => {
    if (IMG.logo) ctx.drawImage(IMG.logo, 56, 64, 166, 102);
    // episode chip
    const label = 'EP03 · LOAN KERETA';
    ctx.font = fU(26, 800); const w = ctx.measureText(label).width + 44;
    rrect(ctx, W - 56 - w, 92, w, 50, 25); ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 2; ctx.stroke();
    text(ctx, label, W - 56 - w / 2, 126, fU(26, 800), C.ink, 'center', 1);
  });
}

// Driver-cam window with the mascot. Its head breaks the top edge of the frame.
function driverCam(ctx, t, IMG) {
  const k = sp(t, 0.05, SPRING.snappy);
  const out = ease(t, CUT.cta - 0.25, CUT.cta + 0.1, E.inCubic);
  if (k <= 0 || out >= 1) return;
  const x = 56, y = 1096, w = 320, h = 272;
  ctx.save(); ctx.translate(-(1 - k) * 420 - out * 420, 0);
  rrect(ctx, x, y, w, h, 30); ctx.fillStyle = C.card; ctx.fill();
  ctx.save(); rrect(ctx, x, y, w, h, 30); ctx.clip();
  ctx.fillStyle = 'rgba(255,199,44,0.08)';
  for (let i = 0; i < 7; i++) { para(ctx, x - 200 + i * 90, y, 36, h, 140); ctx.fill(); }
  ctx.restore();
  rrect(ctx, x, y, w, h, 30); ctx.strokeStyle = C.line; ctx.lineWidth = 3; ctx.stroke();
  // pose
  let i = 0; for (let j = 0; j < POSES.length; j++) if (t >= POSES[j][0]) i = j;
  const [p0, name] = POSES[i];
  const pk = i === 0 ? 1 : sp(t, p0, SPRING.bouncy);
  const s = 0.82 + 0.18 * pk;
  const bob = Math.sin(t * 2.4) * 3;
  ctx.save(); ctx.beginPath(); ctx.rect(x - 60, 700, w + 120, y + h - 700); ctx.clip();
  sticker(ctx, IMG[name], x + w / 2 + 6, y + h + 2 + bob * 0.3, 300 + bob, s, 0.04 * wobble(t - p0, 2.2, 6));
  ctx.restore();
  // tag
  const tg = 'BANG TAF';
  rrect(ctx, x + 16, y + h - 54, 178, 40, 10); ctx.fillStyle = 'rgba(11,14,21,0.92)'; ctx.fill();
  ctx.fillStyle = t % 1 < 0.6 ? C.R : '#7a2420'; ctx.beginPath(); ctx.arc(x + 38, y + h - 34, 7, 0, M.TAU); ctx.fill();
  text(ctx, tg, x + 54, y + h - 24, fU(22, 800), C.ink, 'left', 2);
  ctx.restore();
}

// Pit checklist: the three checks + the bonus, lit as the episode moves through them.
const ITEMS = [
  ['01', 'Jenis perjanjian', CUT.c1, CUT.c2],
  ['02', 'Goodwill discount', CUT.c2, CUT.c3],
  ['03', 'Settlement quotation', CUT.c3, CUT.em],
  ['+', 'Duit kecemasan', CUT.em, CUT.cta],
];
function checklist(ctx, t) {
  const k = sp(t, 3.80, SPRING.snappy);
  const out = ease(t, CUT.cta - 0.25, CUT.cta + 0.1, E.inCubic);
  if (k <= 0 || out >= 1) return;
  const x = 398, y = 1096, w = 556, h = 272;
  ctx.save(); ctx.translate((1 - k) * 700 + out * 700, 0);
  rrect(ctx, x, y, w, h, 30); ctx.fillStyle = C.card; ctx.fill();
  rrect(ctx, x, y, w, h, 30); ctx.strokeStyle = C.line; ctx.lineWidth = 3; ctx.stroke();
  text(ctx, 'PIT CHECKLIST', x + 28, y + 52, fD(40), C.Y, 'left', 2);
  const done = ITEMS.filter((it) => t >= it[3]).length;
  text(ctx, `${Math.min(done, 3)}/3`, x + w - 28, y + 50, fD(36), C.ink, 'right');
  ITEMS.forEach(([n, label, a, b], i) => {
    const rk = sp(t, 5.34 + i * 0.12, SPRING.snappy);
    if (rk <= 0) return;
    const ry = y + 70 + i * 49, active = t >= a && t < b, isDone = t >= b;
    ctx.save(); ctx.translate((1 - rk) * 60, 0); ctx.globalAlpha *= rk;
    if (active) {
      const ak = sn(t, a);
      ctx.fillStyle = 'rgba(255,199,44,0.16)'; rrect(ctx, x + 14, ry, (w - 28) * ak, 44, 10); ctx.fill();
      ctx.fillStyle = C.Y; ctx.fillRect(x + 14, ry, 6, 44);
    }
    // number pod
    rrect(ctx, x + 30, ry + 6, 50, 32, 8);
    ctx.fillStyle = isDone ? C.Y : active ? C.Y : 'rgba(255,255,255,0.08)'; ctx.fill();
    text(ctx, n, x + 55, ry + 33, fD(26), isDone || active ? C.paperInk : C.mute, 'center');
    text(ctx, label, x + 98, ry + 33, fU(29, active ? 800 : 700), active ? C.ink : isDone ? '#C9CFDC' : C.mute);
    if (isDone) { // drawn tick
      const tk = ease(t, b, b + 0.3);
      ctx.save(); ctx.strokeStyle = C.Y; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.beginPath(); const tx = x + w - 60, ty = ry + 22;
      const pts = [[tx - 12, ty], [tx - 3, ty + 10], [tx + 15, ty - 11]];
      ctx.moveTo(...pts[0]);
      if (tk < 0.4) ctx.lineTo(lerp(pts[0][0], pts[1][0], tk / 0.4), lerp(pts[0][1], pts[1][1], tk / 0.4));
      else { ctx.lineTo(...pts[1]); const q = (tk - 0.4) / 0.6; ctx.lineTo(lerp(pts[1][0], pts[2][0], q), lerp(pts[1][1], pts[2][1], q)); }
      ctx.stroke(); ctx.restore();
    }
    ctx.restore();
  });
  ctx.restore();
}

// ------------------------------------------------------------------ captions (karaoke)
function captions(ctx, t) {
  let pi = -1; for (let i = 0; i < PHRASES.length; i++) if (t >= PHRASES[i][0][0] - 0.05) pi = i;
  if (pi < 0) return;
  const P = PHRASES[pi], t0 = P[0][0] - 0.05;
  const k = sn(t, t0);
  const f = fU(50, 800), maxW = 900, lh = 66;
  ctx.font = f;
  const space = ctx.measureText(' ').width;
  const lines = [[]]; let lw = 0;
  P.forEach(([ts, w]) => {
    const ww = ctx.measureText(w).width;
    if (lw > 0 && lw + space + ww > maxW) { lines.push([]); lw = 0; }
    lines[lines.length - 1].push([ts, w, ww]); lw += (lw > 0 ? space : 0) + ww;
  });
  const widths = lines.map((l) => l.reduce((s, x) => s + x[2], 0) + space * (l.length - 1));
  const bw = Math.max(...widths) + 64, bh = lines.length * lh + 34;
  const cx = W / 2, top = 1412;
  ctx.save(); ctx.translate(0, (1 - k) * 26); ctx.globalAlpha = clamp(k * 1.4);
  rrect(ctx, cx - bw / 2, top, bw, bh, 22); ctx.fillStyle = 'rgba(8,10,16,0.92)'; ctx.fill();
  ctx.fillStyle = C.Y; rrect(ctx, cx - bw / 2, top, 10, bh, 5); ctx.fill();
  lines.forEach((l, li) => {
    let x = cx - widths[li] / 2; const y = top + 17 + lh * (li + 1) - 18;
    l.forEach(([ts, w, ww]) => {
      const said = t >= ts - 0.02;
      const next = P.find((q) => q[0] > ts);
      const active = said && (!next || t < next[0] - 0.02);
      const pop = active ? 1 + 0.06 * Math.exp(-(t - ts) * 10) : 1;
      ctx.save(); scaleAt(ctx, pop, x + ww / 2, y - 18);
      text(ctx, w, x, y, f, active ? C.Y : said ? C.ink : 'rgba(243,245,250,0.42)');
      ctx.restore();
      x += ww + space;
    });
  });
  ctx.restore();
}

// ------------------------------------------------------------------ icons
function coin(ctx, x, y, r, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s * 0.42);
  ctx.fillStyle = C.Ydk; ctx.beginPath(); ctx.arc(0, 18, r, 0, M.TAU); ctx.fill();
  ctx.fillStyle = C.Y; ctx.beginPath(); ctx.arc(0, 0, r, 0, M.TAU); ctx.fill();
  ctx.strokeStyle = 'rgba(0,0,0,0.18)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(0, 0, r * 0.72, 0, M.TAU); ctx.stroke();
  ctx.restore();
}
function car(ctx, x, y, s, color) { // simple side-view hatchback, origin at bottom centre
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(-120, -20); ctx.lineTo(-118, -52); ctx.quadraticCurveTo(-112, -62, -96, -64);
  ctx.lineTo(-58, -68); ctx.lineTo(-24, -100); ctx.quadraticCurveTo(-14, -108, 2, -108);
  ctx.lineTo(56, -108); ctx.quadraticCurveTo(72, -108, 84, -96); ctx.lineTo(108, -66);
  ctx.quadraticCurveTo(122, -60, 122, -44); ctx.lineTo(122, -20); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(11,14,21,0.85)';
  ctx.beginPath(); ctx.moveTo(-46, -68); ctx.lineTo(-18, -94); ctx.lineTo(22, -94); ctx.lineTo(22, -68); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(32, -68); ctx.lineTo(32, -94); ctx.lineTo(62, -94); ctx.lineTo(88, -68); ctx.closePath(); ctx.fill();
  for (const wx of [-70, 72]) {
    ctx.fillStyle = '#0B0E15'; ctx.beginPath(); ctx.arc(wx, -18, 24, 0, M.TAU); ctx.fill();
    ctx.fillStyle = '#AEB6C8'; ctx.beginPath(); ctx.arc(wx, -18, 10, 0, M.TAU); ctx.fill();
  }
  ctx.restore();
}
function neq(ctx, x, y, r, k) { // the "not equal" badge, drawn (no glyph fallback)
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.rotate((1 - k) * -0.6);
  ctx.fillStyle = C.Y; ctx.beginPath(); ctx.arc(0, 0, r, 0, M.TAU); ctx.fill();
  ctx.strokeStyle = C.bg; ctx.lineWidth = 10; ctx.stroke();
  ctx.strokeStyle = C.paperInk; ctx.lineWidth = 9; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-r * 0.42, -r * 0.18); ctx.lineTo(r * 0.42, -r * 0.18);
  ctx.moveTo(-r * 0.42, r * 0.2); ctx.lineTo(r * 0.42, r * 0.2);
  ctx.moveTo(r * 0.2, -r * 0.5); ctx.lineTo(-r * 0.2, r * 0.52); ctx.stroke();
  ctx.restore();
}
function tick(ctx, x, y, s, p, color = C.Y, lw = 7) {
  if (p <= 0) return;
  const pts = [[x - 12 * s, y], [x - 3 * s, y + 10 * s], [x + 15 * s, y - 12 * s]];
  ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(...pts[0]);
  if (p < 0.4) ctx.lineTo(lerp(pts[0][0], pts[1][0], p / 0.4), lerp(pts[0][1], pts[1][1], p / 0.4));
  else { ctx.lineTo(...pts[1]); const q = clamp((p - 0.4) / 0.6); ctx.lineTo(lerp(pts[1][0], pts[2][0], q), lerp(pts[1][1], pts[2][1], q)); }
  ctx.stroke(); ctx.restore();
}
function cross(ctx, x, y, r, p, color = C.R, lw = 14) {
  if (p <= 0) return;
  ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = 'round';
  const a = clamp(p * 2), b = clamp(p * 2 - 1);
  ctx.beginPath(); ctx.moveTo(x - r, y - r); ctx.lineTo(x - r + 2 * r * a, y - r + 2 * r * a);
  if (b > 0) { ctx.moveTo(x + r, y - r); ctx.lineTo(x + r - 2 * r * b, y - r + 2 * r * b); }
  ctx.stroke(); ctx.restore();
}

// ------------------------------------------------------------------ S1 hook  0 – 2.96
function sHook(ctx, t, IMG) {
  title(ctx, t, { kick: 'ADA DUIT LEBIH?', kickT: 0.0, l1: 'SETTLE LOAN', l1T: 0.86, l2: 'AWAL?', l2T: 1.5, size1: 150, size2: 130 });
  // coin stacks: "duit lebih"
  const baseY = 1000;
  [[140, 6], [262, 8], [384, 5]].forEach(([cx, n], si) => {
    for (let i = 0; i < n; i++) {
      const t0 = 0.02 + si * 0.12 + i * 0.07;
      const k = ease(t, t0, t0 + 0.32, E.outBounce);
      if (k <= 0) continue;
      coin(ctx, cx, lerp(560, baseY - i * 30, k), 56);
    }
  });
  withAlpha(ctx, ease(t, 0.46, 0.7), () => text(ctx, 'DUIT LEBIH', 250, 1060, fU(30, 800), C.ink, 'center', 3));
  // dashed arrow with a question
  const ak = ease(t, 1.68, 2.2, E.outCubic);
  if (ak > 0) {
    ctx.save(); ctx.strokeStyle = C.Y; ctx.lineWidth = 8; ctx.setLineDash([18, 14]); ctx.lineDashOffset = -t * 60;
    ctx.beginPath(); ctx.moveTo(430, 860); ctx.lineTo(430 + 170 * ak, 860); ctx.stroke(); ctx.setLineDash([]);
    if (ak > 0.9) { ctx.fillStyle = C.Y; ctx.beginPath(); ctx.moveTo(612, 860); ctx.lineTo(588, 844); ctx.lineTo(588, 876); ctx.fill(); }
    ctx.restore();
    const qk = sp(t, 2.0);
    ctx.save(); ctx.translate(515, 770); ctx.scale(qk, qk); ctx.rotate(0.08 * Math.sin(t * 5));
    ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(0, 0, 42, 0, M.TAU); ctx.fill();
    text(ctx, '?', 0, 22, fD(64), C.paperInk, 'center'); ctx.restore();
  }
  // the loan card
  const ck = sp(t, 1.7, SPRING.snappy);
  if (ck > 0) {
    const x = 630, y = 640, w = 392, h = 420;
    ctx.save(); ctx.translate(0, (1 - ck) * 300); ctx.globalAlpha = clamp(ck * 1.5);
    ctx.translate(x + w / 2, y + h / 2); ctx.rotate(0.035); ctx.translate(-x - w / 2, -y - h / 2);
    rrect(ctx, x, y, w, h, 26); ctx.fillStyle = C.paper; ctx.fill();
    ctx.save(); rrect(ctx, x, y, w, h, 26); ctx.clip(); ctx.fillStyle = C.Y; ctx.fillRect(x, y, w, 84); ctx.restore();
    text(ctx, 'LOAN KERETA', x + 28, y + 60, fD(46), C.paperInk, 'left', 1);
    car(ctx, x + w / 2, y + 250, 1.15, C.paperInk);
    ctx.fillStyle = '#D8DCE6'; rrect(ctx, x + 28, y + 290, w - 56, 14, 7); ctx.fill(); rrect(ctx, x + 28, y + 318, w * 0.5, 14, 7); ctx.fill();
    text(ctx, 'BAKI', x + 28, y + 384, fU(26, 800), C.mute);
    text(ctx, 'RM ??,???', x + w - 28, y + 386, fD(44), C.paperInk, 'right');
    ctx.restore();
  }
}

// ------------------------------------------------------------------ S2 stop: start lights  2.96 – 6.08
function sStop(ctx, t) {
  title(ctx, t, { kick: 'TUNGGU DULU', kickT: 2.96, l1: 'JANGAN BAYAR DULU', l1T: 2.96, l2: 'SEMAK 3 BENDA', l2T: 4.90, size1: 124, size2: 112 });
  // gantry
  const gk = sp(t, 3.1, SPRING.snappy);
  if (gk <= 0) return;
  const gx = 90, gy = 640, gw = 900, gh = 270;
  ctx.save(); ctx.translate(0, -(1 - gk) * 500);
  ctx.fillStyle = '#05070B'; ctx.fillRect(W / 2 - 14, 560, 28, gy - 560);
  rrect(ctx, gx, gy, gw, gh, 36); ctx.fillStyle = '#05070B'; ctx.fill();
  rrect(ctx, gx, gy, gw, gh, 36); ctx.strokeStyle = C.line; ctx.lineWidth = 4; ctx.stroke();
  const reds = [3.0, 3.30, 3.66], yell = 5.34;
  for (let i = 0; i < 3; i++) {
    const cx = gx + 150 + i * 300, cy = gy + gh / 2, r = 98;
    const on = t >= reds[i], toY = sn(t, yell + i * 0.1);
    ctx.fillStyle = '#1A1F2B'; ctx.beginPath(); ctx.arc(cx, cy, r + 12, 0, M.TAU); ctx.fill();
    const col = toY > 0.5 ? C.Y : on ? C.R : '#2A1414';
    if (on && toY < 0.5) { const g = ctx.createRadialGradient(cx, cy, r * 0.4, cx, cy, r * 1.6); g.addColorStop(0, 'rgba(255,74,61,0.35)'); g.addColorStop(1, 'rgba(255,74,61,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, r * 1.6, 0, M.TAU); ctx.fill(); }
    const pop = on ? 1 + 0.08 * wobble(t - reds[i], 3, 7) : 1;
    ctx.fillStyle = col; ctx.beginPath(); ctx.arc(cx, cy, r * pop, 0, M.TAU); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.beginPath(); ctx.ellipse(cx - 30, cy - 38, 34, 20, -0.5, 0, M.TAU); ctx.fill();
    if (toY > 0) {
      ctx.save(); scaleAt(ctx, toY, cx, cy);
      text(ctx, String(i + 1), cx, cy + 46, fD(130), C.paperInk, 'center'); ctx.restore();
    }
  }
  ctx.restore();
  // under-label swaps from STOP to 3 checks
  const s1 = sn(t, 3.62), s2 = sn(t, yell);
  withAlpha(ctx, s1 * (1 - s2), () => text(ctx, 'STOP. JANGAN TERUS BAYAR.', W / 2, 1000 + (1 - s1) * 30, fU(38, 800), C.R, 'center', 3));
  withAlpha(ctx, s2, () => text(ctx, '3 PIT CHECK SEBELUM SETTLE', W / 2, 1000 + (1 - s2) * 30, fU(38, 800), C.Y, 'center', 3));
}

// ------------------------------------------------------------------ S3 check 1: contract type  6.08 – 12.44
function barCard(ctx, t, t0, x, y, w, h, head, sub, vals, foot, hl, bt) {
  const k = sp(t, t0, SPRING.snappy);
  if (k <= 0) return;
  ctx.save(); ctx.translate(0, (1 - k) * 260); ctx.globalAlpha *= clamp(k * 1.5);
  rrect(ctx, x, y, w, h, 26); ctx.fillStyle = C.card; ctx.fill();
  rrect(ctx, x, y, w, h, 26); ctx.strokeStyle = hl ? C.Y : C.line; ctx.lineWidth = 3; ctx.stroke();
  text(ctx, head, x + 26, y + 66, fD(52), C.ink);
  text(ctx, sub, x + 26, y + 104, fU(22, 700), C.mute, 'left', 1);
  // bars: interest share per instalment (illustration)
  const bx = x + 26, by = y + h - 92, bw = w - 52, bh = 190, n = vals.length, gap = 6;
  const cw = (bw - gap * (n - 1)) / n;
  ctx.strokeStyle = C.line; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(bx, by + 1); ctx.lineTo(bx + bw, by + 1); ctx.stroke();
  vals.forEach((v, i) => {
    const g = sp(t, bt + i * 0.045, SPRING.snappy);
    const hh = bh * v * g;
    ctx.fillStyle = i < 3 ? C.Y : 'rgba(255,199,44,0.45)';
    rrect(ctx, bx + i * (cw + gap), by - hh, cw, hh, 5); ctx.fill();
  });
  text(ctx, 'BULAN AWAL', bx, by + 34, fU(20, 700), C.mute, 'left', 1);
  text(ctx, 'AKHIR', bx + bw, by + 34, fU(20, 700), C.mute, 'right', 1);
  text(ctx, foot, x + 26, y + h - 22, fU(24, 800), C.ink);
  ctx.restore();
}
function sCheck1(ctx, t) {
  title(ctx, t, { kick: 'CHECK 1 / 3', kickT: 6.08, l1: 'JENIS', l1T: 6.12, l2: 'PERJANJIAN', l2T: 6.66, num: '01' });
  const r78 = Array.from({ length: 12 }, (_, i) => 1 - i * 0.078);
  const rb = Array.from({ length: 12 }, (_, i) => 0.62 * Math.pow(0.93, i));
  barCard(ctx, t, 7.2, 56, 590, 462, 390, 'RULE OF 78', 'FAEDAH IKUT FORMULA 78', r78, 'Faedah berat di depan', t >= 7.84 && t < 9.62, 7.84);
  barCard(ctx, t, 7.36, 562, 590, 462, 390, 'REDUCING BALANCE', 'FAEDAH IKUT BAKI', rb, 'Faedah ikut baki semasa', t >= 9.62 && t < 10.26, 9.62);
  const nk = sp(t, 10.26);
  if (nk > 0) neq(ctx, W / 2 + 2, 805, 56, nk);
  const pk = sn(t, 10.66);
  withAlpha(ctx, pk, () => {
    const lbl = 'CARA KIRA BAKI SETTLE BERBEZA';
    ctx.font = fU(30, 800); const w = ctx.measureText(lbl).width + 60;
    ctx.save(); ctx.translate(0, (1 - pk) * 20);
    rrect(ctx, W / 2 - w / 2, 1030 - 50, w, 60, 30); ctx.fillStyle = C.Y; ctx.fill();
    text(ctx, lbl, W / 2, 1030 - 9, fU(30, 800), C.paperInk, 'center', 1); ctx.restore();
  });
  withAlpha(ctx, ease(t, 8.2, 8.6), () => text(ctx, 'Ilustrasi sahaja', W - 60, 584, fU(20, 600), C.dim, 'right'));
}

// ------------------------------------------------------------------ S4 check 2: goodwill discount  12.44 – 18.10
function bank(ctx, x, y, s, color) { // classical bank facade, origin top-left
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = color;
  ctx.beginPath(); ctx.moveTo(0, 70); ctx.lineTo(120, 0); ctx.lineTo(240, 70); ctx.closePath(); ctx.fill();
  ctx.fillRect(0, 78, 240, 16);
  for (let i = 0; i < 4; i++) ctx.fillRect(18 + i * 58, 102, 30, 104);
  ctx.fillRect(-8, 212, 256, 20);
  ctx.fillStyle = C.bg; text(ctx, 'RM', 120, 60, fD(30), C.bg, 'center');
  ctx.restore();
}
function sCheck2(ctx, t) {
  title(ctx, t, { kick: 'CHECK 2 / 3 · KONTRAK RULE OF 78', kickT: 13.34, l1: 'GOODWILL', l1T: 12.44, l2: 'DISCOUNT', l2T: 12.9, num: '02' });
  // bank + bubble
  const bk = sp(t, 13.5, SPRING.snappy);
  if (bk > 0) {
    ctx.save(); scaleAt(ctx, bk, 190, 840);
    bank(ctx, 70, 600, 1.0, C.ink);
    text(ctx, 'BANK', 190, 872, fU(28, 800), C.mute, 'center', 4);
    ctx.restore();
  }
  const qk = sp(t, 14.6, SPRING.snappy);
  if (qk > 0) {
    const x = 360, y = 604, w = 664, h = 116;
    ctx.save(); scaleAt(ctx, qk, x, y + h);
    rrect(ctx, x, y, w, h, 24); ctx.fillStyle = C.ink; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + 6, y + h - 40); ctx.lineTo(x - 34, y + h + 6); ctx.lineTo(x + 50, y + h - 6); ctx.fill();
    text(ctx, '"Boleh dapat goodwill', x + 32, y + 50, fU(34, 800), C.paperInk);
    text(ctx, 'discount tak?"', x + 32, y + 94, fU(34, 800), C.paperInk);
    ctx.restore();
  }
  // the tag
  const tk = sp(t, 15.96, SPRING.bouncy);
  if (tk > 0) {
    const x = 400, y = 752, w = 600, h = 120;
    ctx.save(); ctx.translate(x, y + h / 2); ctx.rotate(-0.05 + 0.06 * wobble(t - 15.96, 1.8, 4)); ctx.scale(tk, tk); ctx.translate(-x, -(y + h / 2));
    ctx.fillStyle = C.Y; ctx.beginPath();
    ctx.moveTo(x, y + h / 2); ctx.lineTo(x + 54, y); ctx.lineTo(x + w, y); ctx.lineTo(x + w, y + h); ctx.lineTo(x + 54, y + h); ctx.closePath(); ctx.fill();
    ctx.fillStyle = C.bg; ctx.beginPath(); ctx.arc(x + 50, y + h / 2, 12, 0, M.TAU); ctx.fill();
    text(ctx, 'GOODWILL DISCOUNT', x + 90, y + 82, fD(58), C.paperInk);
    ctx.restore();
  }
  // eligibility card
  const ek = sp(t, 16.58, SPRING.snappy);
  if (ek > 0) {
    const x = 56, y = 896, w = 968, h = 178;
    ctx.save(); ctx.translate(0, (1 - ek) * 200); ctx.globalAlpha *= clamp(ek * 1.5);
    rrect(ctx, x, y, w, h, 24); ctx.fillStyle = C.card; ctx.fill();
    rrect(ctx, x, y, w, h, 24); ctx.strokeStyle = C.line; ctx.lineWidth = 3; ctx.stroke();
    text(ctx, 'ADA SYARAT KELAYAKAN', x + 28, y + 48, fD(36), C.Y, 'left', 1);
    [['Tunggakan tak lebih 90 hari', 16.96], ['Tiada tindakan undang-undang', 17.48]].forEach(([s, ts], i) => {
      const ry = y + 92 + i * 50, rk = sn(t, ts - 0.2);
      ctx.save(); ctx.globalAlpha *= clamp(rk * 1.5); ctx.translate((1 - rk) * 30, 0);
      rrect(ctx, x + 28, ry - 26, 36, 36, 8); ctx.strokeStyle = C.Y; ctx.lineWidth = 3; ctx.stroke();
      tick(ctx, x + 46, ry - 8, 0.9, ease(t, ts, ts + 0.3), C.Y, 6);
      text(ctx, s, x + 82, ry + 2, fU(30, 700), C.ink);
      ctx.restore();
    });
    text(ctx, 'Sumber: ABM, AIBIM, ADFIM (16 Mac 2026)', x + w - 28, y + h - 18, fU(18, 600), C.mute, 'right');
    ctx.restore();
  }
}

// ------------------------------------------------------------------ S5 check 3: settlement quotation  18.10 – 23.76
function sCheck3(ctx, t) {
  title(ctx, t, { kick: 'CHECK 3 / 3', kickT: 18.10, l1: 'MINTA SETTLEMENT', l1T: 18.16, l2: 'QUOTATION', l2T: 19.4, size1: 118, num: '03' });
  const dk = sp(t, 18.6, SPRING.snappy);
  if (dk > 0) {
    const x = 70, y = 600, w = 560, h = 450;
    ctx.save(); ctx.translate(0, (1 - dk) * 500);
    ctx.translate(x + w / 2, y + h / 2); ctx.rotate(-0.025); ctx.translate(-x - w / 2, -y - h / 2);
    rrect(ctx, x, y, w, h, 20); ctx.fillStyle = C.paper; ctx.fill();
    ctx.save(); rrect(ctx, x, y, w, h, 20); ctx.clip(); ctx.fillStyle = C.paperInk; ctx.fillRect(x, y, w, 96); ctx.restore();
    text(ctx, 'SETTLEMENT', x + 30, y + 46, fD(36), C.ink, 'left', 1);
    text(ctx, 'QUOTATION', x + 30, y + 82, fD(36), C.Y, 'left', 1);
    const rows = [['Baki prinsipal', 0.62], ['Faedah / rebat', 0.48], ['Caj lain', 0.34]];
    rows.forEach(([lbl, bw], i) => {
      const rk = ease(t, 19.5 + i * 0.18, 19.8 + i * 0.18);
      const ry = y + 150 + i * 62;
      withAlpha(ctx, rk, () => {
        text(ctx, lbl, x + 30, ry, fU(28, 700), '#3A4256');
        ctx.fillStyle = '#DCE0EA'; rrect(ctx, x + w - 30 - 170 * rk, ry - 22, 170 * rk, 24, 8); ctx.fill();
      });
    });
    ctx.strokeStyle = '#C9CED9'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x + 30, y + 338); ctx.lineTo(x + w - 30, y + 338); ctx.stroke();
    // total row + highlighter on "berapa lagi balance"
    const hk = ease(t, 22.5, 22.9, E.outCubic);
    if (hk > 0) { ctx.fillStyle = 'rgba(255,199,44,0.85)'; ctx.fillRect(x + 20, y + 356, (w - 40) * hk, 60); }
    text(ctx, 'JUMLAH', x + 30, y + 398, fD(40), C.paperInk, 'left', 1);
    text(ctx, 'RM', x + w - 230, y + 398, fD(40), C.paperInk, 'left');
    ctx.fillStyle = '#C9CED9'; rrect(ctx, x + w - 180, y + 372, 150, 30, 8); ctx.fill();
    // stamp
    const sk = ease(t, 20.36, 20.52, E.inCubic);
    if (sk > 0) {
      const s = lerp(2.4, 1, sk) + (sk >= 1 ? 0.05 * wobble(t - 20.52, 3, 8) : 0);
      ctx.save(); ctx.translate(x + w - 150, y + 292); ctx.rotate(-0.2); ctx.scale(s, s); ctx.globalAlpha *= clamp(sk * 1.4);
      rrect(ctx, -110, -40, 220, 80, 12); ctx.strokeStyle = C.R; ctx.lineWidth = 8; ctx.stroke();
      text(ctx, 'RASMI', 0, 24, fD(62), C.R, 'center', 4);
      ctx.restore();
    }
    ctx.restore();
  }
  // "agak-agak" thought, crossed out
  const bk = sp(t, 20.96, SPRING.bouncy);
  if (bk > 0) {
    const cx = 842, cy = 720;
    ctx.save(); scaleAt(ctx, bk, cx, cy + 120);
    ctx.fillStyle = C.card; ctx.strokeStyle = C.line; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(cx, cy, 128, 0, M.TAU); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx - 110, cy + 150, 22, 0, M.TAU); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx - 150, cy + 196, 12, 0, M.TAU); ctx.fill(); ctx.stroke();
    text(ctx, 'RM ???', cx, cy + 22, fD(70), C.mute, 'center');
    text(ctx, 'AGAK-AGAK', cx, cy + 70, fU(22, 800), C.mute, 'center', 3);
    cross(ctx, cx, cy, 86, ease(t, 21.56, 21.95), C.R, 16);
    ctx.restore();
  }
  // "baki sebenar" pointer to the total
  const pk = sp(t, 22.96, SPRING.snappy);
  if (pk > 0) {
    ctx.save(); ctx.translate((1 - pk) * 200, 0); ctx.globalAlpha *= clamp(pk * 1.5);
    const x = 668, y = 952, w = 356, h = 92;
    rrect(ctx, x, y, w, h, 18); ctx.fillStyle = C.Y; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x, y + 30); ctx.lineTo(x - 30, y + 46); ctx.lineTo(x, y + 62); ctx.fill();
    text(ctx, 'BAKI SEBENAR', x + 26, y + 46, fD(40), C.paperInk, 'left', 1);
    text(ctx, 'hitam putih dari bank', x + 26, y + 76, fU(20, 700), C.paperInk);
    ctx.restore();
  }
  withAlpha(ctx, ease(t, 19.6, 20), () => text(ctx, 'Ilustrasi sahaja, bukan dokumen sebenar', 70, 1078, fU(18, 600), C.dim));
}

// ------------------------------------------------------------------ S6 emergency fund: fuel gauge  23.76 – 29.02
function noodles(ctx, x, y, s) { // generic instant-noodle bowl
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.strokeStyle = 'rgba(243,245,250,0.6)'; ctx.lineWidth = 5; ctx.lineCap = 'round';
  for (let i = -1; i <= 1; i++) { ctx.beginPath(); ctx.moveTo(i * 28, -70); ctx.bezierCurveTo(i * 28 + 14, -92, i * 28 - 14, -108, i * 28, -130); ctx.stroke(); }
  ctx.fillStyle = '#F2D27A'; ctx.beginPath(); ctx.ellipse(0, -40, 96, 22, 0, 0, M.TAU); ctx.fill();
  ctx.strokeStyle = '#D9A93A'; ctx.lineWidth = 4;
  for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(-60 + i * 24, -42, 12, 0, Math.PI); ctx.stroke(); }
  ctx.fillStyle = C.R; ctx.beginPath(); ctx.moveTo(-104, -40); ctx.quadraticCurveTo(-96, 40, 0, 44); ctx.quadraticCurveTo(96, 40, 104, -40); ctx.closePath(); ctx.fill();
  ctx.fillStyle = C.ink; ctx.fillRect(-104, -46, 208, 8);
  ctx.strokeStyle = C.ink; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(40, -120); ctx.lineTo(-20, -30); ctx.moveTo(62, -116); ctx.lineTo(4, -28); ctx.stroke();
  ctx.restore();
}
function sEmergency(ctx, t) {
  title(ctx, t, { kick: 'LEPAS TU · BONUS CHECK', kickT: 23.76, l1: 'DUIT KECEMASAN', l1T: 23.82, l2: 'MASIH CUKUP?', l2T: 26.44 });
  const gk = sp(t, 24.0, SPRING.snappy);
  if (gk <= 0) return;
  const cx = W / 2, cy = 1010, R = 330;
  ctx.save(); scaleAt(ctx, 0.7 + 0.3 * gk, cx, cy); ctx.globalAlpha *= clamp(gk * 1.5);
  // dial face
  ctx.fillStyle = C.card; ctx.beginPath(); ctx.arc(cx, cy, R + 24, Math.PI, 0); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = C.line; ctx.lineWidth = 4; ctx.stroke();
  // zones
  ctx.lineWidth = 34; ctx.lineCap = 'butt';
  ctx.strokeStyle = C.R; ctx.beginPath(); ctx.arc(cx, cy, R - 24, Math.PI, Math.PI * 1.22); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.14)'; ctx.beginPath(); ctx.arc(cx, cy, R - 24, Math.PI * 1.22, Math.PI * 2); ctx.stroke();
  // ticks
  for (let i = 0; i <= 8; i++) {
    const a = Math.PI + (i / 8) * Math.PI, r0 = R - 60, r1 = R - 84 - (i % 2 ? 0 : 14);
    ctx.strokeStyle = C.ink; ctx.lineWidth = i % 2 ? 3 : 6;
    ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); ctx.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); ctx.stroke();
  }
  text(ctx, 'E', cx - R + 80, cy - 20, fD(64), C.R, 'center');
  text(ctx, 'F', cx + R - 80, cy - 20, fD(64), C.ink, 'center');
  
  // needle level 0..1 (E..F): full, settle drains it, then the month-end scare
  const lvl = M.springKeys(t, [[24.0, 0], [24.46, 1], [25.02, 0.5], [26.44, 0.42], [27.2, 0.08]], SPRING.bouncy);
  const a = Math.PI + clamp(lvl, -0.02, 1.02) * Math.PI;
  ctx.strokeStyle = C.Y; ctx.lineWidth = 12; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(a) * (R - 70), cy + Math.sin(a) * (R - 70)); ctx.stroke();
  ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(cx, cy, 26, 0, M.TAU); ctx.fill();
  // readout
  const pct = Math.round(clamp(lvl) * 100);
  rrect(ctx, cx - 110, cy - 200, 220, 100, 22); ctx.fillStyle = C.bg; ctx.fill();
  text(ctx, `${pct}%`, cx, cy - 116, fD(84), pct < 22 ? C.R : C.ink, 'center');
  text(ctx, 'TANGKI DUIT KECEMASAN', cx, cy + 66, fU(26, 800), C.mute, 'center', 3);
  ctx.restore();
  // "bayar settle" drain chip
  const dk = sp(t, 25.02, SPRING.snappy), dOut = ease(t, 26.3, 26.6);
  withAlpha(ctx, dk * (1 - dOut), () => {
    ctx.save(); ctx.translate(0, (1 - dk) * -40);
    rrect(ctx, 640, 596, 384, 70, 35); ctx.fillStyle = C.ink; ctx.fill();
    text(ctx, '- BAYAR SETTLE', 832, 644, fD(40), C.paperInk, 'center', 1); ctx.restore();
  });
  // low-fuel warning + noodles at month end
  const wk = sn(t, 27.2);
  if (wk > 0) {
    const blink = (t * 2.5) % 1 < 0.6 ? 1 : 0.35;
    withAlpha(ctx, wk * blink, () => {
      rrect(ctx, 640, 596, 384, 70, 35); ctx.fillStyle = C.R; ctx.fill();
      text(ctx, 'AMARAN: LOW', 832, 644, fD(40), C.ink, 'center', 2);
    });
  }
  const nk = sp(t, 27.92, SPRING.bouncy);
  if (nk > 0) {
    ctx.save(); scaleAt(ctx, nk, 190, 760);
    noodles(ctx, 190, 760, 1.0);
    text(ctx, 'HUJUNG BULAN', 190, 830, fU(24, 800), C.Y, 'center', 3);
    ctx.restore();
  }
}

// ------------------------------------------------------------------ S7 CTA  29.02 – end
function sCTA(ctx, t, IMG) {
  // headline
  const x = 64;
  rise(ctx, 'NAK SENARAI', x, 470, fD(150), C.paperInk, t, 29.02);
  const bk = sn(t, 29.48);
  if (bk > 0) {
    const L = layout(ctx, 'SEMAK PENUH?', fD(132), 0);
    ctx.fillStyle = C.paperInk; para(ctx, x - 8, 492, (L.width + 60) * bk, 150, 24); ctx.fill();
    rise(ctx, 'SEMAK PENUH?', x + 24, 492 + 150 - 18, fD(132), C.Y, t, 29.56);
  }
  // KOMEN [SETTLE]
  const kk = sp(t, 30.28, SPRING.bouncy);
  if (kk > 0) {
    ctx.save(); scaleAt(ctx, kk, W / 2, 770);
    text(ctx, 'KOMEN', W / 2, 762, fD(120), C.paperInk, 'center', 4);
    ctx.restore();
  }
  const sk = sp(t, 30.72, SPRING.bouncy);
  if (sk > 0) {
    ctx.save(); ctx.translate(W / 2, 866); ctx.rotate(-0.04 + 0.05 * wobble(t - 30.72, 2, 5)); ctx.scale(sk, sk);
    rrect(ctx, -330, -90, 660, 180, 34); ctx.fillStyle = C.paperInk; ctx.fill();
    text(ctx, 'SETTLE', 0, 70, fD(190), C.Y, 'center', 8);
    ctx.restore();
  }
  // comment box: types SETTLE, sends
  const ck = sn(t, 30.9);
  if (ck > 0) {
    const bx = 120, by = 1004, bw = 840, bh = 104;
    ctx.save(); ctx.translate(0, (1 - ck) * 60); ctx.globalAlpha *= ck;
    rrect(ctx, bx, by, bw, bh, 52); ctx.fillStyle = '#FFFFFF'; ctx.fill();
    rrect(ctx, bx, by, bw, bh, 52); ctx.strokeStyle = C.paperInk; ctx.lineWidth = 5; ctx.stroke();
    ctx.fillStyle = C.paperInk; ctx.beginPath(); ctx.arc(bx + 54, by + bh / 2, 30, 0, M.TAU); ctx.fill();
    ctx.fillStyle = C.Y; ctx.beginPath(); ctx.arc(bx + 54, by + bh / 2 - 8, 10, 0, M.TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(bx + 54, by + bh / 2 + 22, 18, Math.PI, 0); ctx.fill();
    const word = 'SETTLE', n = Math.floor(clamp((t - 31.1) / 0.6) * word.length + 1e-6);
    const typed = word.slice(0, n);
    const sent = t >= 32.0;
    if (!sent) {
      if (n === 0) text(ctx, 'Tulis komen...', bx + 104, by + 66, fU(36, 600), '#9AA2B4');
      else text(ctx, typed, bx + 104, by + 68, fD(52), C.paperInk, 'left', 3);
      ctx.font = fD(52); ctx.letterSpacing = '3px'; const tw = n ? ctx.measureText(typed).width : 0; ctx.letterSpacing = '0px';
      if ((t * 2) % 1 < 0.55) { ctx.fillStyle = C.paperInk; ctx.fillRect(bx + 106 + tw, by + 26, 4, 52); }
    } else {
      const ok = sp(t, 32.0, SPRING.bouncy);
      ctx.save(); ctx.translate(0, (1 - ok) * 20); ctx.globalAlpha *= clamp(ok * 1.5);
      tick(ctx, bx + 128, by + 54, 1.2, ease(t, 32.05, 32.35), '#1FA463', 8);
      text(ctx, 'Komen dihantar!', bx + 160, by + 66, fU(36, 800), C.paperInk);
      ctx.restore();
    }
    const press = n === word.length ? 1 : 0;
    const pk = 1 - 0.15 * Math.exp(-Math.max(0, t - 31.9) * 12) * (t >= 31.9 ? 1 : 0);
    ctx.save(); scaleAt(ctx, pk, bx + bw - 52, by + bh / 2);
    ctx.fillStyle = press ? C.R : C.paperInk; ctx.beginPath(); ctx.arc(bx + bw - 52, by + bh / 2, 34, 0, M.TAU); ctx.fill();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(bx + bw - 52, by + bh / 2 + 16); ctx.lineTo(bx + bw - 52, by + bh / 2 - 16);
    ctx.moveTo(bx + bw - 66, by + bh / 2 - 2); ctx.lineTo(bx + bw - 52, by + bh / 2 - 16); ctx.lineTo(bx + bw - 38, by + bh / 2 - 2); ctx.stroke();
    ctx.restore();
    ctx.restore();
  }
  // brand row: logo + mascot
  const lk = sp(t, 29.3, SPRING.snappy);
  if (lk > 0 && IMG.logo) {
    ctx.save(); ctx.translate(-(1 - lk) * 500, 0);
    ctx.drawImage(IMG.logo, 64, 1184, 300, 184); ctx.restore();
  }
  const mk = sp(t, 29.5, SPRING.bouncy);
  const pose = t >= 30.28 ? IMG.flex : IMG.idea;
  const pk2 = t >= 30.28 ? sp(t, 30.28, SPRING.bouncy) : 1;
  if (mk > 0) {
    const x = 560, y = 1150, w = 460, h = 230;
    ctx.save(); ctx.translate((1 - mk) * 520, 0);
    rrect(ctx, x, y, w, h, 30); ctx.fillStyle = C.paperInk; ctx.fill();
    ctx.save(); rrect(ctx, x, y, w, h, 30); ctx.clip(); ctx.fillStyle = 'rgba(255,199,44,0.12)';
    for (let i = 0; i < 8; i++) { para(ctx, x - 200 + i * 90, y, 36, h, 140); ctx.fill(); } ctx.restore();
    ctx.beginPath(); ctx.rect(x - 80, 900, w + 160, y + h - 900); ctx.clip();
    sticker(ctx, pose, x + w / 2 + 20, y + h + 2, 300, 0.85 + 0.15 * pk2, 0.03 * wobble(t - 30.28, 2, 5));
    ctx.restore();
  }
}

// ------------------------------------------------------------------ scene table + wipe
const SCENES = [
  [0, sHook], [CUT.s2, sStop], [CUT.c1, sCheck1], [CUT.c2, sCheck2],
  [CUT.c3, sCheck3], [CUT.em, sEmergency], [CUT.cta, sCTA],
];
function drawScene(ctx, i, t, IMG) {
  const tone = SCENES[i][1] === sCTA ? 'yellow' : 'dark';
  background(ctx, t, tone);
  SCENES[i][1](ctx, t, IMG);
}
// Diagonal livery-stripe wipe: new scene behind the stripe, old ahead of it. Both on screen.
function frame(ctx, t, IMG) {
  let i = 0; for (let j = 0; j < SCENES.length; j++) if (t >= SCENES[j][0] - WIPE / 2) i = j;
  const T = SCENES[i][0];
  const p = i === 0 ? 1 : E.inOutCubic(prog(t, T - WIPE / 2, T + WIPE / 2));
  if (p >= 1) { drawScene(ctx, i, t, IMG); return; }
  const slope = 0.42, span = W + H * slope + 400;
  const xTop = -200 + p * span; // wipe edge position at y=0
  const edge = (y) => xTop - y * slope;
  const region = (left) => {
    ctx.beginPath();
    if (left) { ctx.moveTo(-10, -10); ctx.lineTo(edge(-10), -10); ctx.lineTo(edge(H + 10), H + 10); ctx.lineTo(-10, H + 10); }
    else { ctx.moveTo(W + 10, -10); ctx.lineTo(edge(-10), -10); ctx.lineTo(edge(H + 10), H + 10); ctx.lineTo(W + 10, H + 10); }
    ctx.closePath();
  };
  ctx.save(); region(false); ctx.clip(); drawScene(ctx, i - 1, t, IMG); ctx.restore();
  ctx.save(); region(true); ctx.clip(); drawScene(ctx, i, t, IMG); ctx.restore();
  // the stripe itself: yellow band + dark pinstripe
  ctx.save();
  ctx.fillStyle = C.Y; ctx.beginPath();
  ctx.moveTo(edge(-10) - 90, -10); ctx.lineTo(edge(-10), -10); ctx.lineTo(edge(H + 10), H + 10); ctx.lineTo(edge(H + 10) - 90, H + 10); ctx.closePath(); ctx.fill();
  ctx.fillStyle = C.paperInk; ctx.beginPath();
  ctx.moveTo(edge(-10) - 120, -10); ctx.lineTo(edge(-10) - 104, -10); ctx.lineTo(edge(H + 10) - 104, H + 10); ctx.lineTo(edge(H + 10) - 120, H + 10); ctx.closePath(); ctx.fill();
  ctx.restore();
}

M.film({
  fonts: [fD(100), fU(40, 800), fU(40, 700), fU(40, 600)],
  images: {
    logo: 'assets/logo.png', confused: 'assets/confused.png', clipboard: 'assets/clipboard.png',
    idea: 'assets/idea.png', facepalm: 'assets/facepalm.png', thinking: 'assets/thinking.png', flex: 'assets/flex.png',
  },
  samples: 6,
  hits: [],
  async init() { PHRASES = await fetch('assets/phrases.json').then((r) => r.json()); },
  draw(ctx, u, t, IMG) {
    frame(ctx, t, IMG);
    hud(ctx, t, IMG);
    driverCam(ctx, t, IMG);
    checklist(ctx, t);
    captions(ctx, t);
  },
});
