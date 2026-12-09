// node render.js <out.mp4> [workers] [fps] [t0] [t1]
const { chromium } = require('playwright');const { spawn } = require('child_process');const fs=require('fs');
const OUT=process.argv[2]||'work/video_noaudio.mp4', W=+(process.argv[3]||3), FPS=+(process.argv[4]||30);
(async()=>{
  const b=await chromium.launch();
  const p0=await b.newPage({viewport:{width:1080,height:1920}});await p0.goto('http://127.0.0.1:8765/video.html');await p0.evaluate(()=>window.READY);
  const dur=await p0.evaluate(()=>window.TIMING.duration);fs.writeFileSync('work/cues.json',JSON.stringify(await p0.evaluate(()=>window.getCues()),null,0));await p0.close();
  const t0=+(process.argv[5]||0), t1=+(process.argv[6]||dur);
  const N=Math.round((t1-t0)*FPS);const per=Math.ceil(N/W);const segs=[];const st=Date.now();
  await Promise.all([...Array(W)].map(async(_,w)=>{
    const a=w*per,e=Math.min(N,a+per);if(a>=e)return;const seg=`work/seg_${w}.mp4`;segs[w]=seg;
    const page=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
    await page.goto('http://127.0.0.1:8765/video.html');await page.evaluate(()=>window.READY);
    const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-r',String(FPS),seg]);
    for(let f=a;f<e;f++){await page.evaluate(t=>window.renderFrame(t),t0+f/FPS);
      const buf=await page.screenshot({type:'jpeg',quality:94});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
      if(w===0&&f%60===0)console.log(`w0 ${f-a}/${e-a} ${((Date.now()-st)/1000).toFixed(0)}s`);}
    ff.stdin.end();await new Promise(r=>ff.on('close',r));await page.close();}));
  fs.writeFileSync('work/segs.txt',segs.filter(Boolean).map(s=>`file '${s.replace('work/','')}'`).join('\n'));
  await b.close();
  await new Promise(r=>spawn('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i','work/segs.txt','-c','copy',OUT],{stdio:'inherit'}).on('close',r));
  console.log('done',OUT,((Date.now()-st)/1000).toFixed(0)+'s');
})();
