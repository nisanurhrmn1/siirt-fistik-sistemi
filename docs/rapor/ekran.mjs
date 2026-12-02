// Rapor için panel ekran görüntüleri (headless Chrome, DevTools protokolü). Demo verili sunucu 8020'de çalışmalı.
// Kullanım: node docs/rapor/ekran.mjs "<chrome.exe>" "<geçici profil klasörü>"
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const [chrome, profil] = process.argv.slice(2);
const cikti = join(dirname(fileURLToPath(import.meta.url)), 'ekran');
mkdirSync(cikti, { recursive: true });
const PANEL = 'http://127.0.0.1:8020/';
const p = spawn(chrome, ['--headless=new', '--remote-debugging-port=9334', `--user-data-dir=${profil}`, '--no-first-run',
  '--hide-scrollbars', 'about:blank']);
const bekle = (ms) => new Promise((r) => setTimeout(r, ms));
let hedef;
for (let i = 0; i < 40 && !hedef; i++) {
  await bekle(250);
  try { hedef = (await (await fetch('http://127.0.0.1:9334/json')).json()).find((t) => t.type === 'page'); } catch {}
}
const ws = new WebSocket(hedef.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let n = 0; const bekleyen = new Map();
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (bekleyen.has(m.id)) { bekleyen.get(m.id)(m); bekleyen.delete(m.id); } });
const gonder = (method, params = {}) => new Promise((r) => { const id = ++n; bekleyen.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async (expr) => {
  const r = await gonder('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400));
  return r.result.result.value;
};
const boyut = (w, h, dsf = 1.5, mobil = false) => gonder('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dsf, mobile: mobil });

async function kaydet(ad, clip) {
  const r = await gonder('Page.captureScreenshot', { format: 'jpeg', quality: 86, captureBeyondViewport: !!clip, ...(clip ? { clip: { ...clip, scale: 1 } } : {}) });
  writeFileSync(join(cikti, ad + '.jpg'), Buffer.from(r.result.data, 'base64'));
  console.log('kaydedildi', ad);
}
async function kutu(secici, azami = 1400, pay = 12) {
  return js(`(() => { const e = ${secici}; const r = e.getBoundingClientRect();
    return { x: Math.max(0, r.left + scrollX - ${pay}), y: Math.max(0, r.top + scrollY - ${pay}),
             width: r.width + ${pay * 2}, height: Math.min(r.height + ${pay * 2}, ${azami}) }; })()`);
}
const sekme = async (id) => { await js(`Alpine.$data(document.body).tab = '${id}'; scrollTo(0, 0); 1`); await bekle(2500); };
const bolum = (id) => `document.querySelector("section[x-show=\\"tab === '${id}'\\"]")`;

await gonder('Page.enable');
await boyut(1360, 860);
await gonder('Page.navigate', { url: PANEL });
await bekle(3000);
await js(`localStorage.clear(); sessionStorage.clear(); navigator.serviceWorker.getRegistrations().then(rs => Promise.all(rs.map(r => r.unregister()))).then(() => 1)`);
await gonder('Page.reload'); await bekle(4000);
await kaydet('01-giris');

await js(`[...document.querySelectorAll('button')].find(b => b.textContent.includes('Tüm işlemler')).click(); 1`);
await bekle(5000);
await js('scrollTo(0, 0); 1'); await bekle(500);
await kaydet('02-panel');

await sekme('kantar');
await kaydet('03-kantar', await kutu(bolum('kantar') + '.children[0]', 1250));
await kaydet('04-teslimatlar', await kutu(`[...document.querySelectorAll('h2')].find(h => h.textContent.includes('Bugünkü Teslimatlar')).closest('.panel-kutu')`, 700));
await sekme('uretici');
await js(`(async () => { const d = Alpine.$data(document.body); await d.ureticiSec(d.ureticiler[0]); return 1; })()`);
await bekle(2000);
await kaydet('05-uretici', await kutu(bolum('uretici'), 1500));
await sekme('fiyat');
await kaydet('06-fiyat-depo', await kutu(bolum('fiyat'), 1500));
await sekme('sevkiyat');
await kaydet('07-sevkiyat', await kutu(bolum('sevkiyat'), 1100));
await sekme('alicilar');
await kaydet('08-alicilar', await kutu(bolum('alicilar'), 800));
await sekme('kullanicilar');
await kaydet('09-kullanicilar', await kutu(bolum('kullanicilar'), 1100));
await sekme('raporlar');
await bekle(2000);
await kaydet('13-raporlar', await kutu(bolum('raporlar'), 1900));

await sekme('kantar');
const fis = await js(`(async () => {
  const b = [...document.querySelectorAll('button.link')].find(x => x.textContent.trim() === 'Fiş' && x.offsetParent);
  if (!b) return false; b.click(); await new Promise(r => setTimeout(r, 2000));
  const f = [...document.querySelectorAll('.fis-termal')].find(e => e.offsetParent); if (f) f.id = 'rapor-fis'; return !!f; })()`);
if (fis) await kaydet('10-fis', await kutu(`document.getElementById('rapor-fis')`, 2200, 16));
await js(`Alpine.$data(document.body).modal = null; 1`);

// Mobil: üretici bakiye sorgusu (giriş yapmadan)
await js(`localStorage.clear(); sessionStorage.clear(); 1`);
await boyut(390, 844, 2, true);
await gonder('Page.reload'); await bekle(4000);
await js(`(async () => { const d = Alpine.$data(document.body); d.sorguEkraniAc();
  d.sorguForm.tc_kimlik_no = '10000000146'; d.sorguForm.telefon_son4 = '2233';
  await d.ureticiSorgula(); return !!d.sorguSonuc; })()`);
await bekle(1500);
await kaydet('12-mobil-sorgu', await kutu(`[...document.querySelectorAll('.panel-kutu')].find(e => e.offsetParent && e.textContent.includes('hesap özeti'))`, 1700, 10));

ws.close(); p.kill();
