const fs=require('fs'),vm=require('vm'),S=__dirname;const c=vm.createContext({Math,Object,String,console,document:{},window:{}});
let src='';for(const f of['props','eps','eps2','eps3','eps4','eps5'])if(fs.existsSync(S+`/film/${f}.js`))src+=fs.readFileSync(S+`/film/${f}.js`,'utf8')+'\n';
vm.runInContext('const COL={red:1};'+src+';this.EPS=EPS;',c);
const out={};c.EPS.forEach((e,i)=>{const n=i+1;if(n<6)return;const p=[],w=[];e.scenes.forEach(s=>{const sp=s.caps.map(q=>q.split('|')[0].trim()).join(' ');p.push(`[${s.tag}] ${sp}`);w.push(...sp.split(/\s+/))});out[n]={fail:e.fail,prompt:p.join(' '),words:w}});
fs.writeFileSync(S+'/prompt.json',JSON.stringify(out));const a=(process.argv[2]||'').split(',').map(Number);for(const n in out){console.log(n,out[n].words.length,out[n].prompt.length);if(a.includes(+n))console.log(out[n].prompt+'\n')}
