// real calculator -> element crops (x4) with positions
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const srv=http.createServer((q,r)=>{const p=path.join(__dirname,path.basename(q.url.split(/[?#]/)[0]));fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':p.endsWith('html')?'text/html':p.endsWith('css')?'text/css':p.endsWith('js')?'text/javascript':'font/woff2'});r.end(d)})}).listen(8133);
const b=await chromium.launch(),c=await b.newContext({viewport:{width:400,height:900},deviceScaleFactor:3,reducedMotion:'reduce',timezoneId:'Asia/Kuala_Lumpur'}),p=await c.newPage();p.setDefaultTimeout(5000);
await p.clock.setFixedTime(new Date('2027-01-04T20:43:00+08:00'));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8133/app.html?design=bersih#sa');await p.evaluate(()=>document.fonts.ready);await p.click('[data-d=bersih]');
const R={};const cut=async(n,sel,k=0)=>{const l=p.locator(sel).nth(k);const r=await l.evaluate(e=>{for(let a=e.parentElement;a;a=a.parentElement){a.dataset.bk=a.getAttribute('style')||'';for(const s of['background','border-color','box-shadow'])a.style.setProperty(s,s=='box-shadow'?'none':'transparent','important')}
 e.dataset.sh=e.style.boxShadow;const c=getComputedStyle(e),o=e.getBoundingClientRect();return{x:o.x,y:o.y+scrollY,w:o.width,h:o.height,r:parseFloat(c.borderRadius)||0}});
 await l.screenshot({path:`a/${n}.png`,omitBackground:true});await l.evaluate(e=>{for(let a=e.parentElement;a;a=a.parentElement)a.setAttribute('style',a.dataset.bk)});R[n]=r};
const rect=async(n,sel,k=0)=>{R[n]=await p.locator(sel).nth(k).evaluate(e=>{const o=e.getBoundingClientRect(),c=getComputedStyle(e);return{x:o.x,y:o.y+scrollY,w:o.width,h:o.height,fit:c.objectFit}})};await p.fill('#net','3000');await p.fill('#com','500');
await p.screenshot({path:'a/page1.png',fullPage:true});
await cut('step','.step');console.log(await p.evaluate(()=>[...document.querySelectorAll('#out .mgrid>*')].slice(0,8).map(e=>e.innerText.replace(/\n/g,' | '))));
await rect('it0img','#out .mgrid>* img',0);for(let k=0;k<8;k++)await cut('it'+k,'#out .mgrid>*',k);
await p.click('[data-mode="2"]');await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:'a/page2.png',fullPage:true});
R.page={w:400,h:await p.evaluate(()=>document.documentElement.scrollHeight)};
await cut('top','.top');await cut('promo','.promo');await cut('tabs','.tabs');await cut('car','#cars>*');await rect('carimg','#cars img');fs.writeFileSync('a/saga.webp',Buffer.from((await p.evaluate(()=>document.querySelector('#cars img').src)).split(',')[1],'base64'));await cut('dep','#depChips');await cut('d10','#depChips [aria-pressed=true]');await cut('yrs','#yrsChips');await cut('y9','#yrsChips [aria-pressed=true]');await cut('res','#out .res');await cut('pdfBtn','#pdfBtn');
await p.click('#pdfBtn');await p.fill('#qName','Pelanggan contoh');await p.click('#qGo');await p.waitForSelector('#qShare',{state:'visible'});await p.waitForTimeout(500);
fs.writeFileSync('a/pdf.png',Buffer.from((await p.evaluate(()=>{const i=document.querySelector('#qd img'),c=document.querySelector('#qd canvas');if(!i)return c.toDataURL('image/png');const k=document.createElement('canvas');k.width=i.naturalWidth;k.height=i.naturalHeight;k.getContext('2d').drawImage(i,0,0);return k.toDataURL('image/png')})).split(',')[1],'base64'));await p.evaluate(()=>document.querySelector('#qd').close());
await p.click('[data-mode="4"]');await p.evaluate(()=>scrollTo(0,0));console.log(await p.evaluate(()=>document.querySelector('#out .vs').outerHTML.replace(/data:[^"]+/g,'D').slice(0,900)));
await cut('vs','#out .vs');await cut('colA','#out .two>div',0);await cut('colB','#out .two>div',1);await cut('vsb','#out .vsb');await rect('vsA','#out .two>div img',0);
for(const d of['raya','sport']){await p.goto('about:blank');await p.goto(`http://localhost:8133/app.html?design=${d}#sa`);await p.click(`[data-d=${d}]`);await p.click('[data-mode="2"]');await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(200);await p.screenshot({path:`a/${d}.png`,clip:{x:0,y:0,width:400,height:1000},fullPage:true})}
fs.writeFileSync('a/rects.json',JSON.stringify(R));console.log(JSON.stringify(R));await b.close();srv.close()})()
