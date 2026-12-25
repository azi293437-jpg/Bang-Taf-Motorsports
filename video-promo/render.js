const {chromium}=require('playwright'),{spawn}=require('child_process'),http=require('http'),fs=require('fs'),path=require('path');
const only=process.argv[2]?process.argv[2].split(',').map(Number):null,FPS=30,[A,B,ID]=(process.env.SEG||'0,1e9,').split(',').map((x,i)=>i<2?+x:x),PORT=8123+(+ID||0);
(async()=>{const srv=http.createServer((q,r)=>{const p=path.join(__dirname,path.basename(q.url.split(/[?#]/)[0]));fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':p.endsWith('html')?'text/html':p.endsWith('css')?'text/css':p.endsWith('js')?'text/javascript':p.endsWith('json')?'application/json':'font/woff2'});r.end(d)})}).listen(PORT);
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},reducedMotion:'reduce',timezoneId:'Asia/Kuala_Lumpur'});
await p.clock.setFixedTime(new Date('2027-01-04T20:43:00+08:00'));p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log('C',m.text()));
await p.goto('http://localhost:'+PORT+'/'+(process.env.STAGE||'stage.html'),{waitUntil:'load'});const dur=await p.evaluate(()=>init());console.log('dur',dur);if(process.env.EV){fs.writeFileSync(process.env.EV,JSON.stringify(await p.evaluate(()=>window.SFX||[])));if(!only&&process.env.EVONLY)process.exit()}
let ff;if(!only)ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',`silent${ID}.mp4`],{stdio:['pipe','inherit','inherit']});
let k=0;for(let n=0;n<dur*FPS;n++){const t=n/FPS;if(n>=B*FPS)break;await p.evaluate(t=>seek(t),t);
 if(only){if(k<only.length&&t>=only[k]-1e-6){await p.screenshot({path:`${process.env.PRE||'f_'}${String(only[k]).padStart(4,'0')}.png`});k++}if(k>=only.length)break}
 else if(n>=A*FPS&&n<B*FPS){const s=await p.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}}
if(ff){ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await b.close();srv.close()})();
