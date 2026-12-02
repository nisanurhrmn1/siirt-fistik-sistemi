# 05 · Modülerlik ve Mimari (C4)

> BMH-405 Yazılım Mühendisliği · Blok III — Hafta 7 (modülerlik), Hafta 8 (mimari ve kalite), Hafta 9 (kararlar ve ortak dil)
> İlgili belgeler: [04 Durum makineleri](04_DURUM_MAKINELERI_VE_SOZLESMELER.md) · [06 Mimari karar kayıtları](06_MIMARI_KARAR_KAYITLARI_ADR.md) · [UML](UML.md) · [ER](ER.md)

Bu belge sistemin **nasıl parçalara ayrıldığını, parçaların neyi gizlediğini ve bu yapının hangi kalite niteliklerini neye karşılık satın aldığını** anlatır. Kodda olmayan bir yapı anlatılmaz: her modülün koddaki karşılığı yazılıdır; hedeflenip henüz ulaşılmayan yerler "dürüst sınır" olarak işaretlenmiştir.

---

## 1. Mimari stil: katmanlı modüler monolit, dış sınırlarda port & bağdaştırıcı

Sistem **tek bir dağıtım birimidir** (tek Spring Boot uygulaması, tek veritabanı) ama içi, sorumluluğu ve değişme nedeni ayrı paketlere bölünmüştür. Dış dünyayla konuşulan her noktada (SMS, Telegram, kantar indikatörü) bir **port** (arayüz) ve onun **bağdaştırıcıları** vardır; çekirdek, karşı tarafın hangi sağlayıcı olduğunu bilmez.

| Paket | Katman / rol | İçerik |
|---|---|---|
| `api` | Gelen bağdaştırıcı (REST) | Kontrolcüler, istek / yanıt kayıtları, doğrulama, hata eşlemesi, rol kuralları |
| `servis` | Uygulama servisleri (kullanım senaryoları) | Tartım, finans, fiyat, sevkiyat, rapor; işlem (transaction) sınırı burada |
| `kural` | Alan kuralları (çekirdek) | `Kurallar` (fiyat kilidi, hakediş, mahsup, emanet, silo), `Dogrulama` (T.C., IBAN, para, saat) |
| `alan` | Alan modeli | JPA varlıkları, durum `enum`'ları ve geçiş tablosu (`TicketStatus`) |
| `sms`, `bildirim` | Giden portlar ve bağdaştırıcılar | `SmsSaglayici` → Netgsm / Simülasyon; Telegram Bot API |
| `config`, `web` | Altyapı | Güvenlik (JWT), ortam değişkenleri, OpenAPI |
| PostgreSQL | Veri ve son savunma hattı | Şema (Flyway V1–V11), tetikleyiciler, CHECK / EXCLUDE kısıtları, görünümler |

**Bağımlılık yönü:** `api → servis → kural → alan`. Alan ve kural katmanı `api`'yi, HTTP'yi ya da SMS / Telegram sağlayıcısını tanımaz.

> **Dürüst sınır — tam hexagonal değil.** Gerçek bir altıgen mimaride çekirdek (alan kuralları) veritabanını bir port arkasından görür. Bu sistemde `Kurallar`, JPA `EntityManager`'ı doğrudan kullanır; yani çekirdek kalıcılık teknolojisine bağlıdır. Port & bağdaştırıcı ayrımı **dış sistemlerde** (SMS, Telegram, kantar) uygulanmıştır, **kalıcılıkta** uygulanmamıştır. Bu bilinçli bir ödünleşimdir: para ve stok kurallarının bir kısmı zaten veritabanı tetikleyicilerinde yaşar ([ADR-004](06_MIMARI_KARAR_KAYITLARI_ADR.md#adr-004)); veritabanını soyutlamak bu kuralları iki yerde tutmayı zorlaştırırdı. Ayrıca `Kurallar` 803 satırla büyük bir sınıftır; fiyat, hakediş ve silo kurallarını ayrı sınıflara bölmek bir sonraki yeniden düzenleme adayıdır.

### 1.1 ISO/IEC 25010 kalite nitelikleri ve ödünleşimler

| Nitelik (ISO/IEC 25010) | Neden bu sistem için önemli | Mimari yanıt | Kanıt |
|---|---|---|---|
| **Güvenilirlik** — olgunluk, hata toleransı | Para ve stok hatası doğrudan üreticinin ya da merkezin kaybıdır. | Tek işlemli kayıt (ya hepsi ya hiçbiri); kurallar hem uygulamada hem veritabanında; dış servis hatası asıl işlemi bozmaz (bildirim commit sonrası, ayrı iş parçacığında). | `test_postgres.py`, `test_durum_makinesi.py` (SQL ile yasak geçişler), `test_telegram.py` (Telegram kapalıyken talep kaydı) |
| **Fonksiyonel uygunluk** — doğruluk | Fiyat, prim, kesinti, mahsup kuruşu kuruşuna doğru olmalı. | Para `BigDecimal`, kuruşa `HALF_UP` yuvarlama; `birim = taban + prim − iskonto` CHECK kısıtı. | `KurallarTest`, `test_kabul.py` KK-1…KK-4 |
| **Performans verimliliği** — zaman davranışı | Kantar başında bekleyen araç; memur her alanda anlık hakediş görmeli. | Önizleme kayıt yapmadan hesaplar; tek işlem, az sorgu; indeksli belge sayaçları. | KS-1: önizleme p95 144 ms, kayıt en kötü 405 ms ([03](03_KABUL_KRITERLERI_VE_KALITE.md)) |
| **Bakım yapılabilirlik** — modülerlik, test edilebilirlik, değiştirilebilirlik | Fiyat, kesinti ve baremler sık değişir (Lehman E-türü). | Değişen her şey veri ve ayar; dış sağlayıcılar port arkasında; 179 otomatik test. | `SmsSaglayici` (yeni sağlayıcı = yeni sınıf), sözleşme testleri |
| **Güvenlik** — gizlilik, bütünlük, hesap verebilirlik | Üretici verisi, ödemeler. | JWT + rol, BCrypt, her kayıt kullanıcıyla imzalı, değiştirilemez defter. | `test_guvenlik.py`, `test_sorgu.py` |

**Bilinçli ödünleşimler**

| Kazanılan | Bedeli | Neden kabul edildi |
|---|---|---|
| Tek işlemde tutarlılık (monolit + tek veritabanı) | Bileşenler ayrı ayrı ölçeklenemez | Bir alım merkezinin yükü (günde onlarca–yüzlerce tartım) tek sunucunun çok altında ([ADR-001](06_MIMARI_KARAR_KAYITLARI_ADR.md#adr-001)). |
| Yarış durumlarında kesinlik (`PESSIMISTIC_WRITE`) | Aynı siloya / üreticiye eşzamanlı işlemler sıraya girer | Çakışma seyrek, bekleme milisaniyeler; yanlış stok ise kabul edilemez ([ADR-003](06_MIMARI_KARAR_KAYITLARI_ADR.md#adr-003)). |
| Kuralların veritabanında da korunması | Kural iki yerde (Java + SQL) tutulur | Uygulamayı atlayan SQL'e karşı son savunma; ikilik sözleşme testleriyle eşitlenir ([ADR-004](06_MIMARI_KARAR_KAYITLARI_ADR.md#adr-004)). |
| Çevrimdışı tartım **yapılmaması** | İnternet kesilince kantar kayıt yapamaz | Fiyat kilidi, fiş numarası ve stok kuralları sunucuda tek doğruluk kaynağı ister ([ADR-002](06_MIMARI_KARAR_KAYITLARI_ADR.md#adr-002)). |

---

## 2. C4 Modeli — Seviye 2: Kapsayıcı (container) diyagramı

Seviye 1 (sistem bağlamı) için bkz. [01 Kapsam diyagramı](01_KAPSAM_VE_AKTORLER.md#2-kapsam-diyagramı-context-diagram). Burada sistemin içindeki çalışan birimler (kapsayıcılar) ve aralarındaki protokoller gösterilir.

```mermaid
flowchart TB
    memur["👤 Kantar memuru / Muhasebe / Yönetici<br/><i>[Kişi]</i>"]
    uretici["👨‍🌾 Üretici<br/><i>[Kişi]</i>"]
    kantar["⚖️ Kantar indikatörü<br/><i>[Donanım, RS-232]</i>"]

    subgraph sistem["Siirt Fıstığı Alım ve Üretici Ödeme Sistemi"]
        direction TB
        pwa["🖥️ Web paneli (PWA)<br/><i>[HTML, Alpine.js, Tailwind]</i><br/>Tartım formu, raporlar, grafikler.<br/>Service worker: arayüz kabuğu ve<br/>görseller Cache Storage'da.<br/>Web Serial API ile indikatör okuma."]
        api["⚙️ API uygulaması<br/><i>[Java 21, Spring Boot 3 — modüler monolit]</i><br/>REST /api/v1, JWT ve rol denetimi,<br/>tartım, fiyat kilidi, hakediş, emanet,<br/>silo, sevkiyat, rapor."]
        db[("🗄️ Veritabanı<br/><i>[PostgreSQL — Neon]</i><br/>Şema V1–V11, tetikleyiciler,<br/>CHECK / EXCLUDE kısıtları")]
    end

    netgsm["📱 Netgsm SMS API<br/><i>[Dış sistem]</i>"]
    telegram["✈️ Telegram Bot API<br/><i>[Dış sistem]</i>"]

    memur -- "Kullanır<br/>[HTTPS, tarayıcı]" --> pwa
    uretici -- "Bakiye sorgusu<br/>[HTTPS, telefon]" --> pwa
    kantar -- "Ağırlık satırları<br/>[USB-seri, Web Serial]" --> pwa
    pwa -- "JSON istekleri<br/>[HTTPS, REST + JWT]" --> api
    api -- "Okur / yazar<br/>[JDBC, SQL, tek işlem]" --> db
    api -- "SMS gönderir<br/>[HTTPS GET]" --> netgsm
    api -- "Bildirim gönderir<br/>[HTTPS POST sendMessage]" --> telegram
```

| Kapsayıcı | Teknoloji | Sorumluluk | Dağıtım |
|---|---|---|---|
| Web paneli (PWA) | HTML, Alpine.js 3, Tailwind 3 (hepsi yerel dosya), Service Worker, Web Serial API | Kullanıcı arayüzü, canlı önizleme, kantar okuma, grafikler (SVG) | API uygulamasıyla aynı Docker imajından statik dosya olarak sunulur |
| API uygulaması | Java 21, Spring Boot 3.3, Spring Security, JPA / Hibernate, Flyway | İş kuralları, kalıcılık, yetki, bildirim | Render (Docker, ABD Ohio) |
| Veritabanı | PostgreSQL | Kalıcı veri, son savunma kuralları | Neon (ABD Ohio, API ile aynı bölge) |

> **Not:** Panelin çevrimdışı önbelleği **Cache Storage**'dır (service worker), IndexedDB değildir; yalnızca arayüz dosyalarını ve görselleri tutar. API yanıtları ve tartım kayıtları önbelleğe alınmaz ([ADR-002](06_MIMARI_KARAR_KAYITLARI_ADR.md#adr-002)).

---

## 3. Modüller ve bilgi gizleme (Parnas)

Parnas'ın ölçütü: bir modül, **değişmesi muhtemel bir tasarım kararını** arkasına saklar; o karar değişince yalnızca o modül değişir. Aşağıdaki modül adları mantıksal adlardır; her birinin koddaki karşılığı ayrıca yazılmıştır.

| Modül Adı | Sorumluluk | Gizlediği Değişebilir Karar (Parnas) | Kullanılan Tasarım Kalıbı (Hafta 9) | Koddaki karşılığı |
|---|---|---|---|---|
| **PricingEngine** | Birim fiyatı hesaplamak ve tartım anında kilitlemek | Fiyatın nasıl oluştuğu: taban fiyat + çatlak primi − boş tane iskontosu; prim formülü, azami sınır, eşik. Formül değişirse çağıranlar etkilenmez. | **Strategy (kısmi):** kesinti hesabı yönteme göre (`PERCENT` / `PER_KG` / `FIXED`) seçilir; ancak `switch` ile, ayrı sınıflarla değil. Fiyat **Snapshot / Memento** olarak fişe dondurulur. | `Kurallar.fiyatKilitle`, `catlakPrimi`, `bosIskontosu`, `kesintiTutari`; `FiyatServisi` |
| **WeighbridgeSerialAdapter** | Kantar indikatörünün ağırlık satırını okuyup kararlı değeri vermek | İndikatör markası, satır biçimi (`ST,GS,+004800kg`, `4.800 kg`…), baud hızı, kararlılık kuralı (ST bayrağı ya da art arda 3 aynı değer) | **Adapter:** farklı indikatör çıktılarını tek bir `{kg, durum}` biçimine çevirir; **Promise tabanlı bekleme** (kararlı değer gelene kadar) | Panelde `SeriKantar` sınıfı ve `kantarSatiriniCoz()` (`app/static/js/app.js`) |
| **NotificationGateway** | Üreticiye SMS, yöneticiye Telegram bildirimi | Hangi sağlayıcının kullanıldığı (Netgsm / simülasyon), API biçimi, token / şifre, yeniden deneme ve hata sınıflandırması | **Adapter** (`SmsSaglayici` arayüzü → `NetgsmSaglayici`, `SimulasyonSaglayici`); **Observer** (Spring olayı `HesapTalebiOlustu` → `@TransactionalEventListener`, commit sonrası, `@Async`) | `sms/Sms.java`, `SmsServisi`, `bildirim/TelegramBildirimServisi` |
| **TicketStateMachine** | Fişin hangi durumdan hangisine geçebileceğine karar vermek | Geçiş tablosu: hangi geçişlerin izinli, hangilerinin son durum olduğu | **Tablo güdümlü durum makinesi** (`enum` + geçiş haritası). GoF *State* kalıbının sınıf başına durum biçimi değil; durumlar davranış taşımadığı için tablo yeterli ve daha sade. | `alan/TicketStatus` (`gecebilir`, `sonDurum`), `Kurallar.durumDegistir`, V11 tetikleyicisi |
| **SiloFifoService** | Lotu uygun siloya yerleştirmek ve sevkiyatta stoğu düşmek | Silo seçimi (sınıfa adanmış silo, kapasite), çıkış sırası (ilk giren ilk çıkar, emanet en son), lot başına hareket yazımı | **Facade / derin modül:** tek çağrı (`kaydet`) silo kilidi, stok denetimi, FIFO lot dağıtımı ve hareket yazımını gizler | `SevkiyatServisi.kaydet`, `Kurallar.silodanSevkEt`, `siloKabulEderMi`, `TartimServisi.siloSec` |
| *Kimlik ve Yetki* | Giriş, rol, her kaydın imzalanması | Token biçimi (JWT), şifre algoritması (BCrypt), rol → işlem eşlemesi | **Interceptor / filtre zinciri** (Spring Security); rol eşlemesi tek tabloda (`Yetki.ISLEMLER`) | `config/GuvenlikAyarlari`, `api/Yetki` |
| *Doğrulama* | T.C., VKN, IBAN, plaka, telefon, para, saat | Algoritmalar ve biçimler (mod-97, T.C. kontrol basamağı, kuruş yuvarlama, Türkiye saati) | **Saf fonksiyonlar** (yan etkisiz, birim test edilebilir) | `kural/Dogrulama` |

---

## 4. Derin modül analizi (Ousterhout)

Ousterhout'a göre iyi bir modül **derindir**: arayüzü küçük, arkasında yaptığı iş büyüktür. Sığ bir tasarımda istemci (panel) işi kendisi parça parça yönetmek zorunda kalırdı: önce fişi kilitle, sonra emanet kalanını oku, sonra fiyat bul, sonra hakediş yaz… Her adım arasında başka bir istek araya girebilir, ve istemci her kuralı bilmek zorunda kalır.

### `emanetiSatisaCevir(id, miktar)` — tek çağrı, tek işlem

```
POST /api/v1/tartimlar/{id}/satisa-cevir   { "miktar_kg": 400 }
```

| Arkada gizlenen iş (istemci hiçbirini bilmez) | Neden istemcide olmamalı |
|---|---|
| Emanet fişini `PESSIMISTIC_WRITE` ile kilitlemek | Aynı emanetten eşzamanlı iki bozdurma kalandan fazlasını satamasın |
| `DEPOSITED` mi, kalan > 0 mı, `0 < miktar ≤ kalan` mı | Durum makinesi ve sınır değerleri tek yerde |
| Ana fişe bağlı `EB-…` fişi ve numarası (kilitli sayaç) | Boşluksuz, benzersiz numara |
| **Bugünkü** fiyatı bulup prim / iskontoyla kilitlemek | Fiyat kilidi kuralı ([04 D3](04_DURUM_MAKINELERI_VE_SOZLESMELER.md)) |
| Kalite analizini emanet fişinden taşımak | Prim teslimattaki numuneye göre hesaplanır |
| Emanet lotundan satış lotuna transfer çifti (aynı silo) | Silo toplamı değişmez, mal sahibi değişir |
| Kesintiler, FIFO avans mahsubu, hakediş, cari defter hareketi | Para kuralları |
| Satılan miktarı artırmak (asla azaltmamak) | Emanet değişmezi |
| Her kaydı işlemi yapan kullanıcıyla imzalamak | Hesap verebilirlik |
| Commit sonrası üreticiye SMS | Bildirim hatası işlemi bozmasın |

**Sonuç:** Arayüz iki parametre (fiş, miktar); arkasında ~10 adım ve 6 tablo. Herhangi bir adım başarısız olursa hiçbir şey yazılmaz. `sevkiyatOlustur()` (`SevkiyatServisi.kaydet`) aynı yaklaşımla silo kilidi, stok denetimi, alıcı bulma / oluşturma, FIFO lot dağıtımı ve hareket yazımını tek çağrıda gizler.

> **Karşı örnek (dürüst sınır):** `Kurallar` sınıfı derin metotlar içerse de **kendisi geniştir** (31 public üye). Derin modül ilkesi metot düzeyinde sağlanmış, sınıf düzeyinde ise bölünme bekleyen bir yapı vardır (§1).

---

## 5. Hyrum Yasası koruması

> *"Bir API'nin yeterince kullanıcısı varsa, sözleşmede ne yazdığının önemi kalmaz: sistemin gözlemlenebilir her davranışına birileri bağımlı olur."* — Hyrum Wright

Sözleşmede açıkça yazmayan ama istemcilerin (panel, CSV'yi Excel'de açan muhasebe, SMS metnini okuyan üretici) bağımlı hâle gelebileceği davranışlar **testlerle sabitlenmiştir**. Böylece biri bu davranışı istemeden değiştirirse test kırılır ve değişiklik bilinçli bir karara dönüşür.

| Gözlemlenebilir davranış | Kim bağımlı olabilir | Sabitleyen test |
|---|---|---|
| Sevkiyatta lotların **ilk giren ilk çıkar** sırasıyla, emanetin en son düşmesi | Hangi üreticinin malının hangi alıcıya gittiğini izleyen rapor | `test_sevkiyat.py::test_sevkiyat_stogu_lot_bazinda_ilk_giren_ilk_cikar_dusurur`, `test_emanet.py::test_sevkiyat_once_merkezin_kendi_malini_cikarir` |
| Avans mahsubunun **en eski avanstan** başlaması | Üretici ekstresi, muhasebe mutabakatı | `test_api.py::test_avans_teslimattan_buyukse_eksi_bakiye_ve_mahsup` |
| **Hata kodları:** doğrulama 422, iş kuralı 400, bulunamadı 404, çakışma 409, yetki 401 / 403, deneme sınırı 429 | Panelin hata gösterimi, alan bazlı kırmızı çerçeve | `test_api.py::test_uretici_dogrulama_hatalari_422`, `test_ayni_tc_ikinci_kayit_409`, `test_guvenlik.py`, `test_sorgu.py` |
| Hata gövdesi biçimi (`hata`, `detaylar[].alan`) | Panelin hangi alanı kırmızı yapacağı | `test_api.py`, `test_sorgu.py::test_dogrulamalar` |
| **Kuruş yuvarlama:** `HALF_UP`, 2 basamak (10,005 → 10,01) | Hakediş, fiş ve CSV toplamları | `KurallarTest.paraKurusaYuvarlanirVeTurkceBicimlenir` |
| Para ve ağırlığın JSON'da **metin** olarak dönmesi (`"300000.00"`) | Hassasiyet kaybı yaşamaması gereken istemciler | Sözleşme testlerinin tamamı `Decimal(...)` ile karşılaştırır |
| Fiş numarası biçimi (`KF-2026-000001`, emanet bozdurmada `EB-`) | Kâğıt fiş arşivi, SMS metni | `test_emanet.py::test_parcali_satis_kalan_emanette_kalir_ve_lot_bolunur`, `test_durum_makinesi.py::test_bozdurma_fisi_tekrar_bozdurulamaz` |
| Gün sınırının **Türkiye saati** olması | Gün sonu raporu, günlük özet | `KurallarTest.gunSiniriTurkiyeSaatidir` |
| CSV: UTF-8 BOM, `;` ayraç, ondalık virgül | Türkçe Excel'de çift tıklayınca açılması | `test_raporlar.py::test_gun_sonu_csv_excel_uyumlu` |
| Üretici sorgusunda "kayıt yok" ile "telefon yanlış"ın **aynı** mesajı vermesi | Güvenlik (T.C. kayıtlı mı bilgisinin sızmaması) | `test_sorgu.py::test_eslesmeyen_bilgiler_ayni_mesaji_verir` |

---

## 6. Ortak dil (Ubiquitous Language)

Kodda, veritabanında ve ekranda aynı kavram aynı adla anılır; Türkçe alan terimleri koda olduğu gibi taşınmıştır (sınıf ve tablo adları İngilizce, kurallar ve API Türkçe).

| Saha dili | API / panel | Kod (alan) | Veritabanı |
|---|---|---|---|
| Fiş, tartım | `tartim`, `fis_no` | `WeighTicket` | `weigh_tickets` |
| Emanet | `emanet`, `satisa-cevir` | `SaleMode.DEPOSIT`, `TicketStatus.DEPOSITED` | `sale_mode = 'DEPOSIT'` |
| Bozdurma | `satisa-cevir`, `EB-` fişi | `emanetiSatisaCevir`, `parentTicketId` | `parent_ticket_id`, `deposit_sold_kg` |
| Hakediş | `hakedis` | `Settlement` | `settlements` |
| Avans mahsubu | `avans_mahsubu_toplami` | `AdvanceOffset` | `advance_offsets` |
| Çatlak primi / boş iskontosu | `catlak_primi`, `bos_iskontosu` | `splitPremium`, `emptyPenalty` | `split_premium`, `empty_penalty` |
| Müstahsil / üretici | `uretici` | `Producer` | `producers` |
| Kantar (K) / elle (E) | `brut_kaynagi` | `WeightSource.SCALE` / `MANUAL` | `gross_source` |
| Silo, lot | `silo_kodu`, `lot_no` | `Silo`, `Lot`, `StockMovement` | `silos`, `lots`, `stock_movements` |

Terimlerin anlamı ve sınır kararları [02 Belirsizlik kaydı](02_BELIRSIZLIK_KAYDI.md)'nda, durumları [04](04_DURUM_MAKINELERI_VE_SOZLESMELER.md)'te tanımlıdır.
