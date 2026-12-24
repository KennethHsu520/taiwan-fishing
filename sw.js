const V='twfish-4b42aea022';const M='twfish-snd-1';const B=V.slice(7);const A=['./manifest.webmanifest','./icons/icon-192.png','./icons/icon-512.png','./icons/apple-touch-icon.png','./icons/favicon-64.png'];
const get=u=>fetch(u,{cache:'reload'}).then(r=>{if(!r.ok)throw new Error(u);return r});
const nap=t=>new Promise(s=>setTimeout(s,t));
const page=async()=>{for(let i=0;;i++){const r=await get('./index.html?v='+B+(i?'.'+i:''));const t=await r.clone().text();if(t.includes('__BUILD="'+B+'"'))return new Response(t,{headers:{'content-type':'text/html; charset=utf-8'}});if(i>4)throw new Error('index.html');await nap(4000)}};
const newest=()=>fetch('./sw.js?nc='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{const m=/twfish-([0-9a-f]{10})/.exec(t);return m?m[1]:''}).catch(()=>'');
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(async c=>{const r=await page();await c.put('./index.html',r);await Promise.all(A.map(async u=>c.put(u,await get(u))))}).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V&&x!==M).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
const open=async(r,u)=>{const c=await caches.open(V);const m=await c.match('./index.html');const net=()=>fetch('./index.html?v='+Date.now(),{cache:'reload'}).then(x=>x.ok?x:null).catch(()=>null);
if(!m)return await net()||Response.error();
if(/[?&]u=\d/.test(u.search)){const b=await Promise.race([newest(),nap(5000).then(()=>'')]);if(b&&b!==B){const x=await Promise.race([net(),nap(20000).then(()=>null)]);if(x)return x}}
return m};
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||r.cache==='no-store'||u.pathname.endsWith('/sw.js'))return;
if(r.mode==='navigate'&&/\/(index\.html)?$/.test(u.pathname)){e.respondWith(open(r,u));return}
e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok){const c=res.clone();caches.open(/\/(snd|img)\//.test(u.pathname)?M:V).then(x=>x.put(r,c))}return res})))});
