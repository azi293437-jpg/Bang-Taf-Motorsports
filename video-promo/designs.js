/* Pilihan design untuk Kalkulator Proton. Letak sebelum </body>. Tak ubah kiraan. */
(()=>{
const D=[['raya','Raya Emas','#13204a','#e6b84a'],['bersih','Putih Bersih','#ffffff','#1d4ed8'],['sport','Sport Merah','#141416','#e0261f']];
const css=`
.dpick{display:flex;align-items:center;gap:8px;margin-top:12px}
.dpick>span{font-size:12.5px;font-weight:700;color:var(--mute);line-height:1.15;flex:none}
.dpick button{flex:1;display:flex;align-items:center;justify-content:center;gap:6px;min-height:44px;padding:4px 5px;border:1.5px solid var(--line);border-radius:12px;background:var(--panel);font-weight:600;font-size:12px;line-height:1.1;text-align:left;cursor:pointer}
.dpick button[aria-pressed=true]{border-color:var(--gold);box-shadow:0 0 0 1.5px var(--gold)}
.dpick i{width:18px;height:18px;border-radius:50%;flex:none;border:1px solid #8888}
.promo .alt{display:none}
body:not([data-design=raya]) :is(.lamp,.ktp,.masjid,.sky,.promo .k,.promo .l1,.promo .l2,.pill,.promo::before){display:none!important}
body:not([data-design=raya]) .sg::before,body:not([data-design=raya]) .sg::after{display:none}
body:not([data-design=raya]) :is(.res,.rcpt,.vs,.card).sg{padding-top:16px;padding-bottom:16px}
body[data-design=bersih] .alt.b,body[data-design=sport] .alt.s{display:block}
/* Putih Bersih */
body[data-design=bersih]{--bg:#f3f6fb;--panel:#fff;--panel2:#f1f5fc;--line:#d3dcec;--ink:#14203a;--mute:#56637f;--gold:#1d4ed8;--gold2:#2456dc;--goldink:#fff;--ok:#0f7a45;background:#f3f6fb}
body[data-design=bersih] :is(.card,.vs,.testi,.cta,.tabs){box-shadow:0 6px 20px #1b2f6414;border-width:1px;border-color:#e0e7f3}
body[data-design=bersih] .cta{background:#fff}
body[data-design=bersih] :is(.field,select,.menu,.db input:not([type=checkbox])){background:#fff}
body[data-design=bersih] :is(.chip,.vchips button)[aria-pressed=true]{background:#1d4ed8;border-color:#1d4ed8}
body[data-design=bersih] :is(.tabs button[aria-selected=true],.vchips button[aria-pressed=true]) small{color:#dbe6ff}
body[data-design=bersih] .chip{border-radius:99px}
body[data-design=bersih] .tabs{border-radius:99px}body[data-design=bersih] .tabs button{border-radius:99px}
body[data-design=bersih] .promo{border:0;border-radius:22px;text-align:left;padding:20px;background:linear-gradient(115deg,#1d4ed8,#4b7bff);color:#fff}
body[data-design=bersih] .res{background:#fff;color:#14203a;border:1px solid #e0e7f3;border-left:7px solid #1d4ed8;box-shadow:0 6px 20px #1b2f6414}
body[data-design=bersih] .res>.v{color:#1d4ed8}
body[data-design=bersih] .mc.ok .bd,body[data-design=bersih] .tag.y{background:#d9f5e5;color:#0b5f35}
body[data-design=bersih] .mc.no .bd,body[data-design=bersih] .tag.n{background:#fde3df;color:#8f2318}
body[data-design=bersih] .car .pic img,body[data-design=bersih] .mc img{filter:drop-shadow(0 6px 6px #0003)}
/* Sport Merah */
body[data-design=sport]{--bg:#0d0d0f;--panel:#17171a;--panel2:#212126;--line:#3d3d45;--ink:#fff;--mute:#b9b9c2;--gold:#ff5a4d;--gold2:#ff7a6e;--goldink:#fff;background:repeating-linear-gradient(135deg,#0d0d0f 0 10px,#121215 10px 20px)}
body[data-design=sport] :is(.card,.vs,.testi,.cta,.tabs,.tabs button,.chip,.seg,.field,select,.car,.mc,.res,.vchips button,.vs .two>div,.diff div,.btn,.ftabs button,.dpick button,.step>button,.promo,.top img.me){border-radius:4px}
body[data-design=sport] :is(.card,.vs){border:0;border-top:4px solid #e0261f}
body[data-design=sport] .cta{background:var(--panel)}
body[data-design=sport] :is(.field,select,.menu,.db input:not([type=checkbox])){background:#0d0d0f}
body[data-design=sport] :is(.tabs button[aria-selected=true],.chip[aria-pressed=true],.vchips button[aria-pressed=true],.seg button[aria-pressed=true],.btn.pri,.vs .vsb){background:#d31d17;border-color:#d31d17}
body[data-design=sport] :is(.tabs button[aria-selected=true],.vchips button[aria-pressed=true]) small{color:#ffdedb}
body[data-design=sport] :is(.top h1,.big-h,.car .nm,.vs h3){font-style:italic;text-transform:uppercase}
body[data-design=sport] .promo{border:0;text-align:left;padding:20px;color:#fff;background:linear-gradient(112deg,#d31d17 0 72%,#fff 72% 74%,#26262b 74%)}
body[data-design=sport] .res{background:linear-gradient(112deg,#b81611,#e0261f)}
body[data-design=sport] .mir .on{background:#e0261f33}
.alt small{display:block;font-size:12.5px;font-weight:600;opacity:.95}.alt b{display:block;font-size:25px;font-weight:800;line-height:1.12}
.alt.s b{font-style:italic;text-transform:uppercase}`;
const st=document.createElement('style');st.textContent=css;document.head.append(st);
document.querySelector('.promo').insertAdjacentHTML('beforeend','<div class="alt b"><small>Kira dulu, baru pilih</small><b>Proton yang ikut<br>bajet anda</b></div><div class="alt s"><small>Kira ansuran terus</small><b>Pilih Proton<br>anda</b></div>');
document.querySelector('.top').insertAdjacentHTML('afterend','<div class="dpick" role="group" aria-label="Pilih design"><span>Pilih<br>design</span>'+D.map(d=>`<button type="button" data-d="${d[0]}"><i style="background:linear-gradient(135deg,${d[2]} 50%,${d[3]} 50%)"></i>${d[1]}</button>`).join('')+'</div>');
const set=(k,save)=>{if(!D.some(d=>d[0]==k))k='raya';document.body.dataset.design=k;document.querySelectorAll('.dpick button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.d==k));if(save)try{localStorage.setItem('kalk-design',k)}catch{}};
document.querySelector('.dpick').onclick=e=>{const b=e.target.closest('button');if(b)set(b.dataset.d,1)};
let k=new URLSearchParams(location.search).get('design');try{k??=localStorage.getItem('kalk-design')}catch{}
set(k||'raya');
})();
