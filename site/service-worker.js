const CACHE_NAME='auroralab-portal-static-6.2.0';
const APP_SHELL=['/operations.js?v=20261130-ntfy','/aurora.js?v=20261121-v39','/power.css?v=20261127-v52','/power.js?v=20261127-v52','/aurora-layout.css?v=20261127-v52','/aurora-layout.js?v=20261130-static','/monitor-processos.html','/energia.html','/aurora.css?v=20261127-v52','/portal-health.css?v=20261007-1','/mobile-nav.js?v=20261007-1','/pwa.js?v=20261127-v51','/manifest.json','/icons/app-192.png','/icons/app-512.png'];
async function installShell(){
  const cache=await caches.open(CACHE_NAME);
  await cache.addAll(APP_SHELL.map(url=>new Request(url,{cache:'reload',redirect:'error',credentials:'same-origin'})));
}
self.addEventListener('install',event=>{event.waitUntil(installShell().then(()=>self.skipWaiting()))});
self.addEventListener('activate',event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>(key.startsWith('aurora-shell-')||key.startsWith('auroralab-'))&&key!==CACHE_NAME).map(key=>caches.delete(key)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',event=>{
  const request=event.request,url=new URL(request.url);
  if(url.pathname==='/'||url.pathname==='/index.html')return;
  if(url.pathname.startsWith('/mirror/')||url.pathname.startsWith('/socket.io/'))return;
  if(['/homeassistant','/homeboard','/manyfold'].some(path=>url.pathname===path||url.pathname.startsWith(path+'/'))||url.pathname.startsWith('/auth/')||request.method!=='GET'||url.origin!==self.location.origin||/^\/fitness(?:[-./]|$)/.test(url.pathname)||url.pathname==='/opengym'||url.pathname==='/opengym.html'||(url.pathname==='/garmin'||url.pathname.startsWith('/garmin/'))||['/mealie','/actual','/octoprint','/cockpit','/camera-stream'].includes(url.pathname))return;
  if(request.mode==='navigate'){
    event.respondWith(fetch(request).then(response=>{if(response.ok&&!response.redirected){const copy=response.clone();caches.open(CACHE_NAME).then(cache=>cache.put(request,copy))}return response}).catch(async()=>await caches.match(request)||await caches.match('/monitor-processos.html')));
    return;
  }
  if(/\.(?:css|js|svg|webmanifest)$/.test(url.pathname))event.respondWith(caches.match(request).then(cached=>cached||fetch(request).then(response=>{if(response.ok&&!response.redirected){const copy=response.clone();caches.open(CACHE_NAME).then(cache=>cache.put(request,copy))}return response})));
});
