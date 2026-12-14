# FıstıkKantar — Siirt Fıstığı Alım ve Üretici Ödeme Sistemi

<p align="center"><img src="app/static/img/logo-tam.webp" alt="FıstıkKantar logosu" width="220"></p>

> Yazılım Mühendisliği Dönem Projesi · Siirt Üniversitesi
> **Hazırlayanlar:** Nisanur HARMAN (230304014), Vesile KARADEMİR (230304034) · **Danışman:** Prof. Dr. Musa ATAŞ · **Dönem:** 2026–2027 Güz

Siirt fıstığı alım merkezlerinde yapılan işlerin tamamını tek sistemde toplayan bir web uygulaması:
kantar tartımı, kalite analizi, günlük fiyat, üretici hakedişi, avans, ödeme ve depo stoğu.
Sistem bir **REST API** (Java 21 · Spring Boot 3 · PostgreSQL) ve bu API'yi kullanan bir **web yönetim paneli**nden oluşur.
Panel dahil her şey **internetsiz** çalışır.

### 🌐 Canlı demo: **https://siirt-fistik.onrender.com**
Giriş ekranındaki düğmelerle her rolü (Kantar memuru, Muhasebe, Fiyat yöneticisi…) tek tıkla deneyebilirsiniz. Demo verisi her gece 03:00'te, sunucu uykudaysa da uyandığında (o gün henüz tartım yoksa) sıfırlanır; ekranlar ve gün sonu raporu her zaman güncel tarihli veriyle açılır. Sunucu ücretsiz planda çalıştığı için 15 dakika kullanılmazsa uyur; ilk açılış 30–60 saniye sürebilir.

![Günlük özet kartları](docs/ekran-goruntuleri/01-ozet-paneli.png)

---

## BMH-405 Yazılım Mühendisliği Teorik Çerçevesi

Bu proje yalnızca çalışan bir kod değildir; arkasında açıkça yazılmış bir **kapsam sınırı**, bir **belirsizlik kaydı** ve **test edilebilir kabul kriterleri** vardır:

| Belge | Ders haftası | İçerik |
|---|---|---|
| 🧭 [01 · Kapsam ve aktörler](docs/01_KAPSAM_VE_AKTORLER.md) | Hafta 5 | Sistem sınırı (içeride / dışarıda), Mermaid kapsam diyagramı, aktör listesi, Cockburn biçiminde UC-01 *Kantar Tartımı ve Fiyat Kilitleme* |
| 🔍 [02 · Belirsizlik kaydı](docs/02_BELIRSIZLIK_KAYDI.md) | Hafta 4 | Altı belirsizlik türünün (kapsam, eksiklik, sözcüksel, muğlaklık, yapısal, gönderim) her biri için fıstık senaryosu, müşteriye sorulacak soru ve sistemdeki karar |
| ✅ [03 · Kabul kriterleri ve kalite](docs/03_KABUL_KRITERLERI_VE_KALITE.md) | Hafta 5 | Sınır değerli 4 Given-When-Then kabul kriteri ve 2 ölçülebilir kalite senaryosu; her biri `tests/test_kabul.py` içinde çalışan bir teste bağlı |
| 🔁 [04 · Durum makineleri ve sözleşmeler](docs/04_DURUM_MAKINELERI_VE_SOZLESMELER.md) | Hafta 6 | Fiş, hakediş ve lot durum makineleri (Mermaid), geçiş tablosu, geçersiz durumları yazılamaz kılan kısıtlar (Minsky), üç işlemin ön / son koşulları, değişmezleri ve dokunulmayanları (Meyer), dört temel değişmez ve kilitleme |
| 🧱 [05 · Modülerlik ve mimari (C4)](docs/05_MODULERLIK_VE_MIMARI_C4.md) | Hafta 7–9 | Mimari stil (modüler monolit, dış sınırlarda port & bağdaştırıcı), ISO/IEC 25010 nitelikleri ve ödünleşimler, C4 kapsayıcı diyagramı, Parnas bilgi gizleme tablosu ve tasarım kalıpları, derin modül analizi (Ousterhout), Hyrum Yasası koruması, ortak dil |
| 🧭 [06 · Mimari karar kayıtları (ADR)](docs/06_MIMARI_KARAR_KAYITLARI_ADR.md) | Hafta 9 | 4 ADR: modüler monolit, çevrimdışı tartım kuyruğunun ertelenmesi, `PESSIMISTIC_WRITE`, veritabanı tetikleyicisiyle durum geçişleri |

**Hafta 9 ara teslim kontrol listesi (Slayt 26) — 6 / 6 tamamlandı**

| # | Kontrol maddesi (Slayt 26) | Ölçüt | Durum | Kanıt |
|---|---|---|---|---|
| 1 | **Kapsam diyagramı ve belirsizlik kaydı** (Hafta 4–5) | Her dış varlık ve ok etiketli mi? Açık belirsizlikler "AÇIK" diye işaretli mi? | ✅ | [01 §2](docs/01_KAPSAM_VE_AKTORLER.md): 10 dış varlık, 18 okun hepsi etiketli (ne aktığı yazılı). [02](docs/02_BELIRSIZLIK_KAYDI.md): 12 belirsizlik; 9'u **KAPALI**, 3'ü **AÇIK** (B-10 emanetin sevki, B-11 çevrimdışı tartım, B-12 fiş iptali) ve bugünkü davranışları yazılı. |
| 2 | **Kabul kriterleri** (Hafta 5) | Given-When-Then; somut değerler; sınır örnekleri; dışarıdan gözlenebilir mi? | ✅ | [03](docs/03_KABUL_KRITERLERI_VE_KALITE.md): 4 Gherkin senaryosu (Türkçe anahtar sözcükler), somut tutarlar (300 → 320 ₺, 1.200 → 400 kg, −209.600 ₺), 7 satırlık sınır tablosu (%85 / %85,5 / %95 / %99, boş %3 / %3,2 / %5) ve %84,9'da sınıf düşmesi. Her sonuç HTTP yanıtından okunur. |
| 3 | **Durum makineleri ve sözleşmeler** (Hafta 6) | Geçiş tablosundaki "?" hücreleri soruldu mu? Değişmezler yazıldı mı? | ✅ | [04 §2.2–2.3](docs/04_DURUM_MAKINELERI_VE_SOZLESMELER.md): geçiş tablosu ve tasarımda "?" olan 7 hücrenin her biri için sorulan soru ve akıbeti (4 KAPALI, 3 AÇIK). §5: 3 işlem için ön / son koşul, değişmez, dokunulmayanlar. §6: 4 temel değişmez (D1–D4). |
| 4 | **Modül listesi ve C4 çizimleri** (Hafta 7–9) | Her modülün gizlediği karar tek cümleyle yazılı mı? | ✅ | [05 §3](docs/05_MODULERLIK_VE_MIMARI_C4.md): 7 modül, her birinin gizlediği karar **tek cümle**, kalıbı ve koddaki karşılığı. §2: C4 Seviye 2 kapsayıcı diyagramı; Seviye 1 [01](docs/01_KAPSAM_VE_AKTORLER.md)'de. |
| 5 | **Karar kayıtları** (Hafta 9) | En az üç kayıt; seçenekler, gerekçe ve olumsuz sonuçlar var mı? | ✅ | [06](docs/06_MIMARI_KARAR_KAYITLARI_ADR.md): 4 ADR; her birinde 3–4 değerlendirilen seçenek, gerekçe ve **olumsuz** sonuçlar. ADR-003 yazılırken bulunan kilitlenme hatası düzeltildi ve testle korunuyor. |
| 6 | **Kara kutu doğrulama paketi** (Hafta 5–6) | Testler arayüz sözleşmesi üzerinden, kabul kriterleri ve durum makinelerinden türetildi mi? | ✅ | `tests/test_kabul.py` (15) kabul kriterlerinden, `tests/test_durum_makinesi.py` (18) geçiş tablosunun yasak hücrelerinden türetildi; ikisi de sistemi yalnızca **REST API sözleşmesi** üzerinden dener (iç sınıflara erişmez). Ek olarak SQL testleri veritabanı kısıtlarını, `DurumMakinesiTest` (JUnit) geçiş tablosunu doğrular. Toplam **144 sözleşme testi + 42 birim testi**, hepsi geçiyor. |

📄 **Proje raporu (PDF, 17 sayfa):** [docs/Siirt_Fistik_Proje_Raporu.pdf](docs/Siirt_Fistik_Proje_Raporu.pdf) — kapak, mimari, ekranlar, BMH-405 çerçevesi ve test sonuçları; kaynakları ve yeniden üretme adımları [docs/rapor/](docs/rapor/README.md).


**Lehman: E-türü yazılım.** Sistem dünyaya gömülüdür ve dünyayla birlikte değişmek zorundadır: fiyatlar her gün, kesinti oranları mevzuatla, kalite baremleri merkezin yönergesiyle değişir. Bu yüzden değişken olan her şey koda değil **veriye** konuldu (günlük fiyat, çatlak primi / boş iskonto kuralı, kesinti türleri ve oranları, kalite sınıfı eşikleri, silolar) ve panelden yönetilir. Değişikliğin geçmişi bozmaması için de her hesap anındaki değer **dondurulur**: fiyat tartımda, kesinti oranı hakedişte kopyalanır; eski kayıt yeni kuralla yeniden hesaplanmaz.

**Naur: "Programlama teori kurmaktır".** Bir programın asıl değeri, onu yazanların kafasındaki *neden böyle?* bilgisidir; bu bilgi kaybolursa kod çalışsa bile "anlama borcu" birikir. Projede bu teori kodun dışına üç yolla taşındı: (1) her belirsizliğin kararı ve gerekçesi [belirsizlik kaydında](docs/02_BELIRSIZLIK_KAYDI.md) ve [SRS](docs/GEREKSINIMLER.md) gereksinimlerinde; (2) bu kararlar **138 uçtan uca sözleşme testi** ve **42 birim testiyle** çalıştırılabilir hâle getirildi (karar değişirse test kırılır); (3) en kritik kurallar (fiyat kilidi, değiştirilemez cari defter, eksi stok yasağı) ayrıca veritabanı tetikleyicileriyle korunur, yani teori uygulamayı atlayan bir SQL'e karşı bile geçerlidir.

**Brooks: dört özsel zorluk** (*No Silver Bullet*) ve sistemdeki karşılıkları:

| Zorluk | Bu sistemde nasıl görünüyor | Nasıl ele alındı |
|---|---|---|
| **Karmaşıklık** | Aynı teslimat fiyat, prim, iskonto, kesinti, FIFO avans mahsubu, emanet ve silo kurallarının hepsinden geçer; kurallar birbirini etkiler. | Kurallar tek bir kural katmanında (`kural/Kurallar.java`) toplandı; her kural tek işlemde uygulanır. Sınır değerleri tek tek test edilir ([KK-3](docs/03_KABUL_KRITERLERI_VE_KALITE.md)). |
| **Uyum (conformity)** | Sistem dış dünyanın keyfî kurallarına uymak zorunda: T.C. / VKN / IBAN algoritmaları, stopaj ve borsa oranları, kantar indikatörünün satır biçimi, Netgsm ve Telegram API'leri. | Her dış kural bir doğrulama ya da adaptör sınıfında yalıtıldı (`Dogrulama`, `SmsSaglayici`, `TelegramBildirimServisi`, `kantarSatiriniCoz`); dış servis hatası asıl işlemi bozmaz. |
| **Değişkenlik** | Fiyatlar gün içinde, oranlar yılda bir, baremler sezona göre değişir; yeni ürün türü (yaş fıstık) sonradan eklendi. | Değişen her şey veri ve panel ayarı; şema Flyway göçleriyle (V1–V11) sürüm sürüm gelişti; değişiklikler regresyon testleriyle korunur. |
| **Görünmezlik** | Fiyat kilidinin, avans mahsubunun ya da stok hareketinin "neden böyle olduğu" ekrandan görünmez. | Kapsam diyagramı, UML ve ER diyagramları; fişte baz fiyat / prim / iskonto ayrı satırlar; değiştirilemez cari defter ve her kaydın işlemi yapan kullanıcıyla imzalanması iz bırakır; grafikli raporlar eğilimleri görünür kılar. |

## Proje dokümanları

| Doküman | İçerik |
|---|---|
| 🧭 [01 · Kapsam ve aktörler](docs/01_KAPSAM_VE_AKTORLER.md) | Sistem sınırı, kapsam diyagramı (Mermaid), aktörler, UC-01 (Cockburn) |
| 🔍 [02 · Belirsizlik kaydı](docs/02_BELIRSIZLIK_KAYDI.md) | 9 belirsizlik: tür, olası yorumlar, müşteriye soru, karar, kaynak |
| ✅ [03 · Kabul kriterleri ve kalite](docs/03_KABUL_KRITERLERI_VE_KALITE.md) | Given-When-Then kabul kriterleri, performans ve yarış durumu kalite senaryoları |
| 🔁 [04 · Durum makineleri ve sözleşmeler](docs/04_DURUM_MAKINELERI_VE_SOZLESMELER.md) | Durum diyagramları, geçiş tablosu, Design by Contract, değişmezler |
| 🧱 [05 · Modülerlik ve mimari (C4)](docs/05_MODULERLIK_VE_MIMARI_C4.md) | Mimari stil, C4 kapsayıcı diyagramı, modüller ve bilgi gizleme, derin modül, Hyrum Yasası |
| 🧭 [06 · Mimari karar kayıtları (ADR)](docs/06_MIMARI_KARAR_KAYITLARI_ADR.md) | ADR-001…004: bağlam, seçenekler, karar, gerekçe, ödünleşimler |
| 📋 [Gereksinimler (SRS)](docs/GEREKSINIMLER.md) | Fonksiyonel ve fonksiyonel olmayan gereksinimler, iş kuralları, kullanım durumları, izlenebilirlik matrisi |
| 📐 [UML diyagramları](docs/UML.md) | Kullanım durumu, sınıf, sıralama, etkinlik, durum ve bileşen/dağıtım diyagramları |
| 🗄️ [Veritabanı (ER)](docs/ER.md) | ER diyagramı, tablolar ve iş kuralı → şema eşlemesi |
| 🌐 [İnternette yayınlama](docs/YAYINLAMA.md) | Neon (PostgreSQL) + Render (Docker) ile ücretsiz yayın, adım adım |

## İçindekiler
1. [Projenin amacı](#1-projenin-amacı)
2. [Çözülen belirsizlikler (edge case'ler)](#2-çözülen-belirsizlikler-edge-caseler)
3. [Sistem mimarisi](#3-sistem-mimarisi)
4. [Kullanılan teknolojiler](#4-kullanılan-teknolojiler)
5. [Kurulum ve çalıştırma](#5-kurulum-ve-çalıştırma)
6. [API uç noktaları](#6-api-uç-noktaları)
7. [Ekran görüntüleri](#7-ekran-görüntüleri)
8. [Testler](#8-testler)
9. [Proje yapısı](#9-proje-yapısı)
10. [Bilinen kısıtlar ve geliştirme önerileri](#10-bilinen-kısıtlar-ve-geliştirme-önerileri)

---

## 1. Projenin amacı

Siirt'te fıstık alımı çoğu yerde hâlâ kâğıt fiş ve el defteriyle yürütülüyor. Bunun yol açtığı sorunlar:

- Aynı gün birden çok kez gelen üreticinin teslimatları birbirine karışıyor.
- Gün içinde fiyat değiştiğinde hangi teslimatın hangi fiyattan hesaplanacağı tartışma konusu oluyor.
- Sezon öncesi verilen avansların hangi teslimattan düşüldüğü izlenemiyor.
- Hangi siloda hangi kalitede ne kadar fıstık olduğu bilinmiyor.

Bu proje alım sürecinin tamamını kayıt altına alır ve para hesaplarını **kuralla** yapar:

| Modül | Kapsam |
|---|---|
| Üretici kaydı | TC/VKN (kontrol basamağı doğrulamalı), iletişim, IBAN (mod-97 doğrulamalı) |
| Kantar | Brüt / dara / net kg, araç plakası, benzersiz fiş ve lot numarası |
| Kalite | Çatlak, randıman, boş, çürük ve nem oranından otomatik sınıf; kuru-kavlak (A / B / Iskarta) ve yaş fıstık (YA / YB / YISK) ayrı |
| Fiyat | Kalite sınıfı bazında, zaman aralığıyla geçerli, onaylı taban fiyat |
| Avans ve kesinti | Stopaj, borsa tescil ve komisyon kesintileri; avansın sonraki teslimatlardan mahsubu |
| Ödeme | Net hakediş, parçalı veya tam ödeme, cari hesap ekstresi |
| Depo | Silo, lot ve kaliteye göre stok; kalite ayrıştırması ve kapasite kontrolü |
| Raporlama | Günlük alım, ortalama randıman, ödenen tutar, üretici bakiyeleri |

---

## 2. Çözülen belirsizlikler (edge case'ler)

> Tam kayıt (belirsizlik türü, olası yorumlar, müşteriye sorulan soru, karar ve doğrulayan test): **[docs/02_BELIRSIZLIK_KAYDI.md](docs/02_BELIRSIZLIK_KAYDI.md)**

### 2.1 Aynı gün birden fazla teslimat
**Sorun:** Bir üretici aynı gün birkaç kez gelebilir. Teslimatlar "üretici + tarih" ile tanımlanırsa birbirinin üzerine yazılır.

**Çözüm:**
- Her tartım, üretici ve tarihten bağımsız ayrı bir kayıttır.
- Her tartım iki benzersiz numara alır: fiş (`KF-2026-000001`) ve lot (`LOT-2026-000001`).
- Numaralar yıl bazlı bir sayaç tablosundan (`document_sequences`) satır kilidiyle (`SELECT … FOR UPDATE`) üretilir. Aynı anda iki kantar fişi kesilse bile numara çakışmaz veya atlanmaz.
- Veritabanında `ticket_no` ve `lot_no` için `UNIQUE` kısıtı vardır; (üretici, tarih) üzerinde bilerek kısıt **yoktur**.

### 2.2 Fiyat kilitleme (snapshot)
**Sorun:** Fiyat gün içinde değişebilir. Kalite analizi ve ödeme tartımdan saatler sonra yapılabilir. Hangi fiyat geçerli olmalı?

**Çözüm:** Geçerli olan, **tartım anında onaylı** fiyattır. Bu fiyat teslimata kopyalanır ve bir daha değişmez.

```
09:00  A sınıfı fiyat 300 ₺ onaylandı ──┐
11:30  Ahmet'in 2. teslimatı tartıldı ──┼─► fiyat 300 ₺ olarak KİLİTLENDİ
12:00  A sınıfı fiyat 320 ₺ oldu        │   (eski kayıt kapatıldı, yeni kayıt açıldı)
13:00  Kalite analizi yapıldı           │
16:00  Hakediş ödendi ──────────────────┘   hesap yine 300 ₺ ile yapılır
```

| Kural | Nasıl uygulanıyor |
|---|---|
| Fiyat tartım anına göre bulunur | `valid_from ≤ tartım < valid_to` **ve** `approved_at ≤ tartım` |
| Bulunan fiyat teslimata kopyalanır | `weigh_tickets.daily_price_id` ve `unit_price` |
| Kopyalanan fiyat değiştirilemez | ORM doğrulayıcısı ve PostgreSQL trigger'ı |
| Onaylı fiyat düzenlenemez | Fiyat değişince eski kayıt kapanır, yeni kayıt açılır (geçmiş korunur) |
| Geçmişe dönük fiyat girilemez | Başlangıcı geçmişte olan fiyat 400 hatası alır |
| Aynı sınıfın onaylı fiyatları çakışamaz | PostgreSQL `EXCLUDE USING gist` kısıtı |
| Sonradan iptal edilen fiyat geçmişi bozmaz | Fiyat aranırken `revoked_at > tartım` olan kayıtlar da sayılır |

### 2.3 Avans mahsubu ve eksi bakiye
**Sorun:** Üreticiye sezon başında avans verilir. Avans ilk teslimatın tutarından büyük olabilir.

**Çözüm:** Her üreticinin bir **cari hesabı** (`producer_ledger_entries`) vardır. Bu hesap yalnızca kayıt ekleyerek ilerler; bakiyenin tek doğruluk kaynağıdır.

1. Avans verildiği anda cari hesaba **borç** yazılır. Bakiye eksiye düşebilir.
2. Her hakedişte açık avanslar, **en eski avanstan başlayarak** (FIFO), kesinti sonrası tutar kadar mahsup edilir.
3. Kapanmayan avans açık kalır ve sonraki teslimatlardan otomatik düşülür.
4. Hakediş oluştuktan **sonra** verilen avans, ödeme yapılırken kalan tutardan mahsup edilir.

| Adım | Brüt − kesinti | Avans mahsubu | Net ödenecek | Açık avans | Cari bakiye |
|---|---:|---:|---:|---:|---:|
| 500.000 ₺ avans verildi | — | — | — | 500.000 | **−500.000** |
| 1. teslimat (1.000 kg × 300 ₺) | 290.400 | 290.400 | 0 *(avansa mahsup)* | 209.600 | **−209.600** |
| 2. teslimat (800 kg × 300 ₺) | 232.320 | 209.600 | 22.720 | 0 | **+22.720** |

```
Net hakediş = (Net kg × Kilitli fiyat) − Yasal kesintiler − Avans mahsubu        (her zaman ≥ 0)
```

Hakedişin net tutarı hiçbir zaman eksi olmaz. Eksi bakiye hakedişte değil, cari hesapta tutulur. Böylece "eksi tutarlı hakediş nasıl ödenir" sorunu ortadan kalkar ve hangi avansın hangi teslimattan düşüldüğü (`advance_offsets`) izlenebilir.

### 2.4 Diğer kurallar
- **Parçalı ödeme:** Bir hakediş birden çok ödemeyle kapatılabilir. Hakedişin durumu `Ödenmedi → Kısmi ödendi → Ödendi` şeklinde ilerler. Bir ödeme ne hakedişin kalan tutarını ne de üreticinin cari bakiyesini aşabilir.
- **Kesinti oranları:** Hakediş oluşurken kesinti oranları hakedişe kopyalanır. Mevzuattaki oran sonradan değişse de eski hakedişler etkilenmez.
- **Kalite ayrıştırması:** Bir siloya yalnızca kendi kalite sınıfı girebilir. Sınıfa ayrılmamış bir siloda da farklı kaliteler karışamaz. Siloların kapasitesi de kontrol edilir.
- **Denetlenebilirlik:** Cari hesap kayıtları silinemez ve güncellenemez (trigger ile korunur). Düzeltme ancak ters kayıtla (`REVERSAL`) yapılır.
- **Para hassasiyeti:** Hiçbir yerde `float` kullanılmaz. Veritabanında `NUMERIC`, Java'da `BigDecimal` ve `HALF_UP` yuvarlama kullanılır. API para değerlerini metin olarak döndürür (`"300000.00"`).

---

## 3. Sistem mimarisi

Sunucu **Java 21 + Spring Boot 3** ile yazılmıştır ve katmanlı bir mimari kullanır. Her katman yalnızca bir altındaki katmanı bilir.

```mermaid
flowchart TB
    subgraph İstemci
        P["Web Paneli<br/>HTML + Alpine.js + Tailwind"]
        S["Swagger UI / ReDoc"]
    end
    subgraph "Spring Boot Uygulaması (java-backend)"
        R["REST Kontrolcüleri<br/>api/Kontrolculer"]
        V["İstek kayıtları + Bean Validation<br/>api/Istekler, 422"]
        SV["Servisler (@Transactional)<br/>servis/*"]
        D["İş Kuralları<br/>kural/Kurallar"]
        M["JPA Varlıkları (Hibernate)<br/>alan/*"]
    end
    DB[("PostgreSQL<br/>Flyway göçleri, trigger'lar, view'lar")]

    P -- "fetch /api/v1 (JSON)" --> R
    S --> R
    R --> V --> SV --> D --> M --> DB
```

| Katman | Java paketi | Sorumluluk |
|---|---|---|
| **Sunum** | `resources/static` | Tek sayfalık panel. Veriyi yalnızca REST API'den alır; iş kuralı içermez. |
| **API** | `api` (`Kontrolculer`, `HataYoneticisi`) | HTTP yönlendirmesi, kullanıcı çözümleme, hata → HTTP kodu (400, 401, 404, 409, 422). |
| **İstek/yanıt** | `api` (`Istekler`, `Yanitlar`, `Gecerli`) | Java `record` sınıfları. TC, IBAN, plaka ve oran doğrulaması Bean Validation ile yapılır; hata alan bazlı Türkçe mesajla döner. |
| **Servisler** | `servis` | İş akışları. Örneğin tartım → kalite → fiyat kilidi → hakediş → stok adımları tek `@Transactional` işlemde çalışır. |
| **Alan / iş kuralları** | `kural` (`Kurallar`, `Dogrulama`) | Fiyat bulma, FIFO avans mahsubu, kesinti hesabı, ödeme dağıtımı, satır kilitleri. HTTP'den bağımsızdır. |
| **Veri** | `alan` + `resources/db/migration` | 19 JPA varlığı; şema Flyway ile kurulur. CHECK / UNIQUE / EXCLUDE kısıtları, trigger'lar ve rapor view'ları. |

Bir kuralın birden fazla katmanda tekrarlanması bilinçli bir tercihtir (derinlemesine savunma). Örneğin "net kg pozitif olmalı" kuralı istek doğrulamasında, iş kuralı katmanında ve veritabanındaki `CHECK` kısıtında ayrı ayrı denetlenir.

Veritabanı şemasının ayrıntıları ve ER diyagramı: **[docs/ER.md](docs/ER.md)** · Sınıf, sıralama ve durum diyagramları: **[docs/UML.md](docs/UML.md)**

### Python prototipinden Java'ya

Sistem önce Python (FastAPI) ile prototiplendi, ardından aynı mimariyle Java'ya taşındı. Python sürümü depoda `app/` klasöründe ve **`python-surum`** Git etiketinde durur. İki sürüm **aynı REST sözleşmesini**, aynı veritabanı şemasını ve aynı paneli kullanır; aynı 27 API testi ikisinde de geçer (bkz. [Testler](#8-testler)).

| Kavram | Python prototipi | Java sürümü |
|---|---|---|
| İş kuralları | `app/domain/rules.py` | `kural/Kurallar.java` |
| Varlıklar / ORM | SQLAlchemy `app/db/models.py` | JPA/Hibernate `alan/*.java` |
| İstek doğrulama | Pydantic `app/schemas` | Bean Validation `api/Istekler.java` |
| Servisler | `app/services` | `servis/*Servisi.java` |
| Uç noktalar | FastAPI router'ları | Spring `@RestController` |
| Şema kurulumu | `create_all` + SQL dosyası | Flyway `V1__sema.sql`, `V2__tetikleyiciler_ve_viewlar.sql` |

---

## 4. Kullanılan teknolojiler

| Alan | Teknoloji | Neden |
|---|---|---|
| Dil | **Java 21** (LTS) | Güçlü tip sistemi; `BigDecimal` ile kesin para hesabı; `record` ile kısa veri sınıfları |
| Çatı | **Spring Boot 3.3** (Web MVC) | Endüstri standardı; bağımlılık enjeksiyonu, deklaratif transaction |
| ORM | **Spring Data JPA / Hibernate 6** | Varlık sınıfları, JPQL sorguları, satır kilitleri (`PESSIMISTIC_WRITE`) |
| Doğrulama | **Jakarta Bean Validation** | Alan kısıtları ve özel `@Gecerli` (TC, IBAN, plaka, telefon) kısıtı |
| Veritabanı | **PostgreSQL** (18.6 ile test edildi) | `EXCLUDE` kısıtı, trigger'lar, rapor view'ları, `timestamptz` |
| Şema yönetimi | **Flyway** | Sürümlü SQL göçleri |
| API dokümanı | **springdoc-openapi** (Swagger UI) | Koddan otomatik OpenAPI 3; jar içinden çalışır |
| Arayüz | **Alpine.js** + **Tailwind CSS** | Node/React derleme adımı olmadan reaktif, modern arayüz |
| Derleme | **Maven** (`mvnw` sarmalayıcısı) | Maven kurmadan derleme |
| Test | **JUnit 5** + ortak sözleşme testleri (pytest) | Birim testleri ve uçtan uca API testleri |
| Güvenlik | **Spring Security** + **JWT** (HS256), BCrypt | Rol bazlı yetki (`@PreAuthorize`), durumsuz (stateless) oturum |
| Kod kısaltma | **Lombok** | Varlık sınıflarında getter/setter |

Arayüz kütüphaneleri (Tailwind, Alpine.js, Inter yazı tipi, ReDoc) `static/vendor/` klasöründedir; Swagger UI jar içinde gelir. Sistem **hiçbir dış adrese istek atmaz**.

**Raporlar (grafikli sezon analizi).** Yönetici, Muhasebe ve Fiyat yöneticisi **Raporlar** sekmesinde seçilen tarih aralığı (7 gün, 30 gün, 90 gün, 1 yıl ya da özel) için şunları görür:
- özet: toplam alım, brüt tutar, ortalama birim fiyat, ortalama randıman ve çatlak, ödenen ve açık hakediş
- günlük alım çubuk grafiği (üzerine gelince günün teslimat sayısı, tutarı ve ortalama fiyatı; tablo görünümü de var)
- seçilen kalite sınıfının taban fiyat geçmişi ve dönem içindeki değişimi
- günlük ortalama çatlak ve randıman eğilimi
- kalite sınıfı ve ürün türüne göre dağılım, en çok teslim eden 10 üretici, hakediş ödeme durumu

Grafikler dış kütüphane kullanmadan SVG olarak çizilir; site internetsiz çalışmaya devam eder. Renkler renk körlüğü denetiminden geçirilmiş, ikinci seri ayrıca kesikli çizgi ve doğrudan etiketle ayrılmıştır. Ortalamalar kg ağırlıklıdır; emanette bekleyen fıstık satışa çevrilene kadar alıma sayılmaz. Demo verisi, grafikler anlamlı olsun diye son 5 haftalık bir sezonu da içerir: 8 üretici, değişen günlük fiyatlar, ödemeler ve silo dolunca yapılan sevkiyatlar. Bu sezon gerçek servislerden "o günün saatiyle" geçirilerek üretildiği için fiyat kilidi, silo ve kesinti kuralları aynen uygulanır.

**Tema.** Renkler `app/static/css/app.css` başındaki CSS değişkenlerinde tanımlıdır: birincil derin fıstık ağacı yeşili `#1E4620` (hover `#2D5A27`), vurgu olgun kabuk `#C05621` / kehribar `#D97706`, zemin `#F7F8F6`, kartlar beyaz (`#E2E8F0` kenar, yumuşak gölge), başlıklar `#1A202C`, gövde metni `#4A5568`, tablo başlıkları `#EDF2F7`. Tailwind'in `emerald`, `teal`, `lime` ve `stone` ölçekleri de bu palete yeniden tanımlandığından şablonlardaki hazır sınıflar aynı temaya uyar. Aktif sekme koyu yeşil zemin ve altta kehribar çizgiyle gösterilir.

**Görseller ve çevrimdışı önbellek.** Giriş ekranında dalında olgunlaşmış kırmızı kabuklu fıstık, panel şeridinde kavlak (çatlak) fıstık fotoğrafı; ürün türü seçiminde, fiyat listesinde, çatlak primi ve silo kartlarında yaş / kuru-kavlak minyatürleri vardır. Fotoğraflar WebP'dir (4 dosya, toplam ~78 KB) ve koyu yeşil perde/maske ile verilerin okunurluğunu bozmaz. `/sw.js` service worker'ı panel kabuğunu, kütüphaneleri ve bu görselleri önbelleğe alır (API yanıtlarını almaz); önbellek adı sürüme bağlıdır. Fotoğraf kaynakları ve lisansları: [`app/static/img/foto/KAYNAKLAR.md`](app/static/img/foto/KAYNAKLAR.md).

---

## 5. Kurulum ve çalıştırma

### Gereksinimler
- Windows 10/11, macOS veya Linux
- **Java 21** (`java -version`) — örn. [Eclipse Temurin](https://adoptium.net)
- **PostgreSQL 15+** ([indir](https://www.postgresql.org/download/windows/); pgAdmin birlikte gelir)
- Python 3.11+ — yalnızca veritabanı kurulum betiği ve sözleşme testleri için
- İnternet yalnızca ilk derlemede, bağımlılıkları indirmek için gerekir. Sonrasında sistem tamamen çevrimdışı çalışır.

### 1) Veritabanını hazırlayın (bir kez)

```bash
git clone https://github.com/nisanurhrmn1/siirt-fistik-sistemi.git
cd siirt-fistik-sistemi
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.postgres_kurulum
```

Kurulum betiği `postgres` yönetici şifresini sorar ve şunları yapar:
- `fistik` adında ayrı bir uygulama kullanıcısı oluşturur; uygulama yönetici hesabıyla çalışmaz.
- `siirt_fistik` (asıl) ve `siirt_fistik_test` (testler) veritabanlarını oluşturur.
- Rastgele üretilen uygulama şifresini yalnızca `.env` dosyasına yazar (`.env` Git'e yüklenmez).

<details><summary>Python kullanmadan, elle kurulum</summary>

pgAdmin'deki Query Tool'da (postgres kullanıcısıyla):

```sql
CREATE ROLE fistik LOGIN PASSWORD 'kendi-sifreniz';
CREATE DATABASE siirt_fistik OWNER fistik ENCODING 'UTF8' TEMPLATE template0;
```

Ardından proje kökünde `.env` dosyası oluşturun:

```
DATABASE_URL=postgresql://fistik:kendi-sifreniz@localhost:5432/siirt_fistik
```
</details>

### 2) ⚡ Tek tıkla başlatma (önerilen)

**Windows:** proje klasöründeki **`baslat.bat`** dosyasına çift tıklayın. Betik ilk seferde Java projesini derler, sunucuyu başlatır ve paneli tarayıcıda açar. Örnek veriyle başlatmak için (üretici tablosu boşsa yükler):

```bash
baslat.bat --fistik.demo-verisi=true
```

İlk açılışta Flyway tabloları, trigger'ları ve view'ları kurar. Uygulama da yönetici kullanıcıyı, A/B/Iskarta kalite sınıflarını, örnek kesinti türlerini ve siloları otomatik oluşturur.

### Geliştirici komutları

```bash
cd java-backend
.\mvnw.cmd spring-boot:run          # geliştirme sunucusu (http://127.0.0.1:8000)
.\mvnw.cmd test                     # JUnit birim testleri
.\mvnw.cmd package                  # target/siirt-fistik.jar
java -jar target\siirt-fistik.jar --server.port=8080
```

| Adres | İçerik |
|---|---|
| http://127.0.0.1:8000/ | Web yönetim paneli |
| http://127.0.0.1:8000/docs | Swagger UI (API'yi tarayıcıdan deneme) |
| http://127.0.0.1:8000/redoc | ReDoc (okunabilir API dokümanı) |
| http://127.0.0.1:8000/openapi.json | OpenAPI 3 tanımı |

Tartım yapabilmek için önce **Fiyat & Depo** sekmesinden günlük fiyat girilmelidir. Veriler pgAdmin'de `siirt_fistik` veritabanı altında incelenebilir; view'lar (`v_producer_balance`, `v_daily_purchases`, `v_silo_stock` …) doğrudan SQL raporu olarak kullanılabilir.

### Ayarlar

| Ayar | Varsayılan | Açıklama |
|---|---|---|
| `DATABASE_URL` (`.env`) | — | `postgresql://kullanici:sifre@localhost:5432/siirt_fistik` |
| `TEST_DATABASE_URL` (`.env`) | — | Sözleşme testleri için ayrı veritabanı |
| `--server.port` / `PORT` | `8000` | Sunucu portu |
| `DEMO_VERISI` / `--fistik.demo-verisi` | `false` | `true` ise boş veritabanına örnek veri yükler |
| `DEMO_HESAPLARI` | `true` | Giriş ekranında tek tıkla demo girişi |
| `GECE_SIFIRLAMA` | `false` | `true` ise demo verisini her gece 03:00'te ve açılışta o güne ait tartım yoksa sıfırlar |
| `JWT_SECRET` (`.env`) | geçici | Giriş token'larının imza anahtarı (en az 32 karakter) |
| `SEED_DEMO_DATA` | `true` | Kalite sınıfı, kesinti ve silo tanımlarını oluşturur |
| `YONETICI_KULLANICI`, `YONETICI_SIFRESI`, `YONETICI_AD` | — | Kalıcı yönetici hesabı: açılışta oluşturulur, gece sıfırlamasında silinmez. Şifre yalnızca ortam değişkeninde durur; panelden değiştirilebilir (`YONETICI_SIFRE_SIFIRLA=true` ile bir sonraki açılışta ortam değişkenindeki şifreye döner) |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_CHAT_ID` | — | Hesap talebi gelince yöneticiye Telegram bildirimi. İkisi de boşsa bildirim atlanır (loga uyarı), talep yine kaydedilir |
| `SMS_SAGLAYICI` | `simulasyon` | `netgsm` ise gerçek SMS gönderilir (`SMS_KULLANICI`, `SMS_SIFRE`, `SMS_BASLIK` gerekir); eksikse simülasyona düşer |
| `SMS_ETKIN` | `true` | `false` ise tartım ve avans SMS'i hiç gönderilmez |
| `API_DOKUMANI` | `true` | `false` ise Swagger (`/docs`), ReDoc ve `/openapi.json` tamamen kapanır (gerçek kullanımda önerilir). Panel menüsünde API bağlantısı yoktur; adres doğrudan yazılarak açılır. |

### Kantar sahasında kullanım

Kantar sekmesi fare kullanmadan, klavye ve kantar indikatörüyle çalışacak şekilde tasarlandı.

**Kantar indikatörü (seri port).** Formun sağ üstündeki **Bağlan** düğmesiyle indikatörün bağlı olduğu COM portu seçilir (⚙ menüsünden baud hızı; çoğu cihazda 9600). Brüt ve dara alanlarındaki **⚖ Oku** düğmeleri (ya da `F2` / `F3`) indikatörden **kararlı** değeri okur:

- `US` (kararsız, araç hâlâ sallanıyor) satırları atlanır, `ST` (kararlı) satırı beklenir. Durum bayrağı göndermeyen cihazlarda art arda 3 aynı değer kararlı sayılır.
- Okunan değer alana **kilitli** yazılır ve fişte `(K)` olarak görünür. "Elle düzelt" ile kilit açılırsa ya da değer elle yazılırsa fişte `(E)` yazar; kaynak veritabanına da kaydedilir (`gross_source`, `tare_source`).
- Tarayıcı seri portu desteklemiyorsa (Firefox, Safari, telefon) ya da cihaz takılı değilse sistem durmaz: uyarı verir ve elle girişe izin verir.
- Web Serial yalnızca **Chrome / Edge masaüstü** ve **HTTPS** (ya da `localhost`) üzerinde çalışır. İzin verilen port bir sonraki açılışta sormadan bağlanır.

**Klavye akışı.** Plaka → Üretici (yazıp `Enter`; `↑` `↓` ile eşleşenler arasında gezilir) → Ürün türü (`←` `→`) → Brüt → Araç darası → Çuval sayısı → Kalite → Kaydet. `Enter` bir sonraki alana geçer; `F9` veya `Ctrl`+`Enter` kaydedip fişi basar. Fiş kapanınca imleç bir sonraki aracın plakasına döner.

**Çuval darası.** Net = Brüt − Araç darası − (Çuval sayısı × Çuval darası). Çuval darası ⚙ menüsünden ayarlanır (varsayılan 1 kg) ve o bilgisayarda saklanır.

**Ürün türü.** Kuru-kavlak ve yaş fıstığın kalite sınıfları, fiyatları ve siloları ayrıdır: `A` / `B` / `ISK` ve `YA` / `YB` / `YISK`. Fiyat ekranında iki grup ayrı görünür. Yaş fıstıkta nem sınırı uygulanmaz. Yaş fıstık kurutma firesi nedeniyle kuru-kavlağın yaklaşık %40–50'si fiyatından alınır; demo verisinde A / B / ISK = 300 / 260 / 150 ₺, YA / YB / YISK = 135 / 115 / 65 ₺. Eşikler örnektir; merkezin kendi yönergesine göre `quality_grades` tablosundan güncellenmelidir.

**Üretici cari hesap dökümü.** Üretici & Finans sekmesinde üretici seçilip **Cari Hesap Ekstresi Al** ile açılır; isteğe bağlı tarih aralığı seçilir. A4 sayfada:

- başlık, üretici bilgileri (ad soyad, T.C. kimlik / vergi no, üretici kodu, telefon) ve rapor tarihi
- tarih sıralı tek hareket tablosu: Tarih/Saat · Belge/Fiş No · İşlem türü (teslimat, kesinti, avans, ödeme; ödeme yöntemiyle) · Ürün & Sınıf · Miktar (kg) · Birim fiyat · Borç · Alacak · Bakiye (A: merkez borçlu, B: üretici borçlu)
- alt toplam: teslim edilen kg, brüt hakediş, kesintiler, verilen avans, nakit ve havale ödemeler, **kalan net bakiye**
- "Üretici İmzası" ve "Yetkili İmzası" alanları

**Yazdır / PDF** ile yazdırılır; yazdırma penceresinde "PDF olarak kaydet" seçilirse PDF olur.

**Müstahsil bilgilendirme SMS'i.** Tartım kaydedilince ve avans verilince üreticiye SMS gider:

> Sn. Fatma Demir, KF-2026-000007 ile 1.000 kg Kuru-kavlak A sınıfı fıstığınız teslim alınmıştır. Avans mahsubu sonrası net hakediş: 290.400,00 TL. Güncel bakiyeniz: 711.480,00 TL.

- Sağlayıcı `SmsSaglayici` arayüzüyle değiştirilebilir. Hazır olanlar: **Netgsm** (HTTP API) ve **simülasyon**. Yeni bir sağlayıcı (ör. İletiMerkezi) için arayüz uygulanıp `Sms.SmsAyarlari`'na eklenir.
- Varsayılan **simülasyon**dur: gerçek SMS gitmez, mesaj loglanır, panelde "SMS Gönderildi (Simülasyon)" bildirimi ve fişte "SMS Gönderildi ✓" görünür.
- SMS hiçbir zaman tartımı veya avansı bozmaz: işlem kaydedildikten sonra gönderilir; sağlayıcı hata verirse işlem geçerli kalır, fişte "SMS gönderilemedi" ve nedeni görünür.
- Her gönderim `sms_messages` tablosuna yazılır (`GET /api/v1/sms`).
- Tutarlar SMS'te "₺" yerine "TL" ile yazılır (₺ işareti standart SMS karakter setinde yok). Bu mesajlar bilgilendirme amaçlıdır; ticari ileti sayılmadığı için İYS onayı gerektirmez, yine de üreticinin telefonunun SMS için kullanılacağı kayıt sırasında kendisine söylenmelidir.

**Gün sonu raporu.** Kantar sekmesinde Bugünkü Teslimatlar tablosunun üstünden gün seçilip **Gün Sonu Raporu Al** ile indirilir. CSV dosyası Excel'de çift tıklayınca doğrudan açılır. İçinde özet (kg, tutar, kesinti, avans mahsubu, kalan hakediş), kasa (nakit / havale / çek ödemeler ve avanslar, kasadan çıkan nakit), ürün türü kırılımı, teslimat listesi, kasa hareketleri ve silo bazlı giren stok bulunur.

**Emanet fıstık.** Kantar formunda **Teslim şekli: Emanete bırak** seçilirse fıstık tartılır, kalite sınıfı belirlenir, lotu siloya girer ve üreticinin **emanet stoğuna** yazılır; fiyat kilitlenmez, hakediş ve cari hareket oluşmaz. Fişte "EMANET" yazar, üreticiye "emanet olarak teslim alınmıştır" SMS'i gider.

- Üretici bozdurmak istediğinde Üretici & Finans sekmesindeki teslimat satırında **Satışa Çevir** (Yönetici, Muhasebe) düğmesine basılır. **Satılacak miktar** girilir (varsayılan: kalan emanetin tamamı); pencere bugünkü fiyat, çatlak primi, boş tane kesintisi, kesintiler ve avans mahsubuyla net hakedişi gösterir.
- Onaylanınca satılan miktar için ayrı bir **Emanet Bozdurma fişi (EB-…)** açılır: fiyatı o anda kilitlenir, hakedişi normal akışla oluşur. Emanet lotundaki stok satılan kadar bu fişin lotuna aktarılır; kalan kg siloda emanet olarak kalır. Örneğin 1.200 kg emanetin 400 kg'ı bozdurulursa 800 kg emanette kalır, üretici daha sonra kalanı (veya bir kısmını) başka günün fiyatıyla satabilir.
- Emanet fişi kalıcı belge olarak kalır ve kalan kg'ı gösterir. Kalandan fazlası satılamaz; emanete sonradan fiyat yazılamaz ve satılan miktar geri azaltılamaz. Bu kurallar veritabanında da korunur.
- Silo kartlarında ve sevkiyat ekranında silodaki emanet miktarı görünür. Sevkiyatta önce merkezin satın aldığı lotlar çıkar, emanet en son kullanılır; emanete dokunacak bir çıkışta uyarı verilir.
- Gün sonu raporunda emanet teslimatlar ve o gün satışa çevrilenler ayrı listelenir.

**Numune analizi ve çatlak primi.** Kantar formunda **Randıman analizi (numuneden)** açılırsa numune gramı (varsayılan 100 g), çatlak gram ve kör/boş gram girilir; çatlak ve boş oranı hem ekranda hem sunucuda hesaplanır, gramlar da kaydedilir ve fişte yazar. Fiyat & Depo sekmesindeki **Çatlak Primi / İskontosu** kartından (Yönetici, Fiyat yöneticisi) ürün türü başına kural tanımlanır:

> Birim fiyat = baz fiyat + (çatlak % − baz çatlak %) × puan başı ₺, en fazla ± azami fark

Örneğin baz %85, puan başı 2 ₺, azami ±20 ₺ iken %90 çatlak +10 ₺/kg prim, %80 çatlak −10 ₺/kg iskonto alır.

Aynı kartta **Boş tane iskontosu** da tanımlanır: kör/boş oranı eşiği aşarsa eşik üzeri her puan için baz fiyattan ₺/kg düşülür (ör. eşik %3, puan başı 5 ₺ iken %6 boş → −15 ₺/kg). Çatlak yüksek olsa bile boş tane fazlaysa fiyat kırılır. Kesinti fişte "Boş tane kesintisi" olarak görünür ve kilitlenen birim fiyata yansır:

> Birim fiyat = baz fiyat + çatlak primi − boş tane kesintisi Kural kapalıyken baz fiyat aynen uygulanır. Prim fiyat kilidinin parçasıdır: fişte baz fiyat, prim ve birim fiyat ayrı görünür, sonradan değiştirilemez. Demo verisinde kuru-kavlak için kural açıktır.

**Satış ve sevkiyat (depodan çıkış).** **Sevkiyat** sekmesinden alıcı firmaya kamyonla çıkış yapılır (Yönetici ve Depo sorumlusu; diğer roller yalnızca görür). Akış ve klavye sırası: Alıcı → Plaka → Şoför → Çıkış silosu → Dara (boş araç, `F3`) → Brüt (dolu araç, `F2`) → Satış birim fiyatı → Ödeme durumu (nakit alındı / havale alındı / vadeli-açık hesap) → `F9` ile onay.

- Net çıkış kadar silo stoğu düşer. Düşüm, silodaki lotlardan **ilk giren ilk çıkar** sırasıyla yapılır; irsaliyede hangi üreticinin lotundan ne kadar çıktığı görünür.
- Silodaki stoktan fazla çıkış hem ekranda hem sunucuda reddedilir; veritabanı da bir lotun eksiye düşmesine izin vermez (`trg_stock_non_negative`).
- Alıcılar müşteri kartı olarak saklanır; "ANTEP FISTIKÇILIK" ile "Antep Fıstıkçılık" aynı müşteridir. Vadeli satışların açık hesap toplamı müşteri listesinde görünür.
- Onaydan sonra **Kantar Çıkış ve Sevk İrsaliyesi** 80 / 58 mm termal veya A5 olarak basılır. Bu belge kantar çıkış belgesidir; resmî e-irsaliye yerine geçmez.
- Gün sonu raporunda sevkiyatlar, satış tahsilatı (nakit / havale / vadeli), kasa net nakdi ve silo bazlı giren / çıkan kg da yer alır.

**Üretici bakiye ve emanet sorgulama (halka açık).** Giriş ekranındaki **Üretici Bakiye ve Emanet Sorgula** düğmesiyle üretici şifresiz olarak, T.C. Kimlik No ve kayıtlı telefonunun son 4 hanesiyle kendi özetini görür: teslim ettiği toplam kg, güncel emanet stoğu, aldığı avans, yapılan ödemeler, net alacak bakiyesi ve son 10 teslimat fişi. Ekran mobil uyumludur.

- Yalnızca o üreticinin verisi döner; yanıtta T.C., telefon, IBAN ve soyadı yoktur (ad "Ahmet Y." biçiminde maskelenir).
- "Kayıt yok" ile "telefon eşleşmedi" aynı mesajı verir; hangi T.C.'nin kayıtlı olduğu anlaşılamaz.
- Son 4 hane yalnızca 10.000 olasılık olduğundan hatalı denemeler sınırlanır: aynı T.C. için 5, aynı IP'den 60 hatalı denemeden sonra 15 dakika beklenir (`fistik.sorgu.*` ayarları). T.C. loglara yazılmaz.
- Sonuç kartı 3 dakika sonra kendiliğinden kapanır (ortak cihazda açık kalmasın).
- Daha güçlü doğrulama gerekirse sonraki adım: kayıtlı telefona SMS ile tek kullanımlık kod.

**Alıcılar ve tahsilat.** **Alıcılar** sekmesinde sevkiyat yapılan her firmanın toplam satışı, tahsil edilen tutar (peşin + sonradan) ve kalan açık hesabı listelenir.

- **Tahsilat Ekle** (Yönetici, Muhasebe): alıcı, tutar (varsayılan: açık hesap), ödeme türü (nakit, havale/EFT, çek/senet), belge / dekont no ve tarih (gelecek tarih olamaz). Açık hesaptan fazlası alıcı avansı olarak kalır. Tahsilat makbuzu `TH-…` numarası alır; kayıt sonradan değiştirilemez (veritabanı tetikleyicisi).
- **Ekstre**: alıcının tüm sevkiyat irsaliyeleri (borç) ve ödemeleri (alacak: peşin tahsilat ve sonradan tahsilatlar) tarih sıralı, yürüyen bakiyeli A4 döküm; isteğe bağlı tarih aralığı, yazdır / PDF, imza alanları.
- Gün sonu raporunda alıcı tahsilatları (nakit / havale / çek) ayrı satırdadır; nakit tahsilat kasaya giriş olarak kasa net nakdine eklenir.

**Resmî kesintiler.** Stopaj (%2), borsa tescil (%0,2), SGK / Bağ-Kur (%2) ve komisyon (%1) açıldığında hakedişte brüt tutardan düşülür; fişte, cari ekstrede ve dökümde satır satır görünür. Fiyat & Depo sekmesindeki **Resmî Kesinti Ayarları** kartından (Yönetici, Muhasebe) her kesinti açılıp kapatılır ve oranı değiştirilir. **Yeni kurulumda hepsi kapalı başlar**; v2.9.0 öncesi kurulmuş veritabanlarında (canlı demo dahil) mevcut ayar korunur. Değişiklik yalnızca bundan sonraki hakedişlere uygulanır; oluşmuş hakedişlerin oranı saklıdır. Oranlar örnektir, güncel mevzuata göre ayarlanmalıdır.

**Termal fiş.** Fiş 80 mm (veya ⚙ menüsünden 58 mm) rulo kâğıda göre tasarlandı: sayfanın geri kalanı yazdırılmaz, rulodan boş kâğıt akmaz. Yazıcı ayarında kenar boşluğu **Yok**, ölçek **%100** seçilmelidir. Yazdırma penceresini her seferinde görmemek için kantar bilgisayarında Chrome `--kiosk-printing` parametresiyle açılabilir; fiş varsayılan yazıcıya doğrudan basılır.

### Kullanıcılar ve roller

Panel açıldığında giriş ekranı gelir. Her rol yalnızca kendi işlemlerini yapabilir. Bu kurallar **sunucuda** (`@PreAuthorize`) uygulanır; panel ayrıca yetkisi olmayan butonları kilitler ve nedenini gösterir.

| Rol | Kullanıcı adı | Yapabildikleri |
|---|---|---|
| Yönetici | `admin` | Her şey |
| Kantar memuru | `kantar` | Tartım ve fiş kesme (canlı hakediş önizlemesi dahil) |
| Muhasebe | `muhasebe` | Üretici kaydı, avans verme, hakediş ödemesi |
| Fiyat yöneticisi | `fiyat` | Günlük taban fiyat belirleme |
| Depo sorumlusu | `depo` | Satış ve sevkiyat (depodan çıkış), stok ve raporları izleme |

Okuma işlemleri (listeler, raporlar, ekstre) giriş yapmış herkese açıktır. Her kayıt, işlemi yapan kullanıcıyla imzalanır (`weighed_by_id`, `created_by_id`…).

**Yeni kullanıcılar nasıl eklenir?** Herkese açık bir "kaydol" yoktur, çünkü rolü kullanıcı değil yönetici belirler (aksi halde herkes kendini Muhasebe yapıp ödeme girebilirdi). İki yol vardır:

1. **Hesap talebi:** Giriş ekranındaki **"Hesap talep edin"** bağlantısıyla çalışan ad, kullanıcı adı, görev ve şifresini gönderir. Hesap, yönetici onaylayana kadar giriş yapamaz. Yönetici rolü talep edilemez. `TELEGRAM_BOT_TOKEN` ve `TELEGRAM_BOT_CHAT_ID` tanımlıysa yöneticinin Telegram'ına anında bildirim düşer (ad, kullanıcı adı, rol, not, tarih ve panel bağlantısı; şifre asla gönderilmez). Bildirim talep veritabanına işlendikten sonra arka planda gider: Telegram'a ulaşılamasa da form beklemez ve talep kaybolmaz. Kullanıcılar sekmesindeki **Telegram'ı test et** düğmesi deneme mesajı gönderir ve sorunu ekranda söyler: değişken eksik, token geçersiz, sohbet bulunamadı / bota /start yazılmamış, bot engellenmiş ya da Telegram'a ulaşılamıyor. Token hiçbir yanıtta yer almaz, sohbet kimliği maskeli gösterilir.
2. **Yöneticinin eklemesi:** Yönetici **Kullanıcılar** sekmesinden kullanıcıyı geçici bir şifreyle ekler. Kullanıcı ilk girişte kendi şifresini belirler.

Yönetici aynı sekmeden talepleri onaylar (gerekirse rolü değiştirerek) veya reddeder, rol değiştirir, hesabı pasifleştirir ve şifre sıfırlar. Rol değişikliği ve pasifleştirme, kullanıcının açık oturumunda bir sonraki istekte geçerli olur (rol token'dan değil veritabanından okunur). Her kullanıcı üst bardaki **Şifre** düğmesiyle kendi şifresini değiştirebilir.

- **Demo modu** (varsayılan açık): Giriş ekranında her rol için **tek tıkla giriş** düğmesi vardır. Hesaplar ilk açılışta oluşturulur; başlangıç şifresi `application.properties` içindeki `fistik.baslangic-sifresi` ayarıdır. Herkese açık demoda bu hesaplar kilitlidir (rolü, şifresi değiştirilemez); denemek için yeni kullanıcı eklenebilir. Gece sıfırlaması açıksa sonradan eklenen kullanıcılar da her gece silinir.
- **Gerçek kullanım:** `DEMO_HESAPLARI=false` ve güçlü bir `BASLANGIC_SIFRESI` ortam değişkeni verin.
- **Güvenlik ayrıntıları:**
  - Şifreler BCrypt özeti olarak saklanır.
  - Token 8 saat (bir vardiya) geçerlidir; `.env` içindeki `JWT_SECRET` ile imzalanır.
  - Yanlış girişte "kullanıcı adı veya şifre hatalı" denir; hangi kullanıcı adlarının var olduğu sızdırılmaz.

### İnternette yayınlama

Depoda bir `Dockerfile` ve bir Render kurulum dosyası (`render.yaml`) bulunur. Sistem ücretsiz olarak **Neon** (PostgreSQL) ve **Render** (sunucu) üzerinde yayınlanabilir. Herkese açık demo için her gece 03:00'te demo verisi kendini sıfırlar. Adım adım rehber: **[docs/YAYINLAMA.md](docs/YAYINLAMA.md)**

### Python prototipi (isteğe bağlı)

İnternetsiz ve PostgreSQL'siz hızlı bir gösterim için Python prototipi hâlâ çalışır: **`python-demo.bat`** ayrı bir SQLite dosyasıyla (`demo.db`) açılır. Python sunucusu `.\.venv\Scripts\python.exe -m uvicorn app.main:app` komutuyla da başlatılabilir; `.env` varsa aynı PostgreSQL veritabanını kullanır.

---

## 6. API uç noktaları

Tüm uç noktalar `/api/v1` önekiyle başlar. Ayrıntılı istek/yanıt örnekleri `/docs` adresindedir.

Giriş dışındaki tüm `/api/v1` uç noktaları `Authorization: Bearer <token>` başlığı ister. Swagger'da sağ üstteki **Authorize** düğmesiyle token girilebilir.

| Metot | Yol | Açıklama | Başarı |
|---|---|---|---|
| **Oturum** ||||
| `POST` | `/oturum/giris` | Kullanıcı adı ve şifreyle giriş → JWT | 200 |
| `POST` | `/oturum/demo-giris` | Demo hesabıyla tek tıkla giriş (yalnızca demo modunda) | 200 |
| `GET` | `/oturum/demo-hesaplar` | Giriş ekranındaki demo hesapları (şifre içermez) | 200 |
| `GET` | `/oturum/ben` | Oturumdaki kullanıcı, rolü ve yetkileri | 200 |
| `POST` | `/oturum/hesap-talebi` | Hesap talebi (giriş gerektirmez; yönetici onayına düşer) | 201 |
| `POST` | `/kullanicilar/telegram-test` *(Yönetici)* | Telegram ayarlarını ve token'ı denetler, deneme mesajı gönderir; hata varsa nedenini Türkçe döndürür (20 saniyede bir) | 200 |
| `POST` | `/oturum/sifre-degistir` | Kendi şifresini değiştirme | 200 |
| **Kullanıcılar** *(yalnızca Yönetici)* ||||
| `GET` | `/kullanicilar` | Kullanıcılar ve bekleyen talepler | 200 |
| `POST` | `/kullanicilar` | Geçici şifreyle kullanıcı ekleme | 201 |
| `POST` | `/kullanicilar/{id}/onayla` | Talebi onaylama (isteğe bağlı farklı rol) | 200 |
| `DELETE` | `/kullanicilar/{id}/talep` | Talebi reddetme | 204 |
| `PATCH` | `/kullanicilar/{id}` | Ad, rol veya aktiflik değiştirme | 200 |
| `POST` | `/kullanicilar/{id}/sifre-sifirla` | Geçici şifre belirleme | 200 |
| **Üreticiler** ||||
| `POST` | `/ureticiler` | Yeni üretici (TC/VKN, telefon, IBAN doğrulamalı) | 201 |
| `GET` | `/ureticiler` | Sayfalı, aranabilir üretici listesi | 200 |
| `GET` | `/ureticiler/{id}` | Üretici detayı | 200 |
| `GET` | `/ureticiler/{id}/bakiye-ekstre?baslangic=&bitis=` | Cari hesap özeti, teslimatlar (ürün türüyle), avanslar, ödemeler, yürüyen bakiyeli hareketler | 200 |
| **Kantar ve Alım** ||||
| `POST` | `/tartimlar` | Tartım + kalite → fiyat kilidi → hakediş → stok (tek transaction) | 201 |
| `POST` | `/tartimlar/onizleme` | Kaydetmeden tahmini hakediş (paneldeki canlı hesaplama) | 200 |
| `GET` | `/tartimlar?tarih=` | Günün teslimatları | 200 |
| `GET` | `/tartimlar/{id}` | Teslimat / kantar fişi detayı | 200 |
| **Fiyat Yönetimi** ||||
| `POST` | `/fiyatlar` | Kalite sınıflarına göre taban fiyat girişi | 201 |
| `GET` | `/fiyatlar/guncel` | Şu an geçerli fiyatlar | 200 |
| **Finans** ||||
| `POST` | `/avanslar` | Üreticiye avans verme | 201 |
| `GET` | `/hakedisler/{id}` | Hakediş detayı (kesintiler, avans mahsupları) | 200 |
| `POST` | `/hakedisler/{id}/odeme-yap` | Kısmi veya tam ödeme (önce açık avansı mahsup eder) | 201 / 200* |
| **Depo ve Raporlar** ||||
| `GET` | `/depo/stok-durumu?gruplama=silo\|kalite` | Silo veya kalite sınıfına göre stok ve doluluk | 200 |
| `GET` | `/raporlar/gunluk-ozet?tarih=` | Günlük alım (kg), ödenen tutar, ortalama randıman | 200 |
| `GET` | `/raporlar/uretici-bakiyeleri` | Tüm üreticilerin bakiye ve açık avansı | 200 |
| `GET` | `/raporlar/analiz?baslangic=&bitis=` *(Yönetici, Muhasebe, Fiyat yön.)* | Grafikli analiz: günlük seri, kalite / ürün dağılımı, en çok teslim eden üreticiler, taban fiyat geçmişi, ödeme durumu (varsayılan son 30 gün, en fazla 366 gün) | 200 / 422 |
| `GET` | `/raporlar/gun-sonu?tarih=` | Gün sonu kasa & kantar raporu (JSON) | 200 |
| `POST` | `/tartimlar/{id}/satisa-cevir` | Emaneti (gövdede `miktar_kg` ile kısmen veya tamamen) bugünkü fiyatla satışa çevir; EB-… bozdurma fişi döner (Yönetici, Muhasebe) | 200 |
| `GET` | `/tartimlar/{id}/satis-onizleme?miktar_kg=` | Emanet bugün satılsaydı: fiyat, prim, boş kesintisi, kesinti, avans mahsubu, net | 200 |
| `GET` | `/fiyatlar/catlak-primi` | Çatlak primi / iskontosu kuralları | 200 |
| `PUT` | `/fiyatlar/catlak-primi/{urunTuru}` | Kuralı güncelle (Yönetici, Fiyat yöneticisi) | 200 |
| **Satış ve Sevkiyat** ||||
| `POST` | `/sevkiyatlar` | Sevkiyat kaydı; silo stoğu lot bazında düşer (Yönetici, Depo sorumlusu) | 201 |
| `GET` | `/sevkiyatlar?tarih=` | Sevkiyatlar (tarih yoksa son 100) | 200 |
| `GET` | `/sevkiyatlar/{id}` | Sevkiyat detayı ve çıkan lotlar (irsaliye) | 200 |
| `GET` | `/sms?uretici_id=` | Gönderilen bilgilendirme SMS'leri (Yönetici, Muhasebe) | 200 |
| `POST` | `/musteriler/{id}/tahsilatlar` | Alıcıdan tahsilat (Yönetici, Muhasebe) | 201 |
| `GET` | `/musteriler/{id}/ekstre?baslangic=&bitis=` | Alıcı cari ekstresi (sevkiyatlar, tahsilatlar, yürüyen bakiye) | 200 |
| `POST` | `/sorgu/uretici` *(giriş gerektirmez)* | Üretici bakiye ve emanet özeti (T.C. + telefonun son 4 hanesi; hatalı deneme sınırlı) | 200 / 400 / 429 |
| `GET` | `/kesintiler` | Resmî / ticari kesinti tanımları | 200 |
| `PUT` | `/kesintiler/{kod}` | Kesinti oranı ve açık/kapalı (Yönetici, Muhasebe) | 200 |
| `GET` | `/musteriler` | Alıcı firmalar, satış toplamları ve açık hesap | 200 |
| `GET` | `/raporlar/gun-sonu.csv?tarih=` | Aynı rapor, Excel'de açılan CSV (UTF-8 BOM, `;`, ondalık virgül) | 200 |
| **Sistem** ||||
| `GET` | `/saglik` *(önek yok)* | Sağlık kontrolü | 200 |

\* Kalan tutarın tamamı avansa mahsup edildiyse ödeme kaydı oluşmaz ve **200** döner.

### Hata yanıtları

| Kod | Ne zaman | Örnek gövde |
|---|---|---|
| 400 | İş kuralı ihlali | `{"hata": "A sınıfı için tartım anında (22.10.2026 08:15) onaylı fiyat yok."}` |
| 401 | Giriş yok / token geçersiz / yanlış şifre | `{"hata": "Oturum açmanız gerekiyor."}` |
| 403 | Rolün yetkisi yok | `{"hata": "Bu işlem için yetkiniz yok (rolünüz: Kantar memuru)."}` |
| 404 | Kayıt yok | `{"hata": "Üretici bulunamadı (id=42)."}` |
| 409 | Tekrarlı kayıt | `{"hata": "Bu TC Kimlik No ile kayıtlı bir üretici zaten var (id=1)."}` |
| 422 | Doğrulama hatası | `{"hata": "Gönderilen veriler geçersiz.", "detaylar": [{"alan": "kalite.nem_orani", "mesaj": "En fazla 100 olabilir."}]}` |

### Örnek: tartım kaydı

```bash
curl -X POST http://127.0.0.1:8000/api/v1/tartimlar -H "Content-Type: application/json" -d "{\"uretici_id\": 1, \"plaka\": \"56 ABC 123\", \"brut_kg\": 4800, \"dara_kg\": 3800, \"kalite\": {\"catlak_orani\": 90, \"randiman\": 58, \"bos_orani\": 2, \"curuk_orani\": 1, \"nem_orani\": 6}}"
```

---

## 7. Ekran görüntüleri

**Günlük özet kartları** — bugünkü alım, brüt tutar, kasadan çıkan ödeme, ortalama randıman

![Günlük özet](docs/ekran-goruntuleri/01-ozet-paneli.png)

| **Kantar & Teslimat** — tartım ve kalite girişi, canlı hakediş hesabı | **Kantar fişi** — kilitli fiyat, kesintiler, yazdırılabilir |
|---|---|
| ![Kantar ekranı](docs/ekran-goruntuleri/02-kantar-ekrani.png) | ![Kantar fişi](docs/ekran-goruntuleri/03-kantar-fisi.png) |

**Üretici & Finans** — üretici listesi, cari bakiye, açık avans, hakedişler ve ödeme

![Üretici ve finans](docs/ekran-goruntuleri/04-uretici-finans.png)

**Fiyat & Depo** — günlük taban fiyat paneli, silo doluluk kartları, kaliteye göre stok

![Fiyat ve depo](docs/ekran-goruntuleri/05-fiyat-depo.png)

**Swagger** — `/docs` adresindeki etkileşimli API dokümantasyonu

![Swagger](docs/ekran-goruntuleri/06-swagger-docs.png)

---

## 8. Testler

**Java birim testleri (JUnit 5)** — veritabanı gerektirmez:

```bash
cd java-backend
.\mvnw.cmd test
```

`KurallarTest`: TC Kimlik ve IBAN algoritmaları, plaka/telefon normalizasyonu ve fişe basılan telefonun maskelenmesi, kuruş yuvarlama, kesinti yöntemleri, Türkiye saatine göre gün sınırı, demo verisi için sabitlenen saatin iş bitince geri alınması. `SmsTest`: Netgsm yanıtları. `TelegramTest` (15 test, sahte Telegram sunucusuyla): mesaj biçimi ve Türkiye saati, kullanıcı metninin HTML olarak yorumlanmaması, ayarsızken istek atılmaması, `sendMessage` isteği, Telegram hata verdiğinde ya da ulaşılamadığında istisna fırlatılmaması; test düğmesinde eksik değişkenin, geçersiz token'ın, "chat not found" / "/start yazılmamış" / "engellenmiş" hatalarının Türkçe açıklamaya çevrilmesi, art arda basışın sınırlanması, yanıtta token olmaması, yapıştırılan tırnak ve boşlukların temizlenmesi. `DurumMakinesiTest` (13 test): fiş geçiş tablosunun belgeyle aynı olması — tam 7 izinli geçiş, son durumlardan (`SETTLED`, `DEPOSITED`, `CANCELLED`) çıkış yok, geriye geçiş yok, yalnızca hakedişi oluşmamış fiş iptal edilebilir.

**Sözleşme testleri (uçtan uca)** — aynı test paketi hem Java hem Python sunucusuna karşı çalışır. Böylece iki sürümün aynı davrandığı kanıtlanır:

```bash
# Java sunucusunu test veritabanına bağlı başlatın (ayrı bir terminalde):
#   $env:DATABASE_URL = "<.env içindeki TEST_DATABASE_URL>"; java -jar java-backend\target\siirt-fistik.jar --server.port=8020
.\.venv\Scripts\python.exe -m pytest -q --java http://127.0.0.1:8020   # Java (144 test: 30 + 10 güvenlik + 9 kullanıcı + 8 saha + 4 rapor + 8 sevkiyat + 4 SMS + 11 emanet/prim + 7 tahsilat/kesinti + 5 sorgu + 7 Telegram + 4 analiz + 15 kabul + 18 durum makinesi + 4 fiş)
.\.venv\Scripts\python.exe -m pytest -q --pg                           # Python + PostgreSQL (30 test)
.\.venv\Scripts\python.exe -m pytest -q                                # Python + SQLite (23 test)
```

- **`tests/test_api.py`** (22 test): Uç noktaların hepsini HTTP üzerinden dener. Kapsam:
  - doğrulama hataları (negatif kg, %100'ü aşan oran, geçersiz TC/IBAN)
  - fiyat kilidi ve aynı gün çoklu teslimat
  - avansın teslimattan büyük olması ve sonradan verilen avansın mahsubu
  - parçalı ödeme, stok ve günlük rapor
  - panelin ve doküman sayfalarının hiçbir dış adrese bağlı olmaması
  - fıstık fotoğraflarının WebP ve toplam 150 KB altında olması; service worker'ın bunları önbelleğe alıp API'yi almaması
- **`tests/test_postgres.py`** (8 test): Uygulamayı atlayıp doğrudan SQL ile veri bozmaya çalışır ve PostgreSQL'in reddettiğini doğrular. Kapsam: cari hesap defterinin değiştirilememesi, onaylı ve kilitli fiyatların korunması, çakışan fiyat aralığı, hakediş formülü, yanlış kalitenin siloya girememesi, rapor view'larının API ile aynı sonucu vermesi.
- **`tests/test_guvenlik.py`** (10 test, yalnızca Java): Kapsam:
  - giriş yapılmadan API'ye erişilememesi; sahte token ve yanlış şifrenin reddi
  - yanlış girişte kullanıcı adlarının sızdırılmaması
  - rol kuralları (kantar memuru ödeme yapamaz, muhasebe tartım yapamaz, depo sorumlusu avans ve ödeme yapamaz)
  - her kaydın işlemi yapan kullanıcıyla imzalanması
- **`tests/test_kullanicilar.py`** (9 test, yalnızca Java): Kapsam:
  - hesap talebinin onaylanmadan giriş yapamaması, onayda rolün değiştirilebilmesi, reddedilen talebin silinmesi
  - yönetici rolü talep edilememesi, tekrarlı kullanıcı adı ve kısa şifrenin reddi
  - geçici şifrenin ilk girişte değiştirilmesi ve şifre sıfırlama
  - pasifleştirmenin ve rol değişikliğinin açık oturumda hemen geçerli olması
  - demo hesaplarının ve yöneticinin kendi hesabının korunması
- **`tests/test_durum_makinesi.py`** (18 test, yalnızca Java): [docs/04](docs/04_DURUM_MAKINELERI_VE_SOZLESMELER.md) geçiş tablosundaki yasak ("—") hücreler. API ile: hemen satış fişini ve bozdurma fişini satışa çevirmek, tamamen bozulmuş emanetten 1 kg daha, kalan + 0,01 kg / 0 / eksi miktar, tamamen ödenmiş hakedişe ikinci ödeme, tükenmiş silodan sevkiyat; fiyat değişince `SETTLED` fişin aynı kalması. SQL ile (uygulama atlanarak): `SETTLED` ve `DEPOSITED` fişten her duruma geçiş, tanımsız durum (`PARTIALLY_SETTLED`), kilitli fiyatın, satılan emanet miktarının değiştirilmesi — hepsini veritabanı reddeder.
- **`tests/test_kabul.py`** (15 test, yalnızca Java): [docs/03](docs/03_KABUL_KRITERLERI_VE_KALITE.md) belgesindeki senaryoların birebir karşılığı. KK-1 fiyat kilidi; KK-2 avans hakedişten büyükken net ödemenin 0 ₺, bakiyenin −209.600 ₺ olması; KK-3 çatlak primi ve boş iskontosunun 7 sınır değeri ile baz değerin hemen altında sınıf düşmesi; KK-4 1.200 kg emanetin 400 kg'ı bozulunca 800 kg kalması; KS-2 iki ayrı bağlantıdan **aynı anda** gönderilen iki sevkiyat / iki tartımdan yalnızca birinin geçmesi (stok eksiye düşmez, kapasite aşılmaz); aynı üreticiye eşzamanlı tartım ve emanet bozdurmanın kilitlenmeden (deadlock) geçmesi (ADR-003); KS-1 önizleme ve kayıt tepki süresinin ölçülmesi (`--sure-esigi 500` verilirse eşik de doğrulanır).
- **`tests/test_analiz.py`** (4 test, yalnızca Java): boş aralıkta her günün sıfırla dönmesi; alım toplamı, kg ağırlıklı randıman, kalite sınıfı payları (toplam %100), üreticilerin kg'a göre sıralanması, fiyat geçmişinin son noktası ve emanetin alıma sayılmaması; ters ve 366 günden uzun aralığın reddi; yalnızca Yönetici, Muhasebe ve Fiyat yöneticisinin erişebilmesi.
- **`tests/test_telegram.py`** (7 test, yalnızca Java): test, 127.0.0.1 üzerinde sahte bir Telegram API'si açar. Sunucu `TELEGRAM_API_ADRESI=http://127.0.0.1:8029`, `TELEGRAM_BOT_TOKEN=123456:TEST`, `TELEGRAM_BOT_CHAT_ID=42` ile başlatılır; test `FISTIK_TELEGRAM_SAHTE_PORT=8029` ile çalıştırılır. Kapsam: talep kaydedilince doğru sohbete HTML mesaj gitmesi (şifre içermez, kullanıcı metni kaçışlı); başarısız talepte (alınmış kullanıcı adı, yönetici rolü) mesaj gitmemesi; yanıtın Telegram'ı beklememesi. Test düğmesi için: yalnızca yöneticinin kullanabilmesi, sahte sohbete deneme mesajı gitmesi (token ve kimlik yanıtta açıkça yok), art arda basışta beklemesi; ayarsız sunucuda eksik değişkenlerin adıyla söylenmesi. Sahte Telegram ayarlıyken 6 test çalışır, 1'i atlanır; ayarsızken 3'ü çalışır, 4'ü atlanır.
- **`tests/test_sorgu.py`** (5 test, yalnızca Java): doğru bilgiyle yalnızca kendi özetinin dönmesi (başka üreticinin verisi, T.C., telefon, IBAN ve soyadının yanıtta olmaması); "kayıt yok" ile "telefon yanlış"ın aynı mesajı vermesi; doğrulamalar; 5 hatalı denemeden sonra 429 (doğru bilgi de bekletilir, başka T.C. etkilenmez); sorgunun giriş gerektirmemesi.
- **`tests/test_tahsilat.py`** (7 test, yalnızca Java): açık hesap ve tahsilat (fazlası alıcı avansı), alıcı ekstresinde yürüyen bakiye ve dönem devri, tarih ve tutar doğrulamaları, yetki, tahsilat kaydının değiştirilemezliği, gün sonu kasasına giriş; resmî kesintilerin açılıp kapatılması ve oran değişikliğinin yalnızca yeni hakedişlere uygulanması.
- **`tests/test_emanet.py`** (11 test, yalnızca Java): parçalı bozdurma (400 / 1.200 kg; kalan emanet, silodaki emanet ve lot aktarımı, kalandan fazlasının reddi, kalanın başka gün fiyatıyla satılması); boş tane iskontosu; emanetin siloya girip hakediş ve cari hareket oluşturmaması; fiyat yokken de alınabilmesi; satışa çevirmenin o günün fiyatıyla ve avans mahsubuyla hakediş oluşturması, ikinci kez çevrilememesi, yetkisi; sevkiyatta önce merkezin kendi lotlarının çıkması; çatlak primi, iskontosu ve azami sınır; numune gramlarından oran hesabı; veritabanının emanet fişine fiyat yazılmasını engellemesi.
- **`tests/test_sms.py`** (4 test, yalnızca Java): tartımda ve avansta SMS metni ve simülasyon durumu, fişte SMS bilgisinin görünmesi, SMS kayıt listesi; cari dökümde hareketlerin belge no, ürün & sınıf, kg ve birim fiyat içermesi.
- **`tests/test_sevkiyat.py`** (8 test, yalnızca Java): ilk giren ilk çıkar lot düşümü ve tutar; stoktan fazla ve boş silodan çıkışın reddi; doğrulamalar; yalnızca Yönetici ve Depo sorumlusunun sevkiyat yapabilmesi; müşteri kartının Türkçe harf farkıyla tekrarlanmaması ve açık hesap toplamı; veritabanının eksi stoğu reddetmesi; gün sonu raporunda sevkiyat ve tahsilat.
- **`tests/test_raporlar.py`** (4 test, yalnızca Java): cari dökümde ürün türü, avans ve ödeme listeleri ve dönem filtresi; gün sonu raporunda nakit/havale ayrımı, kasadan çıkan nakit, kalan hakediş, ürün türü ve silo girişleri; CSV'nin Excel uyumu (BOM, `;`, ondalık virgül).
- **`tests/test_saha.py`** (8 test, yalnızca Java): Kapsam:
  - çuval darasının nete ve önizlemeye yansıması, neti sıfırlayan çuval darasının reddi
  - yaş fıstığın kendi sınıfı, fiyatı ve silosuyla alınması (%35 nemle Iskarta sayılmaması); yaş fiyatı yoksa kuru fiyatla alınmaması
  - elle atanan sınıfın ürün türüyle uyuşması, ağırlık kaynağının (kantar / elle) kaydedilmesi

> PostgreSQL testleri (`--pg`) test veritabanının şemasını silip yeniden kurar. Ardından Java testlerini çalıştıracaksanız Java sunucusunu yeniden başlatın; Flyway şemayı tamamlar.

> Java'ya geçişte bu testler bir sıralama hatasını yakaladı: Hibernate, yeni fiyatı onaylayan güncellemeyi eski fiyatı kapatan güncellemeden önce gönderiyordu. O an iki onaylı fiyat çakıştığı için PostgreSQL'in `EXCLUDE` kısıtı işlemi reddetti. Hata `Kurallar.fiyatOnayla` içinde düzeltildi; veritabanı koruması amacına uygun çalıştı.

---

## 9. Proje yapısı

```
siirt-fistik-sistemi/
├── baslat.bat                Java sunucusunu derler/başlatır, paneli açar (Windows)
├── Dockerfile, render.yaml   Bulutta yayın (Docker imajı, Render Blueprint)
├── java-backend/             ★ Ana sistem: Java 21 + Spring Boot 3
│   ├── pom.xml, mvnw.cmd     Maven projesi ve sarmalayıcısı
│   └── src/
│       ├── main/java/tr/edu/siirt/fistik/
│       │   ├── SiirtFistikApplication.java   Giriş noktası
│       │   ├── alan/         19 JPA varlığı + enum'lar
│       │   ├── kural/        Kurallar (iş kuralları), Dogrulama, Hatalar
│       │   ├── servis/       Tartım, Finans, Fiyat, Rapor, Üretici servisleri; başlangıç ve demo verisi
│       │   ├── api/          REST kontrolcüleri, istek/yanıt record'ları, hata yönetimi, @Gecerli
│       │   ├── web/          Swagger/ReDoc ve OpenAPI ayarları
│       │   └── config/       .env okuyucu, JSON (snake_case, BigDecimal → metin)
│       ├── main/resources/
│       │   ├── application.properties
│       │   ├── db/migration/ V1__sema.sql, V2__tetikleyiciler_ve_viewlar.sql (Flyway)
│       │   └── static/       Panel (index.html, redoc.html, static/css·js·img·vendor)
│       └── test/java/        JUnit testleri
├── app/                      Python (FastAPI) prototipi — panelin kaynak şablonları da burada
├── db/                       schema.sql, postgres_triggers_views.sql
├── docs/                     GEREKSINIMLER.md, UML.md, ER.md, ekran-goruntuleri/
├── scripts/
│   ├── postgres_kurulum.py   PostgreSQL kullanıcı/veritabanı kurulumu, .env üretimi
│   ├── java_panel_aktar.py   Paneli (app/templates) Java projesine aktarır
│   ├── demo.py, demo_verisi.py, scenario_test.py, export_ddl.py   Python prototipi araçları
├── tests/                    Ortak sözleşme testleri (Java: --java, Python: --pg)
├── python-demo.bat           Python prototipi, SQLite ile çevrimdışı demo
├── requirements.txt          Python bağımlılıkları (kurulum betiği ve testler için)
└── .env.example              Ortam değişkenleri örneği (.env Git'e yüklenmez)
```

---

## 10. Bilinen kısıtlar ve geliştirme önerileri

| Konu | Mevcut durum | Öneri |
|---|---|---|
| Şifre unutma | Şifreyi yalnızca yönetici sıfırlayabilir; hatalı giriş denemesi sınırı yok | E-postayla sıfırlama bağlantısı ve art arda hatalı girişte geçici kilit |
| Kesinti oranları | Örnek değerler (stopaj %2, borsa %0,2, komisyon %1) | Güncel mevzuata göre yönetim ekranından düzenleme |
| Tailwind | Tarayıcıda derleyen Play CDN sürümü (yerel dosya) | Üretimde Tailwind CLI ile önceden derlenmiş CSS |
| Tahsilat düzeltme | Tahsilat kaydı değiştirilemez; yanlış girişi düzeltecek ters kayıt ekranı yok | Yönetici onaylı ters kayıt (iptal makbuzu) |
| Kantar entegrasyonu | Seri port (Web Serial) ile okunur; yalnızca Chrome/Edge masaüstü. Kantar kaynağı tarayıcıdan bildirildiği için tek başına hileye karşı kesin kanıt değildir | Kantar bilgisayarında indikatörü sunucuya doğrudan imzalı gönderen küçük bir servis; TCP/IP indikatör desteği |
| Raporlar | Cari döküm yazdır / PDF (tarayıcı), gün sonu raporu CSV | Sunucuda üretilen PDF ve gerçek .xlsx, sezonluk raporlar |

---

## Lisans

Bu proje eğitim amaçlı geliştirilmiştir. Arayüzde kullanılan üçüncü taraf kütüphanelerin lisansları için:
[`app/static/vendor/README.md`](app/static/vendor/README.md)
Fotoğraflar (Wikimedia Commons; CC BY 4.0, CC BY 2.0, kamu malı): [`app/static/img/foto/KAYNAKLAR.md`](app/static/img/foto/KAYNAKLAR.md)

Önceki Python (FastAPI) sürümüne `git checkout python-surum` ile dönülebilir.
