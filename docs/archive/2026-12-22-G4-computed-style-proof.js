// usage: node dump.js <app dir> <outdir>. Method of apcanario/rdr docs/archive/2026-12-22-G4-computed-style-proof.js with RLX's states.
// Computed styles (all non-custom properties, pseudo-elements, every frame), canvas pixels, PNGs. Stopped clock, seeded Math.random.
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const [dist,out]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const CLOCK=`(()=>{let t=0,id=0,frames=new Map();
window.requestAnimationFrame=f=>{frames.set(++id,f);return id};window.cancelAnimationFrame=i=>frames.delete(i);
performance.now=()=>t;Date.now=()=>1800000000000+t;
let r=1;Math.random=()=>(r=(r*16807)%2147483647)/2147483647;
window.__run=n=>{for(let i=0;i<n;i++){t+=25;const d=[...frames.values()];frames.clear();d.forEach(f=>f(t))}}})();`;
const DUMP=()=>{const rows=[],els=[document.documentElement,...document.body.parentNode.querySelectorAll('body, body *')];
const P=[null,'::before','::after','::placeholder','::selection','::-webkit-scrollbar'];
els.forEach((e,i)=>{for(const p of P){const s=getComputedStyle(e,p);const v=[...s].filter(k=>!k.startsWith('--')).sort().map(k=>k+':'+s.getPropertyValue(k));
rows.push(i+' '+e.tagName+(e.id?'#'+e.id:'')+(p||'')+' | '+v.join('; '))}});
document.querySelectorAll('canvas').forEach(c=>rows.push('CANVAS '+c.id+' '+c.width+'x'+c.height+' '+JSON.stringify(c.dataset)+' '+c.toDataURL()));
document.querySelectorAll('meta[name=theme-color]').forEach(m=>rows.push('META '+m.content+' '+matchMedia(m.media).matches));
return rows};
const TYPES={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.webmanifest':'application/manifest+json'};
const run=async(pg,n)=>{for(const f of pg.frames())await f.evaluate(n=>window.__run&&__run(n),n);};
const centre=pg=>[pg.viewportSize().width/2,pg.viewportSize().height*0.75];
const down=async(pg,dx=0,dy=0)=>{const [x,y]=centre(pg);await pg.mouse.move(x,y);await pg.mouse.down();if(dx||dy)await pg.mouse.move(x+dx,y+dy,{steps:5});};
const hit=async(pg,id)=>JSON.parse(await pg.getAttribute('#screen','data-hits'))[id];
const dusk=async(pg,s)=>{await pg.evaluate(s=>{window.__rlxSession.active=s;dispatchEvent(new Event('resize'));dispatchEvent(new Event('pageshow'))},s);await run(pg,4);};
const open=async(pg,id)=>{const p=await hit(pg,id);await pg.mouse.move(p.x,p.y);await pg.mouse.down();await pg.waitForFunction(()=>document.querySelector('iframe.game'));
 const fr=await (await pg.$('iframe.game')).contentFrame();await fr.waitForLoadState('load');await fr.waitForFunction(()=>window.__bricks||window.__pool);await pg.mouse.up();await run(pg,8);};
const HUB='index.html',BR='games/bricks/index.html',PO='games/pool/index.html';
const STATES={
 'hub':[HUB,async pg=>{}],
 'hub-moving':[HUB,pg=>run(pg,240)],
 'hub-pressed':[HUB,async pg=>{const p=await hit(pg,'bricks');await pg.mouse.move(p.x,p.y);await pg.mouse.down();await pg.waitForLoadState('networkidle');await run(pg,8);}],
 'hub-step5':[HUB,pg=>dusk(pg,300)],
 'hub-dusk':[HUB,pg=>dusk(pg,600)],
 'hub-focus':[HUB,async pg=>{await pg.keyboard.press('Tab');await run(pg,4);}],
 'bricks-fresh':[BR,async pg=>{}],
 'bricks-playing':[BR,async pg=>{await down(pg,30,0);await run(pg,80);}],
 'bricks-paused':[BR,async pg=>{await down(pg,30,0);await run(pg,100);await pg.mouse.up();await run(pg,4);}],
 'bricks-long':[BR,async pg=>{await down(pg);await run(pg,1500);}],
 'bricks-dusk':[BR,async pg=>{await dusk(pg,600);await down(pg);await run(pg,80);}],
 'bricks-focus':[BR,async pg=>{await pg.keyboard.press('Tab');await run(pg,4);}],
 'pool-rack':[PO,async pg=>{}],
 'pool-aiming':[PO,async pg=>{await down(pg,0,60);await run(pg,4);}],
 'pool-rolling':[PO,async pg=>{await down(pg,5,70);await pg.mouse.up();await run(pg,16);}],
 'pool-settled':[PO,async pg=>{await down(pg,5,70);await pg.mouse.up();await run(pg,800);}],
 'open-bricks':[HUB,pg=>open(pg,'bricks')],
 'open-pool':[HUB,pg=>open(pg,'pool')],
 'back':[HUB,async pg=>{await open(pg,'pool');await pg.goBack();await pg.waitForFunction(()=>!document.querySelector('iframe.game'));await run(pg,8);}],
 'switch-hub':[HUB,async (pg,other)=>{await pg.emulateMedia({colorScheme:other});await pg.waitForTimeout(300);await run(pg,8);}],
 'switch-bricks':[BR,async (pg,other)=>{await down(pg);await run(pg,80);await pg.emulateMedia({colorScheme:other});await pg.waitForTimeout(300);await run(pg,8);}],
 'switch-pool':[PO,async (pg,other)=>{await down(pg,0,60);await run(pg,4);await pg.emulateMedia({colorScheme:other});await pg.waitForTimeout(300);await run(pg,8);}],
};
(async()=>{
 const srv=http.createServer((q,r)=>{let u=q.url.split('?')[0];if(u.endsWith('/'))u+='index.html';
  fs.readFile(path.join(dist,u),(e,d)=>{if(e){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':TYPES[path.extname(u)]||'application/octet-stream'});r.end(d);});}).listen(0);
 await new Promise(r=>srv.on('listening',r));const base=`http://127.0.0.1:${srv.address().port}/`;
 const b=await chromium.launch();let n=0,bad=0;
 for(const [w,h] of [[375,812],[1280,800]])for(const scheme of ['light','dark']){let i=0;for(const [name,[url,st]] of Object.entries(STATES)){
  const cx=await b.newContext({viewport:{width:w,height:h},colorScheme:scheme,serviceWorkers:'block'}),pg=await cx.newPage(),errs=[];
  pg.on('pageerror',e=>errs.push(String(e)));pg.on('console',m=>{if(m.type()==='error')errs.push(m.text().replace(base,''));});
  await pg.addInitScript(CLOCK);
  await pg.goto(base+url);await pg.waitForFunction(u=>u?!!document.getElementById('screen').dataset.hits:!!(window.__bricks||window.__pool),url===HUB);await run(pg,4);
  await st(pg,scheme==='light'?'dark':'light');const id=`${w}-${scheme}-${String(i++).padStart(2,'0')}-${name}`;
  let txt='';for(const f of pg.frames())txt+='FRAME '+f.url().replace(base,'')+'\n'+(await f.evaluate(DUMP)).join('\n')+'\n';
  fs.writeFileSync(`${out}/${id}.txt`,txt+`errors=${JSON.stringify(errs)}\n`);
  await pg.screenshot({path:`${out}/${id}.png`});n++;if(errs.length){bad++;console.log(id,errs);}await cx.close();
 }}
 await b.close();srv.close();console.log(n,'states,',bad,'with errors');
})();
