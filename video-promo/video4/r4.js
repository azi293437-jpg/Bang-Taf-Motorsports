// r4.js contact step a b | strip a b n name | video a b id   (seek-based, any order)
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),http=require('http'),fs=require('fs'),path=require('path');
const [mode,a0,b0,c0,d0]=process.argv.slice(2),FPS=60,SUB=+(process.env.SUB||1);
(async()=>{const ty={html:'text/html',css:'text/css',js:'text/javascript',json:'application/json',png:'image/png',webp:'image/webp',woff2:'font/woff2'};
const srv=http.createServer((q,r)=>{const p=path.join(__dirname,decodeURI(q.url.split(/[?#]/)[0]));fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':ty[p.split('.').pop()]||''});r.end(d)})}).listen(0);const port=srv.address().port;
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('C',m.text()));
await p.goto(`http://localhost:${port}/v4.html`);const dur=await p.evaluate(()=>init());
if(mode=='sfx'){fs.writeFileSync('sfx4.json',JSON.stringify(await p.evaluate(()=>SFX)));console.log(dur)}
else if(mode!='video'){let ts=[];if(mode=='contact')for(let t=+(b0||0);t<Math.min(+(c0||1e9),dur);t+=+a0)ts.push(t);else for(let i=0;i<+c0;i++)ts.push(+a0+(b0-a0)*i/(c0-1));
 const nm=mode=='contact'?(d0||'contact'):d0;let page=0;fs.mkdirSync('o',{recursive:true});for(let k=0;k<ts.length;k+=18){const g=ts.slice(k,k+18),fs2=[];for(const[i,t]of g.entries()){await p.evaluate(t=>seek(t),t);const f=`o/_${nm}_${String(i).padStart(2,'0')}.jpg`;await p.screenshot({path:f,type:'jpeg',quality:88});fs2.push(f)}
 const args=[];fs2.forEach(f=>args.push('-i',f));const cols=6,fc=fs2.map((_,i)=>`[${i}]scale=330:-1,drawtext=text='${g[i].toFixed(2)}':x=8:y=8:fontsize=24:fontcolor=red[s${i}]`).join(';')+';'+fs2.map((_,i)=>`[s${i}]`).join('')+`xstack=inputs=${fs2.length}:layout=${fs2.map((_,i)=>`${(i%cols)*334}_${Math.floor(i/cols)*590}`).join('|')}:fill=black`;
 if(fs2.length>1)execFileSync('ffmpeg',['-y','-loglevel','error',...args,'-filter_complex',fc,'-frames:v','1',`o/${nm}_${++page}.jpg`])}}
else{const A=Math.round(a0*FPS),B=Math.min(Math.round(b0*FPS),Math.round(dur*FPS));const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',FPS*SUB,'-c:v','mjpeg','-i','-',...(SUB>1?['-vf',`tmix=frames=${SUB},select='eq(mod(n\\,${SUB})\\,${SUB-1})',setpts=N/${FPS}/TB`,'-r',FPS]:[]),'-c:v','libx264','-crf','17','-preset','medium','-threads','2','-pix_fmt','yuv420p','-color_range','tv',`o/seg${c0}.mp4`],{stdio:['pipe','inherit','inherit']});const t1=Date.now();
 for(let n=A*SUB;n<B*SUB;n++){await p.evaluate(t=>seek(t),SUB>1?(Math.floor(n/SUB)+(n%SUB)/SUB*.5)/FPS:n/FPS);const s=await p.screenshot({type:'jpeg',quality:94});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log(c0,B-A,'frame',((Date.now()-t1)/1000).toFixed(0)+'s')}
await b.close();srv.close()})().catch(e=>{console.log(e.message);process.exit(1)});
