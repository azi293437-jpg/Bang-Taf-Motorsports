# mkbrands.py: npm i car-brand-logos (MIT) -> brands.js. Logos stay trademarks of their owners, so brands.js is not committed.
import base64,json,sys
P=sys.argv[1]+'/';B=[('Toyota','toyota-logo.svg'),('Honda','honda-logo.png'),('Chery','chery-logo.png'),('Jaecoo','jaecoo-logo.svg'),('Perodua','perodua-logo.png'),('Mazda','mazda-logo.svg'),('BYD','byd-logo.svg'),('Nissan','nissan-logo.svg')]
D=[[n,'data:image/'+('svg+xml' if f.endswith('svg') else 'png')+';base64,'+base64.b64encode(open(P+f,'rb').read()).decode()] for n,f in B]
open('brands.js','w').write('const BRANDS='+json.dumps(D)+""";
document.head.insertAdjacentHTML('beforeend',`<style>#br{position:absolute;left:90px;right:90px;top:450px;display:grid;grid-template-columns:1fr 1fr;gap:26px}#br div{background:#fff;border-radius:30px;height:228px;display:grid;place-items:center;align-content:center;gap:12px;box-shadow:0 18px 44px #0005;color:#14203a;font-weight:700;font-size:29px}#br img{width:260px;height:118px;object-fit:contain}</style>`);
document.getElementById('dis').insertAdjacentHTML('beforebegin','<div id="br" hidden>'+BRANDS.map(b=>`<div><img src="${b[1]}">${b[0]}</div>`).join('')+'</div>');
const BR_DIS='Logo milik pemilik jenama masing-masing. Kalkulator ini bukan produk rasmi mana-mana jenama.';
const BR_AT=n=>n<4?1.7+n*.55:3.9+(n-4)*.18;
function drawBrands(on,u){const e=document.getElementById('br');e.hidden=!on;if(on)[...e.children].forEach((c,n)=>{const w=BR_AT(n),z=pop((u-w)/.35);c.style.opacity=cl((u-w)/.12);c.style.transform=`scale(${.6+.4*z})`})}
""")
