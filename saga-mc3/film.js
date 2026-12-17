// Saga MC3: gaji RM1,500 pun boleh (Bang Taf Motorsports, iklan jualan). Pure function of time.
// Timing comes from PHRASES (film seconds). With a voice-over, words.json (VO word timings, VO placed
// at +VO_OFF s) re-times every phrase to its first spoken word, and captions follow the words.
import * as M from './lib/motion.js';

const { W, H, E, prog, lerp, clamp, SPRING, fill, rrect, mix, hash01, TAU } = M;

// ------------------------------------------------------------------ brand + look
const C = {
  navy: '#07142E', navy2: '#0B1F45', grid: 'rgba(90,150,255,0.10)', gridMajor: 'rgba(90,150,255,0.22)',
  line: '#5AA0FF', lineDim: 'rgba(90,160,255,0.45)', yellow: '#F2D548', white: '#F4F6FA', grey: '#9FB0CC',
  green: '#2FCB6A', greenDark: '#1E9E50', red: '#E5484D', amber: '#FFB020', panel: 'rgba(8,22,52,0.92)',
};
const DF = (s) => `400 ${Math.round(s)}px Display`;
const UIF = (s, w = 800) => `${w} ${Math.round(s)}px UI`;
const UII = (s) => `italic 900 ${Math.round(s)}px UI`;
const VO_OFF = 0.3;
const DISCLAIMER = '*Tertakluk kepada kelulusan pihak bank.';

const sp = (t, t0, cfg = SPRING.bouncy) => M.spring(t - t0, cfg);
const B = (s) => s / 0.5;

// ------------------------------------------------------------------ script phrases (key, start s, end s, text)
// Placeholder times (estimated read). retime() moves them onto the recorded VO.
const PHRASES = [
  ['gaji', 0.3, 2.8, 'Gaji bersih RM1,500,'],
  ['keretaBaru', 3.7, 6.2, 'boleh ke pakai kereta baru sendiri?'],
  ['boleh', 7.0, 7.9, 'Boleh bang.'],
  ['saga', 8.7, 9.8, 'Saga MC3.'],
  ['varian', 10.1, 11.7, 'Varian Standard dengan Executive'],
  ['pinjaman', 11.7, 13.8, 'boleh mohon pinjaman penuh,'],
  ['deposit', 14.3, 16.7, 'tak payah pening nak kumpul deposit.'],
  ['kenapa', 17.0, 17.9, 'Kenapa Saga?'],
  ['enjin', 18.8, 22.0, 'Enjin 1.5 i-GT baru'],
  ['rantai', 22.0, 24.1, 'guna rantai timing,'],
  ['belt', 24.6, 27.1, 'tak payah risau nak tukar timing belt.'],
  ['gearbox', 27.9, 30.4, 'Gear automatik 4 kelajuan,'],
  ['aisin', 30.7, 32.1, 'buatan Aisin.'],
  ['teruji', 32.5, 34.1, 'Teknologi dah lama teruji,'],
  ['murah', 34.5, 35.8, 'servis pun murah.'],
  ['exec', 36.3, 40.1, 'Ambil Executive, dapat skrin penuh 9 inci,'],
  ['carplay', 40.7, 43.3, 'Apple CarPlay, Android Auto, tanpa wayar,'],
  ['kamera', 43.7, 45.4, 'siap kamera reverse.'],
  ['selamat', 46.1, 48.4, 'Nak lebih selamat? Saga Premium.'],
  ['airbag', 48.4, 49.6, '6 airbag,'],
  ['aeb', 50.0, 51.4, 'brek kecemasan automatik'],
  ['blind', 51.4, 53.5, 'dan amaran titik blind spot.'],
  ['dep2500', 54.3, 56.4, 'Deposit RM2,500,'],
  ['ansuran', 56.4, 61.7, 'ansuran dari RM599 sebulan.'],
  ['sesuai', 62.9, 64.6, 'Sesuai untuk kereta pertama,'],
  ['kerja', 65.2, 66.0, 'kerja harian'],
  ['keluarga', 66.0, 67.0, 'atau keluarga.'],
  ['waranti', 67.0, 68.8, 'Waranti 5 tahun.'],
  ['layak', 69.7, 71.2, 'Nak tahu layak ke tak?'],
  ['butang', 71.6, 72.9, 'Tekan butang di bawah.'],
];
const T = {};          // phrase key -> start (film s)
const TE = {};         // phrase key -> end
PHRASES.forEach(([k, s, e]) => { T[k] = s; TE[k] = e; });
let END = 75.1;

// ------------------------------------------------------------------ scenes (start keys)
const SCENES = [
  { id: 'hook', from: null },
  { id: 'model', from: 'saga' },
  { id: 'enjin', from: 'kenapa', n: 1, chip: 'KENAPA SAGA?' },
  { id: 'gear', from: 'gearbox', n: 2, chip: 'AUTOMATIK 4 KELAJUAN' },
  { id: 'exec', from: 'exec', n: 3, chip: 'SAGA EXECUTIVE' },
  { id: 'premium', from: 'selamat', n: 4, chip: 'EXTRA SELAMAT: SAGA PREMIUM' },
  { id: 'harga', from: 'dep2500', chip: 'SAGA PREMIUM' },
  { id: 'sesuai', from: 'sesuai', chip: 'SESUAI UNTUK' },
  { id: 'cta', from: 'layak' },
];
const st = (sc) => (sc.from ? T[sc.from] - 0.15 : -1);
const WHIP = 0.32;

// labels: [cueKey, offset, slot, text, kind]
const LABELS = {
  model: [['pinjaman', 0.3, 0, 'PINJAMAN PENUH*', 'ok'], ['deposit', 0.4, 1, 'PENING KUMPUL DEPOSIT? TAK PAYAH', 'info']],
  enjin: [['enjin', 0.5, 0, 'ENJIN 1.5L i-GT BARU', 'info'], ['rantai', 0.3, 1, 'GUNA RANTAI TIMING', 'ok'], ['belt', 0.5, 2, 'TIADA TUKAR TIMING BELT', 'ok']],
  gear: [['aisin', 0.2, 0, 'BUATAN AISIN', 'info'], ['teruji', 0.4, 1, 'TEKNOLOGI TERUJI', 'ok'], ['murah', 0.2, 2, 'SERVIS PUN MURAH', 'ok']],
  exec: [['exec', 1.4, 0, 'SKRIN 9 INCI', 'info'], ['carplay', 0.4, 1, 'CARPLAY + ANDROID AUTO TANPA WAYAR', 'ok'], ['kamera', 0.2, 2, 'KAMERA REVERSE', 'ok']],
  premium: [['airbag', 0.2, 0, '6 BEG UDARA', 'ok'], ['aeb', 0.2, 1, 'BREK KECEMASAN AUTOMATIK (AEB)', 'ok'], ['blind', 0.3, 2, 'AMARAN BLIND SPOT', 'ok']],
};

const POSES = [
  ['gaji', 0.05, 'thinking'], ['boleh', 0, 'thumbs'], ['saga', 0, 'car'], ['deposit', 0, 'laugh'],
  ['kenapa', 0, 'idea'], ['gearbox', 0, 'confident'], ['teruji', 0, 'checklist'], ['exec', 0, 'point'],
  ['selamat', 0, 'thinking'], ['airbag', 0, 'fist'], ['dep2500', 0, 'checklist'], ['sesuai', 0, 'laugh'],
  ['waranti', 0, 'thumbs'], ['layak', 0, 'point'],
];

const KEY = new Set(['bersih', 'seribu', 'lima', 'ratus', 'baru', 'sendiri', 'boleh', 'saga', 'mc3', 'standard', 'executive',
  'pinjaman', 'penuh', 'deposit', '1.5', 'i-gt', 'rantai', 'timing', 'belt', 'automatik', 'empat', 'aisin', 'teruji', 'murah',
  'sembilan', 'inci', 'carplay', 'android', 'wayar', 'kamera', 'undur', 'selamat', 'premium', 'enam', 'kecemasan', 'buta',
  'ribu', 'sembilan', 'sebulan', 'pertama', 'kerja', 'keluarga', 'waranti', 'tahun', 'layak', 'butang', 'rm1500', 'rm2500', 'rm599', 'airbag', 'blind', 'spot', '9', '6', '4', 'gear', 'skrin', 'reverse', 'tekan']);

// ------------------------------------------------------------------ captions + VO retime
let CHUNKS = [];
function chunksFromWords(words) {
  const out = []; let cur = [];
  const push = () => { if (cur.length) out.push(cur); cur = []; };
  words.forEach((w, i) => {
    cur.push(w);
    const end = /[.,?!:]$/.test(w.w);
    const gap = words[i + 1] ? words[i + 1].s - w.e : 9;
    if (end || cur.length >= 4 || gap > 0.25) push();
  });
  push();
  return out.map((ws) => ({ ws, s: ws[0].s, e: ws[ws.length - 1].e }));
}
function placeholderWords() {
  // spread each phrase's words evenly over its span (film time -> VO time)
  const ws = [];
  PHRASES.forEach(([, s, e, txt]) => {
    const parts = txt.split(' '); const d = (e - s) / parts.length;
    parts.forEach((w, i) => ws.push({ w, s: s - VO_OFF + i * d, e: s - VO_OFF + (i + 1) * d - 0.05 }));
  });
  return ws;
}
function retime(words) {
  // walk phrases in order; each phrase starts at the first word matching its first token
  const norm = (x) => x.toLowerCase().replace(/[^a-z0-9.-]/g, '').replace(/\.$/, '');
  let wi = 0;
  for (const p of PHRASES) {
    const first = norm(p[3].split(' ')[0]);
    let j = wi;
    while (j < words.length && norm(words[j].w) !== first) j++;
    if (j >= words.length) continue;
    const n = p[3].split(' ').length;
    const last = words[Math.min(words.length - 1, j + n - 1)];
    p[1] = words[j].s + VO_OFF; p[2] = last.e + VO_OFF;
    T[p[0]] = p[1]; TE[p[0]] = p[2];
    wi = j + 1;
  }
  END = words[words.length - 1].e + VO_OFF + 2.2;
}

// ------------------------------------------------------------------ HITS
const HITS = [];
function buildHits() {
  HITS.length = 0;
  const hit = (s, label, sfx, opts) => HITS.push([B(s), label, sfx, opts || {}]);
  hit(T.gaji + 0.1, 'counter start', 'type', { len: 1.2 });
  hit(T.gaji + 1.4, 'RM1,500 lands', 'thud');
  hit(T.keretaBaru + 0.4, 'car in', 'whoosh', { len: 0.5 });
  hit(T.boleh, 'BOLEH stamp', 'impact');
  SCENES.forEach((sc) => { if (sc.from) hit(st(sc), 'whip ' + sc.id, 'whoosh', { len: 0.35, from: 2400, to: 600 }); });
  SCENES.filter((s) => s.chip).forEach((sc) => hit(st(sc) + 0.25, 'chip ' + sc.id, 'click'));
  Object.values(LABELS).flat().forEach(([k, o, , txt, kind]) => hit(T[k] + o, 'label ' + txt, 'blip', { pitch: kind === 'ok' ? 'E6' : 'C6' }));
  POSES.forEach(([k, o, n]) => hit(T[k] + o, 'sticker ' + n, 'boing', { pitch: 'G4', to: 'C5', gain: 0.12 }));
  hit(T.varian + 0.2, 'standard', 'pop', { pitch: 'C6' });
  hit(T.varian + 1.0, 'executive', 'pop', { pitch: 'E6' });
  ['airbag'].forEach((k) => [0, 1, 2, 3, 4, 5].forEach((i) => hit(T[k] + 0.15 + i * 0.1, 'airbag ' + i, 'tok', { pitch: ['C6', 'D6', 'E6', 'G6', 'A6', 'C7'][i] })));
  hit(T.dep2500 + 0.3, 'deposit', 'thud');
  hit(T.ansuran + 0.3, 'ansuran count', 'coins');
  hit(T.waranti + 0.1, 'waranti badge', 'bell', { pitch: 'D6' });
  hit(T.butang + 0.1, 'button', 'impact');
}

// ------------------------------------------------------------------ backdrop: blueprint grid
let BG = null;
function makeBg() {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const c = cv.getContext('2d');
  const g = c.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#0A1C40'); g.addColorStop(0.55, C.navy2); g.addColorStop(1, '#050E22');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  for (let x = 0; x <= W; x += 36) { c.strokeStyle = x % 180 === 0 ? C.gridMajor : C.grid; c.lineWidth = x % 180 === 0 ? 1.5 : 1; c.beginPath(); c.moveTo(x + 0.5, 0); c.lineTo(x + 0.5, H); c.stroke(); }
  for (let y = 0; y <= H; y += 36) { c.strokeStyle = y % 180 === 0 ? C.gridMajor : C.grid; c.lineWidth = y % 180 === 0 ? 1.5 : 1; c.beginPath(); c.moveTo(0, y + 0.5); c.lineTo(W, y + 0.5); c.stroke(); }
  const v = c.createRadialGradient(W / 2, H * 0.4, 200, W / 2, H * 0.45, H * 0.8);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,10,0.7)');
  c.fillStyle = v; c.fillRect(0, 0, W, H);
  return cv;
}
function backdrop(ctx, t) {
  ctx.drawImage(BG, 0, 0);
  // scanning line
  const y = 380 + ((t * 120) % 1000);
  const g = ctx.createLinearGradient(0, y - 60, 0, y);
  g.addColorStop(0, 'rgba(90,160,255,0)'); g.addColorStop(1, 'rgba(90,160,255,0.07)');
  ctx.fillStyle = g; ctx.fillRect(0, y - 60, W, 60);
}

// ------------------------------------------------------------------ chrome
function header(ctx, t, IMG) {
  const k = sp(t, -0.1, SPRING.snappy);
  const y0 = 250 - (1 - k) * 160;
  const lh = 104, lw = lh * (IMG.logo.width / IMG.logo.height);
  ctx.save(); rrect(ctx, 72, y0, lw, lh, 16); ctx.fillStyle = '#000'; ctx.fill(); ctx.clip(); ctx.drawImage(IMG.logo, 72, y0, lw, lh); ctx.restore();
  rrect(ctx, 72, y0, lw, lh, 16); ctx.strokeStyle = C.yellow; ctx.lineWidth = 3; ctx.stroke();
  ctx.textAlign = 'right';
  ctx.font = DF(30); ctx.fillStyle = C.yellow; ctx.fillText('PROTON SAGA', 930, y0 + 42);
  ctx.font = DF(48); ctx.fillStyle = C.white; ctx.fillText('SAGA MC3', 930, y0 + 94);
  ctx.textAlign = 'left';
  ctx.fillStyle = C.lineDim; ctx.fillRect(72, y0 + 128, 858, 2);
  ctx.fillStyle = C.yellow; ctx.fillRect(72, y0 + 126, 160, 6);
}
function chip(ctx, t, sc) {
  if (!sc.chip) return;
  const t0 = st(sc) + 0.2;
  const p = E.outCubic(prog(t, t0, t0 + 0.35));
  if (p <= 0) return;
  ctx.font = DF(46);
  const tw = ctx.measureText(sc.chip).width + 56;
  const x = W / 2 - tw / 2 - 20, y = 450;
  ctx.save(); ctx.beginPath(); ctx.rect(x, y - 44, tw * p + 2, 90); ctx.clip();
  rrect(ctx, x, y - 38, tw, 76, 12); ctx.fillStyle = C.yellow; ctx.fill();
  ctx.fillStyle = '#0A1530'; ctx.textBaseline = 'middle'; ctx.fillText(sc.chip, x + 28, y + 3);
  ctx.restore(); ctx.textBaseline = 'alphabetic';
}
function labels(ctx, t, list) {
  if (!list) return;
  const x = 440, w = 490;
  for (const [key, off, slot, txt, kind] of list) {
    const t0 = T[key] + off;
    const k = sp(t, t0, SPRING.snappy);
    if (k <= 0) continue;
    const y = 1030 + slot * 74;
    const col = kind === 'ok' ? C.green : C.yellow;
    ctx.save(); ctx.translate((1 - k) * -90, 0); ctx.globalAlpha = clamp(k * 1.5);
    rrect(ctx, x, y, w, 62, 10); ctx.fillStyle = C.panel; ctx.fill();
    ctx.strokeStyle = mix(col, '#000000', 0.3); ctx.lineWidth = 2; ctx.stroke();
    // check / dot marker
    ctx.beginPath(); ctx.arc(x + 32, y + 31, 15, 0, TAU); ctx.fillStyle = col; ctx.fill();
    if (kind === 'ok') { ctx.strokeStyle = '#06210F'; ctx.lineWidth = 4.5; ctx.beginPath(); ctx.moveTo(x + 24, y + 31); ctx.lineTo(x + 30, y + 37); ctx.lineTo(x + 41, y + 25); ctx.stroke(); }
    let size = 31; ctx.font = UIF(size);
    while (ctx.measureText(txt).width > w - 80 && size > 21) { size -= 1; ctx.font = UIF(size); }
    ctx.fillStyle = C.white; ctx.textBaseline = 'middle'; ctx.fillText(txt, x + 60, y + 33);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  }
}
function sticker(ctx, t, IMG) {
  let i = -1;
  for (let j = 0; j < POSES.length; j++) if (t >= T[POSES[j][0]] + POSES[j][1]) i = j;
  if (i < 0) return;
  const t0 = T[POSES[i][0]] + POSES[i][1];
  const img = IMG['stk_' + POSES[i][2]];
  const hgt = 300, s = hgt / img.height, w = img.width * s;
  const k = sp(t, t0, SPRING.bouncy);
  ctx.save();
  ctx.translate(34 + w / 2, 1306 + Math.sin(t * 2.4) * 5);
  ctx.rotate(Math.sin(t * 1.7 + 1) * 0.02 + (1 - k) * -0.25);
  ctx.scale(lerp(0.55, 1, k), lerp(0.55, 1, k));
  ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 10;
  ctx.drawImage(img, -w / 2, -hgt, w, hgt);
  ctx.restore();
}
function caption(ctx, t) {
  const tv = t - VO_OFF;
  let ci = -1;
  for (let j = 0; j < CHUNKS.length; j++) if (tv >= CHUNKS[j].s - 0.08) ci = j;
  if (ci < 0) return;
  const ch = CHUNKS[ci], next = CHUNKS[ci + 1];
  if (tv > ch.e + 0.6 && (!next || tv < next.s - 0.08)) return;
  const size = 56;
  ctx.font = UII(size);
  const space = ctx.measureText(' ').width;
  const ws = ch.ws.map((w) => ({ ...w, wd: ctx.measureText(w.w).width }));
  const total = ws.reduce((a, w) => a + w.wd, 0) + space * (ws.length - 1);
  const scale = Math.min(1, 860 / total);
  const bw = total * scale + 70, bh = 104;
  const k = sp(tv, ch.s - 0.08, SPRING.snappy);
  ctx.save();
  ctx.translate(500, 1378); ctx.scale(lerp(0.85, 1, k), lerp(0.85, 1, k));
  rrect(ctx, -bw / 2, -bh / 2, bw, bh, 18); ctx.fillStyle = C.white; ctx.fill();
  ctx.lineWidth = 4; ctx.strokeStyle = '#000'; ctx.stroke();
  ctx.scale(scale, scale);
  let x = -total / 2; ctx.textBaseline = 'middle';
  for (const w of ws) {
    const said = tv >= w.s - 0.05;
    const key = KEY.has(w.w.toLowerCase().replace(/[^a-z0-9.-]/g, '').replace(/\.$/, ''));
    if (key && said) {
      const p = E.outCubic(prog(tv, w.s - 0.05, w.s + 0.15));
      ctx.save(); ctx.transform(1, 0, -0.18, 1, 0, 0);
      ctx.fillStyle = C.yellow; ctx.fillRect(x - 6, -size * 0.52, (w.wd + 12) * p, size * 1.04); ctx.restore();
    }
    ctx.font = UII(size); ctx.fillStyle = said ? '#111' : 'rgba(17,17,17,0.28)';
    ctx.fillText(w.w, x, 4); x += w.wd + space;
  }
  ctx.restore(); ctx.textBaseline = 'alphabetic';
}

// ------------------------------------------------------------------ drawing helpers
function car(ctx, IMG, cx, cy, w, o = {}) {
  const img = IMG.saga, h = w * img.height / img.width;
  ctx.save();
  // floor glow
  const g = ctx.createRadialGradient(cx, cy + h * 0.42, 10, cx, cy + h * 0.42, w * 0.6);
  g.addColorStop(0, `rgba(90,160,255,${0.55 * (o.glow ?? 1)})`); g.addColorStop(1, 'rgba(90,160,255,0)');
  ctx.fillStyle = g; ctx.save(); ctx.translate(cx, cy + h * 0.42); ctx.scale(1, 0.18); ctx.translate(-cx, -(cy + h * 0.42));
  ctx.fillRect(cx - w * 0.7, cy + h * 0.42 - w * 0.6, w * 1.4, w * 1.2); ctx.restore();
  ctx.globalAlpha = o.alpha ?? 1;
  ctx.drawImage(img, cx - w / 2, cy - h / 2, w, h);
  ctx.restore();
}
function tag(ctx, x, y, txt, bg, fg, k = 1, size = 34) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
  ctx.font = DF(size); const w = ctx.measureText(txt).width + 40;
  rrect(ctx, -w / 2, -size * 0.78, w, size * 1.56, 10); ctx.fillStyle = bg; ctx.fill();
  ctx.fillStyle = fg; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, 0, 2);
  ctx.restore(); ctx.textBaseline = 'alphabetic';
}
function outlineTag(ctx, x, y, txt, col, k = 1, size = 32) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
  ctx.font = DF(size); const w = ctx.measureText(txt).width + 40;
  rrect(ctx, -w / 2, -size * 0.78, w, size * 1.56, 10); ctx.fillStyle = 'rgba(5,14,34,0.85)'; ctx.fill();
  ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.stroke();
  ctx.fillStyle = col; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, 0, 2);
  ctx.restore(); ctx.textBaseline = 'alphabetic';
}
function rm(v) { return 'RM' + Math.round(v).toLocaleString('en-US'); }
function gearShape(ctx, x, y, r, teeth, rot, col, lw = 3) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.beginPath();
  for (let i = 0; i < teeth * 2; i++) {
    const a0 = (i / (teeth * 2)) * TAU, a1 = ((i + 1) / (teeth * 2)) * TAU;
    const rr = i % 2 ? r : r * 1.14;
    ctx.lineTo(Math.cos(a0) * rr, Math.sin(a0) * rr); ctx.lineTo(Math.cos(a1) * rr, Math.sin(a1) * rr);
  }
  ctx.closePath(); ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.stroke();
  ctx.beginPath(); ctx.arc(0, 0, r * 0.32, 0, TAU); ctx.stroke();
  ctx.restore();
}

// ------------------------------------------------------------------ scenes
function sceneHook(ctx, t, IMG) {
  // salary counter
  const ck = sp(t, T.gaji - 0.25, SPRING.snappy);
  const v = lerp(934, 1500, E.outCubic(prog(t, T.gaji + 0.1, T.gaji + 1.4)));
  ctx.save(); ctx.globalAlpha = clamp(ck * 2); ctx.textAlign = 'center';
  ctx.font = UIF(40); ctx.fillStyle = C.grey; ctx.fillText('GAJI BERSIH', 540, 450);
  const land = M.wobble(t - (T.gaji + 1.4), 2, 5) * 0.08;
  ctx.translate(540, 625); ctx.scale(1 + land, 1 + land);
  ctx.font = DF(170); ctx.fillStyle = C.yellow; ctx.fillText(rm(v), 0, 0);
  ctx.restore();
  // question
  const qk = sp(t, T.keretaBaru, SPRING.snappy);
  if (qk > 0) { ctx.save(); ctx.globalAlpha = clamp(qk * 2); ctx.translate(0, (1 - qk) * 30); ctx.textAlign = 'center'; ctx.font = DF(58); ctx.fillStyle = C.white; ctx.fillText('KERETA BARU SENDIRI?', 540, 715); ctx.restore(); }
  // car slides in
  const kk = sp(t, T.keretaBaru + 0.3, { stiffness: 90, damping: 15 });
  if (kk > 0) car(ctx, IMG, lerp(1500, 560, kk), 930, 700, { glow: kk });
  // BOLEH stamp
  const bk = sp(t, T.boleh, { stiffness: 420, damping: 15 });
  if (bk > 0) {
    ctx.save(); ctx.translate(760, 1080); ctx.rotate(-0.08); ctx.scale(lerp(2.2, 1, bk), lerp(2.2, 1, bk)); ctx.globalAlpha = clamp(bk * 2);
    rrect(ctx, -150, -56, 300, 112, 16); ctx.fillStyle = C.green; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 6; ctx.stroke();
    ctx.font = DF(80); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('BOLEH!', 0, 5);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  }
}

function sceneModel(ctx, t, IMG) {
  const k = sp(t, T.saga - 0.1, SPRING.gentle);
  ctx.save(); ctx.globalAlpha = clamp(k * 2); ctx.textAlign = 'center';
  ctx.font = DF(120); ctx.fillStyle = C.white; ctx.fillText('SAGA MC3', 540, 560 - (1 - k) * 40);
  ctx.restore();
  const zoom = M.kf(t, [[T.saga, 0.92], [T.deposit + 1.5, 1.04]], E.inOutSine);
  car(ctx, IMG, 540, 740, 820 * zoom * lerp(0.8, 1, k), { glow: k });
  tag(ctx, 380, 925, 'STANDARD', '#fff', '#0A1530', sp(t, T.varian + 0.2), 36);
  tag(ctx, 700, 925, 'EXECUTIVE', '#fff', '#0A1530', sp(t, T.varian + 1.0), 36);
  // no-deposit badge
  const dk = sp(t, T.deposit + 0.1, SPRING.bouncy);
  if (dk > 0) {
    ctx.save(); ctx.translate(820, 610); ctx.scale(dk, dk); ctx.rotate(0.1);
    ctx.beginPath(); ctx.arc(0, 0, 78, 0, TAU); ctx.fillStyle = C.red; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 5; ctx.stroke();
    ctx.font = DF(30); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText('DEPOSIT?', 0, -6); ctx.font = DF(26); ctx.fillText('TAK PAYAH', 0, 26);
    ctx.restore();
  }
}

function sceneEnjin(ctx, t) {
  const k = sp(t, T.kenapa, SPRING.gentle);
  const cx = 540, cy = 730;
  ctx.save(); ctx.globalAlpha = clamp(k * 2);
  // engine block outline
  ctx.strokeStyle = C.lineDim; ctx.lineWidth = 3; ctx.setLineDash([10, 8]);
  rrect(ctx, cx - 230, cy - 210, 460, 400, 24); ctx.stroke(); ctx.setLineDash([]);
  ctx.font = UIF(22); ctx.fillStyle = C.grey; ctx.fillText('ENJIN 1.5L i-GT', cx - 214, cy + 176);
  // sprockets
  const rot = t * 2.2;
  const cam1 = [cx - 95, cy - 110], cam2 = [cx + 95, cy - 110], crank = [cx, cy + 90];
  gearShape(ctx, ...cam1, 58, 18, rot * 0.5, C.line, 3);
  gearShape(ctx, ...cam2, 58, 18, rot * 0.5, C.line, 3);
  gearShape(ctx, ...crank, 34, 12, rot, C.line, 3);
  // chain: draws in on "rantai timing", then runs
  const ch = E.inOutCubic(prog(t, T.rantai, T.rantai + 0.8));
  if (ch > 0) {
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(cam1[0] - 66, cam1[1]); ctx.arc(...cam1, 66, Math.PI, Math.PI * 1.5);
    ctx.lineTo(cam2[0], cam2[1] - 66); ctx.arc(...cam2, 66, Math.PI * 1.5, Math.PI * 0.15);
    ctx.lineTo(crank[0] + 40, crank[1]); ctx.arc(...crank, 40, 0, Math.PI);
    ctx.closePath();
    ctx.strokeStyle = C.yellow; ctx.lineWidth = 9;
    const len = 1250;
    ctx.setLineDash([len * ch, len]); ctx.stroke();
    if (ch >= 1) { ctx.setLineDash([12, 10]); ctx.lineDashOffset = -t * 80; ctx.strokeStyle = '#8a6d00'; ctx.lineWidth = 4; ctx.stroke(); }
    ctx.restore();
    outlineTag(ctx, cx + 170, cy - 210, 'RANTAI TIMING', C.yellow, sp(t, T.rantai + 0.5), 28);
  }
  ctx.restore();
  // BELT crossed out
  const bk = sp(t, T.belt + 0.3, SPRING.snappy);
  if (bk > 0) {
    ctx.save(); ctx.translate(cx, cy + 245); ctx.scale(bk, bk);
    tag(ctx, 0, 0, 'TIMING BELT', '#2A3550', C.grey, 1, 34);
    ctx.strokeStyle = C.red; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-140, -10); ctx.lineTo(140, 10); ctx.stroke();
    ctx.restore();
  }
}

function sceneGear(ctx, t) {
  const k = sp(t, T.gearbox, SPRING.gentle);
  const cx = 540, cy = 700;
  ctx.save(); ctx.globalAlpha = clamp(k * 2); ctx.translate(0, (1 - k) * 60);
  // gearbox casing
  ctx.strokeStyle = C.lineDim; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.ellipse(cx, cy, 250, 170, 0, 0, TAU); ctx.stroke();
  const r = t * 1.6;
  gearShape(ctx, cx - 70, cy, 95, 24, r, C.line, 4);
  gearShape(ctx, cx + 92, cy - 52, 52, 14, -r * 1.8, C.line, 3);
  gearShape(ctx, cx + 92, cy + 62, 44, 12, -r * 2.1, C.line, 3);
  ctx.restore();
  // 1-2-3-4 stepping
  const steps = [0, 1, 2, 3].map((i) => sp(t, T.gearbox + 0.6 + i * 0.35, SPRING.bouncy));
  const lit = Math.floor(clamp((t - T.gearbox - 0.6) / 0.35, 0, 4));
  for (let i = 0; i < 4; i++) {
    const x = cx - 180 + i * 120, y = cy + 230;
    if (i < 3) { ctx.strokeStyle = i < lit - 1 ? C.yellow : C.lineDim; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(x + 34, y); ctx.lineTo(x + 86, y); ctx.stroke(); }
    ctx.save(); ctx.translate(x, y); ctx.scale(lerp(0.6, 1, steps[i]), lerp(0.6, 1, steps[i]));
    ctx.beginPath(); ctx.arc(0, 0, 34, 0, TAU); ctx.fillStyle = i < lit ? C.yellow : 'rgba(10,25,60,0.9)'; ctx.fill();
    ctx.strokeStyle = C.yellow; ctx.lineWidth = 4; ctx.stroke();
    ctx.font = DF(40); ctx.fillStyle = i < lit ? '#0A1530' : C.yellow; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(String(i + 1), 0, 3);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  }
}

function sceneExec(ctx, t) {
  const k = sp(t, T.exec, SPRING.gentle);
  const x = 170, y = 530, w = 740, h = 390;
  ctx.save(); ctx.globalAlpha = clamp(k * 2); ctx.translate(0, (1 - k) * 60);
  rrect(ctx, x - 18, y - 18, w + 36, h + 36, 34); ctx.fillStyle = '#0d0f14'; ctx.fill(); ctx.strokeStyle = '#3a4152'; ctx.lineWidth = 4; ctx.stroke();
  ctx.save(); rrect(ctx, x, y, w, h, 18); ctx.clip();
  ctx.fillStyle = '#05070c'; ctx.fillRect(x, y, w, h);
  const camOn = E.outCubic(prog(t, T.kamera, T.kamera + 0.4));
  // screen wakes on "skrin": lit display with a big 9-inch readout, until the CarPlay tiles take over
  const wake = E.outCubic(prog(t, T.exec + 1.1, T.exec + 1.5)) * (1 - E.outCubic(prog(t, T.carplay, T.carplay + 0.35)));
  if (wake > 0) {
    ctx.globalAlpha = wake;
    const gw = ctx.createLinearGradient(x, y, x + w, y + h); gw.addColorStop(0, '#0E3A8C'); gw.addColorStop(1, '#071A40');
    ctx.fillStyle = gw; ctx.fillRect(x, y, w, h);
    ctx.font = DF(200); ctx.fillStyle = C.white; ctx.textAlign = 'center'; ctx.fillText('9"', x + w / 2 - 70, y + h / 2 + 72);
    ctx.font = DF(70); ctx.fillStyle = C.yellow; ctx.fillText('SKRIN', x + w / 2 + 130, y + h / 2 - 10);
    ctx.font = DF(70); ctx.fillStyle = C.white; ctx.fillText('INCI', x + w / 2 + 130, y + h / 2 + 62);
    ctx.textAlign = 'left'; ctx.globalAlpha = 1;
  }
  // home screen with app tiles
  const tiles = ['#34C759', '#0A84FF', '#FF9F0A', '#FF375F', '#5E5CE6', '#64D2FF', '#FFD60A', '#BF5AF2'];
  tiles.forEach((c, i) => {
    const kk = sp(t, T.carplay + 0.1 + i * 0.06, SPRING.bouncy) * (1 - camOn);
    if (kk <= 0) return;
    const tx = x + 90 + (i % 4) * 170, ty = y + 90 + Math.floor(i / 4) * 170;
    ctx.save(); ctx.translate(tx + 55, ty + 55); ctx.scale(kk, kk); rrect(ctx, -55, -55, 110, 110, 26); ctx.fillStyle = c; ctx.fill(); ctx.restore();
  });
  // reverse camera view
  if (camOn > 0) {
    ctx.globalAlpha = camOn;
    const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#3b4a5a'); g.addColorStop(0.45, '#556270'); g.addColorStop(1, '#2a2f35');
    ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
    const lines = [[C.green, 0.15], [C.amber, 0.45], [C.red, 0.75]];
    ctx.lineWidth = 7;
    for (let s = -1; s <= 1; s += 2) {
      ctx.beginPath();
      for (let i = 0; i <= 3; i++) { const f = i / 3; const px = x + w / 2 + s * lerp(300, 150, f); const py = y + h - f * h * 0.8; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
      ctx.strokeStyle = C.amber; ctx.stroke();
    }
    lines.forEach(([c, f]) => { const yy = y + h - f * h * 0.8 - 10; const half = lerp(300, 150, f); ctx.strokeStyle = c; ctx.beginPath(); ctx.moveTo(x + w / 2 - half, yy); ctx.lineTo(x + w / 2 + half, yy); ctx.stroke(); });
  }
  ctx.restore();
  // "9 INCI" dimension line
  const dk = E.outCubic(prog(t, T.exec + 1.2, T.exec + 1.7));
  if (dk > 0) {
    ctx.strokeStyle = C.yellow; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x, y + h + 48); ctx.lineTo(x + w * dk, y + h + 48); ctx.stroke();
    outlineTag(ctx, 540, y + h + 48, '9 INCI', C.yellow, sp(t, T.exec + 1.6), 28);
  }
  ctx.restore();
}

function topCar(ctx, cx, cy, s) {
  ctx.save(); ctx.translate(cx, cy);
  rrect(ctx, -90 * s, -190 * s, 180 * s, 380 * s, 70 * s); ctx.fillStyle = 'rgba(10,30,70,0.9)'; ctx.fill();
  ctx.strokeStyle = C.line; ctx.lineWidth = 4; ctx.stroke();
  rrect(ctx, -70 * s, -95 * s, 140 * s, 60 * s, 16 * s); ctx.strokeStyle = C.lineDim; ctx.stroke();
  rrect(ctx, -70 * s, 70 * s, 140 * s, 50 * s, 16 * s); ctx.stroke();
  ctx.restore();
}
function scenePremium(ctx, t) {
  const k = sp(t, T.selamat, SPRING.gentle);
  const cx = 540, cy = 760, s = 1.05;
  ctx.save(); ctx.globalAlpha = clamp(k * 2);
  // AEB radar cone (car faces up)
  const ak = E.outCubic(prog(t, T.aeb, T.aeb + 0.5));
  if (ak > 0) {
    for (let i = 0; i < 3; i++) {
      const ph = ((t - T.aeb) * 0.9 + i / 3) % 1;
      ctx.beginPath(); ctx.moveTo(cx, cy - 190 * s);
      ctx.arc(cx, cy - 190 * s, 40 + ph * 200, -Math.PI / 2 - 0.45, -Math.PI / 2 + 0.45); ctx.closePath();
      ctx.fillStyle = `rgba(90,160,255,${0.28 * (1 - ph) * ak})`; ctx.fill();
    }
    outlineTag(ctx, cx + 230, cy - 330, 'AEB', C.line, sp(t, T.aeb + 0.2), 30);
  }
  // blind-spot zones
  const bk = E.outCubic(prog(t, T.blind, T.blind + 0.4));
  if (bk > 0) {
    const pulse = 0.65 + 0.35 * Math.sin(t * 7);
    ctx.fillStyle = `rgba(255,176,32,${0.45 * bk * pulse})`;
    for (const sx of [-1, 1]) {
      ctx.beginPath(); ctx.moveTo(cx + sx * 95 * s, cy + 20 * s); ctx.lineTo(cx + sx * 260 * s, cy + 80 * s); ctx.lineTo(cx + sx * 260 * s, cy + 300 * s); ctx.lineTo(cx + sx * 95 * s, cy + 190 * s); ctx.closePath(); ctx.fill();
    }
  }
  topCar(ctx, cx, cy, s);
  // 6 airbags
  const bags = [[-45, -120], [45, -120], [-80, -30], [80, -30], [-80, 70], [80, 70]];
  bags.forEach(([bx, by], i) => {
    const kk = sp(t, T.airbag + 0.15 + i * 0.1, SPRING.bouncy);
    if (kk <= 0) return;
    ctx.beginPath(); ctx.arc(cx + bx * s, cy + by * s, 20 * kk, 0, TAU); ctx.fillStyle = C.yellow; ctx.fill();
    ctx.strokeStyle = '#0A1530'; ctx.lineWidth = 3; ctx.stroke();
  });
  const nk = sp(t, T.airbag + 0.1, SPRING.bouncy);
  if (nk > 0) { ctx.save(); ctx.translate(cx - 260, cy - 40); ctx.scale(nk, nk); ctx.font = DF(120); ctx.fillStyle = C.yellow; ctx.textAlign = 'center'; ctx.fillText('6', 0, 40); ctx.font = UIF(22); ctx.fillStyle = C.white; ctx.fillText('BEG UDARA', 0, 80); ctx.restore(); }
  ctx.restore();
}

function sceneHarga(ctx, t, IMG) {
  const k = sp(t, T.dep2500 - 0.1, SPRING.gentle);
  car(ctx, IMG, 540, 650, 580 * lerp(0.8, 1, k), { glow: k });
  const dk = sp(t, T.dep2500 + 0.3, SPRING.snappy);
  if (dk > 0) {
    ctx.save(); ctx.globalAlpha = clamp(dk * 2); ctx.textAlign = 'center';
    ctx.font = UIF(28); ctx.fillStyle = C.grey; ctx.fillText('DEPOSIT', 600, 815);
    ctx.font = DF(84); ctx.fillStyle = C.white; ctx.fillText('RM2,500', 600, 893);
    ctx.restore();
  }
  const ak = sp(t, T.ansuran + 0.2, SPRING.snappy);
  if (ak > 0) {
    const v = lerp(0, 599, E.outCubic(prog(t, T.ansuran + 0.3, T.ansuran + 1.8)));
    ctx.save(); ctx.globalAlpha = clamp(ak * 2); ctx.textAlign = 'center';
    ctx.font = UIF(28); ctx.fillStyle = C.grey; ctx.fillText('ANSURAN DARI', 600, 940);
    ctx.font = DF(130); ctx.fillStyle = C.green; ctx.fillText(rm(v), 600, 1058);
    ctx.font = DF(40); ctx.fillStyle = C.green; ctx.fillText('SEBULAN', 600, 1106);
    ctx.font = UIF(22); ctx.fillStyle = C.grey; ctx.fillText(DISCLAIMER, 690, 1146);
    ctx.restore();
  }
}

function iconKey(ctx, s) { ctx.beginPath(); ctx.arc(-8 * s, 0, 9 * s, 0, TAU); ctx.moveTo(1 * s, 0); ctx.lineTo(16 * s, 0); ctx.lineTo(16 * s, 6 * s); ctx.stroke(); }
function iconBag(ctx, s) { rrect(ctx, -16 * s, -8 * s, 32 * s, 22 * s, 4 * s); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-6 * s, -8 * s); ctx.lineTo(-6 * s, -14 * s); ctx.lineTo(6 * s, -14 * s); ctx.lineTo(6 * s, -8 * s); ctx.stroke(); }
function iconHeart(ctx, s) { ctx.beginPath(); ctx.moveTo(0, 14 * s); ctx.bezierCurveTo(-22 * s, -2 * s, -10 * s, -20 * s, 0, -8 * s); ctx.bezierCurveTo(10 * s, -20 * s, 22 * s, -2 * s, 0, 14 * s); ctx.fill(); }
function sceneSesuai(ctx, t) {
  const rows = [['sesuai', 'KERETA PERTAMA', iconKey], ['kerja', 'KERJA HARIAN', iconBag], ['keluarga', 'KELUARGA', iconHeart]];
  rows.forEach(([key, txt, icon], i) => {
    const kk = sp(t, T[key] + 0.25, SPRING.snappy);
    if (kk <= 0) return;
    const y = 560 + i * 130;
    ctx.save(); ctx.translate((1 - kk) * -140, 0); ctx.globalAlpha = clamp(kk * 1.5);
    rrect(ctx, 190, y - 52, 700, 104, 18); ctx.fillStyle = C.panel; ctx.fill(); ctx.strokeStyle = C.lineDim; ctx.lineWidth = 3; ctx.stroke();
    ctx.save(); ctx.translate(260, y); ctx.strokeStyle = C.yellow; ctx.fillStyle = C.red; ctx.lineWidth = 5; icon(ctx, 2); ctx.restore();
    ctx.font = DF(54); ctx.fillStyle = C.white; ctx.textBaseline = 'middle'; ctx.fillText(txt, 330, y + 3);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  });
  const wk = sp(t, T.waranti + 0.1, SPRING.bouncy);
  if (wk > 0) {
    ctx.save(); ctx.translate(540, 1000); ctx.scale(wk, wk);
    // shield
    ctx.beginPath(); ctx.moveTo(-190, -40); ctx.lineTo(-140, -70); ctx.lineTo(-90, -40); ctx.lineTo(-90, 10); ctx.quadraticCurveTo(-140, 60, -140, 60); ctx.quadraticCurveTo(-190, 30, -190, 10); ctx.closePath();
    ctx.fillStyle = C.green; ctx.fill();
    ctx.font = DF(70); ctx.fillStyle = C.green; ctx.fillText('WARANTI 5 TAHUN', -60, 10);
    ctx.font = UIF(28); ctx.fillStyle = C.grey; ctx.fillText('ATAU 150,000 KM', -56, 54);
    ctx.restore();
  }
}

function blueBag(ctx, x, y, sc, t) {
  // TikTok-style blue shopping bag (the link/anchor button under the video)
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  const ring = (t * 1.2) % 1;
  ctx.globalAlpha = (1 - ring) * 0.55; ctx.strokeStyle = '#4C8DFF'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.arc(0, 10, 110 + ring * 70, 0, TAU); ctx.stroke(); ctx.globalAlpha = 1;
  ctx.beginPath(); ctx.arc(0, 10, 112, 0, TAU); ctx.fillStyle = '#FFFFFF'; ctx.fill();
  ctx.lineWidth = 13; ctx.strokeStyle = '#1F6BFF'; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.arc(0, -22, 30, Math.PI, 0); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-58, -22); ctx.lineTo(58, -22); ctx.lineTo(66, 62); ctx.quadraticCurveTo(66, 70, 58, 70);
  ctx.lineTo(-58, 70); ctx.quadraticCurveTo(-66, 70, -66, 62); ctx.closePath(); ctx.fillStyle = '#1F6BFF'; ctx.fill();
  ctx.beginPath(); ctx.arc(-26, 2, 6, 0, TAU); ctx.arc(26, 2, 6, 0, TAU); ctx.fillStyle = '#fff'; ctx.fill();
  ctx.lineWidth = 7; ctx.strokeStyle = '#fff'; ctx.beginPath(); ctx.arc(0, 4, 26, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke();
  ctx.restore(); ctx.lineCap = 'butt';
}

function sceneCta(ctx, t, IMG) {
  const k = sp(t, T.layak - 0.1, SPRING.gentle);
  car(ctx, IMG, 540, 560, 640 * lerp(0.85, 1, k), { glow: k });
  // blue bag pops as "tekan" lands
  const bk = sp(t, T.layak + 0.7, { stiffness: 380, damping: 16 });
  if (bk > 0) blueBag(ctx, 650, 840, bk * (1 + 0.04 * Math.sin((t - T.layak) * 6)), t);
  const pk = sp(t, T.butang + 0.25, SPRING.bouncy);
  if (pk > 0) {
    ctx.save(); ctx.translate(650, 1035); ctx.scale(pk, pk);
    rrect(ctx, -250, -58, 500, 116, 58); ctx.fillStyle = '#1F6BFF'; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 5; ctx.stroke();
    ctx.font = DF(68); ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('TEKAN BEG BIRU', 0, 4);
    ctx.restore(); ctx.textBaseline = 'alphabetic';
  }
  const ak = sp(t, T.butang + 0.6, SPRING.gentle);
  if (ak > 0) {
    ctx.globalAlpha = clamp(ak, 0, 1);
    ctx.font = UIF(30); ctx.fillStyle = C.yellow; ctx.textAlign = 'center'; ctx.fillText('SEMAK KELAYAKAN ANDA', 650, 1142);
    const ay = 1170 + 16 * Math.abs(Math.sin(t * 4.5));
    ctx.fillStyle = C.yellow; ctx.beginPath(); ctx.moveTo(612, ay); ctx.lineTo(688, ay); ctx.lineTo(650, ay + 52); ctx.fill();
    ctx.font = UIF(22); ctx.fillStyle = C.grey; ctx.fillText(DISCLAIMER, 650, 1270); ctx.textAlign = 'left';
    ctx.globalAlpha = 1;
  }
}

const BODY = { hook: sceneHook, model: sceneModel, enjin: sceneEnjin, gear: sceneGear, exec: sceneExec, premium: scenePremium, harga: sceneHarga, sesuai: sceneSesuai, cta: sceneCta };
function stage(ctx, t, sc, IMG) { BODY[sc.id](ctx, t, IMG); chip(ctx, t, sc); labels(ctx, t, LABELS[sc.id]); }

M.film({
  fonts: [DF(100), UIF(40), UII(40)],
  images: {
    logo: 'assets/logo.png', saga: 'assets/saga.png',
    ...Object.fromEntries(['thumbs', 'confident', 'thinking', 'shocked', 'laugh', 'point', 'car', 'checklist', 'facepalm', 'shrug', 'idea', 'fist'].map((n) => ['stk_' + n, `assets/stk/${n}.png`])),
  },
  hits: HITS,
  samples: 8,
  async init() {
    BG = makeBg();
    const words = await fetch('words.json').then((r) => (r.ok ? r.json() : null)).catch(() => null);
    if (words && words.length) { retime(words); CHUNKS = chunksFromWords(words); } else CHUNKS = chunksFromWords(placeholderWords());
    buildHits();
    window.HITS = HITS;
  },
  draw(ctx, u, t, IMG) {
    backdrop(ctx, t);
    let i = 0;
    for (let j = 0; j < SCENES.length; j++) if (t >= st(SCENES[j])) i = j;
    const sc = SCENES[i];
    const p = i > 0 ? E.inOutCubic(prog(t, st(sc), st(sc) + WHIP)) : 1;
    if (p < 1) {
      ctx.save(); ctx.translate(-W * p, 0); stage(ctx, t, SCENES[i - 1], IMG); ctx.restore();
      ctx.save(); ctx.translate(W * (1 - p), 0); stage(ctx, t, sc, IMG); ctx.restore();
    } else stage(ctx, t, sc, IMG);
    header(ctx, t, IMG);
    sticker(ctx, t, IMG);
    caption(ctx, t);
  },
});
