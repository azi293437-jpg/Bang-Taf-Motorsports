/* BANG TAF EDUCATION – "Apa Perlu Buat Kalau Kereta Masuk Banjir?"
 * Canvas film. Every frame is a pure function of time: window.seek(t) paints frame t.
 * No timers, no Math.random (seeded noise only), no state carried between frames.
 * Modes (query string): default = film;  ?cover=1 = TikTok cover;  ?info=1..5 = infographic poster.
 */
(() => {
  const W = 1080, H = 1920;
  const cv = document.getElementById('c');
  const MAIN = cv.getContext('2d');
  let ctx = MAIN;
  const TL = window.TL;
  const Q = new URLSearchParams(location.search);

  // ------------------------------------------------------------------ palette + type
  const C = {
    black: '#0a0a0b', ink: '#111214', white: '#ffffff', yellow: '#FFC72C', yellow2: '#F5B400',
    red: '#E5242B', red2: '#FF4040', grey: '#9aa3ad', water: [74, 60, 40], blue: '#5fb4ff', green: '#2fd26b',
  };
  const DISPLAY = 'Anton', UI = 'InterX';

  // ------------------------------------------------------------------ math
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const P = (t, t0, d) => clamp((t - t0) / d);
  const E = {
    out: x => 1 - Math.pow(1 - x, 3),
    out5: x => 1 - Math.pow(1 - x, 5),
    inout: x => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    back: x => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
    in: x => x * x * x,
  };
  // closed-form damped spring 0 -> 1 (overshoots, settles)
  const spring = (t, t0, f = 2.4, z = 0.42) => {
    if (t <= t0) return 0;
    const x = t - t0, w = 2 * Math.PI * f, wd = w * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w * x) * (Math.cos(wd * x) + (z * w / wd) * Math.sin(wd * x));
  };
  function mulberry32(a) {
    return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  const frac = x => x - Math.floor(x);

  // ------------------------------------------------------------------ timeline helpers
  const SC = Object.fromEntries(TL.scenes.map(s => [s.name, s]));
  const CU = TL.cues;
  const ORDER = TL.scenes.map(s => s.name);
  const sceneAt = t => { let k = 0; for (let i = 0; i < TL.scenes.length; i++) if (t >= TL.scenes[i].start) k = i; return k; };

  // ------------------------------------------------------------------ assets
  const IMG = {};
  const load = (k, src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => { IMG[k] = im; res(); }; im.onerror = rej; im.src = src; });
  const off = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };

  const SPR = {}; // pre-rendered sprites
  function buildSprites() {
    // night-tinted car + day/mud versions
    const car = IMG.car, cw = car.width, ch = car.height;
    const night = off(cw, ch), nx = night.getContext('2d');
    nx.drawImage(car, 0, 0);
    nx.globalCompositeOperation = 'source-atop';
    nx.fillStyle = 'rgba(8,16,34,0.50)'; nx.fillRect(0, 0, cw, ch);
    const g = nx.createLinearGradient(0, 0, 0, ch); g.addColorStop(0, 'rgba(120,150,190,0.10)'); g.addColorStop(1, 'rgba(0,0,0,0.25)');
    nx.fillStyle = g; nx.fillRect(0, 0, cw, ch);
    SPR.carNight = night;
    const mud = off(cw, ch), mx = mud.getContext('2d');
    mx.drawImage(car, 0, 0);
    mx.globalCompositeOperation = 'source-atop';
    mx.fillStyle = 'rgba(20,24,30,0.18)'; mx.fillRect(0, 0, cw, ch);
    const mg = mx.createLinearGradient(0, ch * 0.45, 0, ch);
    mg.addColorStop(0, 'rgba(110,84,50,0)'); mg.addColorStop(0.18, 'rgba(110,84,50,0.55)'); mg.addColorStop(1, 'rgba(80,60,35,0.8)');
    mx.fillStyle = mg; mx.fillRect(0, ch * 0.45, cw, ch * 0.55);
    // a dried water line
    mx.fillStyle = 'rgba(150,120,80,0.65)'; mx.fillRect(0, ch * 0.56, cw, ch * 0.012);
    SPR.carMud = mud;

    // glow sprite
    const glow = (r, rgb) => { const c = off(r * 2, r * 2), x = c.getContext('2d'); const gg = x.createRadialGradient(r, r, 0, r, r, r);
      gg.addColorStop(0, `rgba(${rgb},1)`); gg.addColorStop(0.25, `rgba(${rgb},0.45)`); gg.addColorStop(1, `rgba(${rgb},0)`);
      x.fillStyle = gg; x.fillRect(0, 0, r * 2, r * 2); return c; };
    SPR.glowY = glow(128, '255,200,110');
    SPR.glowW = glow(128, '230,240,255');
    SPR.glowR = glow(128, '255,60,50');
    SPR.glowB = glow(128, '120,180,255');

    // presenter stickers with soft shadow + white keyline
    SPR.st = [];
    for (let i = 0; i < 12; i++) {
      const im = IMG['st' + i], pad = 40;
      const c = off(im.width + pad * 2, im.height + pad * 2), x = c.getContext('2d');
      x.shadowColor = 'rgba(0,0,0,0.55)'; x.shadowBlur = 26; x.shadowOffsetY = 10;
      x.drawImage(im, pad, pad);
      x.shadowColor = 'transparent';
      SPR.st.push({ c, pad, w: im.width, h: im.height });
    }

    // vignette
    const v = off(W, H), vx = v.getContext('2d');
    const vg = vx.createRadialGradient(W / 2, H * 0.46, H * 0.25, W / 2, H * 0.5, H * 0.75);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.62)');
    vx.fillStyle = vg; vx.fillRect(0, 0, W, H);
    SPR.vig = v;

    // grain tiles
    SPR.grain = [];
    for (let k = 0; k < 4; k++) {
      const c = off(256, 256), x = c.getContext('2d'), d = x.createImageData(256, 256), r = mulberry32(99 + k);
      for (let i = 0; i < d.data.length; i += 4) { const n = (r() * 255) | 0; d.data[i] = d.data[i + 1] = d.data[i + 2] = n; d.data[i + 3] = 255; }
      x.putImageData(d, 0, 0); SPR.grain.push(x.createPattern(c, 'repeat'));
    }

    // city skyline strip (static, seeded)
    const sky = off(W + 400, 320), sx = sky.getContext('2d'), r = mulberry32(5);
    let xx = 0;
    while (xx < W + 400) {
      const bw = 40 + r() * 110, bh = 80 + r() * 230;
      sx.fillStyle = `rgb(${10 + r() * 8},${15 + r() * 8},${26 + r() * 10})`;
      sx.fillRect(xx, 320 - bh, bw, bh);
      for (let wy = 320 - bh + 12; wy < 310; wy += 18) for (let wx = xx + 8; wx < xx + bw - 8; wx += 14)
        if (r() < 0.22) { sx.fillStyle = `rgba(255,${190 + r() * 50},${110 + r() * 60},${0.25 + r() * 0.4})`; sx.fillRect(wx, wy, 6, 8); }
      xx += bw + 4;
    }
    SPR.city = sky;
  }

  // seeded particle sets
  const R0 = mulberry32(11);
  const RAIN = Array.from({ length: 300 }, () => ({ x: R0() * (W + 400) - 200, y: R0() * H, l: 30 + R0() * 70, v: 1500 + R0() * 1400, a: 0.12 + R0() * 0.35, w: 1 + R0() * 2.2 }));
  const RIPPLES = Array.from({ length: 70 }, () => ({ x: R0() * W, y: R0(), p: R0(), s: 0.6 + R0() * 0.8 }));
  const BOKEH = Array.from({ length: 22 }, () => ({ x: R0() * W, y: 700 + R0() * 90, r: 20 + R0() * 50, c: R0() < 0.35 ? 'R' : (R0() < 0.5 ? 'W' : 'Y'), ph: R0() * 6 }));
  const STREAKS = Array.from({ length: 46 }, () => ({ y: R0(), x: R0(), l: 80 + R0() * 260, v: 0.5 + R0() * 0.9 }));

  // ------------------------------------------------------------------ drawing primitives
  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
  function font(size, fam = UI, weight = 900) { return fam === DISPLAY ? `${size}px ${DISPLAY}` : `${weight} ${size}px ${UI}`; }
  function text(str, x, y, o = {}) {
    const { size = 60, fam = UI, weight = 900, color = C.white, align = 'center', base = 'alphabetic', stroke = 0, strokeColor = '#000', shadow = 0, ls = 0, alpha = 1 } = o;
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.font = font(size, fam, weight); ctx.textAlign = align; ctx.textBaseline = base;
    ctx.letterSpacing = ls + 'px';
    if (shadow) { ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = shadow; ctx.shadowOffsetY = shadow * 0.3; }
    if (stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = stroke; ctx.strokeStyle = strokeColor; ctx.strokeText(str, x, y); ctx.shadowColor = 'transparent'; }
    ctx.fillStyle = color; ctx.fillText(str, x, y);
    ctx.restore();
  }
  function measure(str, size, fam = UI, weight = 900, ls = 0) { ctx.save(); ctx.font = font(size, fam, weight); ctx.letterSpacing = ls + 'px'; const w = ctx.measureText(str).width; ctx.restore(); return w; }
  function fitSize(str, size, maxW, fam = DISPLAY, weight = 900, ls = 0) { const w = measure(str, size, fam, weight, ls); return w > maxW ? size * maxW / w : size; }
  function glowAt(spr, x, y, r, a = 1, comp = 'lighter') { ctx.save(); ctx.globalAlpha *= a; ctx.globalCompositeOperation = comp; ctx.drawImage(spr, x - r, y - r, r * 2, r * 2); ctx.restore(); }

  // warning triangle icon
  function warnTri(x, y, s, fill = C.yellow, ink = C.black) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100);
    ctx.beginPath(); ctx.moveTo(0, -50); ctx.lineTo(56, 46); ctx.lineTo(-56, 46); ctx.closePath();
    ctx.lineJoin = 'round'; ctx.lineWidth = 14; ctx.strokeStyle = fill; ctx.fillStyle = fill; ctx.stroke(); ctx.fill();
    ctx.fillStyle = ink; rr(-6, -22, 12, 42, 6); ctx.fill(); ctx.beginPath(); ctx.arc(0, 32, 7.5, 0, 7); ctx.fill();
    ctx.restore();
  }
  // check-engine pictogram (drawn, 100 x 60 unit box)
  function enginePict(x, y, s, col, lw = 7) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100); ctx.translate(-50, -30);
    ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(20, 16); ctx.lineTo(36, 16); ctx.lineTo(36, 8); ctx.moveTo(29, 6); ctx.lineTo(55, 6); ctx.moveTo(47, 8); ctx.lineTo(47, 16);
    ctx.moveTo(36, 16); ctx.lineTo(70, 16); ctx.lineTo(76, 24); ctx.lineTo(84, 24); ctx.lineTo(84, 14); ctx.lineTo(94, 14); ctx.lineTo(94, 52); ctx.lineTo(84, 52); ctx.lineTo(84, 42); ctx.lineTo(76, 42);
    ctx.lineTo(70, 54); ctx.lineTo(30, 54); ctx.lineTo(24, 46); ctx.lineTo(16, 46); ctx.lineTo(16, 38); ctx.lineTo(6, 38); ctx.moveTo(6, 22); ctx.lineTo(6, 50);
    ctx.moveTo(6, 30); ctx.lineTo(16, 30); ctx.lineTo(16, 22); ctx.lineTo(20, 22); ctx.lineTo(20, 16);
    ctx.stroke(); ctx.restore();
  }
  function checkMark(x, y, s, col = C.green, lw = 10, p = 1) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100);
    ctx.strokeStyle = col; ctx.lineWidth = lw * 100 / s; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const pts = [[-34, 2], [-10, 26], [36, -24]];
    const L1 = Math.hypot(24, 24), L2 = Math.hypot(46, 50), tot = L1 + L2, d = p * tot;
    ctx.beginPath(); ctx.moveTo(...pts[0]);
    if (d <= L1) ctx.lineTo(lerp(pts[0][0], pts[1][0], d / L1), lerp(pts[0][1], pts[1][1], d / L1));
    else { ctx.lineTo(...pts[1]); const q = (d - L1) / L2; ctx.lineTo(lerp(pts[1][0], pts[2][0], q), lerp(pts[1][1], pts[2][1], q)); }
    ctx.stroke(); ctx.restore();
  }
  function noSign(x, y, r, p = 1, col = C.red) {
    ctx.save(); ctx.translate(x, y);
    ctx.strokeStyle = col; ctx.lineWidth = r * 0.17; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(0, 0, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * clamp(p * 1.6)); ctx.stroke();
    const q = clamp(p * 1.6 - 0.8) / 0.8;
    if (q > 0) { const a = Math.PI * 0.75, dx = Math.cos(a) * r * 0.72, dy = -Math.sin(a) * r * 0.72; ctx.beginPath(); ctx.moveTo(dx, dy); ctx.lineTo(lerp(dx, -dx, q), lerp(dy, -dy, q)); ctx.stroke(); }
    ctx.restore();
  }
  function phoneIcon(x, y, s, col) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100); ctx.fillStyle = col;
    ctx.beginPath();
    ctx.moveTo(-30, -44); ctx.quadraticCurveTo(-46, -40, -44, -20); ctx.bezierCurveTo(-36, 20, -8, 44, 22, 46); ctx.quadraticCurveTo(42, 46, 44, 32);
    ctx.lineTo(44, 22); ctx.lineTo(22, 12); ctx.lineTo(12, 22); ctx.bezierCurveTo(-4, 14, -14, 2, -20, -12); ctx.lineTo(-10, -22); ctx.lineTo(-20, -44); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  function personShield(x, y, s, col, accent) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100);
    ctx.beginPath(); ctx.moveTo(0, -60); ctx.bezierCurveTo(30, -46, 44, -46, 52, -44); ctx.bezierCurveTo(52, 10, 36, 40, 0, 62); ctx.bezierCurveTo(-36, 40, -52, 10, -52, -44); ctx.bezierCurveTo(-44, -46, -30, -46, 0, -60); ctx.closePath();
    ctx.fillStyle = accent; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = col; ctx.stroke();
    ctx.fillStyle = col; ctx.beginPath(); ctx.arc(0, -18, 13, 0, 7); ctx.fill();
    ctx.beginPath(); ctx.moveTo(-24, 30); ctx.quadraticCurveTo(-24, 0, 0, 0); ctx.quadraticCurveTo(24, 0, 24, 30); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  function exitIcon(x, y, s, col) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100); ctx.strokeStyle = col; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.strokeRect(-40, -48, 46, 96);
    ctx.beginPath(); ctx.moveTo(-6, 0); ctx.lineTo(46, 0); ctx.moveTo(30, -16); ctx.lineTo(46, 0); ctx.lineTo(30, 16); ctx.stroke();
    ctx.restore();
  }
  function wrenchIcon(x, y, s, col) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.8); ctx.scale(s / 100, s / 100); ctx.fillStyle = col;
    rr(-9, -10, 18, 70, 9); ctx.fill();
    ctx.beginPath(); ctx.arc(0, -30, 26, 0, 7); ctx.fill();
    ctx.globalCompositeOperation = 'destination-out'; rr(-9, -60, 18, 34, 3); ctx.fill();
    ctx.restore();
  }
  function bookmarkIcon(x, y, s, col) { ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-30, -44); ctx.lineTo(30, -44); ctx.lineTo(30, 46); ctx.lineTo(0, 22); ctx.lineTo(-30, 46); ctx.closePath(); ctx.fill(); ctx.restore(); }
  function shareIcon(x, y, s, col) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100); ctx.fillStyle = col;
    ctx.beginPath(); ctx.moveTo(8, -46); ctx.lineTo(50, -6); ctx.lineTo(8, 34); ctx.lineTo(8, 12); ctx.bezierCurveTo(-20, 10, -38, 22, -50, 44); ctx.bezierCurveTo(-46, 4, -26, -20, 8, -24); ctx.closePath(); ctx.fill(); ctx.restore();
  }

  // ------------------------------------------------------------------ the rainy road world
  const HZ = 780; // horizon
  function drawRoad(t, o) {
    const { water = 0.15, flow = 0, rain = 1, carX = 540, carW = 780, carY = 1060, tilt = 0, lightning = 0, carSpr = SPR.carNight, push = 1, day = false } = o;
    ctx.save();
    // camera push (log-space scale around frame centre)
    ctx.translate(W / 2, 900); ctx.scale(push, push); ctx.translate(-W / 2, -900);
    // sky
    const sg = ctx.createLinearGradient(0, 0, 0, HZ);
    if (day) { sg.addColorStop(0, '#47586b'); sg.addColorStop(1, '#9fb0bf'); } else { sg.addColorStop(0, '#04070d'); sg.addColorStop(1, '#1a2536'); }
    ctx.fillStyle = sg; ctx.fillRect(-200, -200, W + 400, HZ + 200);
    if (lightning > 0) { ctx.fillStyle = `rgba(200,215,255,${0.55 * lightning})`; ctx.fillRect(-200, -200, W + 400, HZ + 200); }
    // skyline
    ctx.save(); ctx.globalAlpha = day ? 0.55 : 1; ctx.drawImage(SPR.city, -200 - ((t * 6) % 1), HZ - 300); ctx.restore();
    // street lamps along both sides (perspective)
    if (!day) for (let i = 0; i < 4; i++) {
      const z = 0.25 + i * 0.22, side = i % 2 ? 1 : -1;
      const lx = 540 + side * (90 + 620 * z * z * 1.6), ly = HZ - 40 - 340 * z;
      ctx.strokeStyle = '#05080e'; ctx.lineWidth = 4 + 10 * z; ctx.beginPath(); ctx.moveTo(lx, ly); ctx.lineTo(lx, HZ + 30 * z * 4); ctx.stroke();
      glowAt(SPR.glowY, lx - side * 20, ly, 70 + 160 * z, 0.75);
    }
    // road surface
    const rg = ctx.createLinearGradient(0, HZ, 0, H);
    rg.addColorStop(0, day ? '#5b6168' : '#161a20'); rg.addColorStop(1, day ? '#2c3036' : '#08090b');
    ctx.fillStyle = rg; ctx.beginPath(); ctx.moveTo(480, HZ); ctx.lineTo(600, HZ); ctx.lineTo(W + 600, H); ctx.lineTo(-600, H); ctx.closePath(); ctx.fill();
    // verge
    ctx.fillStyle = day ? '#3c4a3a' : '#080c0a'; ctx.beginPath(); ctx.moveTo(-200, HZ); ctx.lineTo(480, HZ); ctx.lineTo(-600, H); ctx.lineTo(-200, H); ctx.fill();
    ctx.beginPath(); ctx.moveTo(W + 200, HZ); ctx.lineTo(600, HZ); ctx.lineTo(W + 600, H); ctx.lineTo(W + 200, H); ctx.fill();
    // lane dashes moving toward camera
    for (let i = 0; i < 9; i++) {
      const s = frac(i / 9 + t * 0.12), s2 = s + 0.035;
      const y1 = HZ + (H - HZ) * s * s, y2 = HZ + (H - HZ) * s2 * s2;
      const w1 = 3 + 30 * s, w2 = 3 + 30 * s2;
      ctx.fillStyle = `rgba(240,220,150,${0.25 + 0.4 * s})`;
      ctx.beginPath(); ctx.moveTo(540 - w1 / 2, y1); ctx.lineTo(540 + w1 / 2, y1); ctx.lineTo(540 + w2 / 2, y2); ctx.lineTo(540 - w2 / 2, y2); ctx.fill();
    }
    // bokeh traffic lights near horizon
    if (!day) for (const b of BOKEH) glowAt(b.c === 'R' ? SPR.glowR : b.c === 'W' ? SPR.glowW : SPR.glowY, b.x, b.y, b.r, 0.35 + 0.15 * Math.sin(t * 2 + b.ph));
    // wet reflections of lamps on the road
    if (!day) { ctx.save(); ctx.globalCompositeOperation = 'lighter';
      for (const [x, c] of [[200, '255,190,100'], [880, '255,190,100'], [520, '255,80,60']]) {
        const g = ctx.createLinearGradient(0, HZ, 0, H); g.addColorStop(0, `rgba(${c},0.0)`); g.addColorStop(0.3, `rgba(${c},0.16)`); g.addColorStop(1, `rgba(${c},0)`);
        ctx.fillStyle = g; ctx.fillRect(x - 30, HZ, 60, H - HZ);
      } ctx.restore(); }

    // car
    const carH = carW * carSpr.height / carSpr.width;
    const bob = Math.sin(t * 2.1) * 3 + (flow ? Math.sin(t * 3.3) * 6 : 0);
    ctx.save(); ctx.translate(carX, carY + bob); ctx.rotate(tilt);
    // under-car shadow
    const shg = ctx.createRadialGradient(0, -6, 10, 0, -6, carW * 0.55); shg.addColorStop(0, 'rgba(0,0,0,0.65)'); shg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.save(); ctx.scale(1, 0.16); ctx.fillStyle = shg; ctx.beginPath(); ctx.arc(0, -6 / 0.16, carW * 0.55, 0, 7); ctx.fill(); ctx.restore();
    ctx.drawImage(carSpr, -carW / 2, -carH, carW, carH);
    if (!day) { // headlights
      glowAt(SPR.glowW, -carW / 2 + carW * 0.545, -carH + carH * 0.47, 90, 0.9);
      glowAt(SPR.glowW, -carW / 2 + carW * 0.935, -carH + carH * 0.47, 80, 0.9);
      glowAt(SPR.glowY, -carW / 2 + carW * 0.74, -carH + carH * 0.48, 260, 0.25);
    }
    ctx.restore();

    // flood water in front of the car
    if (water > 0) {
      const top = carY - carH * water + bob * 0.5;
      const amp = 7 + flow * 10;
      ctx.save();
      ctx.beginPath(); ctx.moveTo(-200, H + 50);
      for (let x = -200; x <= W + 200; x += 20) {
        const y = top + Math.sin(x * 0.012 + t * (1.6 + flow * 7)) * amp + Math.sin(x * 0.031 - t * 2.3) * amp * 0.45;
        ctx.lineTo(x, y);
      }
      ctx.lineTo(W + 200, H + 50); ctx.closePath();
      const wg = ctx.createLinearGradient(0, top - 20, 0, H);
      const [r, g, b] = C.water;
      wg.addColorStop(0, `rgba(${r + 40},${g + 34},${b + 26},0.82)`); wg.addColorStop(0.12, `rgba(${r},${g},${b},0.9)`); wg.addColorStop(1, `rgba(${r - 45},${g - 40},${b - 28},0.97)`);
      ctx.fillStyle = wg; ctx.fill();
      ctx.clip();
      // moving surface streaks (current)
      ctx.globalCompositeOperation = 'lighter';
      for (const s of STREAKS) {
        const y = top + 10 + s.y * (H - top);
        const sp = 40 + flow * 900 * s.v;
        const x = frac(s.x + t * sp / (W + 600)) * (W + 600) - 300;
        const dep = (y - top) / (H - top);
        ctx.strokeStyle = `rgba(${day ? '230,220,200' : '255,210,150'},${(0.10 + flow * 0.16) * (1 - dep * 0.6)})`;
        ctx.lineWidth = 2 + dep * 4; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + s.l * (0.6 + flow), y + Math.sin(x * 0.02) * 3); ctx.stroke();
      }
      // lamp reflections broken by waves
      if (!day) for (const [x, c] of [[220, '255,190,100'], [860, '255,190,100']]) {
        for (let k = 0; k < 14; k++) {
          const y = top + 20 + k * 38 + Math.sin(t * 3 + k) * 4; const w = 26 + 50 * Math.abs(Math.sin(k * 1.7 + t * 2.4));
          ctx.fillStyle = `rgba(${c},${0.22 - k * 0.012})`; ctx.fillRect(x - w / 2 + Math.sin(t * 2 + k) * 10, y, w, 5);
        }
      }
      // rain ripples on the water
      ctx.globalCompositeOperation = 'source-over';
      for (const rp of RIPPLES) {
        const ph = frac(rp.p + t * rp.s); const y = top + 30 + rp.y * (H - top - 30); const dep = (y - top) / (H - top);
        const rad = (6 + 50 * dep) * ph;
        ctx.strokeStyle = `rgba(220,230,240,${0.35 * (1 - ph) * rain})`; ctx.lineWidth = 1.5 + dep * 2;
        ctx.beginPath(); ctx.ellipse(rp.x, y, rad, rad * 0.28, 0, 0, 7); ctx.stroke();
      }
      ctx.restore();
      // highlight line on the surface
      ctx.save(); ctx.strokeStyle = 'rgba(255,230,190,0.35)'; ctx.lineWidth = 3; ctx.beginPath();
      for (let x = -200; x <= W + 200; x += 20) { const y = top + Math.sin(x * 0.012 + t * (1.6 + flow * 7)) * amp + Math.sin(x * 0.031 - t * 2.3) * amp * 0.45; x === -200 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
      ctx.stroke(); ctx.restore();
      // wake splash around the car body at the waterline
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      for (let k = 0; k < 10; k++) { const ph = frac(k / 10 + t * (0.8 + flow)); const x = carX - carW * 0.42 + carW * 0.84 * (k / 9);
        ctx.fillStyle = `rgba(230,220,200,${0.14 * (1 - ph)})`; ctx.beginPath(); ctx.ellipse(x + flow * ph * 60, top + 4, 26 + 40 * ph, 6 + 4 * ph, 0, 0, 7); ctx.fill(); }
      ctx.restore();
    }
    ctx.restore(); // camera

    // rain streaks (screen space)
    if (rain > 0) {
      ctx.save(); ctx.lineCap = 'round';
      for (const d of RAIN) {
        const y = ((d.y + d.v * t) % (H + 300)) - 150, x = d.x - (y * 0.12);
        ctx.strokeStyle = `rgba(200,215,240,${d.a * rain})`; ctx.lineWidth = d.w;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - d.l * 0.12, y + d.l); ctx.stroke();
      }
      ctx.restore();
    }
    if (lightning > 0) { ctx.fillStyle = `rgba(220,230,255,${0.22 * lightning})`; ctx.fillRect(0, 0, W, H); }
  }

  // ------------------------------------------------------------------ UI components
  function topShade(a = 0.85, to = 760) {
    const g = ctx.createLinearGradient(0, 0, 0, to); g.addColorStop(0, `rgba(0,0,0,${a})`); g.addColorStop(0.7, `rgba(0,0,0,${a * 0.55})`); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, to);
  }
  function bottomShade(a = 0.75, from = 1120) {
    const g = ctx.createLinearGradient(0, from, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.35, `rgba(0,0,0,${a})`); g.addColorStop(1, `rgba(0,0,0,${a})`);
    ctx.fillStyle = g; ctx.fillRect(0, from, W, H - from);
  }

  // brand bar: logo badge + series name + tip progress
  function brandBar(t, tipIdx, alpha = 1) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha = alpha;
    const y = 168, lh = 92, lw = lh * IMG.logo.width / IMG.logo.height;
    ctx.save(); rr(44, y, lw, lh, 16); ctx.clip(); ctx.drawImage(IMG.logo, 44, y, lw, lh); ctx.restore();
    ctx.strokeStyle = 'rgba(255,199,44,0.85)'; ctx.lineWidth = 3; rr(44, y, lw, lh, 16); ctx.stroke();
    text('BANG TAF', 44 + lw + 22, y + 46, { size: 46, fam: DISPLAY, align: 'left', ls: 1.5, shadow: 8 });
    text('EDUCATION', 44 + lw + 24, y + 82, { size: 25, weight: 800, color: C.yellow, align: 'left', ls: 6, shadow: 6 });
    // progress pills
    if (tipIdx > 0) {
      const x0 = 652, pw = 52, gap = 10;
      for (let i = 1; i <= 5; i++) {
        const on = i <= tipIdx; ctx.fillStyle = on ? (i === tipIdx ? C.yellow : 'rgba(255,199,44,0.55)') : 'rgba(255,255,255,0.22)';
        rr(x0 + (i - 1) * (pw + gap), y + 34, pw, 12, 6); ctx.fill();
      }
      text(`TIP ${tipIdx}/5`, x0 + 5 * (pw + gap) - gap, y + 86, { size: 28, weight: 900, align: 'right', ls: 2, color: C.white, shadow: 6 });
    }
    ctx.restore();
  }

  // headline: tip number chip + 1-2 lines of display type, wiping in from the left
  let SUPPRESS = false; // poster mode: hide the scene's own headline/card
  function headline(t, t0, lines, o = {}) {
    if (SUPPRESS) return;
    const { y = 300, chip = null, size = 128, maxW = 980, x = 50, out = null } = o;
    let yy = y;
    let a = 1;
    if (out !== null) a = 1 - P(t, out, 0.22);
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha *= a;
    if (chip) {
      const p = E.back(P(t, t0, 0.38));
      const cw = measure(chip, 34, UI, 900, 4) + 44;
      ctx.save(); ctx.translate(x, yy); ctx.scale(p, p);
      ctx.fillStyle = chip.startsWith('!') ? C.red : C.yellow; rr(0, 0, cw, 56, 10); ctx.fill();
      text(chip.replace(/^!/, ''), cw / 2, 40, { size: 34, color: chip.startsWith('!') ? C.white : C.black, ls: 4 });
      ctx.restore();
      yy += 74;
    }
    lines.forEach((ln, i) => {
      const tl = t0 + 0.08 + i * 0.12;
      const p = E.out5(P(t, tl, 0.42));
      if (p <= 0) return;
      const sz = fitSize(ln.t, ln.size || size, maxW);
      const lh = sz * 1.06;
      const w = measure(ln.t, sz, DISPLAY);
      ctx.save();
      // mask wipe
      ctx.beginPath(); ctx.rect(x - 20, yy - 6, (w + 60) * p + 20, lh + 18); ctx.clip();
      const dx = (1 - p) * -80;
      if (ln.bg) { ctx.fillStyle = ln.bg; rr(x - 16 + dx, yy + 4, w + 32, lh + 4, 10); ctx.fill(); }
      text(ln.t, x + dx, yy + sz * 0.98, { size: sz, fam: DISPLAY, align: 'left', color: ln.c || C.white, ls: 1, stroke: ln.bg ? 0 : 10, strokeColor: 'rgba(0,0,0,0.85)', shadow: ln.bg ? 0 : 18 });
      ctx.restore();
      yy += lh + (ln.bg ? 14 : 2);
    });
    ctx.restore();
  }

  // supporting info card
  function infoCard(t, t0, str, o = {}) {
    if (SUPPRESS) return;
    const { y = 1088, h = 112, col = C.yellow, ink = C.black, icon = null, size = 38 } = o;
    const p = E.out5(P(t, t0, 0.4)); if (p <= 0) return;
    ctx.save(); ctx.globalAlpha *= clamp(p * 2);
    const x = 44, w = W - 88;
    ctx.translate(0, (1 - p) * 40);
    ctx.fillStyle = 'rgba(10,10,12,0.88)'; rr(x, y, w, h, 18); ctx.fill();
    ctx.fillStyle = col; rr(x, y, 16, h, [18, 0, 0, 18]); ctx.fill();
    // wrap into max 2 lines
    const maxw = w - 70 - (icon ? 90 : 0);
    const words = str.split(' '); let l1 = str, l2 = '';
    if (measure(str, size, UI, 800) > maxw) {
      let best = null;
      for (let k = 1; k < words.length; k++) { const a = words.slice(0, k).join(' '), b = words.slice(k).join(' '); const s = Math.max(measure(a, size, UI, 800), measure(b, size, UI, 800)); if (!best || s < best[0]) best = [s, a, b]; }
      [, l1, l2] = best;
    }
    const sz = Math.min(size, size * maxw / Math.max(measure(l1, size, UI, 800), measure(l2 || l1, size, UI, 800)));
    const tx = x + 44 + (icon ? 90 : 0);
    if (icon) icon(x + 84, y + h / 2);
    if (l2) { text(l1, tx, y + h / 2 - 6, { size: sz, weight: 800, align: 'left' }); text(l2, tx, y + h / 2 + sz + 2, { size: sz, weight: 800, align: 'left' }); }
    else text(l1, tx, y + h / 2 + sz * 0.36, { size: sz, weight: 800, align: 'left' });
    ctx.restore();
  }

  // ------------------------------------------------------------------ subtitles
  const KEY_Y = new Set(['banjir', 'redah', 'air', 'kedalamannya', 'deras', 'risiko', 'jalan', 'lain', 'enjin', 'start', 'keselamatan', 'diri', 'selamat', 'towing', 'pusat', 'servis', 'pemeriksaan', 'nyawa', 'bang', 'taf', 'save', 'share', 'dibaiki', 'diganti', 'kereta']);
  const KEY_R = new Set(['jangan', 'mati', 'terperangkap', 'kecemasan', 'serius', 'kerosakan']);
  const norm = w => w.toLowerCase().replace(/[^a-z]/g, '');
  function subtitles(t, y = 1312, hideUntil = -1) {
    const sb = TL.subs.find(s => t >= s.s && t < s.e);
    if (!sb) return;
    if (sb.s < hideUntil) return;
    const size = 64, maxW = 940;
    const ws = sb.words.map(w => ({ w: w[0], s: w[1], e: w[2] }));
    const full = ws.map(w => w.w).join(' ');
    let lines = [ws];
    if (measure(full, size) > maxW) {
      let best = null;
      for (let k = 1; k < ws.length; k++) { const a = ws.slice(0, k), b = ws.slice(k); const s = Math.max(measure(a.map(x => x.w).join(' '), size), measure(b.map(x => x.w).join(' '), size)); if (!best || s < best[0]) best = [s, a, b]; }
      lines = [best[1], best[2]];
    }
    const pin = E.back(P(t, sb.s, 0.16));
    const lh = 80;
    const y0 = y - (lines.length - 1) * lh / 2;
    ctx.save();
    ctx.translate(W / 2, y0); ctx.scale(0.88 + 0.12 * pin, 0.88 + 0.12 * pin); ctx.translate(-W / 2, -y0);
    ctx.globalAlpha *= clamp(pin * 3);
    lines.forEach((ln, li) => {
      const sp = measure(' ', size) + 16;
      const widths = ln.map(w => measure(w.w, size));
      const tot = widths.reduce((a, b) => a + b, 0) + sp * (ln.length - 1);
      let x = W / 2 - tot / 2; const yy = y0 + li * lh;
      ln.forEach((w, i) => {
        const k = norm(w.w);
        const active = t >= w.s - 0.03 && t < w.e + 0.05;
        const said = t >= w.s - 0.03;
        let col = KEY_R.has(k) ? C.red2 : KEY_Y.has(k) ? C.yellow : C.white;
        const sc = active ? 1.07 : 1;
        ctx.save(); ctx.translate(x + widths[i] / 2, yy); ctx.scale(sc, sc);
        text(w.w, 0, 22, { size, color: col, stroke: 13, strokeColor: '#000', shadow: 14, alpha: said ? 1 : 0.72 });
        ctx.restore();
        x += widths[i] + sp;
      });
    });
    ctx.restore();
  }

  // ------------------------------------------------------------------ presenter (Bang Taf caricature)
  function poseAt(t) {
    const c = CU; const s = SC;
    const sched = [
      [0, 3], [s.tip1.start, 5], [s.tip2.start, 2], [c.t2_route, 10], [s.tip3.start, 3], [c.t3_damage, 8],
      [s.tip4.start, 7], [c.t4_999, 5], [s.tip5.start, 6], [c.t5_check, 0], [s.close.start, 1], [c.c_bangtaf, 0], [TL.T - 2.2, 4],
    ];
    let pose = 3, since = 0;
    for (const [tt, p] of sched) if (t >= tt) { pose = p; since = tt; }
    return { pose, since };
  }
  function presenterLayout(t) {
    // keyframed layout: hook (big, left), tips (corner), close quote (corner), sign-off (big centre)
    const L = {
      hook: { x: 290, b: 1895, h: 520 },
      tip: { x: 232, b: 1860, h: 440 },
      sign: { x: 540, b: 1905, h: 640 },
    };
    const a = E.inout(P(t, SC.tip1.start - 0.2, 0.5));
    let cur = { x: lerp(L.hook.x, L.tip.x, a), b: lerp(L.hook.b, L.tip.b, a), h: lerp(L.hook.h, L.tip.h, a) };
    const c = E.inout(P(t, CU.c_bangtaf - 0.15, 0.55));
    cur = { x: lerp(cur.x, L.sign.x, c), b: lerp(cur.b, L.sign.b, c), h: lerp(cur.h, L.sign.h, c) };
    return cur;
  }
  function presenter(t, force = null) {
    const enter = CU.hook_presenter - 0.05;
    if (force === null && t < enter) return;
    const { pose, since } = force ? { pose: force.pose, since: -10 } : poseAt(t);
    const lay = force ? force : presenterLayout(t);
    const sp = force ? SPR.st[pose] : SPR.st[pose];
    const s0 = force ? 1 : spring(t, enter, 2.2, 0.45);
    const sw = force ? 1 : 0.9 + 0.1 * spring(t, since, 3.2, 0.35); // squash on pose change
    const scale = lay.h / sp.h;
    const bob = Math.sin(t * 2.3) * 6, rot = Math.sin(t * 1.4) * 0.018;
    ctx.save();
    ctx.translate(lay.x, lay.b + bob);
    ctx.rotate(rot);
    ctx.scale(scale * s0 * (2 - sw), scale * s0 * sw);
    ctx.drawImage(sp.c, -sp.w / 2 - sp.pad, -sp.h - sp.pad);
    ctx.restore();
  }

  // ------------------------------------------------------------------ scenes
  const scenes = {};

  scenes.hook = (t) => {
    const s = SC.hook;
    const push = 1.0 * Math.pow(1.09, P(t, 0, s.end));
    const water = lerp(0.07, 0.2, E.inout(P(t, 0.3, 4.5)));
    const lt = Math.max(0, 1 - t / 0.25) * (t < 0.25 ? 1 : 0) + (t > 0.32 && t < 0.42 ? 0.7 : 0);
    drawRoad(t, { water, push, lightning: lt, carY: 1080, carW: 800, rain: 1.2 });
    topShade(0.9, 820);
    bottomShade(0.55, 1200);
    // title slam
    const t0 = CU.hook_title;
    const p = spring(t, t0, 2.6, 0.5);
    if (t >= t0) {
      const shake = Math.exp(-(t - t0) * 8) * 14 * Math.sin((t - t0) * 70);
      ctx.save(); ctx.translate(shake, 0);
      // series label
      text('APA PERLU BUAT KALAU...', 540, 352, { size: 34, weight: 900, color: C.yellow, ls: 5, shadow: 10, alpha: clamp(p) });
      ctx.save(); ctx.translate(540, 520); ctx.scale(lerp(1.6, 1, clamp(p)), lerp(1.6, 1, clamp(p))); ctx.globalAlpha *= clamp(p * 2);
      text('KERETA MASUK', 0, 0, { size: 150, fam: DISPLAY, stroke: 12, strokeColor: 'rgba(0,0,0,0.9)', shadow: 24, ls: 2 });
      ctx.restore();
      const p2 = spring(t, t0 + 0.18, 2.6, 0.45);
      ctx.save(); ctx.translate(540, 700); ctx.scale(lerp(1.8, 1, clamp(p2)), lerp(1.8, 1, clamp(p2))); ctx.globalAlpha *= clamp(p2 * 2);
      const bw = measure('BANJIR?', 200, DISPLAY) + 70;
      ctx.fillStyle = C.red; ctx.save(); ctx.transform(1, 0, -0.12, 1, 0, 0); rr(-bw / 2, -178, bw, 205, 14); ctx.fill(); ctx.restore();
      text('BANJIR?', 0, 0, { size: 200, fam: DISPLAY, color: C.white, ls: 3 });
      ctx.restore();
      ctx.restore();
      // warning triangles blink
      const blink = (Math.floor((t - t0) * 3) % 2 === 0) ? 1 : 0.55;
      ctx.save(); ctx.globalAlpha *= clamp(p2) * blink;
      warnTri(118, 640, 110); warnTri(962, 640, 110);
      ctx.restore();
    }
  };

  scenes.tip1 = (t) => {
    const s = SC.tip1;
    const water = lerp(0.2, 0.3, E.inout(P(t, s.start, s.end - s.start)));
    drawRoad(t, { water, push: 1.04, carY: 1070, carW: 760, rain: 1 });
    topShade(0.88, 780); bottomShade(0.6, 1150);
    // depth gauge
    const g0 = CU.t1_gauge - 0.25, gp = E.out5(P(t, g0, 0.5));
    if (gp > 0) {
      const gx = 128, gyT = 740, gyB = 1010;
      ctx.save(); ctx.globalAlpha *= gp; ctx.translate((1 - gp) * -120, 0);
      ctx.fillStyle = 'rgba(10,10,12,0.8)'; rr(gx - 58, gyT - 70, 150, gyB - gyT + 110, 16); ctx.fill();
      text('KEDALAMAN', gx + 17, gyT - 34, { size: 22, weight: 900, color: C.yellow, ls: 2 });
      ctx.fillStyle = '#fff'; ctx.fillRect(gx - 4, gyT, 8, gyB - gyT);
      for (let k = 0; k <= 8; k++) { const y = gyB - k * (gyB - gyT) / 8; const big = k % 2 === 0; ctx.fillRect(gx - (big ? 26 : 16), y - 2, big ? 52 : 32, 4); }
      // level marker climbs then wobbles with uncertainty
      const lv = clamp(E.out(P(t, g0 + 0.3, 1.2)) * 0.7 + Math.sin(t * 5) * 0.06 * P(t, CU.t1_q, 0.3), 0, 1);
      const ly = gyB - lv * (gyB - gyT);
      const wg = ctx.createLinearGradient(0, ly, 0, gyB); wg.addColorStop(0, 'rgba(95,180,255,0.9)'); wg.addColorStop(1, 'rgba(40,90,160,0.9)');
      ctx.fillStyle = wg; ctx.fillRect(gx - 10, ly, 20, gyB - ly);
      ctx.fillStyle = C.yellow; ctx.beginPath(); ctx.moveTo(gx + 36, ly); ctx.lineTo(gx + 62, ly - 16); ctx.lineTo(gx + 62, ly + 16); ctx.closePath(); ctx.fill();
      // dashed level line across the scene
      ctx.setLineDash([18, 14]); ctx.strokeStyle = 'rgba(255,199,44,0.7)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(gx + 70, ly); ctx.lineTo(W - 40, ly); ctx.stroke(); ctx.setLineDash([]);
      ctx.restore();
    }
    // big question mark: depth unknown
    const qp = spring(t, CU.t1_q - 0.1, 2.4, 0.4);
    if (qp > 0) {
      ctx.save(); ctx.translate(850, 860); ctx.scale(qp, qp); ctx.rotate(Math.sin(t * 3) * 0.06);
      ctx.fillStyle = C.red; ctx.beginPath(); ctx.arc(0, 0, 92, 0, 7); ctx.fill();
      ctx.lineWidth = 8; ctx.strokeStyle = '#fff'; ctx.stroke();
      text('?', 0, 58, { size: 170, fam: DISPLAY });
      ctx.restore();
      text('TAK TAHU DALAM?', 850, 1000, { size: 34, weight: 900, color: C.white, stroke: 8, alpha: clamp(qp), ls: 1 });
    }
    headline(t, s.start + 0.1, [{ t: 'JANGAN REDAH AIR!', c: C.white }], { chip: 'TIP 1', y: 300, size: 132 });
    infoCard(t, s.start + 0.9, 'Elakkan laluan yang tidak diketahui kedalamannya.', { y: 1100 });
  };

  scenes.tip2 = (t) => {
    const s = SC.tip2;
    const fl = E.inout(P(t, s.start, 1.0));
    const drift = Math.sin(t * 1.6) * 18 * fl + E.inout(P(t, s.start, 4)) * 40;
    drawRoad(t, { water: 0.26, flow: fl, push: 1.05, carX: 540 + drift, carY: 1070, carW: 740, tilt: Math.sin(t * 1.9) * 0.025 * fl, rain: 0.9 });
    topShade(0.88, 780); bottomShade(0.6, 1150);
    // current arrows
    const ap = P(t, CU.t2_current - 0.3, 0.4);
    if (ap > 0) {
      ctx.save(); ctx.globalAlpha *= ap;
      for (let row = 0; row < 2; row++) for (let k = 0; k < 6; k++) {
        const x = frac(k / 6 + t * 0.55 + row * 0.08) * (W + 200) - 100, y = 1040 + row * 54;
        const a = Math.sin(Math.PI * frac(k / 6 + t * 0.55 + row * 0.08));
        ctx.fillStyle = `rgba(255,199,44,${0.85 * a})`;
        ctx.beginPath(); ctx.moveTo(x, y - 18); ctx.lineTo(x + 26, y); ctx.lineTo(x, y + 18); ctx.lineTo(x + 10, y); ctx.closePath(); ctx.fill();
      }
      ctx.restore();
      const rp = spring(t, CU.t2_risk - 0.1, 2.6, 0.45);
      if (rp > 0) { ctx.save(); ctx.translate(250, 880); ctx.scale(rp, rp); ctx.rotate(-0.06);
        ctx.fillStyle = C.red; rr(-150, -48, 300, 96, 14); ctx.fill(); text('RISIKO!', 0, 26, { size: 70, fam: DISPLAY, ls: 3 }); ctx.restore(); }
    }
    // alternative route card
    const mp = spring(t, CU.t2_route - 0.15, 2.2, 0.5);
    if (mp > 0) {
      ctx.save(); ctx.translate(790, 870); ctx.scale(mp, mp);
      const w = 420, h = 330;
      ctx.fillStyle = '#f3f1ea'; rr(-w / 2, -h / 2, w, h, 26); ctx.fill();
      ctx.fillStyle = '#dfe5d9'; rr(-w / 2 + 14, -h / 2 + 14, w - 28, h - 28, 18); ctx.fill();
      // blocked straight route with water
      ctx.strokeStyle = '#7c8794'; ctx.lineWidth = 26; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(-150, 110); ctx.lineTo(150, -110); ctx.stroke();
      ctx.fillStyle = 'rgba(80,150,220,0.9)'; ctx.beginPath(); ctx.ellipse(0, 0, 62, 40, -0.63, 0, 7); ctx.fill();
      noSign(0, 0, 44, 1);
      // alt route (draws on)
      const dp = E.out(P(t, CU.t2_route + 0.15, 0.9));
      ctx.save(); ctx.strokeStyle = C.green; ctx.lineWidth = 16; ctx.setLineDash([28, 18]);
      const path = new Path2D('M -150 110 C -170 -60, -60 -120, 150 -110');
      ctx.lineDashOffset = -t * 60;
      ctx.beginPath(); ctx.rect(-w / 2, -h / 2, w * dp, h); ctx.clip(); ctx.stroke(path); ctx.restore();
      ctx.fillStyle = '#222'; ctx.beginPath(); ctx.arc(-150, 110, 16, 0, 7); ctx.fill();
      ctx.fillStyle = C.red; ctx.beginPath(); ctx.arc(150, -110, 18, 0, 7); ctx.fill();
      ctx.fillStyle = C.black; rr(-150, h / 2 - 2, 300, 62, 12); ctx.fill();
      text('CARI JALAN LAIN', 0, h / 2 + 42, { size: 32, weight: 900, color: C.yellow, ls: 2 });
      ctx.restore();
    }
    headline(t, s.start + 0.1, [{ t: 'AWAS ARUS DERAS!', c: C.white }], { chip: 'TIP 2', y: 300, size: 132 });
    infoCard(t, s.start + 1.0, 'Jangan ambil risiko. Cari laluan alternatif.', { y: 1100 });
  };

  scenes.tip3 = (t) => {
    const s = SC.tip3;
    const alarm = t > CU.t3_mati ? 0.5 + 0.5 * Math.sin((t - CU.t3_mati) * 9) : 0;
    // dark engine-bay background with pulsing red
    ctx.fillStyle = '#070708'; ctx.fillRect(0, 0, W, H);
    const bg = ctx.createRadialGradient(540, 900, 50, 540, 900, 900);
    bg.addColorStop(0, `rgba(${120 + 60 * alarm},10,14,1)`); bg.addColorStop(0.6, 'rgba(40,4,6,1)'); bg.addColorStop(1, 'rgba(6,6,8,1)');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    // hazard stripes band
    const band = (y, h) => { ctx.save(); ctx.beginPath(); ctx.rect(0, y, W, h); ctx.clip(); ctx.fillStyle = C.yellow; ctx.fillRect(0, y, W, h);
      ctx.fillStyle = C.black; for (let x = -200 + ((t * 60) % 80); x < W + 200; x += 80) { ctx.beginPath(); ctx.moveTo(x, y + h); ctx.lineTo(x + 40, y + h); ctx.lineTo(x + 40 + h, y); ctx.lineTo(x + h, y); ctx.fill(); } ctx.restore(); };
    band(1196, 22);
    // engine card
    const shake = (t > CU.t3_nostart ? Math.exp(-(t - CU.t3_nostart) * 7) * 16 * Math.sin((t - CU.t3_nostart) * 80) : 0)
      + (t > CU.t3_damage ? Math.exp(-(t - CU.t3_damage) * 7) * 10 * Math.sin((t - CU.t3_damage) * 80) : 0);
    ctx.save(); ctx.translate(shake, 0);
    const cp = E.out5(P(t, s.start + 0.3, 0.5));
    ctx.globalAlpha *= cp;
    ctx.fillStyle = 'rgba(12,12,14,0.92)'; rr(40, 640, W - 80, 520, 30); ctx.fill();
    ctx.lineWidth = 6; ctx.strokeStyle = `rgba(229,36,43,${0.5 + 0.5 * alarm})`; rr(40, 640, W - 80, 520, 30); ctx.stroke();
    // engine pictogram, glowing amber/red as warning light
    const ep = spring(t, CU.t3_engine - 0.2, 2.2, 0.5);
    const ecol = t > CU.t3_mati ? `rgb(255,${Math.round(90 + 70 * (1 - alarm))},40)` : '#e8e8e8';
    if (ep > 0) {
      glowAt(SPR.glowR, 330, 860, 260, 0.6 * alarm);
      ctx.save(); ctx.translate(330, 860); ctx.scale(ep, ep); enginePict(0, 0, 360, ecol, 7.5); ctx.restore();
      // water drops into the intake
      for (let k = 0; k < 7; k++) {
        const ph = frac(k / 7 + t * 0.9), x = 220 + k * 30 + Math.sin(k * 3) * 10, y = 700 + ph * 200;
        ctx.fillStyle = `rgba(95,180,255,${0.9 * Math.sin(Math.PI * ph)})`;
        ctx.beginPath(); ctx.moveTo(x, y - 18); ctx.quadraticCurveTo(x + 11, y, x, y + 8); ctx.quadraticCurveTo(x - 11, y, x, y - 18); ctx.fill();
      }
      text('AIR MASUK ENJIN', 330, 1060, { size: 34, weight: 900, color: C.blue, ls: 2, alpha: clamp(ep) });
    }
    // cracks on damage
    const dp = P(t, CU.t3_damage, 0.35);
    if (dp > 0) {
      ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = 4; ctx.lineJoin = 'round';
      const cr = [[330, 860, 250, 790, 230, 740], [330, 860, 410, 800, 470, 770], [330, 860, 300, 940, 260, 990], [330, 860, 420, 930]];
      for (const c of cr) { ctx.beginPath(); ctx.moveTo(c[0], c[1]); for (let i = 2; i < c.length; i += 2) ctx.lineTo(lerp(c[0], c[i], dp), lerp(c[1], c[i + 1], dp)); ctx.stroke(); }
      ctx.restore();
    }
    // START button with prohibition
    const bp = spring(t, CU.t3_nostart - 0.35, 2.4, 0.45);
    if (bp > 0) {
      ctx.save(); ctx.translate(780, 850); ctx.scale(bp, bp);
      const mg = ctx.createRadialGradient(-30, -40, 10, 0, 0, 150); mg.addColorStop(0, '#5a5e66'); mg.addColorStop(1, '#16181c');
      ctx.fillStyle = mg; ctx.beginPath(); ctx.arc(0, 0, 140, 0, 7); ctx.fill();
      ctx.lineWidth = 10; ctx.strokeStyle = '#9aa0a8'; ctx.stroke();
      ctx.strokeStyle = 'rgba(255,90,60,0.9)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(0, 0, 118, 0, 7); ctx.stroke();
      text('ENGINE', 0, -36, { size: 30, weight: 900, color: '#e9edf2', ls: 3 });
      text('START', 0, 14, { size: 50, weight: 900, color: '#fff', ls: 2 });
      text('STOP', 0, 56, { size: 30, weight: 900, color: '#e9edf2', ls: 3 });
      ctx.restore();
      noSign(780, 850, 170, E.out(P(t, CU.t3_nostart, 0.4)));
    }
    ctx.restore();
    topShade(0.6, 620);
    headline(t, s.start + 0.1, [{ t: 'ENJIN MATI?', c: C.white }, { t: 'JANGAN RESTART!', c: C.white, bg: C.red }], { chip: '!TIP 3 · PALING PENTING', y: 284, size: 118 });
    infoCard(t, CU.t3_damage - 0.1, 'Risiko kerosakan enjin lebih serius.', { y: 1040, col: C.red, h: 104, icon: (x, y) => warnTri(x, y + 4, 62) });
  };

  scenes.tip4 = (t) => {
    const s = SC.tip4;
    const water = lerp(0.3, 0.52, E.inout(P(t, s.start, 6)));
    const lt = (t > s.start + 0.35 && t < s.start + 0.45) ? 1 : (t > s.start + 0.55 && t < s.start + 0.62 ? 0.6 : 0);
    drawRoad(t, { water, push: 1.0, carX: 330, carY: 1060, carW: 600, rain: 1.4, lightning: lt });
    topShade(0.88, 780); bottomShade(0.6, 1150);
    // right panel: three icons in sequence
    const panelP = E.out5(P(t, CU.t4_safe - 0.3, 0.5));
    if (panelP > 0) {
      ctx.save(); ctx.globalAlpha *= panelP; ctx.translate((1 - panelP) * 200, 0);
      const px = 620, py = 640, pw = 420, ph = 420;
      ctx.fillStyle = 'rgba(10,10,12,0.86)'; rr(px, py, pw, ph, 28); ctx.fill();
      ctx.strokeStyle = 'rgba(255,199,44,0.7)'; ctx.lineWidth = 4; rr(px, py, pw, ph, 28); ctx.stroke();
      const cx = px + pw / 2;
      const stage = t < CU.t4_out - 0.1 ? 0 : t < CU.t4_999 - 0.15 ? 1 : 2;
      const st0 = [CU.t4_safe - 0.2, CU.t4_out - 0.1, CU.t4_999 - 0.15][stage];
      const ip = spring(t, st0, 2.6, 0.45);
      ctx.save(); ctx.beginPath(); rr(px, py, pw, ph, 28); ctx.clip();
      if (stage === 0) {
        ctx.save(); ctx.translate(cx, py + 165); ctx.scale(ip, ip); personShield(0, 0, 220, C.black, C.yellow); ctx.restore();
        text('UTAMAKAN', cx, py + 340, { size: 46, fam: DISPLAY, ls: 2, alpha: clamp(ip) });
        text('KESELAMATAN', cx, py + 392, { size: 46, fam: DISPLAY, color: C.yellow, ls: 2, alpha: clamp(ip) });
      } else if (stage === 1) {
        ctx.save(); ctx.translate(cx, py + 160); ctx.scale(ip, ip); exitIcon(0, 0, 200, C.white); ctx.restore();
        text('KELUAR HANYA', cx, py + 340, { size: 46, fam: DISPLAY, ls: 2, alpha: clamp(ip) });
        text('JIKA SELAMAT', cx, py + 392, { size: 46, fam: DISPLAY, color: C.yellow, ls: 2, alpha: clamp(ip) });
      } else {
        const ring = frac((t - st0) * 1.3);
        ctx.strokeStyle = `rgba(229,36,43,${1 - ring})`; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(cx, py + 150, 90 + ring * 90, 0, 7); ctx.stroke();
        ctx.save(); ctx.translate(cx, py + 150); ctx.scale(ip, ip);
        ctx.fillStyle = C.red; ctx.beginPath(); ctx.arc(0, 0, 92, 0, 7); ctx.fill();
        phoneIcon(0, 0, 100, '#fff'); ctx.restore();
        const np = spring(t, st0 + 0.2, 2.4, 0.5);
        ctx.save(); ctx.translate(cx, py + 340); ctx.scale(np, np); text('999', 0, 30, { size: 130, fam: DISPLAY, color: C.white, ls: 6 }); ctx.restore();
        text('TALIAN KECEMASAN', cx, py + 404, { size: 30, weight: 900, color: C.yellow, ls: 3, alpha: clamp(np) });
      }
      ctx.restore();
      ctx.restore();
    }
    headline(t, s.start + 0.1, [{ t: 'NYAWA LEBIH', c: C.white }, { t: 'PENTING!', c: C.yellow }], { chip: 'TIP 4', y: 284, size: 120 });
    infoCard(t, CU.t4_trapped - 0.3, 'Keluar hanya jika selamat. Hubungi 999 jika kecemasan.', { y: 1100 });
  };

  // flat-design tow truck carrying a flood-damaged car (side view, drawn)
  function towTruck(x, y, s, t, moving) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const wheel = (wx, r = 46) => { ctx.save(); ctx.translate(wx, 0); ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
      ctx.fillStyle = '#9aa0a8'; ctx.beginPath(); ctx.arc(0, 0, r * 0.45, 0, 7); ctx.fill();
      ctx.rotate(moving * t * 9); ctx.strokeStyle = '#333'; ctx.lineWidth = 6; for (let k = 0; k < 4; k++) { ctx.rotate(Math.PI / 2); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(r * 0.42, 0); ctx.stroke(); } ctx.restore(); };
    // flatbed
    ctx.fillStyle = '#2b2f36'; rr(-420, -112, 560, 34, 6); ctx.fill();
    ctx.fillStyle = C.yellow; ctx.fillRect(-420, -84, 560, 10);
    ctx.fillStyle = '#1b1e23'; ctx.fillRect(-380, -78, 520, 30);
    // car on the bed (side silhouette, muddy lower body)
    ctx.save(); ctx.translate(-150, -112);
    const body = new Path2D('M -230 0 L -230 -46 Q -226 -66 -196 -72 L -130 -80 L -80 -126 Q -64 -138 -30 -140 L 92 -140 Q 124 -138 142 -122 L 186 -82 L 226 -74 Q 246 -66 246 -44 L 246 0 Z');
    ctx.fillStyle = '#c9ced6'; ctx.fill(body);
    ctx.save(); ctx.clip(body); ctx.fillStyle = 'rgba(110,84,50,0.85)'; ctx.fillRect(-240, -48, 500, 60); ctx.fillStyle = 'rgba(150,120,80,0.9)'; ctx.fillRect(-240, -52, 500, 6); ctx.restore();
    ctx.fillStyle = '#1d2430'; ctx.beginPath(); ctx.moveTo(-66, -122); ctx.lineTo(-22, -130); ctx.lineTo(30, -130); ctx.lineTo(30, -86); ctx.lineTo(-110, -84); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(44, -130); ctx.lineTo(96, -130); ctx.quadraticCurveTo(116, -128, 130, -114); ctx.lineTo(160, -86); ctx.lineTo(44, -86); ctx.closePath(); ctx.fill();
    ctx.fillStyle = C.red; ctx.fillRect(-232, -60, 10, 16);
    for (const wx of [-150, 160]) { ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(wx, 0, 40, 0, 7); ctx.fill(); ctx.fillStyle = '#6d727a'; ctx.beginPath(); ctx.arc(wx, 0, 18, 0, 7); ctx.fill(); }
    ctx.restore();
    // cab
    ctx.fillStyle = C.yellow; rr(140, -250, 230, 210, [26, 50, 8, 8]); ctx.fill();
    ctx.fillStyle = '#1d2430'; rr(232, -228, 112, 82, [10, 34, 6, 6]); ctx.fill();
    ctx.fillStyle = C.black; ctx.fillRect(140, -132, 230, 40);
    ctx.fillStyle = '#2b2f36'; rr(130, -60, 260, 30, 6); ctx.fill();
    // beacon
    const on = Math.floor(t * 4) % 2;
    ctx.fillStyle = on ? '#ff9a1a' : '#a35a00'; rr(180, -272, 80, 22, 8); ctx.fill();
    if (on) glowAt(SPR.glowY, 220, -262, 90, 0.8);
    text('TOWING', 255, -102, { size: 28, weight: 900, color: C.yellow, ls: 3 });
    wheel(-300); wheel(-170); wheel(300);
    ctx.restore();
  }

  scenes.tip5 = (t) => {
    const s = SC.tip5;
    // overcast morning after the flood
    drawRoad(t, { water: 0, push: 1.02, carX: 540, carY: 1060, carW: 760, rain: 0.15, carSpr: SPR.carMud, day: true });
    topShade(0.85, 780); bottomShade(0.6, 1150);
    const towT = CU.t5_tow - 0.2;
    // phase A: muddy car + "don't start" key badge
    if (t < towT + 0.6) {
      const kp = spring(t, CU.t5_nostart - 0.1, 2.4, 0.45);
      if (kp > 0) {
        ctx.save(); ctx.translate(860, 860); ctx.scale(kp, kp);
        ctx.fillStyle = 'rgba(10,10,12,0.9)'; ctx.beginPath(); ctx.arc(0, 0, 120, 0, 7); ctx.fill();
        // key
        ctx.fillStyle = '#e8e8e8'; rr(-58, -40, 70, 80, 22); ctx.fill(); ctx.fillStyle = '#222'; ctx.beginPath(); ctx.arc(-23, -6, 9, 0, 7); ctx.fill();
        ctx.fillStyle = '#e8e8e8'; ctx.fillRect(10, -10, 62, 18); ctx.fillRect(48, 8, 10, 14); ctx.fillRect(62, 8, 10, 10);
        noSign(0, 0, 100, E.out(P(t, CU.t5_nostart, 0.35)));
        ctx.restore();
      }
    }
    // phase B: tow truck drives in across a wipe panel
    const tp = P(t, towT, 1.0);
    if (tp > 0) {
      const pan = E.out5(P(t, towT, 0.35));
      ctx.save(); ctx.beginPath(); ctx.rect(0, 640, W * pan, 520); ctx.clip();
      const pg = ctx.createLinearGradient(0, 640, 0, 1160); pg.addColorStop(0, '#26303d'); pg.addColorStop(1, '#141920');
      ctx.fillStyle = pg; ctx.fillRect(0, 640, W, 520);
      ctx.fillStyle = '#0c0f13'; ctx.fillRect(0, 1060, W, 100);
      for (let k = 0; k < 8; k++) { const x = frac(k / 8 - t * 0.6) * (W + 200) - 100; ctx.fillStyle = 'rgba(255,199,44,0.6)'; ctx.fillRect(x, 1104, 70, 8); }
      const tx = lerp(-700, 600, E.out(tp));
      const moving = 1 - E.out(tp) * 0.85;
      // speed lines
      ctx.save(); ctx.globalAlpha = 0.5 * moving;
      for (let k = 0; k < 6; k++) { ctx.fillStyle = '#fff'; ctx.fillRect(tx - 700 - k * 40, 820 + k * 40, 200 + k * 30, 4); }
      ctx.restore();
      towTruck(tx, 1050, 1.0, t, moving + 0.15);
      ctx.restore();
    }
    // phase C: inspection checklist
    const ck = CU.t5_check - 0.25;
    const cpp = E.out5(P(t, ck, 0.45));
    if (cpp > 0) {
      ctx.save(); ctx.translate(0, (1 - cpp) * 120); ctx.globalAlpha *= clamp(cpp * 2);
      ctx.fillStyle = 'rgba(245,244,238,0.97)'; rr(60, 700, W - 120, 400, 28); ctx.fill();
      ctx.fillStyle = C.black; rr(60, 700, W - 120, 96, [28, 28, 0, 0]); ctx.fill();
      wrenchIcon(130, 748, 64, C.yellow);
      text('PEMERIKSAAN PUSAT SERVIS', 190, 764, { size: 40, fam: DISPLAY, align: 'left', ls: 1.5, color: C.white });
      const items = ['Enjin & minyak', 'Sistem elektrik', 'Brek & tayar', 'Kabin & karpet'];
      items.forEach((it, i) => {
        const col = i % 2, row = Math.floor(i / 2);
        const x = 110 + col * 470, y = 870 + row * 120;
        const ip = P(t, CU.t5_check + 0.15 + i * 0.32, 0.3);
        ctx.fillStyle = '#fff'; ctx.strokeStyle = '#c9c9c9'; ctx.lineWidth = 3; rr(x, y - 40, 72, 72, 14); ctx.fill(); ctx.stroke();
        if (ip > 0) checkMark(x + 36, y - 4, 66, C.green, 11, E.out(ip));
        text(it, x + 96, y + 10, { size: 36, weight: 800, color: C.ink, align: 'left' });
      });
      ctx.restore();
    }
    const swap = CU.t5_tow - 0.25;
    headline(t, s.start + 0.1, [{ t: 'JANGAN TERUS START!', c: C.white }], { chip: 'TIP 5', y: 300, size: 124, out: swap });
    if (t >= swap) headline(t, swap + 0.1, [{ t: 'PANGGIL TOWING!', c: C.yellow }], { chip: 'TIP 5', y: 300, size: 132 });
    infoCard(t, CU.t5_check + 1.2, 'Buat pemeriksaan di pusat servis sebelum menghidupkan kereta.', { y: 1120, h: 104, size: 34 });
  };

  scenes.close = (t) => {
    const s = SC.close;
    ctx.fillStyle = C.black; ctx.fillRect(0, 0, W, H);
    // diagonal light sweep + carbon-like stripes
    ctx.save(); ctx.globalAlpha = 0.07; ctx.strokeStyle = '#fff'; ctx.lineWidth = 2;
    for (let x = -H; x < W; x += 26) { ctx.beginPath(); ctx.moveTo(x, H); ctx.lineTo(x + H * 0.6, 0); ctx.stroke(); }
    ctx.restore();
    const sw = frac((t - s.start) * 0.25);
    const sg = ctx.createLinearGradient(sw * W * 2 - W, 0, sw * W * 2 - W + 500, 400);
    sg.addColorStop(0, 'rgba(255,199,44,0)'); sg.addColorStop(0.5, 'rgba(255,199,44,0.10)'); sg.addColorStop(1, 'rgba(255,199,44,0)');
    ctx.fillStyle = sg; ctx.fillRect(0, 0, W, H);
    glowAt(SPR.glowY, 540, 760, 700, 0.12);

    // quote, word-synced
    const sign = CU.c_bangtaf - 0.15;
    const mv = E.inout(P(t, sign, 0.55)); // quote moves up + shrinks at sign-off
    ctx.save();
    ctx.translate(540, lerp(0, -230, mv)); ctx.scale(lerp(1, 0.66, mv), lerp(1, 0.66, mv)); ctx.translate(-540, 0);
    const Wd = TL.words.filter(w => w.seg === 6);
    const wtime = w => (Wd.find(x => x.w.toLowerCase().startsWith(w)) || { s: s.start }).s;
    text('INGAT,', 540, 520, { size: 52, weight: 900, color: C.yellow, ls: 8, alpha: clamp(P(t, s.start + 0.2, 0.3)) });
    const slam = (str, x, y, t0, size, col, bg) => {
      const p = spring(t, t0 - 0.06, 2.8, 0.5); if (p <= 0) return;
      ctx.save(); ctx.translate(x, y); const k = lerp(1.5, 1, clamp(p)); ctx.scale(k, k); ctx.globalAlpha *= clamp(p * 2.5);
      if (bg) { const w = measure(str, size, DISPLAY) + 48; ctx.fillStyle = bg; rr(-w / 2, -size * 0.92, w, size * 1.12, 12); ctx.fill(); }
      text(str, 0, 0, { size, fam: DISPLAY, color: col, ls: 2, shadow: bg ? 0 : 16 });
      ctx.restore();
    };
    slam('KERETA BOLEH', 540, 680, wtime('kereta'), 130, C.white);
    slam('DIBAIKI,', 540, 820, wtime('dibaiki'), 130, C.white);
    slam('NYAWA TAK BOLEH', 540, 990, wtime('nyawa'), 116, C.yellow);
    slam('DIGANTI.', 540, 1140, wtime('diganti'), 140, C.white, C.red);
    ctx.restore();

    // sign-off: logo, save & share
    const lp = spring(t, CU.c_bangtaf, 2.2, 0.5);
    if (lp > 0) {
      const lh = 250, lw = lh * IMG.logo.width / IMG.logo.height;
      ctx.save(); ctx.translate(540, 790); ctx.scale(lp, lp);
      ctx.save(); rr(-lw / 2, -lh / 2, lw, lh, 26); ctx.clip(); ctx.drawImage(IMG.logo, -lw / 2, -lh / 2, lw, lh); ctx.restore();
      ctx.strokeStyle = C.yellow; ctx.lineWidth = 5; rr(-lw / 2, -lh / 2, lw, lh, 26); ctx.stroke();
      ctx.restore();
      text('BANG TAF EDUCATION', 540, 970, { size: 40, weight: 900, color: C.white, ls: 6, alpha: clamp(lp) });
    }
    const btn = (x, label, t0, icon, fill, ink) => {
      const p = spring(t, t0 - 0.08, 2.8, 0.42); if (p <= 0) return;
      ctx.save(); ctx.translate(x, 1080); ctx.scale(p, p);
      ctx.fillStyle = fill; rr(-200, -52, 400, 104, 52); ctx.fill();
      icon(-118, 0, 62, ink); text(label, 34, 20, { size: 56, fam: DISPLAY, color: ink, ls: 3 });
      ctx.restore();
    };
    btn(300, 'SAVE', CU.c_save, bookmarkIcon, C.yellow, C.black);
    btn(780, 'SHARE', CU.c_share, shareIcon, C.white, C.black);
    const ep = P(t, s.vo1 + 0.2, 0.5);
    if (ep > 0) text('EDUCATE FIRST, SELL LATER.', 540, 1186, { size: 36, weight: 900, color: C.yellow, ls: 4, alpha: ep });
  };

  // ------------------------------------------------------------------ compositor
  const bufA = off(W, H), bufB = off(W, H);
  function renderSceneTo(buf, name, t) {
    const prev = ctx; // every helper draws into the closure variable `ctx`; point it at the buffer
    ctx = buf.getContext('2d');
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, W, H);
    scenes[name](t);
    ctx = prev;
  }

  function frame(t) {
    const k = sceneAt(t);
    const name = ORDER[k];
    const TR = 0.34;
    // whip transition: prev slides out left, next slides in from right, landing on scene start
    const s = TL.scenes[k];
    const inTr = k > 0 && t < s.start + 0.12;
    const nextTr = k < ORDER.length - 1 && t >= TL.scenes[k + 1].start - (TR - 0.12);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    let a = null, b = null, p = 0;
    if (nextTr) { a = name; b = ORDER[k + 1]; p = P(t, TL.scenes[k + 1].start - (TR - 0.12), TR); }
    else if (inTr) { a = ORDER[k - 1]; b = name; p = P(t, s.start - (TR - 0.12), TR); }
    if (a) {
      const e = E.inout(p);
      renderSceneTo(bufA, a, t); renderSceneTo(bufB, b, t);
      ctx.drawImage(bufA, -e * W, 0);
      ctx.drawImage(bufB, (1 - e) * W, 0);
      // speed streaks on the seam
      const seam = (1 - e) * W;
      ctx.save(); ctx.globalAlpha = Math.sin(Math.PI * e) * 0.5; ctx.fillStyle = '#fff';
      const r = mulberry32(k * 31);
      for (let i = 0; i < 18; i++) ctx.fillRect(seam - 300 + r() * 500, r() * H, 200 + r() * 300, 2 + r() * 3);
      ctx.restore();
    } else {
      scenes[name](t);
    }
    // persistent overlays
    const tipIdx = ['tip1', 'tip2', 'tip3', 'tip4', 'tip5'].indexOf(ORDER[sceneAt(t + 0.12)]) + 1;
    const barA = 1 - P(t, CU.c_bangtaf - 0.2, 0.3);
    brandBar(t, tipIdx, barA);
    presenter(t);
    // subtitles: hidden while the closing quote is set as kinetic type
    const subY = t < SC.tip1.start ? 1232 : 1312;
    if (!(t >= SC.close.start && t < CU.c_bangtaf - 0.1)) subtitles(t, t >= CU.c_bangtaf - 0.1 ? 1236 : subY);
    // finish: vignette + grain
    ctx.drawImage(SPR.vig, 0, 0);
    ctx.save(); ctx.globalAlpha = 0.06; ctx.globalCompositeOperation = 'overlay'; ctx.fillStyle = SPR.grain[Math.floor(t * 30) % 4]; ctx.fillRect(0, 0, W, H); ctx.restore();
    // fade in from black for first frames / out at end
    const fo = P(t, TL.T - 0.35, 0.35);
    if (fo > 0) { ctx.fillStyle = `rgba(0,0,0,${fo})`; ctx.fillRect(0, 0, W, H); }
  }

  // ------------------------------------------------------------------ special renders
  function cover() {
    const t = 3.1;
    drawRoad(t, { water: 0.24, push: 1.06, carY: 1090, carW: 860, rain: 1.3, lightning: 0.15 });
    topShade(0.92, 900); bottomShade(0.75, 1150);
    brandBar(t, 0, 1);
    text('APA PERLU BUAT KALAU...', 540, 380, { size: 40, weight: 900, color: C.yellow, ls: 5, shadow: 10 });
    text('KERETA MASUK', 540, 560, { size: 160, fam: DISPLAY, stroke: 12, strokeColor: 'rgba(0,0,0,0.9)', shadow: 24, ls: 2 });
    const bw = measure('BANJIR?', 230, DISPLAY) + 80;
    ctx.save(); ctx.translate(540, 780); ctx.fillStyle = C.red; ctx.transform(1, 0, -0.12, 1, 0, 0); rr(-bw / 2, -205, bw, 235, 16); ctx.fill(); ctx.restore();
    text('BANJIR?', 540, 780, { size: 230, fam: DISPLAY, ls: 3 });
    warnTri(110, 700, 110); warnTri(970, 700, 110);
    ctx.save(); ctx.translate(780, 1270); ctx.rotate(-0.05); ctx.fillStyle = C.yellow; rr(-230, -70, 460, 140, 20); ctx.fill();
    text('5 TIP', 0, -4, { size: 74, fam: DISPLAY, color: C.black, ls: 3 }); text('WAJIB TAHU', 0, 50, { size: 40, weight: 900, color: C.black, ls: 4 }); ctx.restore();
    presenter(t, { pose: 3, x: 290, b: 1900, h: 640 });
    ctx.drawImage(SPR.vig, 0, 0);
  }

  const INFO = {
    1: { scene: 'tip1', t: () => SC.tip1.end - 0.05, title: [{ t: 'JANGAN REDAH BANJIR', c: C.white }], chip: 'TIP 1', sub: 'Elakkan laluan yang tidak diketahui kedalamannya.', pose: 5 },
    2: { scene: 'tip2', t: () => SC.tip2.end - 0.05, title: [{ t: 'AWAS ARUS DERAS', c: C.white }], chip: 'TIP 2', sub: 'Jangan ambil risiko. Cari laluan alternatif.', pose: 10 },
    3: { scene: 'tip3', t: () => SC.tip3.end - 0.3, title: [{ t: 'ENJIN MATI?', c: C.white }, { t: 'JANGAN RESTART!', c: C.white, bg: C.red }], chip: '!TIP 3 · PALING PENTING', sub: 'Risiko kerosakan enjin lebih serius.', pose: 3 },
    4: { scene: 'tip4', t: () => CU.t4_999 + 1.5, title: [{ t: 'UTAMAKAN', c: C.white }, { t: 'KESELAMATAN', c: C.yellow }], chip: 'TIP 4', sub: 'Keluar hanya jika selamat. Hubungi 999 jika kecemasan.', pose: 5 },
    5: { scene: 'tip5', t: () => SC.tip5.end - 0.3, title: [{ t: 'JANGAN TERUS START!', c: C.yellow }], chip: 'TIP 5', sub: 'Buat pemeriksaan di pusat servis sebelum menghidupkan kereta.', pose: 0 },
  };

  // ------------------------------------------------------------------ boot
  let ready = false;
  window.READY = false;
  (async () => {
    await load('car', '../assets/img/car_x50.png');
    await load('logo', '../assets/img/logo_bangtaf.jpg');
    for (let i = 0; i < 12; i++) await load('st' + i, `../assets/img/stickers/sticker_${String(i).padStart(2, '0')}.png`);
    await document.fonts.load('100px Anton'); await document.fonts.load('900 60px InterX'); await document.fonts.load('800 60px InterX'); await document.fonts.load('600 60px InterX');
    await document.fonts.ready;
    buildSprites();
    ready = true; window.READY = true;
    window.seek(Number(Q.get('t') || 0));
  })();

  window.seek = (t) => {
    if (!ready) return false;
    if (Q.get('cover')) { cover(); return true; }
    if (Q.get('info')) {
      const k = Number(Q.get('info')), I = INFO[k], tt = I.t();
      // render scene body without its own headline/card by drawing over a clean scene
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      SUPPRESS = true; scenes[I.scene](tt); SUPPRESS = false;
      brandBar(tt, k, 1);
      text('KERETA BOLEH DIBAIKI,', 540, 1290, { size: 52, fam: DISPLAY, color: C.white, ls: 1.5, shadow: 12 });
      text('NYAWA TAK BOLEH DIGANTI.', 540, 1360, { size: 52, fam: DISPLAY, color: C.yellow, ls: 1.5, shadow: 12 });
      text('SAVE & SHARE  •  BANG TAF EDUCATION', 540, 1408, { size: 26, weight: 900, color: C.white, ls: 3, alpha: 0.85 });
      headline(99, 0, I.title, { chip: I.chip, y: 284, size: 124 });
      infoCard(99, 0, I.sub, { y: 1110, h: 120, col: k === 3 ? C.red : C.yellow, size: 38 });
      presenter(tt, { pose: I.pose, x: 232, b: 1860, h: 440 });
      ctx.drawImage(SPR.vig, 0, 0);
      return true;
    }
    frame(t);
    return true;
  };
})();
