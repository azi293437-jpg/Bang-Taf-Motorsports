const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const S=__dirname,R=S+'/film';
const T={'.html':'text/html','.js':'text/javascript','.json':'application/json'};
const srv=http.createServer((q,r)=>fs.readFile(path.join(R,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(q.url)]||'application/octet-stream'});r.end(d)}));
(async()=>{await new Promise(r=>srv.listen(0,r));const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);await p.evaluate(()=>load(6));await p.addScriptTag({path:R+'/cover20.js'});fs.mkdirSync(S+'/cov',{recursive:true});
for(let n=6;n<26;n++){const d=await p.evaluate(n=>{cover20(n);return shot()},n);fs.writeFileSync(`${S}/cov/${n}.jpg`,Buffer.from(d,'base64'))}await b.close();srv.close()})();
