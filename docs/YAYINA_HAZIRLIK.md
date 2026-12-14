# FıstıkKantar · Yayına hazırlık süreci ve görev listesi

> **Durum tarihi:** 14 Aralık 2026 · **Sürüm:** 2.18.3 (tablo) · Faz 1 → 2.19.0 · **Adres:** https://siirt-fistik.onrender.com
> Bu belge, "siteyi canlıya almadan önce kontrol edilecek 20 madde" listelerini FıstıkKantar'a uyarlar. Siteyi o gün tarayarak her maddenin **şu anki durumunu** yazar. Ardından adım adım bir yayın süreci verir.
> Teknik kurulum (Neon + Render) için: [YAYINLAMA.md](YAYINLAMA.md).

---

## 0. Önce önemli bir ayrım: FıstıkKantar bir "tanıtım sitesi" değil

Sosyal medyadaki listeler, ziyaretçi çekmek isteyen **pazarlama siteleri** için yazılmış. FıstıkKantar ise **giriş gerektiren bir iş paneli**: kantar memuru, muhasebeci ve yönetici kullanıyor, içinde üreticilerin TC kimlik numarası, telefonu ve alacakları var.

Bu yüzden maddeler iki yere dağılıyor:

| Yer | Ne olmalı | Hangi maddeler |
|---|---|---|
| **Tanıtım sayfası** (herkese açık, henüz yok) | Arama motorunda görünsün, ne olduğunu anlatsın, "Demo iste / Giriş yap" düğmesi olsun | CTA, meta başlık ve açıklama, Open Graph, sitemap, SSS, iletişim, analytics |
| **Panel** (giriş arkası, şu anki site) | Arama motoruna **girmesin**, hızlı ve güvenli olsun, kişisel veriyi korusun | noindex, güvenlik başlıkları, 404, formlar, erişilebilirlik, mobil, KVKK |

**Neden önemli:** Google, giriş formundan başka bir şey göstermeyen sayfaları birbirinin kopyası sayabilir ve arama sonuçlarına bu boş giriş ekranını koyabilir. Google'ın önerisi, giriş yapmamış ziyaretçiye içerikli bir tanıtım sayfası ve oradan bir giriş bağlantısı göstermek. ([kaynak](https://www.searchenginejournal.com/google-your-login-pages-may-be-hurting-your-seo-performance/555292/))

İki yayın hedefi var; öncelikler buna göre işaretlendi:

- **D (Demo):** Masterclass, jüri ve hoca. Sahte verilerle çalışan herkese açık demo.
- **P (Pilot):** Siirt'te gerçek bir alım merkezi, gerçek üretici verisi. KVKK maddeleri burada **zorunlu** hale gelir.

---

## 1. Mevcut durum: 20 madde (+ listelerde olmayan kritik olanlar)

Ölçüm 14.12.2026'da canlı siteye `curl` ile ve depo taranarak yapıldı.
**Durum işaretleri:** ✅ var · ⚠️ kısmen · ❌ yok · ➖ bu site için gerekmez.
**Öncelik:** P0 = yayından önce şart · P1 = ilk hafta · P2 = sonra.

### 1.1 Hukuki ve güven

| # | Madde | Durum | Bulgu | Ne yapılacak | Öncelik |
|---|---|---|---|---|---|
| 1 | Gizlilik politikası / **KVKK aydınlatma metni** | ❌ | Sitede KVKK metni yok. Sistem TC kimlik no, telefon ve ödeme bilgisi işliyor. | İki metin hazırlanmalı. **(a) Üretici aydınlatma metni:** fişte ve kayıtta gösterilir. **(b) Panel kullanıcı aydınlatma metni:** giriş sayfasından bağlantı verilir. İçerik KVKK m.10 ve Aydınlatma Tebliği'ne göre yazılmalı: veri sorumlusu, amaç, hukuki sebep, aktarılan taraflar, haklar. | D: P1 · **P: P0** |
| 2 | Kullanım koşulları | ❌ | Yok. | Kısa bir "Kullanım Koşulları" sayfası: hizmetin kapsamı, sorumluluk sınırı, hesap güvenliği. Demoda "örnek veridir, gerçek bilgi girmeyin" uyarısı. | D: P1 · P: P0 |
| 3 | Çerez onayı (banner) | ➖ | Site **hiç çerez kullanmıyor**. Oturum `sessionStorage`'da, ekran tercihleri `localStorage`'da tutuluyor. İkisi de hizmetin çalışması için zorunlu. | **Banner gerekmez.** KVKK Çerez Rehberi, giriş yapma gibi kullanıcının istediği hizmet için zorunlu çerez ve benzeri teknolojilerde açık rıza aramıyor. Gizlilik metninde yine de bir "Çerez ve yerel depolama" paragrafı olmalı. **Analytics eklenirse bu madde yeniden açılır** (bkz. #10). | ➖ |
| 4 | Verinin yurt dışında tutulması | ❌ | Veritabanı Neon'da, sunucu Render'da; ikisi de **ABD (Ohio)** bölgesinde. | Demoda sorun yok (sahte veri). **Pilotta** gerçek TC ve telefon verisi yurt dışına aktarılmış olur (KVKK m.9). Ya Kurul'un standart sözleşmesi imzalanıp Kurum'a bildirilmeli ya da veri Türkiye'deki bir sunucuya taşınmalı. Hukukçuya danışılmalı. | **P: P0** |
| 5 | İletişim bilgileri | ❌ | Panelde ve dokümanlarda iletişim yok. | Tanıtım sayfasına ve giriş ekranının altına: e-posta, Siirt Üniversitesi bağlantısı, KVKK başvuru adresi. | D: P1 |

### 1.2 Arama motoru ve paylaşım (SEO)

| # | Madde | Durum | Bulgu | Ne yapılacak | Öncelik |
|---|---|---|---|---|---|
| 6 | Meta başlık (title) | ✅ | `FıstıkKantar · Siirt Fıstığı Alım & Ödeme` | Tanıtım sayfasına ayrı ve daha açıklayıcı bir başlık. | — |
| 7 | Meta açıklama (description) | ❌ | Yok. | 150–160 karakterlik Türkçe açıklama. Örnek: "Siirt fıstığı alım merkezleri için kantar, kalite, fiyat ve üretici ödemesini tek kayıtta tutan sistem." | D: P1 |
| 8 | robots.txt | ❌ | `/robots.txt` 404 dönüyor (JSON hata). | Tanıtım sayfasına izin ver, `/api/` yolunu engelle, sitemap adresini yaz. **Dikkat:** Panelin aramada görünmemesi için robots.txt değil, `noindex` kullanılmalı. Google robots.txt içindeki noindex kuralını desteklemiyor, ayrıca robots.txt ile engellenen sayfadaki noindex'i göremiyor. ([Google](https://developers.google.com/search/docs/crawling-indexing/block-indexing)) | D: P1 |
| 9 | sitemap.xml | ❌ | 404. | Yalnızca herkese açık sayfaları listele: tanıtım, SSS, gizlilik, koşullar. Panel ekranları **listeye girmez**. | D: P2 |
| 10 | Canonical URL | ❌ | Yok. | Her herkese açık sayfaya `<link rel="canonical">`. Özel alan adı alınırsa canonical oraya işaret etmeli; `onrender.com` adresi yönlendirilmeli. | D: P2 |
| 11 | Open Graph / sosyal paylaşım görseli | ❌ | `og:` etiketi yok. Link WhatsApp'ta ve LinkedIn'de çıplak görünüyor. | `og:title`, `og:description`, `og:image` (1200×630, logo ve slogan), `og:locale=tr_TR`. Sunum ve e-postalarda link paylaşıldığı için **demoda bile değerli**. | D: P1 |
| 12 | Panelin aramada görünmemesi | ❌ | Panelde `noindex` yok. | Panel ve API yanıtlarına `X-Robots-Tag: noindex` başlığı (ya da `<meta name="robots" content="noindex">`). | D: P1 |
| 13 | llms.txt | ❌ | 404. | İsteğe bağlı. llms.txt, yapay zekâ araçlarına sitenin ne olduğunu anlatan bir markdown dosyası; tarama kontrolü sağlamaz. Etkisi henüz kanıtlanmamış. Tanıtım sayfasıyla birlikte 10 dakikalık bir iş. ([llmstxt.org](https://llmstxt.org/)) | P2 |
| 14 | Sık sorulan sorular | ❌ | Yok. | Tanıtım sayfasında 6–8 soru. Örnekler: "Kantarıma bağlanır mı?", "İnternet kesilirse ne olur?", "Verilerim nerede?", "Emanet fıstık nasıl tutuluyor?", "Fiyatı kim belirliyor?", "Ücreti ne?". | D: P2 |

### 1.3 Kullanıcı deneyimi

| # | Madde | Durum | Bulgu | Ne yapılacak | Öncelik |
|---|---|---|---|---|---|
| 15 | Net CTA (ilk ekranda) | ⚠️ | Panelin ilk ekranı giriş formu, yani "Giriş yap" düğmesi var. Ama ilk kez gelen biri ürünün ne olduğunu göremiyor. | Tanıtım sayfasının ilk ekranında tek bir ana düğme: **"Canlı demoyu aç"**. Yanında ikincil düğme: "Bize ulaşın". | D: P1 |
| 16 | Sabit mobil CTA | ➖ | Panelde gerekmez. | Yalnızca tanıtım sayfasında, mobilde alta sabit "Demoyu aç" düğmesi. | P2 |
| 17 | Mobil görünüm | ✅ | `viewport` etiketi var. Tailwind'in `sm`/`lg` kırılımları kullanılıyor, yan menü daraltılabiliyor. | Gerçek bir Android telefonda kantar, fiş ve rapor ekranlarını baştan sona deneyin. Telefon testini otomatik testler yerine koyamaz. | D: P1 |
| 18 | Formların çalışması ve form hataları | ✅ | Sunucu her girdiyi doğruluyor. 141 sözleşme testi ve 42 JUnit testi hata durumlarını da kapsıyor. | Kontrol listesi (bkz. §3): boş gönderim, hatalı TC, aynı plakayla iki kez tartım, bağlantı koptuğunda ne oluyor. | D: P1 |
| 19 | Yükleniyor durumları | ⚠️ | Panelde var. **Asıl sorun Render'ın uyku ekranı:** 15 dakika kimse girmezse sunucu uyuyor ve ilk açılış 30–60 saniye sürüyor. | Kısa vadede: her 10–14 dakikada siteye istek atan bir zamanlayıcı (GitHub Actions ya da UptimeRobot). Pilotta: ücretli plan (uyumaz). | **D: P0** |
| 20 | Teşekkür sayfası | ➖ | Panelde form sonrası bildirim var. | Tanıtım sayfasına "Bize ulaşın" formu eklenirse, gönderimden sonra bir teşekkür ekranı göster. | P2 |
| 21 | Özel 404 sayfası | ❌ | Tarayıcıda yanlış bir adres açılınca ham JSON çıkıyor: `{"status":404,"error":"Not Found"...}`. | HTML isteyen tarayıcıya markalı bir 404 sayfası ("Aradığınız sayfa yok · Ana sayfaya dön"). `/api/` istekleri JSON dönmeye devam etmeli. | **D: P0** |
| 22 | Kırık linkler | ❓ | Henüz taranmadı. | Yayın öncesi otomatik link taraması (bkz. §3). README ve rapordaki dış bağlantılar dahil. | D: P1 |
| 23 | Favicon | ✅ | 64 px PNG, apple-touch-icon, 192/512 ikonlar ve `manifest.json` var. | Küçük eksik: `/favicon.ico` 404 dönüyor. Bazı tarayıcılar ve botlar doğrudan bu adresi istiyor; bir `.ico` eklenmeli. | P2 |

### 1.4 Hız, erişilebilirlik ve ölçüm

| # | Madde | Durum | Bulgu | Ne yapılacak | Öncelik |
|---|---|---|---|---|---|
| 24 | Site hızı | ⚠️ | Sunucu uyanıkken ana sayfa ~0,7–0,8 s'de geliyor. HTML 157 KB (sıkıştırılmış 34 KB). **Ama:** (a) Tailwind'in tarayıcıda çalışan "Play CDN" sürümü kullanılıyor (124 KB gzip), oysa Tailwind bunun üretim için olmadığını söylüyor ([Tailwind](https://tailwindcss.com/docs/installation/play-cdn)). (b) Tüm Lucide ikon paketi yükleniyor (81 KB gzip). (c) Tüm statik dosyalar `Cache-Control: no-cache` ile geliyor; her ziyarette yeniden doğrulanıyor. | (a) Tailwind CSS'i derleme adımında üret (tek ve küçük bir `.css`). (b) Yalnızca kullanılan ikonları paketle. (c) Sürüm numaralı (`?v=`) dosyalara 1 yıllık önbellek. Hedef: Core Web Vitals "iyi" eşikleri, yani LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 ([web.dev](https://web.dev/articles/defining-core-web-vitals-thresholds)). | D: P1 |
| 25 | Optimize görseller | ✅ | Logolar WebP (en büyüğü 39 KB). | Tanıtım sayfasına eklenecek ekran görüntüleri de WebP olmalı ve `width`/`height` verilmeli (CLS'yi önler). | — |
| 26 | Görsel alt metinleri | ✅ | Şablonlardaki tüm `<img>` etiketlerinde `alt` var. | Tanıtım sayfasındaki görsellere de eklenmeli. | — |
| 27 | Erişilebilirlik | ⚠️ | `lang="tr"` var, bazı düğmelerde `aria-label` var. Sistemli bir tarama yapılmadı. | Lighthouse ve axe ile tarayın. Klavyeyle tüm akışı deneyin (Tab ile kantar → fiş). Renk kontrastını kontrol edin. Hedef WCAG 2.2 AA. Kantar memuru sahada, güneş altında telefondan bakabilir; kontrast burada gerçekten önemli. | D: P1 |
| 28 | Analytics | ❌ | Yok. | Tanıtım sayfası için **çerezsiz** bir araç seçin (örneğin Cloudflare Web Analytics, Plausible ya da Umami); böylece çerez banner'ı gerekmez. Panelde kişisel veri içeren ekranlar izlenmemeli. Araç çerez kullanıyorsa #3 yeniden açılır ve açık rıza gerekir. | D: P2 |

### 1.5 Listelerde olmayan ama bu site için kritik olanlar

| # | Madde | Durum | Bulgu | Ne yapılacak | Öncelik |
|---|---|---|---|---|---|
| 29 | HTTPS ve yönlendirme | ✅ | HTTP → HTTPS 301, HSTS 1 yıl. | — | — |
| 30 | Güvenlik başlıkları | ⚠️ | Var: `X-Frame-Options: DENY`, `nosniff`, HSTS. Yok: **Content-Security-Policy**, `Referrer-Policy`, `Permissions-Policy`. | CSP ekle (bkz. #24a: Tailwind Play CDN sıkı bir CSP'yi zorlaştırır; önce derlemeye geçin). `Referrer-Policy: strict-origin-when-cross-origin`. | D: P1 · P: P0 |
| 31 | API dokümanı açıkta | ⚠️ | `/docs` herkese açık Swagger'a yönleniyor. | Demoda bilinçli olarak açık (jüri inceleyebilsin). **Pilotta** `API_DOKUMANI=false` yapılmalı; ayar zaten mevcut. | P: P0 |
| 32 | Demo verisi ve hesapları | ⚠️ | `DEMO_VERISI=true`, demo hesapları herkese açık. | Demoda kalsın, ama giriş ekranında "Bu bir demodur, gerçek kişisel veri girmeyin" uyarısı gösterilsin. Pilotta: demo kapalı, demo hesapları silinmiş, yönetici şifresi değiştirilmiş. | D: P1 · P: P0 |
| 33 | Gizli anahtarlar | ✅ | `DATABASE_URL`, `JWT_SECRET` ve Telegram token ortam değişkenlerinde tutuluyor; `.env` depoda değil. | Pilot öncesi `JWT_SECRET` yenilenmeli ve demo ortamıyla aynı olmamalı. | P: P0 |
| 34 | Yedekleme ve geri dönüş | ❓ | Neon'un zamana göre geri yükleme süresi ücretsiz planda kısa. | Pilotta günlük `pg_dump` yedeği ve bir kez **geri yükleme denemesi**. Kötü bir sürümde geri dönmek için Render'daki "önceki deploy'a dön" adımını bir kez deneyin. | P: P0 |
| 35 | İzleme ve hata bildirimi | ⚠️ | Telegram bildirimi var. Kesinti izleme yok. | Uptime izleme (#19'daki zamanlayıcı bunu da yapar) ve hata loglarına haftalık bakış. | D: P1 |
| 36 | Giriş denemesi sınırı | ❓ | Kontrol edilmedi. | Aynı hesaba art arda başarısız girişleri yavaşlat ya da geçici kilitle. Kaba kuvvet saldırısına karşı. | P: P0 |

---

## 2. Yayına alma süreci (adım adım)

```mermaid
flowchart LR
    A["Faz 1<br/>Hızlı teknik düzeltmeler"] --> B["Faz 2<br/>Tanıtım sayfası + SEO"]
    B --> C["Faz 3<br/>KVKK ve hukuki metinler"]
    C --> D["Faz 4<br/>Hız ve erişilebilirlik"]
    D --> E["Faz 5<br/>Yayın günü kontrolü"]
    E --> F["Faz 6<br/>Yayın sonrası izleme"]
    C -. "pilot için zorunlu" .-> G["Pilot hazırlığı<br/>(gerçek veri)"]
```

### Faz 1 · Hızlı teknik düzeltmeler (demo için) — ✅ v2.19.0'da yapıldı
- [x] Render uyku sorunu: `.github/workflows/uyanik-tut.yml` 10 dakikada bir `/saglik` adresine istek atıyor; site 3 denemede yanıt vermezse görev kırmızıya düşüyor ve GitHub e-posta gönderiyor (#19, #35)
- [x] Tarayıcıya markalı 404 sayfası (`app/templates/404.html`, Java'da `static/error/404.html`); API istemcileri JSON almaya devam ediyor (#21)
- [x] Tüm yanıtlarda `X-Robots-Tag: noindex` (#12)
- [x] `robots.txt` (`/api/` kapalı, panel taramaya açık ki noindex görülsün) ve `/favicon.ico` (#8, #23)
- [x] Meta açıklama, Open Graph ve Twitter kartı; 1200×630 paylaşım görseli `static/img/paylasim.png` (#7, #11)
- [x] Giriş ekranında "Bu bir demodur" uyarısı ve proje sayfası bağlantısı (#32, #5, kısmen: gerçek bir iletişim e-postası eklenmeli)
- [x] `Referrer-Policy: strict-origin-when-cross-origin` ve `Permissions-Policy` (kamera, mikrofon, konum, ödeme, USB kapalı; Web Serial yalnızca bu site için açık) (#30)
- [x] Önbellek: sürüm numaralı dosyalar 1 yıl, diğer statik dosyalar 1 gün, HTML ve API her seferinde sunucudan (#24c)
- [x] Testler: `tests/test_yayin.py` (8 test, Python ve Java'da aynı)

### Faz 2 · Tanıtım sayfası ve SEO (~2–3 gün)
- [ ] `/` adresinde herkese açık tanıtım sayfası; panel `/panel` adresine taşınır. Sayfada: problem, çözüm (3 adım), ekran görüntüleri, SSS, iletişim. İlk ekranda tek bir ana CTA: "Canlı demoyu aç" (#15, #14)
- [ ] Tanıtım sayfası için canonical, `sitemap.xml`, `llms.txt` (#9, #10, #13)
- [ ] Mobilde sabit CTA (#16)
- [ ] Google Search Console'a site ekle, sitemap'i gönder
- [ ] Linki WhatsApp ve LinkedIn'de paylaşıp önizlemeyi kontrol et

### Faz 3 · KVKK ve hukuki metinler (pilot için zorunlu)
- [ ] Üretici aydınlatma metni: fişte kısa hali, tam hali bağlantıda (#1)
- [ ] Panel kullanıcı aydınlatma metni ve "Çerez ve yerel depolama" paragrafı (#1, #3)
- [ ] Kullanım koşulları (#2)
- [ ] Veri konumu kararı: yurt dışı aktarım için standart sözleşme + Kurum'a bildirim **ya da** Türkiye'de barındırma (#4)
- [ ] VERBİS kayıt yükümlülüğü ve muafiyet durumunu kontrol et
- [ ] Saklama ve imha süresi: üretici kaydı kaç yıl tutulacak? Vergi mevzuatıyla birlikte belirlenir
- [ ] Açık rıza gerekiyorsa (örneğin SMS ile pazarlama) aydınlatma metninden **ayrı** bir metin hazırla
- [ ] Metinleri bir hukukçuya kontrol ettir. Bu belge hukuki görüş değildir

### Faz 4 · Hız ve erişilebilirlik (~2 gün)
- [ ] Tailwind Play CDN → derlenmiş CSS (#24a); ardından Content-Security-Policy (#30)
- [ ] Lucide ikonlarını yalnızca kullanılanlarla paketle (#24b)
- [ ] Lighthouse (mobil): Performans ≥ 90, Erişilebilirlik ≥ 95 hedefi
- [ ] axe taraması, klavyeyle tam akış ve kontrast kontrolü (#27)

### Faz 5 · Yayın günü kontrolü (go / no-go)
Bu kutuların hepsi işaretlenmeden yayın duyurusu yapılmaz:
- [ ] Tüm testler yeşil: JUnit, sözleşme testleri (`--java`), PG testleri
- [ ] Site sıcak: açılış < 2 s; soğuk başlangıç zamanlayıcısı çalışıyor
- [ ] Gerçek bir telefonda tam akış: giriş → tartım → fiş → ödeme → rapor
- [ ] Yanlış bir adres markalı 404 gösteriyor; `/robots.txt` 200 dönüyor
- [ ] Link taraması 0 kırık bağlantı
- [ ] Paylaşım önizlemesi doğru görünüyor
- [ ] (Pilot) Demo verisi kapalı, `API_DOKUMANI=false`, `JWT_SECRET` yeni, yedekten geri yükleme denendi, KVKK metinleri yayında

### Faz 6 · Yayın sonrası (ilk 2 hafta)
- [ ] Günlük: uptime ve hata logları
- [ ] Haftalık: Search Console'da kapsam ve hata raporu, analytics özeti
- [ ] Kullanıcı geri bildirimleri: ilk alım merkezinden bir haftalık not
- [ ] İkinci Lighthouse ölçümü ve önceki ölçümle karşılaştırma

---

## 3. Kontrol komutları (her yayında tekrar)

```powershell
# Durum kodları: ana sayfa 200, robots 200, yanlış adres 404 (HTML)
$U = "https://siirt-fistik.onrender.com"
"/", "/robots.txt", "/sitemap.xml", "/olmayan-sayfa" | ForEach-Object { try { (Invoke-WebRequest "$U$_" -Method Head).StatusCode } catch { $_.Exception.Response.StatusCode.value__ } }

# Güvenlik ve önbellek başlıkları
(Invoke-WebRequest $U -Method Head).Headers
```

- **Kırık link taraması:** `npx linkinator https://siirt-fistik.onrender.com --recurse`
- **Hız ve erişilebilirlik:** Chrome → Geliştirici Araçları → Lighthouse → Mobil
- **Paylaşım önizlemesi:** Linki kendinize WhatsApp'tan gönderin

---

## 4. Kaynaklar

- KVKK, [Çerez Uygulamaları Hakkında Rehber](https://kvkk.gov.tr/Icerik/7353/Cerez-Uygulamalari-Hakkinda-Rehber): zorunlu çerezlerde açık rıza aranmaması
- KVKK, [100 Soruda Kişisel Verilerin Korunması Kanunu](https://www.kvkk.gov.tr/Icerik/4239/100-Soruda-Kisisel-Verilerin-Korunmasi-Kanunu)
- Alomaliye, [aydınlatma metni ile açık rıza metninin ayrı düzenlenmesi (İlke Kararı, Mart 2026)](https://www.alomaliye.com/2026/03/24/kvkkdan-yeni-ilke-karari-acik-riza-metni-ile-aydinlatma-metni-artik-ayri-duzenlenmeli/)
- Google Search Central, [noindex ile dizine eklemeyi engelleme](https://developers.google.com/search/docs/crawling-indexing/block-indexing)
- Search Engine Journal, [giriş sayfaları ve SEO](https://www.searchenginejournal.com/google-your-login-pages-may-be-hurting-your-seo-performance/555292/)
- web.dev, [Core Web Vitals eşikleri](https://web.dev/articles/defining-core-web-vitals-thresholds)
- Tailwind CSS, [Play CDN: yalnızca geliştirme için](https://tailwindcss.com/docs/installation/play-cdn)
- [llmstxt.org](https://llmstxt.org/): llms.txt önerisi
