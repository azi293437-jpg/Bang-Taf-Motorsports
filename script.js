{
const S = window.SITE, M = window.MODELS, $ = id => document.getElementById(id);
const rm = n => 'RM' + Math.round(n).toLocaleString('en-MY');
const q = new URLSearchParams(location.search);
const st = { m: M[0], c: M[0].c[0], v: 0, frame: 0 };

const move = (el, from, ms) => { // gerakan halus, dimatikan kalau pelanggan pilih kurang gerakan
  if (!matchMedia('(prefers-reduced-motion:reduce)').matches) el.animate([from, { opacity: 1, transform: 'none' }], { duration: ms, easing: 'cubic-bezier(.2,.7,.2,1)' });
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
const photo = m => `assets/${m.id}.webp`;
const setColour = c => {
  st.c = c; turning = false;
  document.documentElement.style.setProperty('--paint', c.hex);
  const car = $('car'), spin = !!c.f;
  $('view').classList.toggle('can', spin);
  $('spin').hidden = !spin;
  $('hint').textContent = spin ? 'Seret untuk putar kereta' : '';
  car.onerror = () => { // gambar gagal dimuat: guna gambar sendiri
    car.onerror = null; car.src = photo(st.m); $('view').classList.remove('can'); $('spin').hidden = true; $('hint').textContent = '';
    $('cNote').textContent = 'Gambar warna ini tak dapat dimuat. Gambar mungkin menunjukkan warna lain.';
  };
  car.src = spin ? url(st.frame) : c.img || photo(st.m);
  if (spin) load(url(st.frame));
  car.alt = `Proton ${st.m.n}` + (spin || c.img ? ` warna ${c.n}` : '');
  $('cName').textContent = c.n;
  $('cNote').textContent = c.only ? `Untuk ${c.only} sahaja, ${rm(st.m.v.find(v => v[0] === c.only)[1])}.` : st.m.shown && st.m.shown !== c.n ? `Gambar menunjukkan warna ${st.m.shown}.` : '';
  if (c.only) st.v = st.m.v.findIndex(v => v[0] === c.only);
  $('var').value = st.v;
  [...$('sw').children].forEach((b, i) => b.setAttribute('aria-pressed', st.m.c[i] === c));
  calc();
};
const setModel = m => {
  Object.assign(st, { m, v: 0, frame: 0 }); $('angle').value = 0; fill($('angle'));
  $('mName').textContent = m.n; $('mName').classList.toggle('long', m.n.length > 6);
  $('mPrice').textContent = rm(m.v[0][1]); $('mIns').textContent = `Anggaran ${rm(m.v[0][2])} dengan insurans`;
  $('sw').replaceChildren(...m.c.map(c => {
    const b = document.createElement('button');
    b.type = 'button'; b.style.setProperty('--c', c.hex); b.title = c.n; b.setAttribute('aria-label', c.n); b.onclick = () => { setColour(c); move($('car'), { opacity: .2 }, 450); };
    return b;
  }));
  $('var').replaceChildren(...m.v.map((v, i) => new Option(`${v[0]}, ${rm(v[1])}`, i)));
  [...$('strip').children].forEach((b, i) => b.setAttribute('aria-pressed', M[i] === m));
  const on = $('strip').children[M.indexOf(m)];
  $('strip').scrollLeft = on.offsetLeft - ($('strip').clientWidth - on.clientWidth) / 2;
  setColour(m.c[0]);
  move($('mName'), { opacity: 0, transform: 'translateY(30px)' }, 800); move($('car'), { opacity: 0, transform: 'translateX(70px)' }, 900);
};
$('strip').append(...M.map(m => {
  const b = document.createElement('button'), i = new Image();
  b.type = 'button'; i.src = photo(m); i.alt = ''; b.append(i, m.n); b.onclick = () => setModel(m);
  return b;
}));

/* ---------- ansuran ---------- */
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
document.querySelectorAll('[data-go]').forEach(b => { b.onclick = () => $('shots').scrollBy({ left: b.dataset.go * 356, behavior: 'smooth' }); });
$('src').textContent = `Harga dan warna daripada proton.com dan emas.proton.com, disemak ${S.priceDate}. Harga, promosi dan stok warna boleh berubah.`;
setModel(M.find(m => m.id === q.get('model')) || M[0]);
}
