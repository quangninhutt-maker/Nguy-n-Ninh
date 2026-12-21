const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const srv=http.createServer((q,s)=>{const p=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(p,(e,d)=>{if(e){s.statusCode=404;return s.end()}s.setHeader('Content-Type',p.endsWith('.png')?'image/png':'text/html');s.end(d)})}).listen(8766,async()=>{
const b=await chromium.launch({args:['--no-sandbox']});const pg=await b.newPage({viewport:{width:2000,height:2000}});
await pg.goto('http://localhost:8766/card.html');await pg.waitForTimeout(800);await pg.screenshot({path:'card.png'});await b.close();srv.close();});
