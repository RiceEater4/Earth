const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const [page_,outdir,only]=process.argv.slice(2);
(async()=>{const tl=JSON.parse(fs.readFileSync(path.join(__dirname,'timeline.json')));
const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+path.join(__dirname,page_));await p.waitForFunction(()=>document.title==='ready');
await p.evaluate(tl=>{window.TL=tl;return window.init();},tl);
if(errs.length){console.log(errs);process.exit(1);}
const N=Math.round(tl.total*tl.fps);fs.rmSync(outdir,{recursive:true,force:true});fs.mkdirSync(outdir,{recursive:true});
const list=only?only.split(',').map(Number):[...Array(N).keys()];
for(const i of list){const d=await p.evaluate(f=>render(f),i);fs.writeFileSync(path.join(outdir,`f${String(i).padStart(4,'0')}.png`),Buffer.from(d.split(',')[1],'base64'));}
console.log('frames',list.length,'errs',errs);await b.close();})();
