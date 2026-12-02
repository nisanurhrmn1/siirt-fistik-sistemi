# 04 · Durum Makineleri, Sözleşmeler ve Değişmezler

> BMH-405 Yazılım Mühendisliği · Hafta 6 — Formale doğru: durum makineleri, sözleşmeler ve değişmezler
> İlgili belgeler: [01 Kapsam](01_KAPSAM_VE_AKTORLER.md) · [02 Belirsizlik kaydı](02_BELIRSIZLIK_KAYDI.md) · [03 Kabul kriterleri](03_KABUL_KRITERLERI_VE_KALITE.md) · [ER](ER.md)

Bu belgedeki durumlar, geçişler ve kurallar **kodla aynıdır**; belge bir niyet değil, sistemin kendi tanımıdır:

| Belgedeki | Koddaki karşılığı | Doğrulayan |
|---|---|---|
| Fiş geçiş tablosu (§2.2) | `alan/TicketStatus.java` (`gecebilir`, `sonDurum`) ve `Kurallar.durumDegistir` | `DurumMakinesiTest` (JUnit, 13 test) |
| Yasak geçişler ("—" hücreleri) | Veritabanı tetikleyicisi `trg_weigh_tickets_status_transition` (V11) + CHECK kısıtları | `tests/test_durum_makinesi.py` (18 test) |
| Sözleşmeler (§5) | Servis ve kural sınıflarındaki ön koşul denetimleri, tetikleyiciler | `tests/test_kabul.py`, `test_emanet.py`, `test_sevkiyat.py` |

---

## 1. Neden durum makinesi?

Bir kantar fişi ömrü boyunca birkaç aşamadan geçer: tartılır, sınıflanır, fiyatı kilitlenir, hakedişi çıkar; ya da emanete bırakılır ve parça parça satışa çevrilir. Her aşamada **yapılabilecek işler farklıdır**: emanet fişine ödeme yapılamaz, fiyatı kilitlenmiş fiş emanete döndürülemez. Bu kurallar `if` cümlelerine dağılırsa bir gün biri unutulur. Durum makinesi, hangi durumda hangi olayın kabul edileceğini **tek bir tabloda** toplar; tabloda olmayan her geçiş yasaktır.

Sistemde iki iç içe durum makinesi vardır:

| Nesne | Durum alanı | Ne anlatır |
|---|---|---|
| Teslimat / fiş (`weigh_tickets`) | `status` (`TicketStatus`) | Malın kabul ve fiyatlandırma süreci |
| Hakediş (`settlements`) | `status` (`SettlementStatus`) | Paranın ödeme süreci |

Lotun ayrı bir durum alanı **yoktur**; lot durumu stok hareketlerinden **türetilir** (§3). Bu bilinçli bir karardır: aynı bilgi iki yerde tutulmazsa iki kaynak birbirini tutmaz hâle gelemez.

---

## 2. Teslimat / fiş yaşam döngüsü

### 2.1 Durum diyagramı

```mermaid
stateDiagram-v2
    direction TB
    [*] --> GROSS_WEIGHED: brüt tartım
    GROSS_WEIGHED --> NET_WEIGHED: dara tartımı
    NET_WEIGHED --> GRADED: kalite analizi, hemen satış (fiyat kilitlenir)
    NET_WEIGHED --> DEPOSITED: kalite analizi, emanete bırak (fiyat yok)
    GRADED --> SETTLED: hakediş oluşur
    GROSS_WEIGHED --> CANCELLED: iptal (gerekçeli)
    NET_WEIGHED --> CANCELLED: iptal (gerekçeli)
    GRADED --> CANCELLED: iptal (gerekçeli)
    SETTLED --> [*]
    CANCELLED --> [*]
    DEPOSITED --> [*]

    state DEPOSITED {
        direction TB
        state "Bozulmamış" as Bozulmamis
        state "Kısmen bozulmuş" as KismenBozulmus
        state "Tamamen bozulmuş" as TamamenBozulmus
        [*] --> Bozulmamis
        Bozulmamis --> KismenBozulmus: emanet boz (kalan > 0)
        KismenBozulmus --> KismenBozulmus: emanet boz (kalan > 0)
        Bozulmamis --> TamamenBozulmus: emanet boz (kalanın tamamı)
        KismenBozulmus --> TamamenBozulmus: emanet boz (kalanın tamamı)
    }

    note right of DEPOSITED
        Her bozdurma yeni bir EB fişi doğurur.
        O fiş GRADED doğar, aynı işlemde SETTLED olur.
        Emanet fişi DEPOSITED kalır (emanet belgesi).
    end note
```

**Okuma notları**

- **Tek işlemli kayıt.** Kantarda **F9** ile kaydedilen tartım, tek veritabanı işleminde `GROSS_WEIGHED → NET_WEIGHED → GRADED → SETTLED` (ya da `… → DEPOSITED`) yolunu yürür. Ara durumlar diskte kalıcı olarak görünmez; ama kurallar her adımda ayrı ayrı denetlenir (ör. dara yalnızca `GROSS_WEIGHED` fişe girilebilir).
- **"Kısmen ödendi" fişin değil hakedişin durumudur.** `PARTIALLY_SETTLED` adlı bir fiş durumu yoktur ve bilerek eklenmedi: kısmi ödeme `SettlementStatus.PARTIALLY_PAID` ile, kısmi bozdurma ise emanet fişindeki `deposit_sold_kg` ile izlenir. Bir fiş "kısmen hakedişli" olamaz; hakediş ya vardır ya yoktur.
- **Emanet fişinin alt durumları türetilmiştir:** *Bozulmamış* (`deposit_sold_kg = 0`), *Kısmen bozulmuş* (`0 < deposit_sold_kg < net_kg`), *Tamamen bozulmuş* (`deposit_sold_kg = net_kg`). Ayrı bir alan değildir; satılan miktardan hesaplanır.
- **İptal** tasarımda vardır, durum makinesi ve veritabanı buna izin verir; ancak panelde / API'de iptal uç noktası **henüz yoktur** (FG-KNT-09 🟡). Tek işlemli kayıtta fiş ara durumlarda beklemediği için bugün iptal edilecek açık bir fiş de oluşmaz.

### 2.2 Geçiş tablosu

Satırlar fişin durumu, sütunlar olaylar. Hücre: olaydan sonraki durum. **—** bilinçli olarak yasaklanmış geçiştir (API iş kuralı hatası verir, veritabanı reddeder). 🔒 işaretli hücreler müşteriyle konuşularak kapatılmış sınır kararlarıdır ([02 Belirsizlik kaydı](02_BELIRSIZLIK_KAYDI.md)).

| Durum ↓ / Olay → | Tartım Kaydet | Emanet Boz | Fiyat Güncelle | Sevkiyat Yap | İptal Et |
|---|---|---|---|---|---|
| *(yeni fiş)* | **SETTLED** (hemen satış) / **DEPOSITED** (emanet) | — | — | — | — |
| `GROSS_WEIGHED` | NET_WEIGHED (dara) | — | GROSS_WEIGHED (fiyat henüz kilitli değil) | — | CANCELLED ¹ |
| `NET_WEIGHED` | GRADED / DEPOSITED (analiz) | — | NET_WEIGHED | — | CANCELLED ¹ |
| `GRADED` | SETTLED (hakediş) | — | GRADED, fiyat **değişmez** 🔒 B-03 | GRADED (fiş etkilenmez; lot düşer) | CANCELLED ¹ |
| `SETTLED` | — | — 🔒 (emanet değil) | SETTLED, fiyat ve hakediş **değişmez** 🔒 B-03 | SETTLED (fiş etkilenmez; lot düşer) | — (ters kayıt gerekir) |
| `DEPOSITED`, bozulmamış / kısmen | — | DEPOSITED (kalan ↓) + yeni **EB fişi: SETTLED** 🔒 B-04 | DEPOSITED (fiyat yok; bozdurma günündeki fiyat uygulanır) 🔒 B-04 | DEPOSITED (emanet lot **en son** düşer) 🔒 B-08 | — |
| `DEPOSITED`, tamamen bozulmuş | — | — (kalan 0) | DEPOSITED | DEPOSITED | — |
| `CANCELLED` | — | — | — | — | — |

¹ Tasarlandı, durum makinesi ve veritabanı izin veriyor; uç nokta henüz yok (FG-KNT-09 🟡).

**Sınır değerleri (tablonun kenarları):**

| Kenar | Sistemin davranışı | Test (`tests/test_durum_makinesi.py`) |
|---|---|---|
| Emanet boz: miktar = kalan (1.200 / 1.200 kg) | Kabul; emanet *tamamen bozulmuş* olur, fiş yine `DEPOSITED` | `test_emanet_fisi_dogrudan_odenemez_ve_tamami_bozulunca_kapanir` |
| Emanet boz: miktar = kalan + 0,01 kg | Ret (400) | aynı test |
| Emanet boz: 0 veya eksi miktar | Ret (400 / 422) | aynı test |
| Tamamen bozulmuş emanette 1 kg daha | Ret (400: "…emanetinin tamamı zaten satışa çevrilmiş") | aynı test |
| Hemen satış fişini (`SETTLED`) satışa çevirmek | Ret (400) | `test_settled_fis_satisa_cevrilemez` |
| Bozdurma fişini (EB, `SETTLED`) yeniden bozmak | Ret (400) | `test_bozdurma_fisi_tekrar_bozdurulamaz` |
| Fiyat 300 → 350 ₺ yapılınca `SETTLED` fiş | Fiyatı 300 ₺, brüt hakedişi 300.000 ₺ kalır | `test_fiyat_guncellemesi_settled_fisi_degistirmez` |
| Tamamen ödenmiş hakedişe 1 ₺ daha | Ret (400), hakediş `PAID` kalır | `test_tamamen_odenmis_hakedise_ikinci_odeme_yapilamaz` |
| Tükenmiş silodan 1 kg sevkiyat | Ret (400) | `test_tukenmis_silodan_sevkiyat_yapilamaz` |
| SQL ile `SETTLED → GRADED / NET_WEIGHED / GROSS_WEIGHED / DEPOSITED / CANCELLED` | Veritabanı reddeder (V11 tetikleyicisi) | `test_veritabani_settled_fisten_cikisa_izin_vermez` (5 durum) |
| SQL ile `DEPOSITED → GRADED / SETTLED / CANCELLED` | Veritabanı reddeder | `test_veritabani_emanet_fisinden_cikisa_izin_vermez` (3 durum) |
| SQL ile tanımsız durum (`PARTIALLY_SETTLED`) | Veritabanı reddeder (CHECK) | `test_veritabani_tanimsiz_durumu_reddeder` |
| SQL ile `SETTLED` fişin fiyatını değiştirmek | Veritabanı reddeder | `test_veritabani_settled_fisin_fiyatini_degistirmeye_izin_vermez` |
| SQL ile satılan emanet miktarını azaltmak / netin üstüne çıkarmak | Veritabanı reddeder | `test_veritabani_emanetten_satilan_miktari_geri_alamaz` |
| SQL ile satış fişine "satılan emanet" yazmak | Veritabanı reddeder (CHECK) | `test_veritabani_satis_fisine_emanet_satisi_yazamaz` |

### 2.3 Tasarımda "?" olan hücreler ve akıbetleri

Geçiş tablosu ilk çizildiğinde aşağıdaki hücrelerin cevabı belli değildi ("?"). Her biri müşteriye sorulacak bir soruya dönüştürüldü ([02 Belirsizlik kaydı](02_BELIRSIZLIK_KAYDI.md)); kapananlar tabloya karar olarak, açık kalanlar sistemin bugünkü davranışıyla birlikte işlendi. Tabloda artık açıklamasız "?" hücresi yoktur.

| Hücre (durum × olay) | Soru | Soruldu mu? | Akıbet |
|---|---|---|---|
| `SETTLED` × Fiyat Güncelle | Gün içinde fiyat değişirse sabahki fişin hakedişi değişir mi? | ✅ B-03 | **KAPALI** — değişmez (fiyat kilidi) |
| `DEPOSITED` × Emanet Boz (kısmi) | Emanetin bir kısmı bozdurulabilir mi, fiyat hangi gün? | ✅ B-04 | **KAPALI** — kısmi bozdurma; bozdurma günündeki fiyat |
| `DEPOSITED` × Fiyat Güncelle | Emanetin fiyatı teslimat günü mü belirlenir? | ✅ B-04 | **KAPALI** — fiyat yok, bozdurma gününde belirlenir |
| `GRADED` / `SETTLED` × Sevkiyat Yap | Sevkiyat fişin durumunu etkiler mi? | ✅ B-08 | **KAPALI** — etkilemez; stok lot üzerinden düşer (FIFO) |
| `DEPOSITED` × Sevkiyat Yap | Merkez stoğu yetmezse emanet sevk edilebilir mi? | ✅ B-10 (soru yazıldı) | **AÇIK** — bugün: en son düşer, yasak değil |
| `GROSS_WEIGHED` / `NET_WEIGHED` / `GRADED` × İptal Et | Hakedişi oluşmamış fiş iptal edilebilir mi? | ✅ B-12 (soru yazıldı) | **AÇIK** — durum makinesi ve veritabanı izin veriyor, uç nokta yok |
| `SETTLED` × İptal Et | Hakedişi çıkmış fiş iptal mi, ters kayıt mı? | ✅ B-12 (soru yazıldı) | **AÇIK** — bugün: yasak (—), ters kayıt gerekir |

### 2.4 Hakediş (ödeme) durumu

```mermaid
stateDiagram-v2
    direction LR
    [*] --> UNPAID: net ödenecek > 0
    [*] --> OFFSET_ONLY: tamamı avansa mahsup (net = 0)
    UNPAID --> PARTIALLY_PAID: kısmi ödeme
    UNPAID --> PAID: kalanın tamamı ödendi
    PARTIALLY_PAID --> PARTIALLY_PAID: kısmi ödeme
    PARTIALLY_PAID --> PAID: kalanın tamamı ödendi
    PAID --> [*]
    OFFSET_ONLY --> [*]
```

Hakedişin tutar alanları (`gross_amount`, `deductions_total`, `net_payable` …) oluştuktan sonra veritabanında değiştirilemez (`trg_settlements_freeze`); değişen tek şey `paid_amount` ve ona bağlı durumdur. `PAID` ve `OFFSET_ONLY` durumundaki hakedişe ödeme yapılamaz.

---

## 3. Silo lotu yaşam döngüsü (türetilmiş durum)

Lotun durumu, o lotun stok hareketlerinin toplamından (`stok = Σ quantity_kg`) okunur:

| Türetilmiş durum | Tanım |
|---|---|
| **AKTİF** | `stok = başlangıç kg` (henüz hiç çıkış yok) |
| **KISMEN SEVK** | `0 < stok < başlangıç kg` |
| **TÜKENDİ** | `stok = 0` |
| *(dik eksen)* **EMANETTE** | Lotun fişi `DEPOSITED`: mal üreticinin; sevkiyatta en son düşer |

```mermaid
stateDiagram-v2
    direction LR
    state "AKTİF" as AKTIF
    state "KISMEN SEVK" as KISMEN_SEVK
    state "TÜKENDİ" as TUKENDI
    [*] --> AKTIF: tartım kaydet (lot siloya yerleşir)
    [*] --> AKTIF: emanet boz (satış lotu doğar)
    AKTIF --> KISMEN_SEVK: sevkiyat / emanet boz (çıkış < stok)
    AKTIF --> TUKENDI: sevkiyat / emanet boz (çıkış = stok)
    KISMEN_SEVK --> KISMEN_SEVK: sevkiyat (çıkış < stok)
    KISMEN_SEVK --> TUKENDI: sevkiyat (çıkış = stok)
    TUKENDI --> [*]
```

| Durum ↓ / Olay → | Tartım Kaydet | Emanet Boz | Fiyat Güncelle | Sevkiyat Yap | İptal Et |
|---|---|---|---|---|---|
| *(yok)* | **AKTİF** (yeni lot) | **AKTİF** (satış lotu, aynı silo) | — | — | — |
| AKTİF | — | KISMEN SEVK / TÜKENDİ (emanet lotu için) | AKTİF (lotun fiyatı yok) | KISMEN SEVK / TÜKENDİ | — ² |
| KISMEN SEVK | — | KISMEN SEVK / TÜKENDİ | KISMEN SEVK | KISMEN SEVK / TÜKENDİ | — ² |
| TÜKENDİ | — | — | TÜKENDİ | — (stoktan fazla çıkış) | — |

² Sevkiyat iptali yoktur; yanlış sevkiyat ters hareketle düzeltilir (gelecek çalışma).

**Neden saklanmıyor?** Lotun durumu bir sütunda tutulsaydı, her stok hareketinde o sütunu da güncellemek gerekirdi ve ikisi bir gün ayrışabilirdi. Stok hareketleri yalnızca eklenen bir defterdir; durum her an bu defterden hesaplanır (tek doğruluk kaynağı).

---

## 4. Geçersiz durumları yazılamaz kılmak (Yaron Minsky: *"Make illegal states unrepresentable"*)

Fişin durumu üç ayrı boolean bayrakla tutulsaydı (`emanetMi`, `odendiMi`, `iptalMi`), 2³ = 8 bileşim olurdu; bunların çoğu anlamsızdır (ör. hem `emanetMi` hem `iptalMi` hem `odendiMi` doğru olan bir fiş). Her kodda bu anlamsız bileşimlere karşı savunma yazmak gerekirdi. Bunun yerine:

1. **Tek durum alanı.** Fişin süreç durumu tek bir `enum` alanıdır (`TicketStatus`); aynı anda iki durumda olamaz. Ödeme bilgisi fişte değil hakedişte, kendi `enum`'uyla (`SettlementStatus`) tutulur.
2. **Durum ile alanların uyumu CHECK kısıtıyla bağlanır.** Bir durumun gerektirdiği alanlar yoksa, ya da o durumda olmaması gereken bir alan doluysa satır **yazılamaz**:

| Kısıt (PostgreSQL) | Yazılamayan geçersiz durum |
|---|---|
| `ck_weigh_tickets_ticket_status` | Tanımsız bir durum (ör. `PARTIALLY_SETTLED`) |
| `ck_weigh_tickets_priced_when_graded` | Fiyatı kilitlenmemiş `GRADED` / `SETTLED` fiş |
| `ck_weigh_tickets_price_snapshot_complete` | Yarım fiyat kaydı (fiyat var, kilit anı yok vb.) |
| `ck_weigh_tickets_deposit_unpriced` | Fiyatı olan `DEPOSITED` fiş ya da satış modunda emanet |
| `ck_weigh_tickets_deposit_sold` | Emanet olmayan fişte satılan emanet; netten fazla satılan emanet |
| `ck_weigh_tickets_parent` | Bozdurma tarihi olmayan bozdurma fişi |
| `ck_weigh_tickets_tare_required` | Darası olmayan, `GROSS_WEIGHED` ötesine geçmiş fiş |
| `ck_weigh_tickets_cancel_reason` | Gerekçesiz iptal |
| `ck_weigh_tickets_premium` | `birim fiyat ≠ taban + çatlak primi − boş iskontosu` |
| `ck_settlements_net_non_negative` | Eksi net ödenecek |
| `ck_advances_offset_range` | Avansından fazla mahsup edilmiş avans |
| `ck_daily_prices_revoked_fields` | İptal zamanı olmayan iptal edilmiş fiyat (ve tersi) |

3. **Geçişin kendisi de korunur.** CHECK kısıtı yalnızca *durumu* denetler; "SETTLED bir fiş GRADED'e dönebilir mi?" sorusunu denetleyemez. Bunun için `trg_weigh_tickets_status_transition` tetikleyicisi (V11) son durumlardan (`SETTLED`, `DEPOSITED`, `CANCELLED`) çıkışı ve geriye gidişi reddeder. Java tarafında aynı tablo `TicketStatus.gecebilir` ile tek adımlık geçişleri denetler; veritabanı, Hibernate'in bir işlemdeki birkaç adımı tek `UPDATE` ile yazabilmesi nedeniyle ileriye doğru ulaşılabilen tüm durumları kabul eder (geçişli kapanış), geri ve son durumlardan çıkışı ise asla.

> **Dürüst istisna:** Kullanıcı tablosunda hâlâ iki boolean vardır (`active`, `pending_approval`). "Hem aktif hem onay bekliyor" bileşimi kodda oluşturulmaz, ama veritabanında bir kısıtla engellenmez. İyileştirme adayı: tek bir `hesap_durumu` alanına (`ONAY_BEKLIYOR`, `AKTIF`, `PASIF`) çevirmek.

---

## 5. Sözleşmeyle tasarım (Design by Contract, Bertrand Meyer)

Her işlem bir sözleşmedir: **çağıran** ön koşulları sağlarsa, **işlem** son koşulları garanti eder; değişmezler işlemden önce de sonra da doğrudur; dokunulmayanlar (*frame*) işlemin hiçbir koşulda değiştirmediği verilerdir. Ön koşul sağlanmazsa işlem **hiçbir şey yazmadan** reddedilir (tek veritabanı işlemi, `@Transactional`).

### 5.1 `kantarTartimiKaydet()` — `TartimServisi.kaydet`, `POST /api/v1/tartimlar`

| | |
|---|---|
| **Ön koşullar** | Çağıranın `tartim` yetkisi var. Üretici kayıtlı ve **aktif**. `brüt > 0`, `0 ≤ dara < brüt`, net (çuval darası düşülmüş) `> 0`, plaka geçerli. Kalite oranları 0–100, `boş + çürük ≤ 100`. Hemen satışta: ürün türünün belirlenen sınıfı için **o an geçerli ve o an onaylı** fiyat var. Seçilmişse silo var, aktif, aynı sınıfa ait ve kapasitesi yetiyor; seçilmemişse böyle bir silo bulunabiliyor. |
| **Son koşullar** | Yeni fiş ve lot benzersiz, boşluksuz numara aldı. Fiş durumu: hemen satışta `SETTLED`, emanette `DEPOSITED`. Hemen satışta: `birim fiyat = taban(t) + çatlak primi − boş iskontosu` (t = tartım anı) kilitlendi; `hakediş.net = brüt − kesintiler − avans mahsubu ≥ 0`; mahsup en eski avanstan başladı (FIFO); üreticinin cari bakiyesi `brüt − kesintiler` kadar arttı. Emanette: fiyat, hakediş ve cari hareket **yok**. Her iki durumda: lotun tamamı tek bir uygun siloya yerleşti, silo stoğu net kg kadar arttı. Fiş, işlemi yapan kullanıcıyla imzalandı. |
| **Değişmezler** | Silo: tek kalite sınıfı, `0 ≤ stok ≤ kapasite`. Cari bakiye = cari defter hareketlerinin toplamı. Avans: `0 ≤ mahsup ≤ tutar`. Fiyat aralıkları aynı sınıf için çakışmaz. |
| **Dokunulmayanlar** | Daha önce kesilmiş **hiçbir fişin** fiyatı, ağırlığı, üreticisi ve hakedişi. Fiyat tablosu (yalnızca okunur). Başka üreticilerin cari hesabı ve avansları. Başka lotların stoğu. Kesinti oranları (hakedişe kopyalanır, kendileri değişmez). |

### 5.2 `emanetiSatisaCevir()` — `TartimServisi.emanetiSatisaCevir`, `POST /api/v1/tartimlar/{id}/satisa-cevir`

| | |
|---|---|
| **Ön koşullar** | Çağıranın `emanet_cevir` yetkisi var. Fiş var ve durumu `DEPOSITED`. `kalan = net − satılan > 0`. İstenen miktar verilmişse `0 < miktar ≤ kalan` (verilmemişse kalanın tamamı). Fişin sınıfı için **bugün** onaylı fiyat var. |
| **Son koşullar** | Ana fişe bağlı yeni bir bozdurma fişi (`EB-…`) oluştu, net = miktar, durumu `SETTLED`. Fiyat **bozdurma anındaki** taban fiyat + teslimattaki numuneye göre prim / iskonto ile kilitlendi. Bozdurma fişinin hakedişi, kesintileri ve avans mahsubu normal tartımdaki gibi oluştu. Emanet fişinde `satılan' = satılan + miktar`; durum yine `DEPOSITED`. Silodaki emanet lotundan **miktar kadar** yeni bir satış lotuna aktarıldı (aynı silo, transfer çifti). Üreticiye SMS gitti (işlem kaydedildikten sonra). |
| **Değişmezler** | `0 ≤ satılan ≤ net` (emanet fişinde). Silonun toplam stoğu **değişmez** (yalnızca malın sahibi değişir). Cari bakiye = defter toplamı. Satılan miktar asla azalmaz (`trg_weigh_tickets_freeze`). |
| **Dokunulmayanlar** | Emanet fişinin brüt / dara / net ağırlığı, kalite analizi ve teslim tarihi. Emanet fişinin durumu (`DEPOSITED` kalır). Silodaki **diğer** lotlar. Daha önceki bozdurma fişleri ve fiyatları. |

### 5.3 `sevkiyatOlustur()` — `SevkiyatServisi.kaydet`, `POST /api/v1/sevkiyatlar`

| | |
|---|---|
| **Ön koşullar** | Çağıranın `sevkiyat` yetkisi var. Silo var ve aktif, içinde **tek** kalite sınıfı var. `net = brüt − dara > 0`. Silo stoğu `≥ net`. Birim fiyat `> 0`. Alıcı adı verilmiş. |
| **Son koşullar** | Benzersiz sevkiyat numarası (`SV-…`), `tutar = net × birim fiyat`. Silo stoğu tam `net` kg azaldı; çıkış lotlardan **ilk giren ilk çıkar** sırasıyla ve **emanet lotlar en son** düşüldü, her lot için ayrı çıkış hareketi yazıldı. Alıcı yoksa oluştu (Türkçe büyük / küçük harf duyarsız eşleşme). Vadeli satışta alıcının açık hesabı `tutar` kadar arttı. |
| **Değişmezler** | Her lotun her silodaki stoğu `≥ 0` (`trg_stock_non_negative`). Silo tek sınıf. Stok = hareket defteri toplamı. |
| **Dokunulmayanlar** | Hiçbir fişin durumu, fiyatı ve hakedişi. Hiçbir üreticinin cari hesabı (sevkiyat merkezin malını satar; üreticinin hakedişi tartımda oluşmuştur). Diğer silolar. Fiyat tablosu. |

---

## 6. Sistemin dört temel değişmezi ve eşzamanlılık koruması

| # | Değişmez | Nerede uygulanır | Yarış durumuna karşı |
|---|---|---|---|
| **D1** | **Silo stoğu:** her lotun her silodaki stoğu `≥ 0`; silo toplamı `≤ kapasite`; siloda tek kalite sınıfı. | `Kurallar.siloKabulEderMi`, `silodanSevkEt`; `trg_stock_non_negative`, `trg_stock_grade_check` | Silo satırı `PESSIMISTIC_WRITE` ile kilitlenir (sevkiyatta ve tartımda yerleştirmede). |
| **D2** | **Cari bakiye:** üreticinin bakiyesi = değiştirilemez cari defter hareketlerinin toplamı; ödeme hakedişin kalanını ve bakiyeyi aşamaz. | `FinansServisi`, `Kurallar.hakedisOlustur`; `trg_ledger_append_only` | Üretici satırı `PESSIMISTIC_WRITE` ile kilitlenir (`ureticiKilitle`): aynı üreticiye eşzamanlı iki ödeme / avans / hakediş sıraya girer. Açık avanslar da kilitlenerek okunur. |
| **D3** | **Fiyat kilidi:** `GRADED` / `SETTLED` fişin fiyatı vardır ve bir kez yazılır; `birim = taban + prim − iskonto`. Aynı sınıf için onaylı fiyat aralıkları çakışmaz. | `Kurallar.fiyatKilitle`; `trg_weigh_tickets_freeze`, `ck_weigh_tickets_premium`, `EXCLUDE ex_daily_prices_no_overlap` | Yeni fiyat onaylanırken eski açık fiyat `PESSIMISTIC_WRITE` ile kilitlenip kapatılır; `EXCLUDE` kısıtı iki onaylı fiyatın bir an bile çakışmasına izin vermez. |
| **D4** | **Emanet önceliği:** emanet fişinde `0 ≤ satılan ≤ net` ve satılan azalmaz; sevkiyatta merkezin kendi lotları **önce**, emanet lotları **en son** düşer. | `Kurallar.emanetiSatisaCevir`, `silodanSevkEt` (sıralama); `ck_weigh_tickets_deposit_sold`, `trg_weigh_tickets_freeze` | Emanet fişi bozdurmada `PESSIMISTIC_WRITE` ile kilitlenir: aynı emanetten eşzamanlı iki bozdurma toplamda kalandan fazlasını satamaz. |

### `PESSIMISTIC_WRITE` yarış durumunu nasıl önler?

`em.find(…, LockModeType.PESSIMISTIC_WRITE)` PostgreSQL'de `SELECT … FOR UPDATE` üretir. İki işlem aynı satırı kilitlemek isterse ikincisi, birincisi bitene (commit / rollback) kadar **bekler**; sonra satırı ve stoğu **güncel hâliyle** okur ve kuralı yeniden denetler. Böylece "ikisi de kontrolü geçti, ikisi de yazdı" durumu (kontrol ile yazma arasındaki pencere, *check-then-act*) oluşmaz.

```
İşlem A (sevkiyat 700 kg)                    İşlem B (sevkiyat 700 kg)
─────────────────────────                    ─────────────────────────
SELECT silo FOR UPDATE   ✔ kilit alındı
stok = 1.000 ≥ 700 ✔                         SELECT silo FOR UPDATE   ⏳ bekliyor…
çıkış −700, COMMIT        → kilit bırakıldı
                                             ✔ kilit alındı
                                             stok = 300 < 700 ✘ → 400, ROLLBACK
```

Doğrulama: `test_kabul.py::test_ks2_ayni_stoga_esanli_iki_sevkiyattan_yalnizca_biri_gecer` (iki ayrı bağlantıdan aynı anda; biri 201, biri 400; stok 300). Kilit uygulamada atlansa bile `trg_stock_non_negative` stoğu eksiye düşürecek hareketi reddeder (`test_sevkiyat.py::test_veritabani_eksi_stoga_izin_vermez`).

### Açık soru (müşteri saati)

> **D4'ün sınırı:** Sevkiyatta emanet lotlar en sona bırakılır, ama merkezin kendi stoğu yetmezse sevkiyat **emanet lotlardan da** düşebilir; sistem bunu bugün yasaklamaz. Soru: *"Silodaki merkez stoğu biterse, üreticinin satışa çevrilmemiş emaneti tüccara sevk edilebilir mi, yoksa sevkiyat reddedilmeli mi?"* Cevap "reddedilmeli" ise D4 şu hâle gelir: *sevkiyat ≤ silo stoğu − silodaki emanet*. Bu değişiklik tek bir denetim ve bir sözleşme testi gerektirir.
