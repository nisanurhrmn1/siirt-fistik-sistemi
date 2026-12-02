// HTML → PDF (headless Chrome, Page.printToPDF). Kullanım: node pdf.mjs <chrome.exe> <profil> <html> <pdf> [altbilgi:1|0]
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const [chrome, profil, html, pdf, altbilgi] = process.argv.slice(2);
const p = spawn(chrome, ['--headless=new', '--remote-debugging-port=9335', `--user-data-dir=${profil}`, '--no-first-run',
  '--allow-file-access-from-files', 'about:blank']);
const bekle = (ms) => new Promise((r) => setTimeout(r, ms));
let hedef;
for (let i = 0; i < 40 && !hedef; i++) {
  await bekle(250);
  try { hedef = (await (await fetch('http://127.0.0.1:9335/json')).json()).find((t) => t.type === 'page'); } catch {}
}
const ws = new WebSocket(hedef.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let n = 0; const bekleyen = new Map();
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (bekleyen.has(m.id)) { bekleyen.get(m.id)(m); bekleyen.delete(m.id); } });
const gonder = (method, params = {}) => new Promise((r) => { const id = ++n; bekleyen.set(id, r); ws.send(JSON.stringify({ id, method, params })); });

await gonder('Page.enable');
await gonder('Page.navigate', { url: pathToFileURL(html).href });
await bekle(2500);
const r = await gonder('Runtime.evaluate', { expression: 'document.fonts.ready.then(() => [...document.fonts].filter(f => f.status === "loaded").length)', awaitPromise: true, returnByValue: true });
console.log('yüklenen yazı tipi:', r.result.result.value);
const yazi = 'font-family: Segoe UI, sans-serif; font-size: 7.5pt; color: #718096; width: 100%; padding: 0 17mm; display: flex; justify-content: space-between;';
const sonuc = await gonder('Page.printToPDF', {
  printBackground: true, preferCSSPageSize: true,
  displayHeaderFooter: altbilgi === '1',
  headerTemplate: '<div></div>',
  footerTemplate: `<div style="${yazi}"><span>Siirt Fıstığı Alım ve Üretici Ödeme Sistemi · Proje Raporu</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`,
});
if (!sonuc.result) throw new Error(JSON.stringify(sonuc));
writeFileSync(pdf, Buffer.from(sonuc.result.data, 'base64'));
console.log('yazıldı', pdf);
ws.close(); p.kill();
