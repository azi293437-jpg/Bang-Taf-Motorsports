// Angin Tayar Kereta Sarat (Bang Taf Motorsports): pure function of time.
// The clock is the voice-over: words.json holds word timings (VO placed at +VO_OFF s in audio/vo.wav).
// docs/shotlist.md is the plan this file follows.
import * as M from './lib/motion.js';

const { W, H, E, prog, lerp, clamp, SPRING, font, fill, rrect, mix, noise1, hash01, TAU } = M;

// ------------------------------------------------------------------ brand
const C = {
  carbon: '#0B0B0C', panel: '#17181B', steel: '#2A2C31', line: '#3A3D44',
  yellow: '#F2D548', white: '#F4F4F2', grey: '#9AA0A8',
  red: '#E5484D', green: '#3FB950', blue: '#4EA8FF', orange: '#FF8A2A',
  body: '#8E949C', bodyDark: '#5E646C', glass: '#1A222C',
};
const D = 'Display';
const UIF = (size, w = 800) => `${w} ${Math.round(size)}px UI`;
const UII = (size) => `italic 900 ${Math.round(size)}px UI`;
const DF = (size) => `400 ${Math.round(size)}px ${D}`;
const VO_OFF = 0.3;

// ------------------------------------------------------------------ time helpers (seconds)
const sp = (t, t0, cfg = SPRING.bouncy) => M.spring(t - t0, cfg);
const snap = (t, t0) => M.spring(t - t0, SPRING.snappy);
const B = (s) => (s - 0.00147) / 0.468751;            // seconds -> beats on beats.json grid

// ------------------------------------------------------------------ scenes
const SCENES = [
  { id: 'hook', t0: 0, t1: 14.2 },
  { id: 'intro', t0: 14.2, t1: 19.5 },
  { id: 'max', t0: 19.5, t1: 27.0, n: 1, chip: 'JANGAN IKUT DINDING TAYAR' },
  { id: 'pelekat', t0: 27.0, t1: 33.2, n: 2, chip: 'MANA NILAI BETUL?' },
  { id: 'muatan', t0: 33.2, t1: 42.1, n: 3, chip: 'KERETA SARAT?' },
  { id: 'sejuk', t0: 42.1, t1: 50.6, n: 4, chip: 'BILA NAK ISI?' },
  { id: 'lentur', t0: 50.6, t1: 62.0, n: 5, chip: 'KENAPA PENTING?' },
  { id: 'spare', t0: 62.0, t1: 68.2, n: 'B', chip: 'BONUS: TAYAR SPARE' },
  { id: 'balik', t0: 68.2, t1: 71.0, n: 'B', chip: 'LEPAS CUTI' },
  { id: 'cta', t0: 71.0, t1: 75.55 },
  { id: 'end', t0: 75.55, t1: 99 },
];
const WHIP = 0.34;

// Labels: [t, slot, text, kind]  kind: ok | bad | info
const LABELS = {
  hook: [[7.3, 0, 'ANGIN TAYAR: MACAM HARI BIASA?', 'info'], [10.5, 1, 'TAYAR CEPAT PANAS', 'bad'], [11.4, 2, 'STERENG RASA BERAT', 'bad'], [12.6, 3, 'MINYAK LAJU HABIS', 'bad']],
  max: [[23.6, 0, 'MAX PRESS = HAD MAKSIMUM', 'bad'], [24.9, 1, 'BUKAN TEKANAN DISYORKAN', 'bad']],
  pelekat: [[29.0, 0, 'PELEKAT: TIANG PINTU PEMANDU', 'ok'], [31.2, 1, 'ATAU DALAM BUKU MANUAL', 'info']],
  muatan: [[37.4, 0, 'BEBAN BIASA: HARI-HARI', 'info'], [39.9, 1, 'SARAT? GUNA MUATAN PENUH', 'ok']],
  sejuk: [[43.5, 0, 'ISI MASA TAYAR SEJUK', 'ok'], [45.5, 1, 'STESEN MINYAK DEKAT RUMAH', 'info'], [48.4, 2, 'PANAS = BACAAN TINGGI PALSU', 'bad']],
  lentur: [[56.9, 0, 'TAYAR PANAS', 'bad'], [58.0, 1, 'HAUS TAK SEKATA', 'bad'], [59.1, 2, 'MINYAK BOROS', 'bad'], [60.6, 3, 'RISIKO TAYAR PECAH', 'danger']],
  spare: [[63.2, 0, 'SEMAK TAYAR SPARE SEKALI', 'info'], [67.2, 1, 'SPARE PUN KEMPIS?', 'bad']],
  balik: [[69.7, 0, 'KEMBALIKAN TEKANAN BIASA', 'ok']],
};

// Sticker poses: [t, name]
const POSES = [
  [0.35, 'confident'], [6.9, 'thinking'], [9.7, 'shocked'], [14.35, 'laugh'], [19.6, 'point'], [23.5, 'shrug'],
  [27.1, 'idea'], [33.3, 'checklist'], [42.2, 'thumbs'], [48.3, 'facepalm'], [50.8, 'thinking'], [60.5, 'shocked'],
  [62.2, 'point'], [66.6, 'facepalm'], [68.5, 'thumbs'], [71.2, 'car'], [73.4, 'checklist'], [75.7, 'fist'],
];

// Caption keywords (highlighted): lower-case, punctuation stripped
const KEY = new Set(['sarat', 'biasa', 'panas', 'berat', 'habis', 'bang', 'taf', 'lima', 'max', 'press', 'maksimum', 'bukan',
  'pelekat', 'pemandu', 'manual', 'muatan', 'penuh', 'sejuk', 'rumah', 'palsu', 'melentur', 'sekata', 'boros', 'pecah',
  'spare', 'kempis', 'share', 'semak', 'belum', 'follow', 'minggu', 'satu', 'dua', 'tiga', 'empat', 'bonus', 'kampung']);

let WORDS = [], CHUNKS = [];
function buildChunks(words) {
  const out = []; let cur = [];
  const push = () => { if (cur.length) out.push(cur); cur = []; };
  words.forEach((w, i) => {
    cur.push(w);
    const end = /[.,?!:]$|\.\.\.$/.test(w.w);
    const gap = words[i + 1] ? words[i + 1].s - w.e : 9;
    if (end || cur.length >= 4 || gap > 0.25) push();
  });
  push();
  return out.map((ws) => ({ ws, s: ws[0].s, e: ws[ws.length - 1].e }));
}

// ------------------------------------------------------------------ HITS (sound on every accent)
const HITS = [];
const hit = (s, label, sfx, opts) => HITS.push([B(s), label, sfx, opts || {}]);
hit(0.35, 'car drives in', 'whoosh', { len: 0.6, from: 300, to: 1400 });
[3.2, 3.35, 3.5, 3.65, 3.8].forEach((s, i) => hit(s, 'head ' + i, 'pop', { pitch: ['C5', 'D5', 'E5', 'G5', 'A5'][i] }));
[4.15, 4.45, 4.75].forEach((s, i) => hit(s, 'bag ' + i, 'thud', { pitch: 140 - i * 15 }));
[5.65, 5.85].forEach((s, i) => hit(s, 'gift ' + i, 'tok', { pitch: ['E6', 'A6'][i] }));
hit(7.1, 'gauge', 'pop', { pitch: 'D6' });
SCENES.forEach((sc, i) => { if (i > 0 && sc.id !== 'end') hit(sc.t0 - 0.12, 'whip ' + sc.id, 'whoosh', { len: 0.4, from: 2400, to: 600 }); });
SCENES.filter((s) => s.n).forEach((sc) => hit(sc.t0 + 0.12, 'chip ' + sc.n, 'click'));
Object.values(LABELS).flat().forEach(([s, , txt, kind]) => hit(s, 'label ' + txt, kind === 'danger' ? 'impact' : 'blip', { pitch: kind === 'bad' ? 'A4' : kind === 'ok' ? 'E6' : 'C6' }));
POSES.forEach(([s, n]) => hit(s, 'sticker ' + n, 'boing', { pitch: 'G4', to: 'C5', gain: 0.15 }));
hit(14.25, 'five', 'impact');
hit(22.3, 'max press', 'tick');
hit(24.85, 'red x', 'thud');
hit(38.5, 'muatan ring', 'bell', { pitch: 'E6' });
hit(40.7, 'guna ni stamp', 'thud');
hit(48.3, 'hot needle', 'riser', { len: 0.5 });
hit(53.9, 'load arrow', 'thud');
hit(74.3, 'dah semak', 'bell', { pitch: 'G6' });
hit(75.3, 'belum', 'pop', { pitch: 'C5' });
hit(75.6, 'end card', 'impact');
hit(75.9, 'logo', 'bell', { pitch: 'D6' });

// ------------------------------------------------------------------ backdrop
let CARBON = null;
function makeCarbon() {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const c = cv.getContext('2d');
  c.fillStyle = C.carbon; c.fillRect(0, 0, W, H);
  const s = 18;
  for (let y = 0; y < H; y += s) for (let x = 0; x < W; x += s) {
    const odd = ((x / s) + (y / s)) % 2 === 0;
    const g = c.createLinearGradient(x, y, odd ? x + s : x, odd ? y : y + s);
    g.addColorStop(0, '#141416'); g.addColorStop(0.5, '#1d1e21'); g.addColorStop(1, '#101012');
    c.fillStyle = g; c.fillRect(x + 1, y + 1, s - 2, s - 2);
  }
  const v = c.createRadialGradient(W / 2, H * 0.42, 200, W / 2, H * 0.45, H * 0.75);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.65)');
  c.fillStyle = v; c.fillRect(0, 0, W, H);
  return cv;
}
function backdrop(ctx, t) {
  ctx.drawImage(CARBON, 0, 0);
  // slow diagonal sheen
  const x = ((t * 90) % (W * 2.4)) - W * 0.7;
  const g = ctx.createLinearGradient(x - 300, 0, x + 300, H * 0.3);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.045)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
function hazard(ctx, y, h, t) {
  ctx.save(); ctx.beginPath(); ctx.rect(0, y, W, h); ctx.clip();
  ctx.fillStyle = C.yellow; ctx.fillRect(0, y, W, h);
  ctx.fillStyle = '#111';
  const off = (t * 40) % 60;
  for (let x = -60 - h + off; x < W + 60; x += 60) {
    ctx.beginPath(); ctx.moveTo(x, y + h); ctx.lineTo(x + 30, y + h); ctx.lineTo(x + 30 + h, y); ctx.lineTo(x + h, y); ctx.fill();
  }
  ctx.restore();
}

// ------------------------------------------------------------------ header
function header(ctx, t, IMG) {
  const k = sp(t, -0.1, SPRING.snappy);
  const y0 = 250 - (1 - k) * 160;
  // logo badge
  const lh = 104, lw = lh * (IMG.logo.width / IMG.logo.height);
  ctx.save();
  rrect(ctx, 72, y0, lw, lh, 16); ctx.fillStyle = '#000'; ctx.fill();
  ctx.clip(); ctx.drawImage(IMG.logo, 72, y0, lw, lh); ctx.restore();
  rrect(ctx, 72, y0, lw, lh, 16); ctx.strokeStyle = C.yellow; ctx.lineWidth = 3; ctx.stroke();
  // topic tag
  ctx.textAlign = 'right';
  ctx.font = DF(30); ctx.fillStyle = C.yellow; ctx.fillText('TIPS AUTOMOTIF', 930, y0 + 42);
  ctx.font = DF(44); ctx.fillStyle = C.white; ctx.fillText('ANGIN TAYAR KERETA SARAT', 930, y0 + 92);
  ctx.textAlign = 'left';
  hazard(ctx, y0 + 126, 20, t);
}

// ------------------------------------------------------------------ step chip
function stepChip(ctx, t, sc) {
  if (!sc.n) return;
  const k = sp(t, sc.t0 + 0.08, SPRING.bouncy);
  const y = 440;
  ctx.save();
  // number disc
  const r = 40, cx = 72 + r;
  ctx.translate(cx, y); ctx.scale(k, k); ctx.rotate((1 - k) * -1.2);
  ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); ctx.fillStyle = C.yellow; ctx.fill();
  ctx.font = DF(sc.n === 'B' ? 40 : 52); ctx.fillStyle = '#111'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(sc.n === 'B' ? '+' : String(sc.n), 0, 3);
  ctx.restore();
  // label pill: wipes open from the disc
  const p = E.outCubic(prog(t, sc.t0 + 0.15, sc.t0 + 0.5));
  if (p <= 0) return;
  ctx.font = DF(44);
  const tw = ctx.measureText(sc.chip).width + 56;
  const x = 72 + r * 2 + 14;
  ctx.save(); ctx.beginPath(); ctx.rect(x, y - 40, tw * p, 80); ctx.clip();
  rrect(ctx, x, y - 36, tw, 72, 14); ctx.fillStyle = '#000'; ctx.fill();
  ctx.strokeStyle = C.yellow; ctx.lineWidth = 3; ctx.stroke();
  ctx.fillStyle = C.white; ctx.textBaseline = 'middle'; ctx.fillText(sc.chip, x + 28, y + 3);
  ctx.restore(); ctx.textBaseline = 'alphabetic';
}

// ------------------------------------------------------------------ labels (right of sticker)
function labels(ctx, t, list) {
  if (!list) return;
  const x = 440, w = 490;
  for (const [t0, slot, txt, kind] of list) {
    const k = sp(t, t0, SPRING.snappy);
    if (k <= 0) continue;
    const y = 1030 + slot * 74;
    const col = kind === 'ok' ? C.green : kind === 'info' ? C.yellow : C.red;
    ctx.save();
    if (kind === 'danger') M.shake(ctx, t, t0, 12, 5, 0.25);
    ctx.translate((1 - k) * -90, 0); ctx.globalAlpha = clamp(k * 1.5);
    rrect(ctx, x, y, w, 62, 10);
    ctx.fillStyle = kind === 'danger' ? '#3a0d10' : 'rgba(20,21,24,0.94)'; ctx.fill();
    ctx.strokeStyle = mix(col, '#000000', 0.35); ctx.lineWidth = 2; ctx.stroke();
    rrect(ctx, x, y, 14, 62, 6); ctx.fillStyle = col; ctx.fill();
    let size = 31; ctx.font = UIF(size);
    while (ctx.measureText(txt).width > w - 50 && size > 22) { size -= 1; ctx.font = UIF(size); }
    ctx.fillStyle = kind === 'danger' ? '#FFD7D8' : C.white; ctx.textBaseline = 'middle';
    ctx.fillText(txt, x + 32, y + 33);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  }
}

// ------------------------------------------------------------------ sticker
function sticker(ctx, t, IMG, opts = {}) {
  let i = -1;
  for (let j = 0; j < POSES.length; j++) if (t >= POSES[j][0]) i = j;
  if (i < 0) return;
  const [t0, name] = POSES[i];
  const img = IMG['stk_' + name];
  if (!img) return;
  const end = opts.end || 0;
  const hgt = lerp(300, 330, end);
  const s = hgt / img.height;
  const w = img.width * s;
  const bx = lerp(34, W / 2 - w / 2, end), by = lerp(1306, 1290, end);
  const k = sp(t, t0, SPRING.bouncy);
  const bob = Math.sin(t * 2.4) * 5, rot = Math.sin(t * 1.7 + 1) * 0.02;
  ctx.save();
  ctx.translate(bx + w / 2, by + bob);
  ctx.rotate(rot + (1 - k) * -0.25);
  const sc = lerp(0.55, 1, k);
  ctx.scale(sc, sc);
  ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 10;
  ctx.drawImage(img, -w / 2, -hgt, w, hgt);
  ctx.restore();
}

// ------------------------------------------------------------------ caption (karaoke + highlighter)
function caption(ctx, t) {
  const tv = t - VO_OFF;
  let ci = -1;
  for (let j = 0; j < CHUNKS.length; j++) if (tv >= CHUNKS[j].s - 0.08) ci = j;
  if (ci < 0) return;
  const ch = CHUNKS[ci];
  const next = CHUNKS[ci + 1];
  if (tv > ch.e + 0.6 && (!next || tv < next.s - 0.08)) return;
  const size = 56;
  ctx.font = UII(size);
  const space = ctx.measureText(' ').width;
  const ws = ch.ws.map((w) => ({ ...w, txt: w.w.replace(/\.\.\.$/, '...'), wd: ctx.measureText(w.w).width }));
  const total = ws.reduce((a, w) => a + w.wd, 0) + space * (ws.length - 1);
  let sz = size;
  if (total > 860) sz = size * 860 / total;
  const scale = sz / size;
  const bw = total * scale + 70, bh = 104;
  const cx = 500, cy = 1378;
  const k = sp(tv, ch.s - 0.08, SPRING.snappy);
  ctx.save();
  ctx.translate(cx, cy); ctx.scale(lerp(0.85, 1, k), lerp(0.85, 1, k));
  rrect(ctx, -bw / 2, -bh / 2, bw, bh, 18); ctx.fillStyle = C.white; ctx.fill();
  ctx.lineWidth = 4; ctx.strokeStyle = '#000'; ctx.stroke();
  ctx.scale(scale, scale);
  let x = -total / 2;
  ctx.textBaseline = 'middle';
  for (const w of ws) {
    const said = tv >= w.s - 0.05;
    const key = KEY.has(w.w.toLowerCase().replace(/[^a-z-]/g, ''));
    if (key && said) {
      const p = E.outCubic(prog(tv, w.s - 0.05, w.s + 0.15));
      ctx.save(); ctx.transform(1, 0, -0.18, 1, 0, 0);
      ctx.fillStyle = C.yellow; ctx.fillRect(x - 6, -size * 0.52, (w.wd + 12) * p, size * 1.04);
      ctx.restore();
    }
    ctx.font = UII(size);
    ctx.fillStyle = said ? '#111' : 'rgba(17,17,17,0.28)';
    ctx.fillText(w.w, x, 4);
    x += w.wd + space;
  }
  ctx.restore(); ctx.textBaseline = 'alphabetic';
}

// ------------------------------------------------------------------ car (generic sedan, faces right)
// Units: 100 wide; y down from roof line; ground at y = 37.5.
function car(ctx, cx, groundY, len, o = {}) {
  const s = len / 100;
  const x0 = cx - len / 2;
  const sag = (o.sag || 0) * 1.6;                 // body drops on its springs
  const roll = o.roll || 0;                       // wheel rotation (rad)
  const P = (x, y) => [x0 + x * s, groundY + (y - 37.5 + sag) * s];
  ctx.save();
  // shadow
  ctx.fillStyle = 'rgba(0,0,0,0.5)';
  ctx.beginPath(); ctx.ellipse(cx, groundY + 4, len * 0.5, 14, 0, 0, TAU); ctx.fill();
  // heat glow under tyres
  if (o.heat > 0) for (const wx of [20, 80]) {
    const [gx, gy] = [x0 + wx * s, groundY - 6 * s];
    const g = ctx.createRadialGradient(gx, gy + 6 * s, 4, gx, gy + 6 * s, 15 * s);
    g.addColorStop(0, `rgba(255,120,30,${0.75 * o.heat})`); g.addColorStop(1, 'rgba(255,80,0,0)');
    ctx.fillStyle = g; ctx.fillRect(gx - 16 * s, gy - 12 * s, 32 * s, 30 * s);
  }
  // roof load (drawn behind body top)
  if (o.load) roofLoad(ctx, P, s, o.load, o.t || 0);
  // body
  const body = [[2, 31], [0.5, 22], [2.5, 15.5], [17, 13], [24, 11.6], [36, 2.6], [58, 2.2], [74, 11.4], [92, 14], [99.5, 18.5], [100, 25], [98.5, 31]];
  ctx.beginPath();
  body.forEach(([x, y], i) => { const [px, py] = P(x, y); i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); });
  ctx.closePath();
  const g = ctx.createLinearGradient(0, P(0, 2)[1], 0, P(0, 31)[1]);
  g.addColorStop(0, '#B5BBC2'); g.addColorStop(0.45, C.body); g.addColorStop(1, C.bodyDark);
  ctx.fillStyle = g; ctx.lineJoin = 'round'; ctx.fill();
  ctx.strokeStyle = '#2b2e33'; ctx.lineWidth = 3; ctx.stroke();
  // windows
  ctx.beginPath();
  [[26, 11.4], [37, 4], [57, 3.6], [71, 11.2]].forEach(([x, y], i) => { const [px, py] = P(x, y); i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); });
  ctx.closePath(); ctx.fillStyle = C.glass; ctx.fill();
  // passengers
  const heads = [[31, 8.2], [38.5, 7.6], [45, 7.6], [55, 7.4], [63.5, 7.6]];
  heads.forEach(([hx, hy], i) => {
    const k = o.heads ? clamp(o.heads[i]) : 0;
    if (k <= 0) return;
    const [px, py] = P(hx, hy);
    ctx.save(); ctx.translate(px, py + (1 - k) * 4 * s); ctx.scale(k, k);
    ctx.beginPath(); ctx.arc(0, 0, 2.5 * s, 0, TAU); ctx.fillStyle = '#C98E62'; ctx.fill();
    ctx.beginPath(); ctx.arc(0, -0.6 * s, 2.6 * s, Math.PI, TAU); ctx.fillStyle = '#2A1E18'; ctx.fill();
    ctx.restore();
  });
  // B-pillar + glass sheen
  ctx.strokeStyle = '#2b2e33'; ctx.lineWidth = 0.9 * s;
  ctx.beginPath(); ctx.moveTo(...P(49.5, 3.4)); ctx.lineTo(...P(50.3, 11.4)); ctx.stroke();
  ctx.save(); ctx.globalAlpha = 0.12; ctx.fillStyle = '#fff';
  ctx.beginPath(); ctx.moveTo(...P(40, 3.9)); ctx.lineTo(...P(45, 3.8)); ctx.lineTo(...P(38, 11.3)); ctx.lineTo(...P(33, 11.3)); ctx.fill(); ctx.restore();
  // door seams, beltline, handles
  ctx.lineWidth = 1.6; ctx.strokeStyle = 'rgba(30,32,36,0.8)';
  for (const [a, b] of [[[28, 12], [27.5, 30]], [[50.5, 12], [50.5, 30]], [[72, 12], [71, 29]]]) { ctx.beginPath(); ctx.moveTo(...P(...a)); ctx.lineTo(...P(...b)); ctx.stroke(); }
  ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(...P(3, 17.5)); ctx.lineTo(...P(97, 18)); ctx.stroke();
  ctx.fillStyle = '#30343a';
  for (const hx of [40, 62]) { const [px, py] = P(hx, 15); ctx.fillRect(px, py, 4 * s, 0.9 * s); }
  // lights
  ctx.fillStyle = '#FFF4C8'; ctx.beginPath(); ctx.moveTo(...P(93, 15)); ctx.lineTo(...P(99.3, 17.6)); ctx.lineTo(...P(99.5, 20)); ctx.lineTo(...P(93, 18)); ctx.fill();
  ctx.fillStyle = '#D8312F'; ctx.beginPath(); ctx.moveTo(...P(1.2, 17)); ctx.lineTo(...P(6, 16)); ctx.lineTo(...P(6, 19.5)); ctx.lineTo(...P(1, 20.5)); ctx.fill();
  // arches
  for (const wx of [20, 80]) {
    const [ax, ay] = P(wx, 29.5);
    ctx.beginPath(); ctx.arc(ax, ay, 9.2 * s, Math.PI, TAU); ctx.fillStyle = '#0d0e10'; ctx.fill();
  }
  ctx.restore();
  // wheels (do not sag: they sit on the ground)
  for (const wx of [20, 80]) wheel(ctx, x0 + wx * s, groundY - 7.4 * s, 7.4 * s, roll, { flat: o.flat || 0, heat: o.heat || 0 });
}
function roofLoad(ctx, P, s, load, t) {
  // load: {bags:[k,k,k], gifts:[k,k]}
  const items = [
    [38, 'bag', '#B5462F', 10, 5.6], [48.5, 'bag', '#2F5DA8', 9, 6.4], [57.5, 'bag', '#3E7D4A', 7.5, 4.8],
    [42, 'gift', '#E9C46A', 6.5, 4.6], [52, 'gift', '#D64F6B', 5.5, 3.8],
  ];
  // rack
  if (Math.max(...(load.bags || [0])) > 0) {
    ctx.strokeStyle = '#222'; ctx.lineWidth = 1.2 * s;
    ctx.beginPath(); ctx.moveTo(...P(34, 2.4)); ctx.lineTo(...P(61, 2.0)); ctx.stroke();
  }
  items.forEach(([x, kind, col, w, h], i) => {
    const k = kind === 'bag' ? (load.bags || [])[i] || 0 : (load.gifts || [])[i - 3] || 0;
    if (k <= 0) return;
    const baseY = kind === 'gift' ? (i === 3 ? 2.0 - 5.6 : 2.0 - 6.4) : 2.0;
    const drop = (1 - clamp(k)) * -30;
    const [px, py] = P(x - w / 2, baseY - h + drop);
    const ww = w * s, hh = h * s;
    ctx.save();
    ctx.translate(px + ww / 2, py + hh); ctx.scale(1 + (k - 1) * 0.6, 1 - (k - 1) * 0.6); ctx.translate(-(px + ww / 2), -(py + hh));
    rrect(ctx, px, py, ww, hh, kind === 'bag' ? 1.2 * s : 0.5 * s); ctx.fillStyle = col; ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,0.5)'; ctx.lineWidth = 2; ctx.stroke();
    if (kind === 'bag') {
      ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(px + ww * 0.15, py + hh * 0.2, ww * 0.7, hh * 0.08);
      ctx.strokeStyle = '#222'; ctx.lineWidth = 0.8 * s; ctx.beginPath(); ctx.moveTo(px + ww * 0.35, py); ctx.lineTo(px + ww * 0.35, py - 1.2 * s); ctx.lineTo(px + ww * 0.65, py - 1.2 * s); ctx.lineTo(px + ww * 0.65, py); ctx.stroke();
    } else {
      ctx.fillStyle = '#fff'; ctx.fillRect(px + ww * 0.44, py, ww * 0.12, hh); ctx.fillRect(px, py + hh * 0.4, ww, hh * 0.16);
    }
    ctx.restore();
  });
}
function wheel(ctx, x, y, r, roll, o = {}) {
  const flat = o.flat || 0;
  ctx.save(); ctx.translate(x, y);
  // tyre: squashed at the bottom when flat
  ctx.beginPath();
  for (let i = 0; i <= 64; i++) {
    const a = (i / 64) * TAU;
    let rr = r, yy = Math.sin(a);
    if (yy > 0) { const bul = flat * yy ** 4; rr = r * (1 + 0.1 * bul); }
    let px = Math.cos(a) * rr, py = Math.sin(a) * rr;
    py = Math.min(py, r * (1 - 0.12 * flat));
    i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
  }
  ctx.closePath(); ctx.fillStyle = '#141416'; ctx.fill();
  if (o.heat > 0) { ctx.strokeStyle = `rgba(255,120,40,${0.9 * o.heat})`; ctx.lineWidth = r * 0.12; ctx.stroke(); }
  ctx.strokeStyle = '#2a2b2f'; ctx.lineWidth = r * 0.06; ctx.beginPath(); ctx.arc(0, 0, r * 0.86, 0, TAU); ctx.stroke();
  // rim
  const rg = ctx.createRadialGradient(-r * 0.2, -r * 0.2, 1, 0, 0, r * 0.64);
  rg.addColorStop(0, '#E8EBEE'); rg.addColorStop(1, '#8A9098');
  ctx.beginPath(); ctx.arc(0, 0, r * 0.62, 0, TAU); ctx.fillStyle = rg; ctx.fill();
  ctx.rotate(roll);
  ctx.fillStyle = '#3A3E44';
  for (let i = 0; i < 5; i++) {
    ctx.rotate(TAU / 5);
    ctx.beginPath(); ctx.moveTo(-r * 0.07, r * 0.14); ctx.lineTo(-r * 0.15, r * 0.56); ctx.lineTo(r * 0.15, r * 0.56); ctx.lineTo(r * 0.07, r * 0.14); ctx.fill();
  }
  ctx.beginPath(); ctx.arc(0, 0, r * 0.13, 0, TAU); ctx.fillStyle = '#C9CED3'; ctx.fill();
  ctx.restore();
}

// ------------------------------------------------------------------ gauge
function gauge(ctx, x, y, r, val, o = {}) {
  // val 0..1 across a 240-degree dial
  ctx.save(); ctx.translate(x, y);
  ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); ctx.fillStyle = '#111'; ctx.fill();
  ctx.lineWidth = r * 0.08; ctx.strokeStyle = o.ring || C.yellow; ctx.stroke();
  ctx.beginPath(); ctx.arc(0, 0, r * 0.9, 0, TAU); ctx.fillStyle = '#F2F2EE'; ctx.fill();
  const a0 = Math.PI * 0.75, a1 = Math.PI * 2.25;
  // zones
  const zone = (f0, f1, col) => { ctx.beginPath(); ctx.arc(0, 0, r * 0.74, lerp(a0, a1, f0), lerp(a0, a1, f1)); ctx.strokeStyle = col; ctx.lineWidth = r * 0.1; ctx.stroke(); };
  zone(0, 0.35, '#F0B429'); zone(0.35, 0.68, C.green); zone(0.68, 1, C.red);
  ctx.strokeStyle = '#222';
  for (let i = 0; i <= 20; i++) {
    const a = lerp(a0, a1, i / 20), big = i % 5 === 0;
    ctx.lineWidth = big ? r * 0.04 : r * 0.02;
    ctx.beginPath(); ctx.moveTo(Math.cos(a) * r * 0.82, Math.sin(a) * r * 0.82); ctx.lineTo(Math.cos(a) * r * (big ? 0.62 : 0.7), Math.sin(a) * r * (big ? 0.62 : 0.7)); ctx.stroke();
  }
  ctx.font = UIF(r * 0.17); ctx.fillStyle = '#333'; ctx.textAlign = 'center'; ctx.fillText('PSI', 0, r * 0.5);
  const a = lerp(a0, a1, clamp(val, -0.05, 1.05));
  ctx.rotate(a);
  ctx.fillStyle = C.red; ctx.beginPath(); ctx.moveTo(-r * 0.12, -r * 0.05); ctx.lineTo(r * 0.8, 0); ctx.lineTo(-r * 0.12, r * 0.05); ctx.fill();
  ctx.rotate(-a);
  ctx.beginPath(); ctx.arc(0, 0, r * 0.09, 0, TAU); ctx.fillStyle = '#222'; ctx.fill();
  ctx.restore();
}
function tag(ctx, x, y, txt, col, k = 1, size = 34) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
  ctx.font = DF(size); const w = ctx.measureText(txt).width + 36;
  rrect(ctx, -w / 2, -size * 0.75, w, size * 1.5, 10); ctx.fillStyle = col; ctx.fill();
  ctx.fillStyle = col === C.yellow ? '#111' : '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, 0, 2);
  ctx.restore(); ctx.textBaseline = 'alphabetic';
}

// ------------------------------------------------------------------ scene bodies
function sceneHook(ctx, t) {
  // car drives in, wheels roll with travel
  const k = sp(t, -0.12, { stiffness: 60, damping: 13 });
  const cx = lerp(-700, 540, k);
  const roll = (cx + 700) / (100) ;
  const heads = [3.2, 3.35, 3.5, 3.65, 3.8].map((s) => sp(t, s, SPRING.bouncy));
  const bags = [4.15, 4.45, 4.75].map((s) => sp(t, s, SPRING.bouncy));
  const gifts = [5.65, 5.85].map((s) => sp(t, s, SPRING.bouncy));
  const sag = clamp(bags.reduce((a, b) => a + b, 0) / 3 + heads.reduce((a, b) => a + b, 0) / 10) * 1.0;
  const heat = 0.5 + 0.5 * Math.sin(t * 7) ;
  const hk = E.outCubic(prog(t, 10.2, 10.8));
  const settle = 0.03 * M.wobble(t - 1.15, 1.4, 3);
  ctx.save();
  ctx.translate(cx, 900); ctx.scale(1 + settle, 1 - settle); ctx.translate(-cx, -900);
  car(ctx, cx, 900, 820, { roll, heads, load: { bags, gifts }, sag, heat: hk * (0.65 + 0.35 * heat), t });
  ctx.restore();
  // heat shimmer lines over the tyres
  if (hk > 0) {
    ctx.save(); ctx.strokeStyle = `rgba(255,150,60,${0.6 * hk})`; ctx.lineWidth = 5; ctx.lineCap = 'round';
    for (const wx of [cx - 820 * 0.3, cx + 820 * 0.3]) for (let j = 0; j < 3; j++) {
      const ph = (t * 1.4 + j / 3) % 1;
      const yy = 820 - ph * 120, xx = wx + (j - 1) * 34;
      ctx.globalAlpha = Math.sin(ph * Math.PI) * hk;
      ctx.beginPath();
      for (let q = 0; q <= 10; q++) { const py = yy - q * 6; const px = xx + Math.sin(q * 0.9 + t * 6) * 7; q ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
      ctx.stroke();
    }
    ctx.restore();
  }
  // chips row
  const chips = [[3.2, '5 ORANG', 230], [4.2, 'BONET PENUH', 540], [5.6, '+ BUAH TANGAN', 850]];
  chips.forEach(([s, txt, x]) => tag(ctx, Math.min(x, 820), 470, txt, C.yellow, sp(t, s, SPRING.bouncy), 40));
  // gauge by the rear wheel
  const gk = sp(t, 7.1, SPRING.bouncy);
  if (gk > 0) {
    const val = 0.5 + (t > 10.3 ? 0.04 * Math.sin(t * 9) : 0);
    ctx.save(); ctx.translate(850, 640); ctx.scale(gk, gk);
    gauge(ctx, 0, 0, 78, val);
    ctx.restore();
    tag(ctx, 850, 745, 'HARI BIASA', '#333', sp(t, 7.5), 28);
  }
}

function sceneIntro(ctx, t) {
  const k = sp(t, 14.05, { stiffness: 200, damping: 14 });
  ctx.save();
  ctx.translate(540, 760); ctx.scale(lerp(2.2, 1, k), lerp(2.2, 1, k)); ctx.globalAlpha = clamp(k * 2);
  ctx.font = DF(360); ctx.fillStyle = C.yellow; ctx.textAlign = 'center';
  ctx.fillText('5', -150, 120);
  ctx.restore();
  const k2 = sp(t, 14.3, SPRING.snappy);
  ctx.save(); ctx.globalAlpha = clamp(k2 * 2); ctx.translate((1 - k2) * 120, 0);
  ctx.font = DF(120); ctx.fillStyle = C.white; ctx.fillText('BENDA', 520, 700);
  ctx.font = DF(64); ctx.fillStyle = C.yellow; ctx.fillText('KAU KENA TAHU', 520, 790);
  ctx.restore();
  const k3 = sp(t, 17.7, SPRING.snappy);
  if (k3 > 0) {
    ctx.save(); ctx.translate(540, 940); ctx.scale(k3, k3);
    ctx.font = DF(58); const w = ctx.measureText('SEBELUM BALIK KAMPUNG').width + 60;
    rrect(ctx, -w / 2, -48, w, 96, 14); ctx.fillStyle = C.yellow; ctx.fill();
    ctx.fillStyle = '#111'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SEBELUM BALIK KAMPUNG', 0, 4);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  }
}

function tyreSide(ctx, x, y, R, rot, o = {}) {
  ctx.save(); ctx.translate(x, y);
  ctx.beginPath(); ctx.arc(0, 0, R, 0, TAU); ctx.fillStyle = '#131315'; ctx.fill();
  // tread blocks
  ctx.save(); ctx.rotate(rot);
  ctx.fillStyle = '#0a0a0b';
  for (let i = 0; i < 48; i++) { ctx.rotate(TAU / 48); ctx.fillRect(-R * 0.03, -R, R * 0.06, R * 0.07); }
  ctx.restore();
  ctx.beginPath(); ctx.arc(0, 0, R * 0.92, 0, TAU); ctx.strokeStyle = '#26272b'; ctx.lineWidth = 4; ctx.stroke();
  // rim
  const rg = ctx.createRadialGradient(-R * 0.1, -R * 0.1, 2, 0, 0, R * 0.58);
  rg.addColorStop(0, '#E6E9EC'); rg.addColorStop(1, '#7E848C');
  ctx.beginPath(); ctx.arc(0, 0, R * 0.56, 0, TAU); ctx.fillStyle = rg; ctx.fill();
  ctx.save(); ctx.rotate(rot); ctx.fillStyle = '#3A3E44';
  for (let i = 0; i < 5; i++) { ctx.rotate(TAU / 5); ctx.beginPath(); ctx.moveTo(-R * 0.05, R * 0.12); ctx.lineTo(-R * 0.13, R * 0.5); ctx.lineTo(R * 0.13, R * 0.5); ctx.lineTo(R * 0.05, R * 0.12); ctx.fill(); }
  ctx.restore();
  ctx.beginPath(); ctx.arc(0, 0, R * 0.1, 0, TAU); ctx.fillStyle = '#C9CED3'; ctx.fill();
  // sidewall text on an arc
  if (o.text) {
    ctx.font = DF(R * 0.12);
    const str = o.text, rad = R * 0.74;
    const widths = [...str].map((c) => ctx.measureText(c).width);
    const tot = widths.reduce((a, b) => a + b, 0);
    let a = -Math.PI / 2 - (tot / rad) / 2;
    if (o.hl > 0) {
      ctx.beginPath(); ctx.arc(0, 0, rad, a - 0.05, a + tot / rad + 0.05);
      ctx.strokeStyle = `rgba(242,213,72,${0.9 * o.hl})`; ctx.lineWidth = R * 0.17; ctx.lineCap = 'round'; ctx.stroke(); ctx.lineCap = 'butt';
    }
    [...str].forEach((c, i) => {
      const am = a + widths[i] / 2 / rad;
      ctx.save(); ctx.rotate(am + Math.PI / 2); ctx.translate(0, -rad);
      ctx.fillStyle = o.hl > 0.5 ? '#111' : '#BFC3C8'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(c, 0, 0); ctx.restore();
      a += widths[i] / rad;
    });
    ctx.textBaseline = 'alphabetic';
  }
  ctx.restore();
}

function sceneMax(ctx, t) {
  const k = sp(t, 19.7, SPRING.gentle);
  const R = 290;
  const rot = (1 - k) * -1.5 + t * 0.05;
  const hl = E.outCubic(prog(t, 22.1, 22.4));
  // camera pushes to the text when MAX PRESS is said
  const z = M.kf(t, [[21.9, 1], [22.6, 1.18], [23.4, 1.18], [24.0, 1]]);
  ctx.save();
  ctx.translate(540, 820); ctx.scale(z * lerp(0.6, 1, k), z * lerp(0.6, 1, k)); ctx.translate(0, (z - 1) * 200);
  ctx.globalAlpha = clamp(k * 2);
  tyreSide(ctx, 0, 0, R, rot * 0, { text: 'MAX PRESS 300 kPa (44 PSI)', hl });
  ctx.restore();
  // red X
  const xk = E.outCubic(prog(t, 24.85, 25.15));
  if (xk > 0) {
    ctx.save(); ctx.translate(540, 605); ctx.strokeStyle = C.red; ctx.lineWidth = 26; ctx.lineCap = 'round';
    const L = 120;
    ctx.beginPath(); ctx.moveTo(-L, -L * 0.5); ctx.lineTo(lerp(-L, L, clamp(xk * 2)), lerp(-L * 0.5, L * 0.5, clamp(xk * 2))); ctx.stroke();
    if (xk > 0.5) { ctx.beginPath(); ctx.moveTo(L, -L * 0.5); ctx.lineTo(lerp(L, -L, clamp(xk * 2 - 1)), lerp(-L * 0.5, L * 0.5, clamp(xk * 2 - 1))); ctx.stroke(); }
    ctx.restore();
  }
}

function placard(ctx, x, y, w, h, o = {}) {
  // a generic tyre-pressure placard (example values)
  ctx.save(); ctx.translate(x, y);
  rrect(ctx, 0, 0, w, h, w * 0.03); ctx.fillStyle = '#FAFAF5'; ctx.fill();
  ctx.lineWidth = 3; ctx.strokeStyle = '#1a1a1a'; ctx.stroke();
  const pad = w * 0.05;
  ctx.fillStyle = '#111'; ctx.font = DF(w * 0.06); ctx.fillText('TEKANAN TAYAR (SEJUK)', pad, pad + w * 0.06);
  ctx.fillStyle = '#C62828'; ctx.fillRect(pad, pad + w * 0.085, w - pad * 2, 4);
  const top = pad + w * 0.13, colW = (w - pad * 2) * 0.32, x1 = pad + (w - pad * 2) * 0.36, x2 = x1 + colW + w * 0.02;
  ctx.font = UIF(w * 0.036); ctx.fillStyle = '#333';
  ctx.fillText('BEBAN BIASA', x1, top + w * 0.04); ctx.fillText('MUATAN PENUH', x2, top + w * 0.04);
  const rows = [['DEPAN', '230 kPa', '33 PSI', '250 kPa', '36 PSI'], ['BELAKANG', '220 kPa', '32 PSI', '280 kPa', '41 PSI']];
  rows.forEach((r, i) => {
    const ry = top + w * 0.13 + i * w * 0.13;
    ctx.font = UIF(w * 0.042); ctx.fillStyle = '#111'; ctx.fillText(r[0], pad, ry);
    ctx.font = DF(w * 0.06); ctx.fillText(r[1], x1, ry); ctx.fillText(r[3], x2, ry);
    ctx.font = UIF(w * 0.03); ctx.fillStyle = '#555'; ctx.fillText(r[2], x1, ry + w * 0.042); ctx.fillText(r[4], x2, ry + w * 0.042);
  });
  // highlight rings
  const hb = (cx, k, col) => {
    if (k <= 0) return;
    ctx.save(); ctx.globalAlpha = clamp(k); rrect(ctx, cx - w * 0.02, top - w * 0.005, colW + w * 0.03, w * 0.33, 12);
    ctx.lineWidth = 7; ctx.strokeStyle = col; ctx.stroke(); ctx.restore();
  };
  hb(x1, o.hlBiasa || 0, '#F0A500');
  hb(x2, o.hlPenuh || 0, C.green);
  ctx.font = UIF(w * 0.026); ctx.fillStyle = '#777';
  ctx.fillText('* nilai contoh. Ikut pelekat kereta kau sendiri.', pad, h - pad * 0.7);
  ctx.restore();
}

function scenePelekat(ctx, t) {
  // door jamb: body on the left, open door edge on the right, placard on the B-pillar
  const k = sp(t, 27.15, SPRING.gentle);
  ctx.save(); ctx.translate((1 - k) * 200, 0); ctx.globalAlpha = clamp(k * 2);
  // car body side
  const g = ctx.createLinearGradient(140, 0, 600, 0);
  g.addColorStop(0, '#7F858D'); g.addColorStop(1, '#A9AFB6');
  rrect(ctx, 150, 540, 420, 440, 20); ctx.fillStyle = g; ctx.fill();
  // pillar
  rrect(ctx, 470, 520, 150, 470, 14); ctx.fillStyle = '#5B6068'; ctx.fill();
  ctx.fillStyle = '#2A2C31'; ctx.fillRect(610, 520, 18, 470);             // rubber seal
  // open door, in perspective
  ctx.beginPath(); ctx.moveTo(640, 520); ctx.lineTo(880, 470); ctx.lineTo(880, 1030); ctx.lineTo(640, 990); ctx.closePath();
  const dg = ctx.createLinearGradient(640, 0, 880, 0); dg.addColorStop(0, '#6E747C'); dg.addColorStop(1, '#B9BEC4');
  ctx.fillStyle = dg; ctx.fill(); ctx.strokeStyle = '#2b2e33'; ctx.lineWidth = 3; ctx.stroke();
  ctx.fillStyle = '#2A2C31'; ctx.fillRect(700, 740, 50, 14);
  // placard
  const pk = sp(t, 28.95, SPRING.bouncy);
  const pulse = 0.5 + 0.5 * Math.sin((t - 28.9) * 6);
  if (pk > 0) {
    ctx.save(); ctx.translate(545, 690); ctx.scale(pk, pk);
    ctx.beginPath(); ctx.arc(0, 0, 100 + 12 * pulse, 0, TAU); ctx.strokeStyle = `rgba(242,213,72,${0.5 + 0.5 * pulse})`; ctx.lineWidth = 8; ctx.stroke();
    rrect(ctx, -52, -70, 104, 140, 8); ctx.fillStyle = '#FAFAF5'; ctx.fill();
    ctx.fillStyle = '#C62828'; ctx.fillRect(-42, -56, 84, 8);
    ctx.fillStyle = '#444'; for (let i = 0; i < 5; i++) ctx.fillRect(-42, -38 + i * 20, i % 2 ? 60 : 84, 7);
    ctx.restore();
  }
  ctx.restore();
  // manual book slides in
  const bk = sp(t, 31.2, SPRING.bouncy);
  if (bk > 0) {
    ctx.save(); ctx.translate(lerp(-200, 210, bk), 860); ctx.rotate(-0.12 + (1 - bk) * -0.5);
    rrect(ctx, -95, -120, 190, 240, 10); ctx.fillStyle = '#1F3B73'; ctx.fill();
    ctx.fillStyle = '#E8E8E0'; ctx.fillRect(85, -112, 10, 224);
    ctx.fillStyle = C.yellow; ctx.font = DF(40); ctx.textAlign = 'center'; ctx.fillText('BUKU', 0, -20); ctx.fillText('MANUAL', 0, 30);
    ctx.restore();
  }
}

function sceneMuatan(ctx, t) {
  const k = sp(t, 33.4, SPRING.gentle);
  const z = M.kf(t, [[33.3, 0.9], [34.4, 1.0]]);
  ctx.save(); ctx.translate(540, 760); ctx.scale(z * lerp(0.7, 1, k), z * lerp(0.7, 1, k)); ctx.rotate((1 - k) * 0.08); ctx.globalAlpha = clamp(k * 2);
  placard(ctx, -420, -230, 840, 460, {
    hlBiasa: E.outCubic(prog(t, 37.3, 37.6)) * (1 - E.outCubic(prog(t, 38.3, 38.6)) * 0.7),
    hlPenuh: E.outCubic(prog(t, 38.35, 38.7)),
  });
  ctx.restore();
  // GUNA NI stamp
  const sk = sp(t, 40.7, { stiffness: 420, damping: 16 });
  if (sk > 0) {
    ctx.save(); ctx.translate(800, 575); ctx.rotate(-0.12); ctx.scale(lerp(2, 1, sk), lerp(2, 1, sk)); ctx.globalAlpha = clamp(sk * 2);
    rrect(ctx, -120, -50, 240, 100, 14); ctx.fillStyle = C.green; ctx.fill();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 5; ctx.stroke();
    ctx.font = DF(60); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('GUNA NI', 0, 4);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  }
}

function sceneSejuk(ctx, t) {
  const g1 = sp(t, 42.4, SPRING.bouncy), g2 = sp(t, 48.3, SPRING.bouncy);
  const shift = E.inOutCubic(prog(t, 48.0, 48.5));
  const x1 = lerp(540, 300, shift);
  if (g1 > 0) {
    ctx.save(); ctx.translate(x1, 720); ctx.scale(g1, g1);
    gauge(ctx, 0, 0, 175, 0.52, { ring: C.blue });
    ctx.restore();
    tag(ctx, x1, 950, 'SEJUK: BACAAN BETUL', C.blue, sp(t, 43.5), 34);
  }
  if (g2 > 0) {
    const v = lerp(0.52, 0.86, E.outCubic(prog(t, 48.5, 49.4))) + 0.01 * Math.sin(t * 20);
    ctx.save(); ctx.translate(780, 720); ctx.scale(g2, g2);
    gauge(ctx, 0, 0, 175, v, { ring: C.red });
    ctx.restore();
    tag(ctx, 780, 950, 'PANAS: TINGGI PALSU', C.red, sp(t, 49.0), 34);
  }
  // fuel station chip
  const fk = sp(t, 45.4, SPRING.bouncy) * (1 - E.inCubic(prog(t, 47.9, 48.2)));
  if (fk > 0) {
    ctx.save(); ctx.translate(820, 560); ctx.scale(fk, fk);
    rrect(ctx, -70, -80, 140, 160, 18); ctx.fillStyle = C.yellow; ctx.fill();
    ctx.fillStyle = '#111'; rrect(ctx, -38, -50, 56, 104, 8); ctx.fill();
    ctx.fillStyle = C.yellow; ctx.fillRect(-28, -38, 36, 26);
    ctx.strokeStyle = '#111'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(18, -20); ctx.lineTo(40, -20); ctx.lineTo(40, 30); ctx.stroke();
    ctx.restore();
  }
}

function sceneLentur(ctx, t) {
  const k = sp(t, 50.9, SPRING.gentle);
  const flex = E.outCubic(prog(t, 54.8, 55.4));
  const wob = 0.15 * Math.sin(t * 9) * prog(t, 54.8, 55.2);
  const heat = E.outCubic(prog(t, 56.6, 57.2)) * (0.7 + 0.3 * Math.sin(t * 8));
  const ground = 900;
  ctx.save(); ctx.globalAlpha = clamp(k * 2);
  ctx.strokeStyle = '#555'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(110, ground); ctx.lineTo(970, ground); ctx.stroke();
  // BETUL wheel
  ctx.save(); ctx.translate(0, (1 - k) * 80);
  wheel(ctx, 300, ground - 160, 160, t * 0.3, {});
  tag(ctx, 300, ground + 52, 'BETUL', C.green, k, 36);
  ctx.restore();
  // RENDAH wheel: flattening + flex + heat
  const flat = 0.35 + 0.65 * flex + wob;
  ctx.save(); ctx.translate(0, (1 - k) * 80);
  if (heat > 0) {
    const gg = ctx.createRadialGradient(780, ground - 60, 10, 780, ground - 60, 260);
    gg.addColorStop(0, `rgba(255,110,30,${0.55 * heat})`); gg.addColorStop(1, 'rgba(255,80,0,0)');
    ctx.fillStyle = gg; ctx.fillRect(500, ground - 330, 560, 400);
  }
  wheel(ctx, 780, ground - 160 + 18 * flat, 160, t * 0.3, { flat: flat * 1.6, heat: heat });
  tag(ctx, 780, ground + 52, 'ANGIN RENDAH', C.red, k, 36);
  ctx.restore();
  // flex arrows on the sidewall
  if (flex > 0) {
    ctx.save(); ctx.strokeStyle = C.yellow; ctx.lineWidth = 8; ctx.globalAlpha = flex;
    for (const s of [-1, 1]) {
      const x = 780 + s * (185 + 12 * Math.sin(t * 9));
      ctx.beginPath(); ctx.moveTo(x - s * 30, ground - 70); ctx.lineTo(x, ground - 40); ctx.lineTo(x - s * 30, ground - 10); ctx.stroke();
    }
    ctx.restore();
    tag(ctx, 780, ground - 150, 'DINDING MELENTUR', C.yellow, sp(t, 54.9), 30);
  }
  // load arrow
  const ak = sp(t, 53.8, { stiffness: 300, damping: 14 });
  if (ak > 0) {
    ctx.save(); ctx.translate(780, lerp(470, 540, ak)); ctx.globalAlpha = clamp(ak * 2);
    ctx.fillStyle = C.white; ctx.beginPath(); ctx.moveTo(-28, -60); ctx.lineTo(28, -60); ctx.lineTo(28, 0); ctx.lineTo(56, 0); ctx.lineTo(0, 56); ctx.lineTo(-56, 0); ctx.lineTo(-28, 0); ctx.fill();
    ctx.font = DF(36); ctx.textAlign = 'center'; ctx.fillText('BEBAN BERAT', 0, -72);
    ctx.restore();
  }
  ctx.restore();
  // pecah burst
  const pk = sp(t, 60.6, { stiffness: 500, damping: 18 });
  if (pk > 0) {
    ctx.save(); ctx.translate(780, ground - 170); ctx.scale(pk, pk); ctx.rotate(0.1);
    ctx.beginPath();
    for (let i = 0; i < 24; i++) { const a = (i / 24) * TAU, r = i % 2 ? 120 : 200 + 20 * hash01(i, 4); ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
    ctx.closePath(); ctx.fillStyle = C.red; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 6; ctx.stroke();
    ctx.font = DF(84); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('PECAH!', 0, 6);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  }
}

function sceneSpare(ctx, t) {
  const k = sp(t, 62.2, SPRING.gentle);
  ctx.save(); ctx.globalAlpha = clamp(k * 2); ctx.translate(0, (1 - k) * 100);
  // boot well
  rrect(ctx, 150, 520, 560, 470, 40); ctx.fillStyle = '#1b1c20'; ctx.fill();
  ctx.strokeStyle = '#3A3D44'; ctx.lineWidth = 6; ctx.stroke();
  ctx.font = DF(36); ctx.fillStyle = C.grey; ctx.fillText('BUT KERETA', 180, 570);
  // spare tyre, sagging when the gauge drops
  const low = E.outCubic(prog(t, 66.9, 67.5));
  wheel(ctx, 430, 780, 170, 0.4, { flat: low * 1.4 });
  ctx.restore();
  const gk = sp(t, 63.3, SPRING.bouncy);
  if (gk > 0) {
    const v = lerp(0.5, 0.12, E.outCubic(prog(t, 66.9, 67.6)));
    ctx.save(); ctx.translate(820, 640); ctx.scale(gk, gk);
    gauge(ctx, 0, 0, 115, v, { ring: low > 0.5 ? C.red : C.yellow });
    ctx.restore();
  }
  // PANCIT tag
  tag(ctx, 800, 850, 'PANCIT TENGAH JALAN?', C.red, sp(t, 65.4, SPRING.bouncy), 30);
}

function sceneBalik(ctx, t) {
  const k = sp(t, 68.3, { stiffness: 70, damping: 14 });
  const cx = lerp(1500, 540, k);
  car(ctx, cx, 950, 760, { roll: -cx / 100, heads: [1, 1, 1, 1, 1] });
  const v = lerp(0.82, 0.52, E.inOutCubic(prog(t, 69.6, 70.4)));
  const gk = sp(t, 68.9, SPRING.bouncy);
  if (gk > 0) {
    ctx.save(); ctx.translate(540, 575); ctx.scale(gk, gk); gauge(ctx, 0, 0, 92, v, { ring: v < 0.6 ? C.green : C.yellow }); ctx.restore();
  }
}

function sceneCta(ctx, t) {
  // share card
  const sk = sp(t, 71.2, SPRING.bouncy) * (1 - E.inCubic(prog(t, 73.2, 73.5)));
  if (sk > 0) {
    ctx.save(); ctx.translate(540, 700); ctx.scale(sk, sk);
    ctx.beginPath(); ctx.arc(0, -60, 110, 0, TAU); ctx.fillStyle = C.yellow; ctx.fill();
    // share glyph: three nodes
    ctx.strokeStyle = '#111'; ctx.lineWidth = 14; ctx.fillStyle = '#111';
    const n = [[-40, -60], [35, -105], [35, -15]];
    ctx.beginPath(); ctx.moveTo(...n[1]); ctx.lineTo(...n[0]); ctx.lineTo(...n[2]); ctx.stroke();
    n.forEach(([x, y]) => { ctx.beginPath(); ctx.arc(x, y, 24, 0, TAU); ctx.fill(); });
    ctx.font = DF(70); ctx.fillStyle = C.white; ctx.textAlign = 'center'; ctx.fillText('SHARE KAT KAWAN', 0, 140);
    ctx.font = DF(44); ctx.fillStyle = C.yellow; ctx.fillText('YANG NAK BALIK KAMPUNG', 0, 205);
    ctx.restore();
  }
  // poll
  const qk = sp(t, 73.4, SPRING.snappy);
  if (qk > 0) {
    ctx.save(); ctx.globalAlpha = clamp(qk * 2); ctx.translate(0, (1 - qk) * 60);
    ctx.font = DF(66); ctx.fillStyle = C.white; ctx.textAlign = 'center'; ctx.fillText('DAH SEMAK ANGIN TAYAR?', 540, 600);
    ctx.restore();
    const b1 = sp(t, 74.2, SPRING.bouncy), b2 = sp(t, 75.2, SPRING.bouncy);
    const btn = (x, txt, col, k) => {
      if (k <= 0) return;
      ctx.save(); ctx.translate(x, 760); ctx.scale(k, k);
      rrect(ctx, -190, -70, 380, 140, 24); ctx.fillStyle = col; ctx.fill();
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 5; ctx.stroke();
      ctx.font = DF(62); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, 0, 4);
      ctx.restore(); ctx.textBaseline = 'alphabetic';
    };
    btn(305, 'DAH SEMAK', C.green, b1); btn(745, 'BELUM', C.red, b2);
    const ck = sp(t, 74.0, SPRING.bouncy);
    tag(ctx, 540, 920, 'KOMEN KAT BAWAH!', C.yellow, ck, 46);
  }
}

function sceneEnd(ctx, t, IMG) {
  const k = sp(t, 75.6, { stiffness: 220, damping: 15 });
  const lh = 280, lw = lh * (IMG.logo.width / IMG.logo.height);
  ctx.save(); ctx.translate(540, 610); ctx.scale(lerp(0.4, 1, k), lerp(0.4, 1, k)); ctx.rotate((1 - k) * -0.2);
  ctx.save(); rrect(ctx, -lw / 2, -lh / 2, lw, lh, 30); ctx.clip(); ctx.drawImage(IMG.logo, -lw / 2, -lh / 2, lw, lh); ctx.restore();
  rrect(ctx, -lw / 2, -lh / 2, lw, lh, 30); ctx.strokeStyle = C.yellow; ctx.lineWidth = 6; ctx.stroke();
  ctx.restore();
  const k2 = sp(t, 75.75, SPRING.snappy);
  ctx.save(); ctx.globalAlpha = clamp(k2 * 2); ctx.translate(0, (1 - k2) * 50); ctx.textAlign = 'center';
  ctx.font = DF(96); ctx.fillStyle = C.yellow; ctx.fillText('FOLLOW BANG TAF', 540, 870);
  ctx.restore();
  const k3 = sp(t, 76.5, SPRING.snappy);
  ctx.save(); ctx.globalAlpha = clamp(k3 * 2); ctx.translate(0, (1 - k3) * 40); ctx.textAlign = 'center';
  ctx.font = DF(52); ctx.fillStyle = C.white; ctx.fillText('TIPS KERETA SETIAP MINGGU', 540, 940);
  ctx.restore();
}

// ------------------------------------------------------------------ compose
const BODY = { hook: sceneHook, intro: sceneIntro, max: sceneMax, pelekat: scenePelekat, muatan: sceneMuatan, sejuk: sceneSejuk, lentur: sceneLentur, spare: sceneSpare, balik: sceneBalik, cta: sceneCta, end: sceneEnd };

function stage(ctx, t, sc, IMG) {
  BODY[sc.id](ctx, t, IMG);
  stepChip(ctx, t, sc);
  labels(ctx, t, LABELS[sc.id]);
}

M.film({
  fonts: [DF(100), UIF(40), UII(40)],
  images: {
    logo: 'assets/logo.png',
    ...Object.fromEntries(['thumbs', 'confident', 'thinking', 'shocked', 'laugh', 'point', 'car', 'checklist', 'facepalm', 'shrug', 'idea', 'fist'].map((n) => ['stk_' + n, `assets/stk/${n}.png`])),
  },
  hits: HITS,
  samples: 8,
  async init() {
    CARBON = makeCarbon();
    WORDS = await fetch('words.json').then((r) => r.json());
    CHUNKS = buildChunks(WORDS);
  },
  draw(ctx, u, t, IMG) {
    backdrop(ctx, t);
    let i = 0;
    for (let j = 0; j < SCENES.length; j++) if (t >= SCENES[j].t0 - 0.12) i = j;
    const sc = SCENES[i];
    const p = i > 0 ? E.inOutCubic(prog(t, sc.t0 - 0.12, sc.t0 - 0.12 + WHIP)) : 1;
    if (p < 1) {
      const prev = SCENES[i - 1];
      ctx.save(); ctx.translate(-W * p, 0); stage(ctx, t, prev, IMG); ctx.restore();
      ctx.save(); ctx.translate(W * (1 - p), 0); stage(ctx, t, sc, IMG); ctx.restore();
    } else {
      // incoming scene may still be mid-whip at its t0: draw from the previous scene's frame
      stage(ctx, t, sc, IMG);
    }
    header(ctx, t, IMG);
    const endK = E.inOutCubic(prog(t, 75.55, 76.1));
    sticker(ctx, t, IMG, { end: endK });
    caption(ctx, t);
  },
});
