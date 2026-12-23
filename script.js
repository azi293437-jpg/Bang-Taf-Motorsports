{
const S = window.SITE, $ = s => document.querySelector(s);
const arches = 'L690 188A65 65 0 0 0 560 188L240 188A65 65 0 0 0 110 188';
const bodies = {
  sedan: { d: `M40 178C34 150 40 122 62 110L150 102C200 68 250 44 330 42L430 42C500 44 545 76 585 104C660 108 730 118 752 140C764 154 764 170 758 186${arches}L52 188Z`,
    w: ['M192 104C232 74 275 57 335 55L366 55L364 104Z', 'M382 55L428 55C480 57 520 80 550 104L380 104Z'], tail: 'M43 126L84 122L80 136L40 142Z' },
  hatch: { d: `M64 178C56 142 62 118 76 98C92 64 112 44 150 40L420 40C490 42 540 76 580 104C655 108 720 118 742 142C752 156 752 172 748 186${arches}L70 188Z`,
    w: ['M116 98C128 70 142 56 170 54L340 53L340 104Z', 'M356 53L418 53C470 56 512 80 546 104L356 104Z'], tail: 'M70 108L98 108L88 138L62 138Z' },
  suv: { d: `M48 180C40 140 46 112 62 90C78 50 96 24 140 20L420 18C490 20 540 60 576 90C660 94 730 106 754 132C764 150 764 168 760 186${arches}L54 188Z`,
    w: ['M100 88C112 54 126 38 158 36L336 34L336 92Z', 'M352 34L418 34C470 38 508 64 540 92L352 92Z'], tail: 'M56 100L100 104L96 116L50 118Z' }
};
const wheel = x => `<g transform="translate(${x} 182)"><circle r="54" fill="#1c1314"/><circle r="37" fill="#d5dcdf"/><circle r="31" fill="#4b4445"/>${
  [0, 72, 144, 216, 288].map(a => `<path d="M-6 0L-4-33H4L6 0Z" fill="#eef2f3" transform="rotate(${a})"/>`).join('')}<circle r="8" fill="#c91f26"/></g>`;
const drawCar = kind => {
  const b = bodies[kind];
  $('#car').innerHTML = `<defs><clipPath id="bd"><path d="${b.d}"/></clipPath>
    <linearGradient id="gl" x2="1" y2="1"><stop stop-color="#7fa9b8"/><stop offset="1" stop-color="#23424e"/></linearGradient></defs>
    <ellipse cx="402" cy="236" rx="385" ry="9" fill="#5f0a10"/>
    <path d="M108 121H692V205H108Z" fill="#1c1314"/>
    <path d="${b.d}" fill="#fff"/>
    <g clip-path="url(#bd)"><path d="M0 150C250 138 520 140 800 152V200H0Z" fill="#cbd8dd"/><path d="M0 176H800V200H0Z" fill="#33292a"/></g>
    ${b.w.map(d => `<path d="${d}" fill="url(#gl)"/>`).join('')}
    <path d="M372 108L370 174M244 122C234 112 226 108 214 106M548 108C552 124 548 136 542 146" fill="none" stroke="#9fb0b6" stroke-width="2.5"/>
    <path d="M318 120h30M500 120h30" stroke="#7d8f96" stroke-width="5" stroke-linecap="round"/>
    <path d="M532 92l24-2q6 12-4 14h-18Z" fill="#fff" stroke="#9fb0b6" stroke-width="2"/>
    <path d="M690 122C715 124 738 130 749 142L712 140Z" fill="#23424e"/><path d="M704 128l34 9" stroke="#fff" stroke-width="4"/>
    <path d="${b.tail}" fill="#e0353c"/>${wheel(175)}${wheel(625)}`;
};
const fill = (sel, names) => names.forEach(n => $(sel).add(new Option(n)));
const pick = name => {
  const m = S.models.find(x => x.name === name);
  if (!m) return;
  drawCar(m.body);
  document.querySelectorAll('[data-model]').forEach(e => e.textContent = name);
  document.querySelectorAll('#models button').forEach(b => b.setAttribute('aria-pressed', b.textContent === name));
  $('#model').value = name;
};
S.models.forEach(m => {
  const b = document.createElement('button');
  b.type = 'button'; b.textContent = m.name; b.onclick = () => pick(m.name);
  $('#models').append(b);
});
fill('#model', [...S.models.map(m => m.name), 'Model lain']);
fill('#kerja', S.services.map(s => s.name));
$('#model').onchange = e => pick(e.target.value);

S.services.forEach(s => {
  const a = document.createElement('article'), h = document.createElement('h3'), p = document.createElement('p'), b = document.createElement('button');
  h.textContent = s.name; p.textContent = s.text;
  b.type = 'button'; b.textContent = 'Tempah ' + s.name.toLowerCase();
  b.onclick = () => { $('#kerja').value = s.name; $('#tempah').scrollIntoView(); $('#nama').focus({ preventScroll: true }); };
  a.append(h, p, b); $('#services').append(a);
});
document.querySelectorAll('[data-info]').forEach(e => {
  const v = S[e.dataset.info];
  e.textContent = v ? (e.dataset.info === 'whatsapp' ? '+' + v : v) : 'Akan dikemas kini';
});
const d = new Date();
$('#tarikh').min = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map(n => String(n).padStart(2, '0')).join('-');

$('#form').onsubmit = e => {
  e.preventDefault();
  const date = $('#tarikh').value.split('-').reverse().join('/');
  const nota = $('#nota').value.trim();
  const text = `Salam Bang Taf Motorsports, saya ${$('#nama').value.trim()}.\nKereta: ${$('#model').value}\nKerja: ${$('#kerja').value}\nTarikh pilihan: ${date}${nota ? '\nCatatan: ' + nota : ''}`;
  const pre = document.createElement('pre'); pre.textContent = text;
  let act;
  if (S.whatsapp) {
    act = document.createElement('a'); act.className = 'btn'; act.textContent = 'Buka WhatsApp';
    act.href = `https://wa.me/${S.whatsapp}?text=${encodeURIComponent(text)}`; act.target = '_blank'; act.rel = 'noopener';
  } else {
    act = document.createElement('p'); act.textContent = 'Nombor WhatsApp bengkel belum diisi, jadi mesej ini belum boleh dihantar.';
  }
  $('#hasil').replaceChildren(pre, act);
};
pick('S70');
}
