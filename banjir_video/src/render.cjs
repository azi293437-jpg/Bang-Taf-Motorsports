// Frame-exact renderer for src/film.html (1080x1920, 30 fps).
//   node src/render.cjs stills --at 1,5.5,10            -> build/stills/t_<t>.png
//   node src/render.cjs contact [--every 1]             -> build/contact.png (one tile per N s)
//   node src/render.cjs video [--from a --to b] [--out build/video.mp4] [--workers 4]
//   node src/render.cjs cover                           -> build/cover.png
//   node src/render.cjs info                            -> build/infographic_<k>.png
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const BUILD = path.join(ROOT, 'build');
const URL0 = 'file://' + path.join(ROOT, 'src', 'film.html');
const TL = JSON.parse(fs.readFileSync(path.join(BUILD, 'timeline.json'), 'utf8'));
const FPS = 30, W = 1080, H = 1920;

const args = process.argv.slice(2);
const mode = args[0];
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };

async function openPage(browser, query = '') {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('PAGE ERROR', e.message));
  page.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });
  await page.goto(URL0 + query);
  await page.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  return page;
}
async function shot(page, t, type = 'png') {
  await page.evaluate(tt => window.seek(tt), t);
  return page.screenshot({ type, quality: type === 'jpeg' ? 94 : undefined, clip: { x: 0, y: 0, width: W, height: H } });
}

(async () => {
  const browser = await chromium.launch({ args: ['--disable-gpu-vsync', '--force-color-profile=srgb'] });
  fs.mkdirSync(BUILD, { recursive: true });
  if (mode === 'stills') {
    const page = await openPage(browser);
    fs.mkdirSync(path.join(BUILD, 'stills'), { recursive: true });
    for (const t of opt('at', '1').split(',').map(Number)) {
      const f = path.join(BUILD, 'stills', `t_${t.toFixed(2)}.png`);
      fs.writeFileSync(f, await shot(page, t)); console.log(f);
    }
  } else if (mode === 'contact') {
    const every = Number(opt('every', 1)), from = Number(opt('from', 0)), to = Number(opt('to', TL.T));
    const page = await openPage(browser);
    const dir = path.join(BUILD, 'contact'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    let i = 0;
    for (let t = from; t < to; t += every) fs.writeFileSync(path.join(dir, `c${String(i++).padStart(3, '0')}.jpg`), await shot(page, t, 'jpeg'));
    const out = opt('out', path.join(BUILD, 'contact.png'));
    const cols = 6;
    execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', path.join(dir, 'c%03d.jpg'), '-vf',
      `scale=270:480,drawtext=text='%{n}':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=${cols}x${Math.ceil(i / cols)}:padding=6:color=gray`,
      '-frames:v', '1', out]);
    console.log(out, i, 'tiles');
  } else if (mode === 'cover') {
    const page = await openPage(browser, '?cover=1');
    const f = path.join(BUILD, 'cover.png'); fs.writeFileSync(f, await shot(page, 0)); console.log(f);
  } else if (mode === 'info') {
    for (let k = 1; k <= 5; k++) {
      const page = await openPage(browser, `?info=${k}`);
      const f = path.join(BUILD, `infographic_${k}.png`); fs.writeFileSync(f, await shot(page, 0)); console.log(f);
      await page.close();
    }
  } else if (mode === 'video') {
    const from = Number(opt('from', 0)), to = Number(opt('to', TL.T));
    const workers = Number(opt('workers', 4));
    const out = opt('out', path.join(BUILD, 'video.mp4'));
    const f0 = Math.round(from * FPS), f1 = Math.round(to * FPS), n = f1 - f0;
    const per = Math.ceil(n / workers);
    const t0 = Date.now(); let done = 0;
    const parts = [];
    await Promise.all(Array.from({ length: workers }, async (_, w) => {
      const a = f0 + w * per, b = Math.min(f1, a + per); if (a >= b) return;
      const part = path.join(BUILD, `part_${w}.mp4`); parts[w] = part;
      const page = await openPage(browser);
      const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(FPS), '-g', '60', part], { stdio: ['pipe', 'inherit', 'inherit'] });
      for (let f = a; f < b; f++) {
        const buf = await shot(page, f / FPS, 'jpeg');
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
        done++;
        if (done % 60 === 0) process.stdout.write(`\r  ${done}/${n} frames  ${(done / ((Date.now() - t0) / 1000)).toFixed(1)} fps   `);
      }
      ff.stdin.end();
      await new Promise(r => ff.on('close', r));
      await page.close();
    }));
    const list = path.join(BUILD, 'parts.txt');
    fs.writeFileSync(list, parts.filter(Boolean).map(p => `file '${p}'`).join('\n'));
    execFileSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', out]);
    parts.filter(Boolean).forEach(p => fs.unlinkSync(p));
    console.log(`\n-> ${out}  ${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
