/* Стара адреса Python Майстерні: прибирає збережену копію сайту й вимикає старий service worker */
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{
  for(const k of await caches.keys())if(k.startsWith('lp-shell-learnpython-'))await caches.delete(k);
  await self.registration.unregister();
})()));
