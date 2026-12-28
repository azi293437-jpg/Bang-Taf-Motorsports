const W=1080,H=1920,DY=1330,C=document.getElementById('c'),g=C.getContext('2d');
const COL={red:'#D7141A',gold:'#F7C515',cream:'#F4EBD6',navy:'#13214B',black:'#0B0D12',white:'#fff',green:'#12924A'};
const INK={red:'#fff',gold:'#0B0D12',cream:'#0B0D12',navy:'#fff'}, ACC={red:'#FFE04A',gold:'#D7141A',cream:'#D7141A',navy:'#F7C515'};
const IMG={}; const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,p)=>a+(b-a)*p, ez=p=>1-Math.pow(1-clamp(p),3);
const pop=t=>t<=0?0:1-Math.exp(-10*t)*Math.cos(15*t);            // spring masuk
const slam=t=>t<=0?0:1+.7*Math.exp(-16*t)*Math.cos(12*t);         // hentak: besar -> tepat
function txt(s,x,y,size,o={}){const f=o.font||'Anton';g.save();g.translate(x,y);if(o.rot)g.rotate(o.rot);const k=o.k??1;if(k<=0){g.restore();return 0}g.scale(k,k);
 g.font=`${f=='PJS'?'800 ':''}${size}px ${f}`;let w=g.measureText(s).width;if(o.max&&w>o.max){size*=o.max/w;g.font=`${f=='PJS'?'800 ':''}${size}px ${f}`;w=g.measureText(s).width}
 g.textAlign=o.align||'center';g.textBaseline='alphabetic';if(o.stroke){g.lineJoin='round';g.lineWidth=o.sw||14;g.strokeStyle=o.stroke;g.strokeText(s,0,0)}g.fillStyle=o.fill||'#fff';g.fillText(s,0,0);g.restore();return w}
function box(x,y,w,h,fill,o={}){g.save();g.translate(x+w/2,y+h/2);g.rotate(o.rot||0);const k=o.k??1;if(k<=0){g.restore();return}g.scale(k,k);
 const r=o.r??18;if(o.shadow!==0){g.fillStyle='rgba(0,0,0,.35)';g.beginPath();g.roundRect(-w/2+12,-h/2+14,w,h,r);g.fill()}
 g.fillStyle=fill;g.beginPath();g.roundRect(-w/2,-h/2,w,h,r);g.fill();if(o.line){g.lineWidth=o.lw||8;g.strokeStyle=o.line;g.stroke()}g.translate(-w/2,-h/2);o.in&&o.in(w,h);g.restore()}
function img(n,cx,by,w,o={}){const i=IMG[n],h=w*i.height/i.width;g.save();g.translate(cx,by);g.rotate(o.rot||0);const k=o.k??1;g.scale(k*(o.flip?-1:1),k*(o.sy||1));if(o.a!=null)g.globalAlpha=o.a;g.drawImage(i,-w/2,-h,w,h);g.restore();return h}
function stamp(s,x,y,size,t,col,rot=-.12){if(t<=0)return;const k=slam(t);g.save();g.translate(x,y);g.rotate(rot);g.scale(k,k);g.font=size+'px Anton';const w=g.measureText(s).width+60;g.fillStyle=col;g.strokeStyle='#fff';g.lineWidth=10;g.beginPath();g.roundRect(-w/2,-size*.72,w,size*1.44,14);g.fill();g.stroke();g.textAlign='center';g.fillStyle='#fff';g.fillText(s,0,size*.41);g.restore()}
function car(x,y,s,col,t){g.save();g.translate(x,y);g.scale(s,s);g.fillStyle='rgba(0,0,0,.3)';g.beginPath();g.ellipse(400,214,390,14,0,0,7);g.fill();
 g.fillStyle=col;g.beginPath();g.moveTo(14,168);g.bezierCurveTo(12,140,40,126,96,116);g.bezierCurveTo(160,104,220,98,262,88);g.bezierCurveTo(310,50,370,26,440,26);g.bezierCurveTo(530,26,600,52,668,82);g.lineTo(752,84);g.bezierCurveTo(782,92,790,112,784,140);g.lineTo(778,172);g.quadraticCurveTo(774,184,756,184);g.lineTo(44,184);g.quadraticCurveTo(16,184,14,168);g.fill();
 g.fillStyle='#0B0D12';g.fillRect(690,56,78,10);g.fillRect(716,62,10,26); g.beginPath();g.moveTo(286,90);g.bezierCurveTo(330,56,380,42,432,42);g.lineTo(440,90);g.closePath();g.fill();g.beginPath();g.moveTo(452,42);g.bezierCurveTo(520,44,570,60,618,84);g.lineTo(458,90);g.closePath();g.fill();
 g.beginPath();g.moveTo(520,118);g.lineTo(612,104);g.lineTo(600,150);g.lineTo(540,150);g.closePath();g.fill();g.fillStyle='#fff';g.beginPath();g.moveTo(40,136);g.lineTo(118,116);g.lineTo(104,136);g.closePath();g.fill();g.fillStyle='#FFE04A';g.fillRect(760,104,24,12);
 g.strokeStyle='rgba(0,0,0,.35)';g.lineWidth=4;g.beginPath();g.moveTo(284,96);g.lineTo(300,166);g.lineTo(500,166);g.stroke();
 for(const wx of[160,650]){g.fillStyle='#0B0D12';g.beginPath();g.arc(wx,164,58,0,7);g.fill();g.fillStyle='#cfd3da';g.beginPath();g.arc(wx,164,37,0,7);g.fill();g.strokeStyle='#0B0D12';g.lineWidth=8;for(let i=0;i<5;i++){const a=i*1.2566-t*9;g.beginPath();g.moveTo(wx,164);g.lineTo(wx+37*Math.cos(a),164+37*Math.sin(a));g.stroke()}g.fillStyle='#D7141A';g.beginPath();g.arc(wx,164,9,0,7);g.fill()}g.restore()}
function s70(cx,by,w,ang,o){const n=((Math.round(ang)%24)+24)%24;img('s70_'+String(n).padStart(2,'0'),cx,by,w,o)}
function cal(x,y,s,day,mon,t,o={}){box(x,y,s,s*1.08,'#fff',{k:pop(t),rot:-.05,in:(w,h)=>{g.fillStyle=o.col||COL.red;g.beginPath();g.roundRect(0,0,w,h*.27,[18,18,0,0]);g.fill();txt(mon,w/2,h*.215,h*.19,{max:w*.86});txt(day,w/2,h*.88,h*.64,{fill:'#0B0D12',max:w*.82});g.fillStyle='#0B0D12';for(const q of[.25,.75]){g.beginPath();g.roundRect(w*q-9,-22,18,48,9);g.fill()}}})}
function phone(x,y,w,t,scr,o={}){const h=w*1.75;box(x,y,w,h,'#0B0D12',{r:44,k:pop(t),rot:(o.rot||0)+(o.shake?Math.sin(t*60)*.03*Math.exp(-((t%1.1))*3):0),in:(w,h)=>{g.fillStyle=o.bg||'#fff';g.beginPath();g.roundRect(14,14,w-28,h-28,32);g.fill();scr(w,h)}})}
function tick(x,y,s,ok=true){g.save();g.translate(x,y);g.fillStyle=ok?COL.green:COL.red;g.beginPath();g.arc(0,0,s,0,7);g.fill();g.strokeStyle='#fff';g.lineWidth=s*.26;g.lineCap=g.lineJoin='round';g.beginPath();if(ok){g.moveTo(-s*.42,s*.04);g.lineTo(-s*.1,s*.36);g.lineTo(s*.46,-s*.32)}else{g.moveTo(-s*.36,-s*.36);g.lineTo(s*.36,s*.36);g.moveTo(s*.36,-s*.36);g.lineTo(-s*.36,s*.36)}g.stroke();g.restore()}
function arrow(x,y,len,ang,col,th=34){g.save();g.translate(x,y);g.rotate(ang);g.fillStyle=col;g.beginPath();g.moveTo(0,-th/2);g.lineTo(len-th*1.3,-th/2);g.lineTo(len-th*1.3,-th*1.3);g.lineTo(len,0);g.lineTo(len-th*1.3,th*1.3);g.lineTo(len-th*1.3,th/2);g.lineTo(0,th/2);g.fill();g.restore()}
const fmt=n=>Math.round(n).toLocaleString('en-US');
/* ---------- enjin ---------- */
let E;
let F={};const OC=document.createElement('canvas');
// foto sebenar di belakang stiker: ph=[[id, mula pada kapsyen ke-, y atas, fokus x, fokus y, zum]]
function foto(s,lt){let cur=null;for(const p of s.ph||[]){const[id,c,y0,fx=.5,fy=.5,z=1]=p,t=lt-(c?s.T[c]:-9);if(t<=0)continue;const nx=(s.ph||[])[s.ph.indexOf(p)+1];if(nx&&lt-s.T[nx[1]]>.22)continue;cur=id;const im=IMG['f'+id],h=DY+60-y0,k=Math.max(W/im.width,h/im.height)*z*(1.02+.012*Math.min(lt,6)),w=im.width*k,hh=im.height*k;const o=OC.getContext('2d');OC.width=W;OC.height=h;o.drawImage(im,(W-w)*fx,(h-hh)*fy,w,hh);o.globalCompositeOperation='destination-in';const G=o.createLinearGradient(0,0,0,250);G.addColorStop(0,'rgba(0,0,0,0)');G.addColorStop(.35,'rgba(0,0,0,.25)');G.addColorStop(1,'#000');o.fillStyle=G;o.fillRect(0,0,W,h);g.save();g.globalAlpha=clamp(t/.22);g.drawImage(OC,0,y0);g.restore()}s.cur=cur}
function kredit(s){const f=F[s.cur];if(!f)return;g.globalAlpha=.75;txt('Foto: '+f.by+' / '+f.lic+' / Wikimedia Commons'+(f.h?' (gambar hiasan)':''),W/2,1612,29,{font:'PJS',fill:'#fff',max:940});g.globalAlpha=1}
window.load=async n=>{E=EPS[n-1];F=await(await fetch('foto.json')).json();for(const s of E.scenes)for(const p of s.ph||[])IMG['f'+p[0]]||=await L(`foto/${p[0]}.jpg`);const words=(await(await fetch(`w${n}.json`)).json());E.env=await(await fetch(`env${n}.json`)).json();
 const real=words.filter(w=>!/^\[/.test(w.text));let i=0;E.dur=words[words.length-1].end+1.15;
 E.scenes.forEach((s,si)=>{s.c=s.caps.map(q=>{const[sp,d]=q.split('|');const k=sp.trim().split(/\s+/);k.forEach((w,j)=>{const a=w.replace(/[^\w]/g,'').toLowerCase(),b=real[i+j].text.replace(/[^\w]/g,'').toLowerCase();if(a!=b)throw`ep${n} ${w} != ${real[i+j].text}`});const o={t:real[i].start,d:(d||sp).trim()};i+=k.length;return o});
  s.t0=si?s.c[0].t-(s.lead??.1):0});
 if(i!=real.length)throw`ep${n} baki perkataan ${real.length-i}`;E.scenes.forEach((s,k)=>{s.t1=E.scenes[k+1]?.t0??E.dur;s.T=s.c.map(c=>c.t-s.t0)});E.scenes[0].T[0]=0;
 for(const k of['shock','smug','think','thumbs','laugh','point','car','check','stress','shrug','idea','yes'])IMG[k]||=await L(`st/${k}.png`);IMG.logo||=await L('logo.png');for(let k=0;k<24;k++){const z=String(k).padStart(2,'0');IMG['s70_'+z]||=await L(`s70/${z}.webp`)}
 await Promise.all(['100px Anton','100px Brush','800 100px PJS'].map(f=>document.fonts.load(f)));
 const ev=[];E.scenes.forEach((s,k)=>{if(k)ev.push([s.t0-.06,'whoosh',.35]);(s.sfx||[]).forEach(([c,n,v=.6,o=0])=>ev.push([s.c[c].t+o,n,v]))});return{dur:E.dur,ev,caps:E.scenes.flatMap(s=>s.c)}};
const L=u=>new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=()=>j(u);i.src=u});
function scene(s,t,first){const lt=t-s.t0;g.fillStyle=COL[s.bg];g.fillRect(0,0,W,DY+60);
 g.save();g.beginPath();g.rect(0,0,W,DY+60);g.clip();g.fillStyle=s.bg=='navy'?'rgba(255,255,255,.045)':'rgba(0,0,0,.055)';for(let i=-3;i<9;i++){const x=i*240+((t*40)%240);g.beginPath();g.moveTo(x+420,0);g.lineTo(x+520,0);g.lineTo(x+100,DY+60);g.lineTo(x,DY+60);g.fill()}g.restore();
 foto(s,first?lt+1.2:lt);const ink=INK[s.bg],ac=ACC[s.bg];s.draw({t:first?lt+1.2:lt,r:window.CV?99:lt,T:s.T,ink,ac,bg:COL[s.bg]});
 if(s.st){const[n,cx,w=600]=s.st,p=pop(first?lt+1:lt-.04),v=E.env[Math.min(E.env.length-1,Math.floor(t*30))]||0;img(n,cx,DY+36+Math.max(0,1-p)*520,w,{rot:Math.max(0,1-p)*.25+Math.sin(t*2.1)*.012,sy:1+v*.035+Math.max(0,p-1)*.55,k:1+v*.012})}}
function desk(t){g.fillStyle=COL.black;g.beginPath();g.moveTo(0,DY+16);g.lineTo(W,DY-16);g.lineTo(W,H);g.lineTo(0,H);g.fill();g.save();g.clip();g.fillStyle='rgba(255,255,255,.03)';for(let i=0;i<14;i++){g.beginPath();g.moveTo(i*110-60,H);g.lineTo(i*110-20,H);g.lineTo(i*110+190,DY-20);g.lineTo(i*110+150,DY-20);g.fill()}g.restore();
 g.fillStyle=COL.gold;g.beginPath();g.moveTo(0,DY+10);g.lineTo(W,DY-22);g.lineTo(W,DY-8);g.lineTo(0,DY+24);g.fill();
 let c=null;for(const s of E.scenes)for(const q of s.c)if(t>=q.t-.05)c=q;c||=E.scenes[0].c[0];const k=E.scenes[0].c[0]==c?1:.86+.14*pop(t-c.t+.05);
 g.save();g.translate(W/2,1462);g.scale(k,k);g.font='800 76px PJS';const ws=[];let hi=false;for(let w of c.d.split(' ')){let a=w.startsWith('*');if(a){hi=true;w=w.slice(1)}let b=w.replace(/[!?.,]+$/,'').endsWith('*');w=w.replace('*','');ws.push([w,hi]);if(b)hi=false}
 const sp=22,M=ws.map(x=>[...x,g.measureText(x[0]).width]),sw=a=>a.reduce((q,x)=>q+x[2]+sp,-sp);let ln=[M];if(sw(M)>880){let b=1e9;for(let i=1;i<M.length;i++){const v=Math.max(sw(M.slice(0,i)),sw(M.slice(i)));if(v<b){b=v;ln=[M.slice(0,i),M.slice(i)]}}}
 ln.forEach((l,i)=>{const tw=l.reduce((a,x)=>a+x[2]+sp,-sp);let x=-tw/2,y=(i-(ln.length-1)/2)*92+26;for(const[w,h,m]of l){g.fillStyle=h?COL.gold:'#fff';g.textAlign='left';g.fillText(w,x,y);x+=m+sp}});g.restore()}
window.seek=t=>{const S=E.scenes;let i=0;while(i<S.length-1&&t>=S[i+1].t0)i++;const s=S[i],lt=t-s.t0,D=.26;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
 if(i&&lt<D){scene(S[i-1],t,i==1);const p=ez(lt/D),x=lerp(W+260,-260,p);g.save();g.beginPath();g.moveTo(x+260,0);g.lineTo(W+600,0);g.lineTo(W+600,H);g.lineTo(x-0,H);g.closePath();g.clip();scene(s,t,false);g.restore();g.fillStyle=COL.gold;g.beginPath();g.moveTo(x+230,0);g.lineTo(x+262,0);g.lineTo(x+2,H);g.lineTo(x-30,H);g.fill()}else scene(s,t,i==0);
 desk(t);kredit(s);if(!s.end){img('logo',920,238,205);const ink=INK[s.bg];g.globalAlpha=.8;txt('Sumber: '+E.src,48,214,29,{font:'PJS',align:'left',fill:ink,max:640});g.globalAlpha=1}};
window.cover=()=>{window.CV=1;const c=E.cover;g.setTransform(1,0,0,1,0,0);const s=E.scenes[0];s.t0=0;scene(s,2.2,true);desk(.2);img('logo',920,238,205);g.fillStyle=COL.black;g.fillRect(0,DY+30,W,H);txt(c[1].toUpperCase(),W/2,1500,130,{max:960,fill:COL.gold});kredit(s)};
window.shot=()=>C.toDataURL('image/jpeg',.94).slice(23);
