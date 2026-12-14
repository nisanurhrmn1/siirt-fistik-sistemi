// Panelde kullanılan Lucide ikonlarını tek küçük pakette toplar (tüm Lucide paketi ~350 KB yerine).
// Şablonlar ve app.js'teki data-lucide="ad" değerleri taranır; çıktı: app/static/js/ikonlar.js
// Çalıştırma: npm run derle:ikon  (yeni bir ikon eklediğinizde yeniden çalıştırın)
import { readFileSync, readdirSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { build } from 'esbuild';
import * as lucide from 'lucide';

const KAYNAKLAR = ['app/static/js/app.js'];
const gez = (klasor) => readdirSync(klasor, { withFileTypes: true }).forEach((d) => {
  const yol = join(klasor, d.name);
  if (d.isDirectory()) gez(yol); else if (d.name.endsWith('.html')) KAYNAKLAR.push(yol);
});
gez('app/templates');

const adlar = new Set();
for (const dosya of KAYNAKLAR) {
  for (const m of readFileSync(dosya, 'utf8').matchAll(/data-lucide="([a-z0-9-]+)"/g)) adlar.add(m[1]);
}
const pascal = (ad) => ad.replace(/(^|-)([a-z0-9])/g, (_, __, h) => h.toUpperCase());
const eksik = [...adlar].filter((ad) => !lucide.icons[pascal(ad)]);
if (eksik.length) { console.error('Lucide\'de bulunamayan ikonlar:', eksik.join(', ')); process.exit(1); }

const liste = [...adlar].sort().map(pascal);
const gecici = mkdtempSync(join(tmpdir(), 'ikon-'));
const giris = join(gecici, 'giris.js');
writeFileSync(giris, `import { createIcons, ${liste.join(', ')} } from 'lucide';
const icons = { ${liste.join(', ')} };
// app.js'in kullandığı lucide.createIcons(...) arayüzü korunur
window.lucide = { icons, createIcons: (secenek = {}) => createIcons({ icons, ...secenek }) };
`);
await build({ entryPoints: [giris], bundle: true, minify: true, format: 'iife', outfile: 'app/static/js/ikonlar.js',
  nodePaths: [join(process.cwd(), 'node_modules')], banner: { js: `/* Lucide v0.468.0 (ISC) — ${liste.length} ikon: npm run derle:ikon */` }, logLevel: 'warning' });
rmSync(gecici, { recursive: true, force: true });
console.log(`${liste.length} ikon paketlendi → app/static/js/ikonlar.js`);
