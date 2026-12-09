// usage: node preview.js out_prefix t1 t2 ...   -> contact sheet frames
const { chromium } = require('playwright');
(async()=>{
  const [,, out, ...ts]=process.argv;
  const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto('http://127.0.0.1:8765/video.html');await p.evaluate(()=>window.READY);
  for(const t of ts){await p.evaluate(t=>window.renderFrame(+t),t);await p.screenshot({path:`${out}_${(+t).toFixed(2)}.jpg`,type:'jpeg',quality:80});}
  console.log('errors:',JSON.stringify(errs.slice(0,10)));await b.close();
})();
