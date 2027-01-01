const V='rev-enem-v8';
const SHELL=['/app/','/app/app.js','/app/app.css','/app/config.js','/app/manifest.webmanifest','/styles.css?v=12','/favicon.svg','/assets/capas/matematica.svg','/assets/capas/linguagens.svg','/assets/capas/natureza.svg','/assets/capas/humanas.svg','/assets/capas/redacao.svg','/assets/capas/estrategia.svg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin) return;
  const dados=u.pathname==='/app/cartoes.json', shell=u.pathname.startsWith('/app/')||u.pathname==='/styles.css'||u.pathname==='/favicon.svg'||u.pathname.startsWith('/assets/capas/');
  if(!dados&&!shell) return;
  // atualiza em segundo plano; responde com o que ja esta guardado
  e.respondWith(caches.open(V).then(async c=>{
    const guardado=await c.match(e.request,{ignoreSearch:false});
    const rede=fetch(e.request).then(r=>{if(r&&r.ok)c.put(e.request,r.clone());return r}).catch(()=>null);
    return guardado||rede||new Response('Sem conexão',{status:503});
  }));
});
