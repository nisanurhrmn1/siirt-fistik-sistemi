# FıstıkKantar · Güvenlik kontrolü (27 madde)

> **Tarih:** 14 Aralık 2026 · **Geçerli sürüm:** 2.24.0 · **Kapsam:** Java/Spring Boot sürümü (canlıdaki), Python prototipi, panel ön yüzü, depo ve git geçmişi.
> Kontrol listesi: Doruk Yalçınsoy, "Vibe Coding Güvenlik Kontrol Listesi: 27 Madde". Her madde koda ve canlı siteye karşı denendi.
> Yayına hazırlık listesi için: [YAYINA_HAZIRLIK.md](YAYINA_HAZIRLIK.md).
> **Bu belge kodla birlikte güncellenir:** kurallar [YAYINA_HAZIRLIK.md §5](YAYINA_HAZIRLIK.md#5-belgeler-nasıl-güncel-kalır); tutarlılığı `tests/test_belgeler.py` denetler.

**Durum:** ✅ uygun · 🔧 bu kontrolde düzeltildi · ⚠️ açık nokta var · ➖ bu sistemde yok

## Özet

- 27 maddenin 22'si uygun ya da bu kontrolde düzeltildi, 5'i bu sistemde yok (ödeme, dosya yükleme, şifre sıfırlama linki, çerez, `PUBLIC_` değişkenleri).
- Bu kontrolde düzeltilenler: **Spring Boot 3.3.5 → 3.5.16** (3.3 serisi artık güvenlik yaması almıyor), Excel raporunda **formül enjeksiyonu**, herkese açık **hesap talebinde IP sınırı**, **hatalı giriş kaydı**, markalı **hata sayfası**, esbuild açığı.
- Açık kalan teknik nokta yok. Son kapanan: IP sınırlarının sahte `X-Forwarded-For` başlığıyla atlatılabilmesi (#12, v2.23.0).
- **Yayın kararı:** Demo için uygun. Pilot için önce [YAYINA_HAZIRLIK.md](YAYINA_HAZIRLIK.md) §4'teki pilot maddeleri.

## 27 madde

| # | Kontrol | Durum | Bulgu ve kanıt |
|---|---|---|---|
| 1 | Sağlam kimlik doğrulama | ✅ | Şifre sunucuda doğrulanır, 8 saatlik imzalı JWT (HS256) verilir; her API isteğinde imza ve süre sunucuda kontrol edilir. Pasif ve onay bekleyen hesap giremez. |
| 2 | API anahtarlarını gizle | ✅ | Telegram token, veritabanı adresi ve JWT anahtarı yalnızca ortam değişkeninde. Tarayıcıya giden JS'te anahtar yok. |
| 3 | Veritabanı yetkisi | ✅ | Tek alım merkezi, rol bazlı yetki: her uç `Yetki` ile rol kontrolü yapar (`tests/test_guvenlik.py`: kantar memuru ödeme yapamaz, muhasebe tartım yapamaz vb.). Halka açık üretici sorgusu yalnızca T.C. + telefonun son 4 hanesi eşleşen üreticinin özetini döndürür, ad maskelenir. |
| 4 | HTTPS zorunlu | ✅ | HTTP → HTTPS 301, HSTS 1 yıl. |
| 5 | Şifre hash'leme | ✅ | bcrypt (`PasswordEncoder`). Şifre hiçbir yanıtta, logda ya da Telegram mesajında yok (testli). |
| 6 | Sunucuda doğrulama | ✅ | Tüm istekler Bean Validation + iş kuralları ile sunucuda doğrulanır (T.C., VKN, IBAN, telefon, miktar aralıkları); 422 ve alan adıyla hata döner. |
| 7 | XSS koruması | ✅ | Alpine `x-text` metni kodlar. `x-html` yalnızca kendi ürettiğimiz SVG grafiklerde, oradaki metinler `svgMetin()` ile kodlanır. Telegram mesajında HTML kaçışı testli. Ek katman: CSP satır içi betiği yasaklar. |
| 8 | Kayıt ve izleme | 🔧 | **Önce:** hatalı giriş loglanmıyordu. **Şimdi:** her hatalı giriş kullanıcı adı, IP ve deneme sayısıyla (şifresiz) `WARN` olarak, kilitlenme ayrıca loglanıyor. Bakiye sorgusunda T.C. loglanmaz. Kesinti izleme: GitHub Actions 10 dakikada bir. |
| 9 | Yönetim yolları | ✅ | Kullanıcı yönetimi, fiyat, iptal gibi işlemlerde rol her istekte sunucuda kontrol edilir; arayüzde düğmeyi gizlemek tek koruma değil. |
| 10 | SQL injection | ✅ | Tüm sorgular JPA parametreli. Birleştirilen iki yerde yalnızca koddaki sabit alan adları var, kullanıcı değeri her zaman `setParameter` ile gider. |
| 11 | Ortam değişkenleri | ➖ | `PUBLIC_`/`NEXT_PUBLIC_` gibi tarayıcıya açılan değişken yok; ön yüz derleme adımı ortam değişkeni okumaz. |
| 12 | Rate limiting | 🔧 | **Var:** giriş (kullanıcı adı başına 10, IP başına 30 / 15 dk), üretici sorgusu (T.C. başına 5, IP başına 60 / 15 dk), hesap talebi (IP başına 3 / saat), ayrıca toplam bekleyen talep tavanı. Hepsi 429 döner. **Düzeltilen açık (v2.23.0):** IP önceden `X-Forwarded-For` başlığının ilk (istemcinin yazabildiği) değerinden okunuyordu; başlığın soluna her seferinde başka adres yazan biri IP sayacını atlatabiliyordu. Artık `web/IstemciAdresi.java` ham bağlantıya bakar: başlık yalnızca iç ağdan (Render'ın vekili) gelen bağlantıda okunur ve zincir **sağdan** okunur (vekilin eklediği değer). **Canlıda ölçüldü (v2.23.1):** istek Cloudflare → Render iç vekili yolunu izliyor; Cloudflare `CF-Connecting-IP`'ye gerçek adresi kendisi yazıyor ve istemcinin gönderdiği bu başlığı reddediyor (hata 1000). Bu yüzden adres `CF-Connecting-IP`'den, yoksa zincirde sondan 3. değerden okunur (ayar: `fistik.istemci-ip.baslik`, `fistik.istemci-ip.vekil-sayisi`). Yönetici `/api/v1/yonetim/istemci-adresi` ile kendi isteğinde ne geldiğini görür. Testler: `IstemciAdresiTest`, `test_sahte_x_forwarded_for_ile_ip_siniri_atlatilamaz`. |
| 13 | CORS | ✅ | CORS hiç açılmamış: tarayıcı başka sitelerin bu API'ye kimlik bilgisiyle istek atmasına izin vermez. Panel ve API aynı adreste. |
| 14 | Güvenlik başlıkları | ✅ | CSP (satır içi betik yok, `object-src 'none'`, `frame-ancestors 'none'`), HSTS, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`. Testli (`tests/test_yayin.py`). |
| 15 | Oturum çerezleri | ➖ | Çerez kullanılmıyor; token `sessionStorage`'da (sekme kapanınca silinir). Bunun bedeli: XSS olursa token okunabilir. Bu yüzden #7 ve CSP birlikte önemli. |
| 16 | CSRF | ✅ | Token çerezde değil, her istekte `Authorization` başlığıyla elle gönderiliyor; başka bir site bu başlığı ekleyemez. Bu yüzden Spring CSRF koruması bilinçli olarak kapalı. |
| 17 | Şifre sıfırlama | ➖ | E-postayla sıfırlama linki yok. Şifreyi yönetici sıfırlar; geçici şifreyle giren kullanıcı ilk girişte şifresini değiştirmek zorunda (`sifre_degistirmeli`). |
| 18 | Dosya yükleme | ➖ | Sistemde dosya yükleme yok. |
| 19 | Fiyat ve ödeme | ✅ | Online ödeme yok. Fiyat ve hakediş tamamen sunucuda hesaplanır: istemcinin gönderdiği tutar kullanılmaz, tartım anında günlük fiyat sunucuda kilitlenir. |
| 20 | Debug kapalı | 🔧 | Hata yanıtları iç ayrıntı (yığın izi, SQL) göstermiyor; 500'de genel mesaj. **Yeni:** tarayıcıya Spring'in "Whitelabel Error Page" yerine markalı 4xx/5xx sayfası. `/actuator`, `/h2-console` yok (canlıda 404). |
| 21 | Bağımlılık açıkları | 🔧 | **Spring Boot 3.3.5 → 3.5.16**, springdoc 2.6.0 → 2.8.17 (3.3 serisinin açık kaynak desteği bitti; Tomcat ve Spring'in sonraki güvenlik düzeltmeleri geldi). `npm audit`: esbuild açığı (yalnızca geliştirme sunucusu) 0.28.2 ile kapandı → **0 açık**. |
| 22 | Kullanılmayan paketler | 🔧 | Tailwind Play CDN ve tüm Lucide paketi v2.21.0'da kaldırıldı. Bağımlılıklar küçük ve kullanılıyor. |
| 23 | Açıkta kalan dosyalar | ✅ | Canlıda `/.env`, `/.git/config`, `/application.properties`, `/pom.xml`, `/docker-compose.yml`, `/actuator` → 404. `.env` git'e hiç girmemiş. |
| 24 | Git geçmişi | ✅ | Tüm geçmiş tarandı (veritabanı adresi, Telegram token biçimi, JWT anahtarı, özel anahtar). Bulunanlar yalnızca örnek değerler: Telegram'ın kendi belgelerindeki örnek token (testte), `kendi-sifreniz`, `********`. |
| 25 | Sızan anahtar | ✅ | Sızan anahtar bulunmadı. Prosedür: önce sağlayıcıda iptal (Neon şifre sıfırlama, BotFather `/revoke`, yeni `JWT_SECRET` tüm oturumları düşürür), sonra yenisini Render'a gir. |
| 26 | Kapsamlı inceleme | ✅ | Bu belge: kimlik, anahtarlar, veri, ödeme, ağ, dosyalar, girdiler ve paketler birlikte. |
| 27 | Test ve raporlama | ✅ | 162 sözleşme testi (Java), 43 Python, 44 JUnit. Yeni testler: giriş kilidi, hesap talebi sınırı, CSV formül enjeksiyonu, CSP, güvenlik başlıkları. |

## Bu kontrolde ayrıca bulunan

- **Excel formül enjeksiyonu (CSV):** Gün sonu raporunda üretici adı gibi serbest metin `=HYPERLINK(...)` ile başlarsa Excel'de formül olarak çalışabiliyordu. Artık `=`, `+`, `-`, `@`, sekme ve satır başıyla başlayan metinlerin önüne `'` konuyor; sayılar (eksi tutarlar dahil) değişmiyor. (`CsvRaporuTest`)
- **Hesap talebi kötüye kullanımı:** Giriş gerektirmeyen bu uç, bekleyen talep tavanını doldurup gerçek talepleri engellemek ve yöneticiye Telegram mesajı yağdırmak için kullanılabiliyordu. Artık IP başına saatte 3 talep.

- **Çift kayıt (v2.24.0):** Sevkiyat formunda gönderim sırasında kilit yoktu; yavaş bağlantıda çift tıklama ya da iki kez F9 iki irsaliye kesip silo stoğunu iki kez düşürebiliyordu. Sevkiyat ve kantar fişi artık işlem sürerken ikinci kez gönderilmiyor. Emanet satışında, miktar değişince eski önizleme tutarı silinir ve "Sat" düğmesi yeni önizleme gelene kadar kapalı kalır.

## Her yayında tekrar

```powershell
npm audit
cd java-backend; .\mvnw -q package; cd ..
git log -p --all | Select-String -Pattern "postgres(ql)?://[^ ]*:[^ @*]+@", "[0-9]{8,10}:AA[A-Za-z0-9_-]{30,}"
```
