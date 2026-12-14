// Gece modu tercihi sayfa boyanmadan önce uygulanır (head içinde, defer olmadan yüklenir).
try { if (localStorage.getItem('fistik_tema') === 'dark') document.documentElement.classList.add('dark'); } catch { /* depolama kapalı */ }

// Çevrimdışı önbellek: panel kabuğu, kütüphaneler ve görseller (API yanıtları önbelleğe alınmaz).
// Satır içi betik yerine burada: içerik güvenlik politikası (CSP) satır içi betiğe izin vermez.
if ('serviceWorker' in navigator && location.protocol !== 'file:') {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
}
