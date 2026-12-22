const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const srv=http.createServer((q,s)=>{const p=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(p,(e,d)=>{if(e){s.statusCode=404;return s.end()}s.setHeader('Content-Type',p.endsWith('.js')||p.endsWith('.mjs')?'text/javascript':p.endsWith('.json')?'application/json':'text/html');s.end(d)})}).listen(8765,async()=>{
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox']});
const pg=await b.newPage({viewport:{width:2000,height:1500}});pg.on('console',m=>console.log('C:',m.text()));pg.on('pageerror',e=>console.log('E:',e.message));
await pg.goto('http://localhost:8765/scene.html?el='+(process.argv[3]||58));await pg.waitForFunction('window.DONE',{timeout:120000});
await pg.screenshot({path:process.argv[2]||'out.png',omitBackground:true});await b.close();srv.close();});
