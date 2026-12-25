{
const S = window.SITE, M = window.MODELS, SP = window.SPECS, $ = id => document.getElementById(id);
const rm = n => 'RM' + Math.round(n).toLocaleString('en-MY');
const q = new URLSearchParams(location.search);
const st = { m: M[0], c: M[0].c[0], v: 0, frame: 0 };

const still = () => matchMedia('(prefers-reduced-motion:reduce)').matches;
const move = (el, from, ms) => { // gerakan halus, dimatikan kalau pelanggan pilih kurang gerakan
  if (!still()) el.animate([from, { opacity: 1, transform: 'none' }], { duration: ms, easing: 'cubic-bezier(.16,.8,.24,1)' });
};
const fill = r => r.style.setProperty('--p', (r.value - r.min) / (r.max - r.min) * 100 + '%');

/* ---------- putaran 360 ---------- */
const cache = new Map();      // url -> Image yang sudah siap dimuat
let turning = false;          // pelanggan sudah mula memutar?
const url = i => `assets/360/${st.m.id}/${st.c.n.toLowerCase().replace(/ /g, '-')}/${String(i).padStart(2, '0')}.webp`;
const load = u => new Promise(ok => {
  if (cache.has(u)) return ok();
  const im = new Image();
  im.onload = () => { cache.set(u, im); ok(); };
  im.onerror = ok; im.src = u;
});
const show = () => {
  if (!st.c.f) return;
  const n = st.c.f;           // tunjuk sudut terdekat yang sudah dimuat
  for (let d = 0; d <= n / 2; d++) for (const i of [st.frame + d, st.frame - d]) {
    const u = url((i % n + n) % n);
    if (cache.has(u)) { $('car').src = u; return; }
  }
};
const loadAll = async () => {
  const c = st.c, all = [...Array(c.f).keys()];
  // sudut kasar dulu, kemudian sudut di antaranya
  const order = [...all.filter(i => i % 4 === 0), ...all.filter(i => i % 4 === 2), ...all.filter(i => i % 2)];
  let done = 0;
  for (let k = 0; k < order.length; k += 6) {
    if (st.c !== c) return;
    await Promise.all(order.slice(k, k + 6).map(i => load(url(i))));
    if (st.c !== c) return;
    done += 6; show();
    $('hint').textContent = done < order.length ? `Memuat sudut ${Math.round(done / order.length * 100)}%` : '';
  }
};
const turn = i => {
  const n = st.c.f;
  st.frame = (i % n + n) % n; $('angle').value = st.frame; fill($('angle'));
  if (!turning) { turning = true; loadAll(); }
  show();
};
let drag = null;
$('view').onpointerdown = e => { if (st.c.f) { drag = { x: e.clientX, f: st.frame }; $('view').setPointerCapture(e.pointerId); } };
$('view').onpointermove = e => {
  if (!drag) return;
  const step = Math.max(12, $('view').clientWidth / 36), d = Math.round((e.clientX - drag.x) / step);
  if (d || turning) turn(drag.f - d);
};
$('view').onpointerup = $('view').onpointercancel = () => { drag = null; };
$('angle').oninput = e => turn(+e.target.value);

/* ---------- warna dan model ---------- */
// Kereta lama ditinggalkan sebagai salinan: memandu keluar (tukar model) atau disapu warna baharu (tukar warna).
let ghost = null;
const swap = how => {
  if (ghost) ghost.remove(); ghost = null;
  const car = $('car');
  if (!how || still() || !car.complete || !car.naturalWidth) return;
  const g = ghost = car.cloneNode(), wide = $('view').clientWidth;
  g.removeAttribute('id'); g.alt = ''; g.className = 'ghost'; $('view').append(g);
  car.getAnimations().forEach(a => a.cancel());
  const go = () => {
    if (ghost !== g) return;
    car.style.opacity = '';
    let a;
    if (how === 'warna') a = g.animate([{ clipPath: 'inset(0 0 0 0)' }, { clipPath: 'inset(0 0 0 100%)' }], { duration: 650, easing: 'cubic-bezier(.5,0,.2,1)' });
    else {
      a = g.animate([{ transform: 'none', opacity: 1 }, { transform: `translateX(${-how * wide * .9}px) scale(.94)`, opacity: 0 }], { duration: 520, easing: 'cubic-bezier(.6,0,.9,.5)' });
      car.animate([{ transform: `translateX(${how * wide}px) scale(.94)` }, { transform: 'none' }], { duration: 1050, delay: 160, fill: 'backwards', easing: 'cubic-bezier(.12,.75,.2,1)' });
    }
    a.onfinish = () => { g.remove(); if (ghost === g) ghost = null; };
  };
  if (how !== 'warna') car.style.opacity = 0;
  car.addEventListener('load', go, { once: true });
  setTimeout(() => { car.style.opacity = ''; if (ghost === g && !g.getAnimations().length) { g.remove(); ghost = null; } }, 4000);
};
const photo = m => `assets/${m.id}.webp`;
// Kilauan lampu melintasi badan kereta. Gambar kereta jadi topeng supaya kilauan ikut bentuknya.
let shineT = 0;
const shine = wait => {
  clearTimeout(shineT);
  if (still()) return;
  shineT = setTimeout(() => {
    const car = $('car'), g = $('gleam'), u = `url("${car.src}")`;
    if (!car.naturalWidth || drag) return;
    g.style.aspectRatio = `${car.naturalWidth}/${car.naturalHeight}`; g.style.maskImage = u; g.style.webkitMaskImage = u;
    g.firstElementChild.animate([{ transform: 'translateX(-60%) skewX(-22deg)' }, { transform: 'translateX(420%) skewX(-22deg)' }], { duration: 1300, easing: 'cubic-bezier(.4,0,.3,1)' });
  }, wait);
};
// Lampu siling terpasang satu demi satu bila kereta baru masuk
const lights = () => {
  if (still()) return;
  const k = [{ opacity: .12 }, { opacity: .9, offset: .12 }, { opacity: .25, offset: .2 }, { opacity: 1, offset: .42 }, { opacity: 1 }];
  document.querySelectorAll('.lamp>g').forEach((g, i) => g.animate(k, { duration: 900, delay: 120 + i * 190, fill: 'backwards' }));
};
let countR = 0;
const count = (from, to) => { // angka ansuran berjalan dari harga kereta lama ke kereta baru
  cancelAnimationFrame(countR);
  if (still() || !from || from === to) return;
  const t0 = performance.now(), f = t => {
    const p = Math.min(1, (t - t0) / 800), e = 1 - (1 - p) ** 4;
    $('heroInst').textContent = rm(from + (to - from) * e);
    if (p < 1) countR = requestAnimationFrame(f);
  };
  $('heroInst').textContent = rm(from); countR = requestAnimationFrame(f);
};
const setColour = (c, how) => {
  swap(how);
  st.c = c; turning = false;
  document.documentElement.style.setProperty('--paint', c.hex);
  const car = $('car'), spin = !!c.f;
  $('view').classList.toggle('can', spin); $('view').dataset.id = st.m.id;
  $('spin').hidden = !spin;
  $('hint').textContent = spin ? 'Seret untuk putar kereta' : '';
  car.onerror = () => { // gambar gagal dimuat: guna gambar sendiri
    car.onerror = null; car.src = photo(st.m); $('view').classList.remove('can'); $('spin').hidden = true; $('hint').textContent = '';
    $('cNote').textContent = 'Gambar warna ini tak dapat dimuat. Gambar mungkin menunjukkan warna lain.';
  };
  car.src = spin ? url(st.frame) : c.img || photo(st.m);
  if (spin) load(url(st.frame));
  shine(how === 'warna' ? 700 : how ? 1150 : 700);
  car.alt = `Proton ${st.m.n}` + (spin || c.img ? ` warna ${c.n}` : '');
  $('cName').textContent = c.n;
  $('cNote').textContent = c.only ? `Untuk ${c.only} sahaja, ${rm(st.m.v.find(v => v[0] === c.only)[1])}.` : st.m.shown && st.m.shown !== c.n ? `Gambar menunjukkan warna ${st.m.shown}.` : '';
  if (c.only) st.v = st.m.v.findIndex(v => v[0] === c.only);
  $('var').value = st.v;
  [...$('sw').children].forEach((b, i) => b.setAttribute('aria-pressed', st.m.c[i] === c));
  calc();
};
const setModel = (m, dir) => {
  const same = m === st.m, was = same ? 0 : instOf(pv(st.m.v[0])); dir = dir || Math.sign(M.indexOf(m) - M.indexOf(st.m)) || 0;
  Object.assign(st, { m, v: 0, frame: 0 }); $('angle').value = 0; fill($('angle'));
  $('mName').textContent = m.n; $('mName').classList.toggle('long', m.n.length > 6);
  $('mPrice').textContent = rm(m.v[0][1]); $('mIns').textContent = `Anggaran ${rm(m.v[0][2])} dengan insurans`; $('kPic').src = photo(m);
  $('sw').replaceChildren(...m.c.map(c => {
    const b = document.createElement('button');
    b.type = 'button'; b.style.setProperty('--c', c.hex); b.title = c.n; b.setAttribute('aria-label', c.n); b.onclick = () => { if (c !== st.c) setColour(c, 'warna'); };
    return b;
  }));
  $('var').replaceChildren(...m.v.map((v, i) => new Option(`${v[0]}, ${rm(v[1])}`, i)));
  [...$('strip').children].forEach((b, i) => b.setAttribute('aria-pressed', M[i] === m));
  const on = $('strip').children[M.indexOf(m)];
  $('strip').scrollTo({ left: on.offsetLeft - ($('strip').clientWidth - on.clientWidth) / 2, behavior: same ? 'auto' : 'smooth' });
  if (mode === 'varian') pick(m, 0, m, 1); else if (mode === 'banding') pick(m, 0, other(m), 0);
  setColour(m.c[0], same ? 0 : dir);
  const at = M.indexOf(m), side = (id, d) => { $(id).src = photo(M[(at + d + M.length) % M.length]); if (!same) $(id).animate(still() ? [] : [{ opacity: 0, transform: `translateX(${dir * 45}%)` }, {}], { duration: 900, delay: 250, fill: 'backwards', easing: 'cubic-bezier(.16,.8,.24,1)' }); };
  side('peekL', -1); side('peekR', 1);
  if (!same) { move($('mName'), { opacity: 0, transform: `translateX(${dir * 90}px) skewX(${-dir * 14}deg)` }, 700); lights(); count(was, instOf(pv(m.v[0]))); }
};
$('strip').append(...M.map(m => {
  const b = document.createElement('button'), i = new Image();
  b.type = 'button'; i.src = photo(m); i.alt = ''; b.append(i, m.n); b.onclick = () => { if (m !== st.m) setModel(m); };
  return b;
}));

const step = d => setModel(M[(M.indexOf(st.m) + d + M.length) % M.length], d);
$('prev').onclick = () => step(-1); $('next').onclick = () => step(1);
// kereta jiran di tepi boleh ditekan juga (tekan sahaja, bukan seret)
let downX = 0;
$('view').addEventListener('pointerdown', e => { downX = e.clientX; });
$('view').onclick = e => { const w = $('view').clientWidth; if (Math.abs(e.clientX - downX) < 6) { if (e.clientX < w * .16) step(-1); else if (e.clientX > w * .84) step(1); } };

/* ---------- ansuran ---------- */
const instOf = (price, dep = +$('dep').value, y = +$('yrs').value, r = Math.max(0, +$('rate').value || 0)) => price * (1 - dep / 100) * (1 + r / 100 * y) / (y * 12);
const pv = v => v[$('ins').checked ? 2 : 1];   // harga ikut pilihan insurans
const terms = () => `Deposit ${$('dep').value}%, ${$('yrs').value} tahun, kadar ${Math.max(0, +$('rate').value || 0)}%`;
const monthly = () => {
  const ins = $('ins').checked, p = st.m.v[st.v][ins ? 2 : 1], loan = p * (1 - $('dep').value / 100), y = +$('yrs').value, r = Math.max(0, +$('rate').value || 0);
  return { ins, p, loan, y, r, inst: loan * (1 + r / 100 * y) / (y * 12) };
};
const choice = () => `Proton ${st.m.n} ${st.m.v[st.v][0]}, ${st.c.n}`;
const waLink = t => `https://wa.me/${S.whatsapp}?text=${encodeURIComponent(t)}`;
const calc = () => {
  const k = monthly();
  $('inst').textContent = rm(k.inst); fill($('dep')); fill($('yrs'));
  $('loan').textContent = `Proton ${st.m.n} ${st.m.v[st.v][0]}, ${rm(k.p)} ${k.ins ? 'dengan' : 'tanpa'} insurans. Deposit ${rm(k.p - k.loan)}, pinjaman ${rm(k.loan)}.`;
  $('heroInst').textContent = rm(instOf(pv(st.m.v[0]))); $('heroNote').textContent = `Ansuran: ${terms().toLowerCase()}, ${k.ins ? 'termasuk' : 'tanpa'} insurans.`;
  $('tv-kira').textContent = rm(k.inst); $('ts-kira').textContent = `${st.m.n} ${st.m.v[st.v][0]}`;
  compare(); salary();
  $('depOut').textContent = $('dep').value + '%'; $('yrsOut').textContent = k.y + ' tahun';
  $('picked').textContent = choice();
  document.querySelectorAll('[data-wa]').forEach(a => {
    if (!S.whatsapp) return;
    a.href = waLink(`Salam Bang Taf, saya berminat dengan ${choice()}. Boleh bagi sebut harga?`); a.target = '_blank'; a.rel = 'noopener';
  });
};
$('dep').value = S.depositPct; $('yrs').value = S.years; $('rate').value = S.rate;
['dep', 'yrs', 'rate', 'ins'].forEach(i => { $(i).oninput = calc; });
$('var').onchange = e => {
  st.v = +e.target.value;
  if (st.c.only && st.m.v[st.v][0] !== st.c.only) setColour(st.m.c[0]); else calc();
};

/* ---------- beza varian dan banding kereta ---------- */
let mode = 'kira', A = null, B = null;       // A dan B: { m, v }
const other = m => M[m.id === 'saga' ? 1 : 0];
const full = x => `${x.m.n} ${x.m.v[x.v][0]}`;
const spec = (x, key) => { const s = SP[x.m.id], q = s[key]; return x.v >= (s.n || x.m.v.length) ? undefined : Array.isArray(q) ? q[x.v] : q; };
const say = v => v === 1 ? 'Ada' : v === 0 ? 'Tiada' : v;
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; };
const pick = (m1, v1, m2, v2) => { A = { m: m1, v: v1 }; B = { m: m2, v: v2 }; };
const options = (sel, x, only) => {
  sel.replaceChildren(...(only ? [only] : M).map(m => { const g = only ? document.createDocumentFragment() : Object.assign(el('optgroup'), { label: m.n }); g.append(...m.v.map((v, i) => new Option(only ? v[0] : `${m.n} ${v[0]}`, M.indexOf(m) + ':' + i))); return g; }));
  sel.value = M.indexOf(x.m) + ':' + x.v;
};
const compare = () => {
  const m = st.m, gap = instOf(pv(m.v[m.v.length - 1])) - instOf(pv(m.v[0])), o = other(m), d = instOf(pv(o.v[0])) - instOf(pv(m.v[0]));
  $('tv-varian').textContent = `${m.v.length} varian`; $('ts-varian').textContent = `${m.n}, beza sampai ${rm(gap)} sebulan`;
  $('tv-banding').replaceChildren(...[m, o].map(x => Object.assign(new Image(), { src: photo(x), alt: '' }))); $('ts-banding').textContent = `${m.n} dan ${o.n}, beza ${rm(Math.abs(d))} sebulan`;
  if (mode !== 'varian' && mode !== 'banding') return;
  const one = mode === 'varian' ? m : null, ia = instOf(pv(A.m.v[A.v])), ib = instOf(pv(B.m.v[B.v])), top = Math.max(ia, ib);
  $('vaL').textContent = one ? 'Dari varian' : 'Kereta pertama'; $('vbL').textContent = one ? 'Naik ke' : 'Kereta kedua';
  options($('va'), A, one); options($('vb'), B, one);
  for (const [k, x, i] of [['va', A, ia], ['vb', B, ib]]) { $(k + 'Pic').src = photo(x.m); $(k + 'Pic').hidden = !!one; $(k + 'Inst').textContent = rm(i) + ' sebulan'; $(k + 'Bar').style.width = i / top * 100 + '%'; }
  const diff = Math.round(Math.abs(ib - ia)), cheap = ia <= ib ? A : B, dear = cheap === A ? B : A;
  $('beza').textContent = one ? (diff ? `${ib > ia ? 'Tambah' : 'Kurang'} ${rm(diff)} sebulan. Ini bezanya:` : 'Harga kedua-dua varian sama.') : diff ? `${full(cheap)} lebih jimat ${rm(diff)} sebulan` : 'Ansuran kedua-duanya sama';
  const rows = window.SPEC_ROWS.map(([k, l]) => [l, spec(A, k), spec(B, k)]).filter(r => r[1] !== undefined && r[2] !== undefined);
  const line = ([l, a, b]) => { const r = el('li'); r.append(el('span', l)); const x = el('span', say(a), a === 0 ? 'no' : ''), y = el('span', say(b), b === 0 ? 'no' : 'yes'); r.append(x, y); return r; };
  const head = el('li', undefined, 'hd'); head.append(el('span', 'Spek'), el('span', one ? A.m.v[A.v][0] : full(A)), el('span', one ? B.m.v[B.v][0] : full(B)));
  const dif = rows.filter(r => r[1] !== r[2]), same = rows.filter(r => r[1] === r[2]), box = $('spec'); box.replaceChildren();
  if (dif.length) { const u = el('ul', undefined, 'rows'); u.append(head, ...dif.map(line)); box.append(u); }
  if (same.length) { const d = el('details'), u = el('ul', undefined, 'rows'); d.append(el('summary', `${same.length} spek yang sama`)); u.append(...same.map(([l, a]) => { const r = el('li', undefined, 'eq'); r.append(el('span', l), el('span', say(a), a === 0 ? 'no' : '')); return r; })); d.append(u); box.append(d); }
  $('specNote').textContent = (rows.length ? '' : 'Spek salah satu varian ini tiada dalam brosur rasmi. Tanya Bang Taf untuk butiran penuh. ') + `${terms()}, ${$('ins').checked ? 'dengan' : 'tanpa'} insurans. Spek daripada brosur rasmi dan boleh berubah.`;
};
for (const [k, set] of [['va', x => { A = x; }], ['vb', x => { B = x; }]]) $(k).onchange = e => { const [i, v] = e.target.value.split(':').map(Number); set({ m: M[i], v }); compare(); };

/* ---------- ikut gaji ---------- */
const salary = () => {
  const g = +$('gj').value, c = +$('km').value, max = Math.max(0, Math.min(g * S.maxCar / 100, g * S.maxAll / 100 - c));
  const fit = M.map(m => { let v = -1; m.v.forEach((x, i) => { if (instOf(pv(x)) <= max && (v < 0 || pv(x) > pv(m.v[v]))) v = i; }); return { m, v }; }).filter(x => x.v >= 0);
  $('gjOut').textContent = rm(g); $('kmOut').textContent = rm(c); fill($('gj')); fill($('km'));
  $('tv-gaji').textContent = `${fit.length} model`; $('ts-gaji').textContent = `muat dengan gaji ${rm(g)}`;
  $('gjSum').textContent = fit.length ? `Bajet selesa ${rm(max)} sebulan. ${fit.length} model muat:` : `Bajet selesa ${rm(max)} sebulan. Belum ada model yang muat.`;
  $('fit').replaceChildren(...fit.map(x => {
    const b = el('button'); b.type = 'button'; b.append(Object.assign(new Image(), { src: photo(x.m), alt: '' }), el('strong', x.m.n), el('span', `Sampai ${x.m.v[x.v][0]}`), el('b', `${rm(instOf(pv(x.m.v[x.v])))} sebulan`));
    b.onclick = () => { if (x.m !== st.m) setModel(x.m); st.v = x.v; if (st.m.v[x.v][0] !== st.c.only && st.c.only) setColour(st.m.c[0]); $('var').value = x.v; calc(); tool('kira'); $('alat').scrollIntoView(); };
    return b;
  }));
  $('gjNote').textContent = `Panduan sahaja, bukan syarat bank: ansuran kereta tak lebih ${S.maxCar}% gaji bersih dan semua komitmen tak lebih ${S.maxAll}%. ${terms()}. ${fit.length ? '' : 'Cuba tambah deposit di Kira ansuran, atau tanya Bang Taf tentang pilihan lain.'}`;
};
$('gj').oninput = $('km').oninput = salary;

/* ---------- tab alat ---------- */
const TOOLS = { kira: 'kira', varian: 'banding', gaji: 'gajian', banding: 'banding' };
const tool = t => {
  mode = t;
  if (t === 'varian') pick(st.m, 0, st.m, 1); if (t === 'banding') pick(st.m, 0, other(st.m), 0);
  for (const k in TOOLS) { $('t-' + k).setAttribute('aria-selected', k === t); $('t-' + k).tabIndex = k === t ? 0 : -1; }
  for (const id of new Set(Object.values(TOOLS))) $(id).hidden = id !== TOOLS[t];
  $('banding').setAttribute('aria-labelledby', 't-' + t); compare();
};
const keys = Object.keys(TOOLS);
keys.forEach((k, i) => {
  $('t-' + k).onclick = () => { tool(k); const p = $(TOOLS[k]).getBoundingClientRect(); if (p.top > innerHeight * .55) $(TOOLS[k]).scrollIntoView({ block: 'start' }); };
  $('t-' + k).onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { const n = keys[(i + d + keys.length) % keys.length]; tool(n); $('t-' + n).focus(); } };
});
document.querySelectorAll('[data-tool]').forEach(a => { a.onclick = () => tool(a.dataset.tool); });

/* ---------- lead ---------- */
const uid = () => crypto.randomUUID ? crypto.randomUUID() : [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, '0')).join('');
const phone = v => { let d = v.replace(/\D/g, ''); if (d.startsWith('0')) d = '6' + d; return /^601\d{8,9}$/.test(d) ? d : ''; };
const post = async data => {
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 20000);
  try {
    // text/plain supaya Google Apps Script terima tanpa semakan awal CORS
    const r = await fetch(S.leadEndpoint, { method: 'POST', body: JSON.stringify(data), headers: { 'Content-Type': 'text/plain;charset=utf-8' }, signal: ctl.signal });
    const j = await r.json(); if (!j.ok) throw new Error(j.error || 'gagal');
  } finally { clearTimeout(t); }
};
let lead = null;
const leadText = () => {
  const x = ['gaji', 'kerja', 'trade', 'bila'].map(i => $(i).value && `${{ gaji: 'Gaji', kerja: 'Kerja', trade: 'Trade-in', bila: 'Bila nak' }[i]}: ${$(i).value}`).filter(Boolean);
  return [`Salam Bang Taf, saya ${lead.nama}. Saya nak semak kelayakan.`, `Kereta: ${lead.pilihan}`, `Anggaran: ${lead.ansuran} sebulan`, ...x].join('\n');
};
const refreshWa = () => { if (S.whatsapp && lead) { $('waLead').hidden = false; $('waLead').href = waLink(leadText()); } };
const NOT_READY = 'Borang belum disambungkan, jadi maklumat ini belum dihantar.';

$('f1').onsubmit = async e => {
  e.preventDefault(); $('err').textContent = '';
  const tel = phone($('tel').value);
  if (!tel) { $('err').textContent = 'Semak nombor telefon. Contoh format: 012-3456789.'; $('tel').focus(); return; }
  const k = monthly();
  lead = {
    id: lead ? lead.id : uid(), step: 1, nama: $('nama').value.trim(), telefon: tel, web: $('web').value, setuju: true,
    model: st.m.n, varian: st.m.v[st.v][0], warna: st.c.n, pilihan: choice(), ansuran: rm(k.inst),
    kiraan: `Deposit ${$('dep').value}%, ${k.y} tahun, ${k.r}%, ${k.ins ? 'dengan' : 'tanpa'} insurans`,
    sumber: q.get('utm_source') || (q.get('ttclid') ? 'tiktok' : '') || (document.referrer ? new URL(document.referrer).hostname : 'terus'),
    kempen: [q.get('utm_campaign'), q.get('utm_content')].filter(Boolean).join(' / ')
  };
  if (!S.leadEndpoint && !S.whatsapp) { $('err').textContent = NOT_READY; return; }
  $('send1').disabled = true;
  let saved = false;
  if (S.leadEndpoint) try { await post(lead); saved = true; } catch (x) { /* mesej di bawah */ }
  $('send1').disabled = false;
  if (!saved && !S.whatsapp) { $('err').textContent = 'Tak berjaya dihantar. Semak internet dan cuba lagi.'; return; }
  $('f1').hidden = true; $('f2').hidden = false; $('send2').hidden = !saved;
  $('thanks').textContent = saved ? `Terima kasih, ${lead.nama}. Bang Taf akan WhatsApp kau.` : `${lead.nama}, tekan butang WhatsApp untuk hantar.`;
  refreshWa(); $('thanks').focus();
};
$('f2').oninput = refreshWa;
$('f2').onsubmit = async e => {
  e.preventDefault(); if (!S.leadEndpoint) return;
  $('send2').disabled = true;
  try {
    await post({ id: lead.id, step: 2, gaji: $('gaji').value, kerja: $('kerja').value, trade: $('trade').value, bila: $('bila').value });
    $('send2').hidden = true; document.querySelectorAll('#f2 label, #f2 > p').forEach(x => { x.hidden = true; }); $('done').textContent = 'Jawapan diterima.';
  } catch (x) { $('done').textContent = 'Jawapan tambahan tak berjaya dihantar. Nama dan nombor kau sudah diterima. Cuba lagi.'; }
  $('send2').disabled = false;
};
document.querySelectorAll('[data-go]').forEach(b => { b.onclick = () => $('shots').scrollBy({ left: b.dataset.go * $('shots').firstElementChild.clientWidth * 1.05, behavior: 'smooth' }); });
$('src').textContent = `Spek daripada brosur rasmi Proton dan e.MAS. Harga dan warna daripada proton.com dan emas.proton.com, disemak ${S.priceDate}. Harga, promosi dan stok warna boleh berubah.`;
st.m = M.find(m => m.id === q.get('model')) || M[0];
setModel(st.m); tool('kira'); lights();

/* ---------- tayangan automatik ---------- */
// Kereta bertukar sendiri sampai pelanggan sentuh laman. Berhenti sementara bila bahagian atas tak kelihatan.
let auto = !q.get('model') && !still(), seen = true, wait = 0;
const SHOW = 6500;
const plan = () => {
  clearTimeout(wait);
  const run = auto && seen && !document.hidden;
  $('auto').classList.toggle('off', !auto); $('auto').setAttribute('aria-label', auto ? 'Hentikan tayangan' : 'Mulakan tayangan');
  document.querySelectorAll('#strip .t').forEach(t => t.remove());
  if (!run) return;
  const t = el('i', undefined, 't'); $('strip').children[M.indexOf(st.m)].append(t);
  t.animate([{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { duration: SHOW, fill: 'forwards' });
  wait = setTimeout(() => { const s = M[(M.indexOf(st.m) + 1) % M.length], im = new Image(); im.onload = im.onerror = () => { if (auto && seen && !document.hidden) { step(1); plan(); } }; im.src = s.c[0].f ? `assets/360/${s.id}/${s.c[0].n.toLowerCase().replace(/ /g, '-')}/00.webp` : s.c[0].img || photo(s); }, SHOW);
};
const halt = e => { if (auto && !(e.target.closest && e.target.closest('#auto'))) { auto = false; plan(); } };
$('auto').hidden = still();
$('auto').onclick = () => { auto = !auto; plan(); };
addEventListener('pointerdown', halt, true); addEventListener('keydown', e => { if (e.key !== 'Tab') halt(e); }, true);
document.addEventListener('visibilitychange', plan);
new IntersectionObserver(([e]) => { if (seen !== e.isIntersecting) { seen = e.isIntersecting; plan(); } }, { threshold: .55 }).observe($('view'));
plan();
// menu bawah: tandakan bahagian yang sedang dilihat
const tabs = [...document.querySelectorAll('.bar a')];
const mark = () => {
  const y = innerHeight * .45, id = ['proses', 'semak', 'delivery', 'alat', 'pilih'].find(i => $(i).getBoundingClientRect().top < y) || 'pilih';
  tabs.forEach(a => { const on = a.hash === '#' + id && (id !== 'alat' || (a.dataset.tool === 'varian') === (mode === 'varian')); if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
};
addEventListener('scroll', mark, { passive: true }); addEventListener('click', () => setTimeout(mark, 0)); mark();
}
