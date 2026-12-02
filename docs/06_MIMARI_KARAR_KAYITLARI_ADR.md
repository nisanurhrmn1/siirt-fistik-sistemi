# 06 · Mimari Karar Kayıtları (ADR)

> BMH-405 Yazılım Mühendisliği · Hafta 9 — Kararlar ve ortak dil
> İlgili belgeler: [05 Modülerlik ve mimari](05_MODULERLIK_VE_MIMARI_C4.md) · [04 Durum makineleri](04_DURUM_MAKINELERI_VE_SOZLESMELER.md) · [03 Kabul kriterleri](03_KABUL_KRITERLERI_VE_KALITE.md)

Mimari karar kaydı (ADR), bir kararın **ne olduğunu değil neden öyle olduğunu** saklar. Kod kararın sonucunu gösterir; gerekçesini ve vazgeçilen seçenekleri göstermez. Bir yıl sonra "neden mikroservis değil?" ya da "neden çevrimdışı tartım yok?" diye soran biri cevabı burada bulmalıdır (Naur: program bir teoridir; ADR bu teorinin yazılı hâlidir).

Her kayıt aynı şablonu izler: **Durum · Bağlam · Değerlendirilen Seçenekler · Karar · Gerekçe · Sonuçlar (olumlu ve olumsuz ödünleşimler)**.

| No | Başlık | Durum |
|---|---|---|
| [ADR-001](#adr-001) | Mikroservis yerine katmanlı modüler monolit (dış sınırlarda port & bağdaştırıcı) | ✅ Kabul edildi |
| [ADR-002](#adr-002) | İnternet kesintisinde: çevrimdışı tartım kuyruğu yerine yalnızca arayüz kabuğu önbelleği | ✅ Kabul edildi (çevrimdışı tartım kuyruğu ertelendi) |
| [ADR-003](#adr-003) | Silo stok yarış durumları için iyimser kilit yerine `PESSIMISTIC_WRITE` | ✅ Kabul edildi |
| [ADR-004](#adr-004) | Durum geçişlerinin uygulamaya ek olarak veritabanı tetikleyicisiyle (V11) zorunlu kılınması | ✅ Kabul edildi |

---

<a id="adr-001"></a>
## ADR-001 · Mikroservis yerine katmanlı modüler monolit

| | |
|---|---|
| **Durum** | ✅ Kabul edildi · Ekim 2026 · Uygulandı (Java 21 / Spring Boot 3, tek dağıtım birimi) |
| **Bağlam** | Sistem; tartım, fiyat, hakediş, avans, emanet, silo, sevkiyat ve rapor işlerini kapsar. Bu işlerin çoğu **aynı anda aynı veriyi** değiştirir: bir tartım tek işlemde fiş, fiyat kilidi, hakediş, cari defter, avans mahsubu ve silo stoğu yazar. Yük düşüktür (bir alım merkezinde günde onlarca–yüzlerce tartım); ekip iki öğrenciden oluşur; barındırma ücretsiz bulut planlarıyla (tek sunucu, 512 MB bellek) sınırlıdır. |
| **Değerlendirilen Seçenekler** | **A) Mikroservisler** (Tartım, Finans, Depo, Bildirim ayrı servisler, ayrı veritabanları, olay yolu ile tutarlılık). **B) Klasik katmanlı monolit** (tek paket ağacı, sınırsız bağımlılık). **C) Modüler monolit**: tek dağıtım birimi ve tek veritabanı; içeride sorumluluğa göre ayrılmış paketler, tek yönlü bağımlılık, dış sistemler port & bağdaştırıcı arkasında. |
| **Karar** | **C) Modüler monolit.** Paketler `api → servis → kural → alan` yönünde bağımlıdır; SMS (`SmsSaglayici`), Telegram ve kantar indikatörü bağdaştırıcı arkasındadır. |
| **Gerekçe** | Tartımın para ve stok etkileri **tek bir ACID işleminde** tutarlı olmalı; mikroservislerde bu, dağıtık işlem ya da saga ile telafi gerektirirdi ve "yarım yazılmış hakediş" gibi ara durumlar doğardı. Yük, bileşenleri ayrı ölçeklemeyi gerektirmiyor. İki kişilik ekip ve tek sunucu için ağ çağrıları, servis keşfi ve dağıtık izleme saf maliyet olurdu. Seçenek B ise kuralların her yere dağılmasına yol açardı; C, ileride bir modülü ayırmanın kapısını açık tutar. |
| **Sonuçlar** | **Olumlu:** tek işlemde tutarlılık; tek komutla derleme, test ve dağıtım; uçtan uca 138 sözleşme testinin tek süreçte koşması; gecikme yok (süreç içi çağrı). **Olumsuz:** bileşenler bağımsız ölçeklenemez ve bağımsız dağıtılamaz; bir modüldeki hata tüm uygulamayı yeniden başlatır. Çekirdek (`Kurallar`) JPA'ya doğrudan bağlı olduğundan tam hexagonal değildir; `Kurallar` sınıfı büyümüştür (803 satır) ve bölünmesi gerekir ([05 §1](05_MODULERLIK_VE_MIMARI_C4.md)). **Yeniden değerlendirme tetikleyicisi:** birden çok alım merkezinin tek sistemde, farklı yük profilleriyle çalışması. |

---

<a id="adr-002"></a>
## ADR-002 · İnternet kesintisinde: yalnızca arayüz kabuğu önbelleği, çevrimdışı tartım kuyruğu yok

| | |
|---|---|
| **Durum** | ✅ Kabul edildi · Ekim 2026 · **Arayüz kabuğu önbelleği uygulandı; çevrimdışı tartım kuyruğu (IndexedDB + mutabakat) bilinçli olarak ertelendi.** |
| **Bağlam** | Kantar kırsal bölgede, internet bağlantısı kesilebilir. Kesinti sırasında kantara araç gelmeye devam eder. Öte yandan sistemin en kritik kuralları **sunucuda tek doğruluk kaynağı** ister: fiyat tartım anında geçerli onaylı fiyatla kilitlenir; fiş numarası boşluksuz sayaçtan gelir; lot, kapasitesi yeten siloya yerleşir; avans mahsubu üreticinin güncel bakiyesine göre yapılır. |
| **Değerlendirilen Seçenekler** | **A) Tam çevrimdışı tartım:** kayıtlar tarayıcıda IndexedDB kuyruğunda tutulur, bağlantı gelince sunucuya gönderilir ve mutabakat yapılır. **B) Yalnızca arayüz kabuğu:** service worker paneli, kütüphaneleri ve görselleri önbellekte tutar; bağlantı yokken panel açılır ama kayıt yapılamaz. **C) Hiç önbellek yok.** |
| **Karar** | **B) Yalnızca arayüz kabuğu** (Cache Storage). API yanıtları ve tartım kayıtları önbelleğe **alınmaz**. A seçeneği ertelendi. |
| **Gerekçe** | Çevrimdışı tartım (A) her kritik kuralı ikiye böler: (1) **Fiyat kilidi:** çevrimdışı fişin fiyatı hangi an kilitlenir? Tartım anı mı, senkronizasyon anı mı? Arada fiyat değişmişse üreticiye söylenen tutar tutmaz. (2) **Fiş numarası:** iki kantar çevrimdışıyken aynı numarayı veremez; geçici numara gerekir, kâğıt fiş sonradan değişir. (3) **Silo kapasitesi ve stok:** çevrimdışı kayıtlar geldiğinde silo dolmuş olabilir; mutabakatta reddedilen bir tartımın fıstığı zaten boşaltılmıştır. (4) **Avans mahsubu:** bakiyeyi başka bir cihaz değiştirmiş olabilir. Bu çatışmaların her biri için iş kuralı ve müşteri kararı gerekir; para ve stok hatası riski, kesintinin maliyetinden büyüktür. B ise kesintide paneli açık tutar (kullanıcı ne olduğunu görür) ve hiçbir tutarlılık riski yaratmaz. |
| **Sonuçlar** | **Olumlu:** fiyat, numara, stok ve bakiye kuralları tek yerde ve hep tutarlı; çatışma çözümü kodu yok. Panel kesintide açılır, bağlantı gelince yeni sürüm otomatik alınır (önbellek adı sürüme bağlı). **Olumsuz:** internet kesilince **kantar kayıt yapamaz**; memur bağlantı gelene kadar kâğıda not almak zorundadır. **A'yı yeniden açmak için gerekenler** (müşteri saati): çevrimdışı fişte fiyatın hangi anda kilitleneceği, geçici numaradan kalıcı numaraya geçiş, mutabakatta reddedilen tartımın nasıl işleneceği. Bu kararlar alınınca tasarım: IndexedDB'de imzalı kuyruk, sunucuda idempotent kayıt ucu (istemci kimliği ile), mutabakat ekranı. |

---

<a id="adr-003"></a>
## ADR-003 · Silo stok yarış durumları için iyimser kilit yerine `PESSIMISTIC_WRITE`

| | |
|---|---|
| **Durum** | ✅ Kabul edildi · Ekim 2026 · Uygulandı (sevkiyatta silo, tartımda silo yerleşimi, üretici, emanet fişi, açık avanslar, belge sayacı) |
| **Bağlam** | Aynı silodan aynı anda iki sevkiyat ya da aynı siloya aynı anda iki tartım gelebilir. Her işlem "stok yeterli mi / kapasite yeter mi?" diye **okur**, sonra **yazar**. Okuma ile yazma arasına başka bir işlem girerse iki işlem de denetimi geçer (*check-then-act* yarışı): stok eksiye düşer ya da silo taşar. |
| **Değerlendirilen Seçenekler** | **A) İyimser kilit** (`@Version` sütunu; çakışmada `OptimisticLockException`, istemci yeniden dener). **B) Kötümser kilit** (`SELECT … FOR UPDATE`, JPA `PESSIMISTIC_WRITE`; ikinci işlem birincinin bitmesini bekler). **C) `SERIALIZABLE` yalıtım düzeyi** (veritabanı çakışmayı yakalar, işlem yeniden denenir). **D) Yalnızca veritabanı kısıtı** (eksi stok tetikleyicisi). |
| **Karar** | **B) `PESSIMISTIC_WRITE`**, ve buna ek olarak **D)** son savunma hattı olarak (`trg_stock_non_negative`). |
| **Gerekçe** | Stok, bir satırın sürüm numarasında değil **hareket defterinin toplamında** yaşar; iyimser kilidin koruyacağı tek bir "stok satırı" yoktur (A, yeni bir toplam satırı ve onun güncellenmesini gerektirirdi). A ve C çakışmada işlemi **geri alıp yeniden denemeyi** gerektirir: kantar başında bekleyen memur için "tekrar deneyin" hatası kötü bir deneyimdir ve yeniden deneme kodu tüm servislere yayılırdı. Çakışma seyrektir (aynı silo, aynı saniye); kötümser kilitte ikinci işlem yalnızca milisaniyeler bekler ve **güncel stokla** doğru kararı verir. Kilitler tek bir sırayla alınır: **üretici → belge sayaçları → silo** (tartım: üretici → fiş ve lot sayacı → silo; emanet bozdurma: emanet fişi → üretici → bozdurma ve lot sayacı; sevkiyat: silo → sevkiyat sayacı, üretici kilitlemez). Bu ADR yazılırken kilit sırası izlendi ve bir **kilitlenme (deadlock) riski bulundu**: tartım lot sayacını tutup üreticiyi beklerken, aynı üreticinin emanet bozdurması üreticiyi tutup lot sayacını bekleyebiliyordu. Tartım artık üreticiyi en başta kilitler (`TartimServisi.kaydet`); iki akış aynı iki satırı ters sırayla kilitlemez. |
| **Sonuçlar** | **Olumlu:** yarış durumunda stok asla eksiye düşmez, kapasite aşılmaz; istemciye yeniden deneme yükü yok; davranış test edilebilir: iki ayrı bağlantıdan aynı anda iki sevkiyat → biri 201, biri 400, stok 300 kg (`test_kabul.py` KS-2). **Olumsuz:** aynı siloya / üreticiye işlemler sıraya girer (yüksek eşzamanlılıkta darboğaz olabilir); uzun süren bir işlem kilidi tutarsa diğerleri bekler; kilit sırası tek bir kuralla zorlanmadığı için yeni bir akış eklenirken (ör. silolar arası transfer ekranı) sıranın döngü oluşturmadığı ayrıca denetlenmelidir. **Not:** tartımlar fiş sayacı kilidi nedeniyle zaten sıraya girer; silo kilidi bu dolaylı korumaya bağımlı kalmamak için ayrıca eklendi ([03 KS-2](03_KABUL_KRITERLERI_VE_KALITE.md)). |

---

<a id="adr-004"></a>
## ADR-004 · Durum geçişlerinin veritabanı tetikleyicisiyle (V11) de zorunlu kılınması

| | |
|---|---|
| **Durum** | ✅ Kabul edildi · Aralık 2026 · Uygulandı (`V11__fis_durum_makinesi.sql`, `TicketStatus.gecebilir`) |
| **Bağlam** | Fişin durum makinesi ([04](04_DURUM_MAKINELERI_VE_SOZLESMELER.md)) para ve stokla doğrudan ilgilidir: `SETTLED` bir fişin `GRADED`'e dönmesi fiyatın yeniden kilitlenmesine, `DEPOSITED` bir fişin `SETTLED` yapılması hakedişsiz ödemeye kapı açar. Uygulama bu kuralları uygular; ama veritabanına uygulama dışından da yazılabilir (yönetici SQL'i, geçiş betiği, gelecekte başka bir servis, hatalı bir göç). |
| **Değerlendirilen Seçenekler** | **A) Yalnızca uygulama** (`enum` geçiş tablosu, servis denetimi). **B) Yalnızca veritabanı** (tetikleyici; uygulama durumu serbestçe yazar). **C) Her ikisi**: uygulama anlamlı hata mesajı ve erken ret için tek adımlık geçişleri denetler; veritabanı son durumlardan çıkışı ve geriye gidişi reddeder. |
| **Karar** | **C) Her ikisi.** Java: `TicketStatus.gecebilir` + `Kurallar.durumDegistir`. Veritabanı: `trg_weigh_tickets_status_transition` (V11), CHECK kısıtlarına (`ck_weigh_tickets_*`) ek olarak. |
| **Gerekçe** | Sistemin diğer para kuralları (değiştirilemez cari defter, dondurulmuş fiyat, eksi stok yasağı) zaten veritabanında korunuyordu; durum geçişi bu zincirdeki eksik halkaydı. CHECK kısıtı yalnızca **durumu** denetler, **geçişi** denetleyemez; geçiş için tetikleyici gerekir. Uygulama denetimi ise kullanıcıya anlaşılır Türkçe hata verir ve geçiş tablosunu birim testle (`DurumMakinesiTest`) belgeyle eşit tutar. **Ayrıntı:** Hibernate bir işlemdeki birkaç adımı tek `UPDATE` ile yazabildiği için tetikleyici tek adımlık tabloyu değil onun **geçişli kapanışını** (ileriye ulaşılabilen durumlar) kabul eder; geri ve son durumlardan çıkış her durumda yasaktır. |
| **Sonuçlar** | **Olumlu:** uygulamayı atlayan SQL bile yasak geçiş yazamaz (`test_durum_makinesi.py`: `SETTLED` ve `DEPOSITED` fişten 8 yasak geçiş, tanımsız durum, kilitli fiyat değişikliği); geçersiz durumlar yazılamaz (Minsky); belge, Java ve SQL aynı tabloyu söyler. **Olumsuz:** kural **iki yerde** yaşar (Java ve PL/pgSQL); biri değişip diğeri unutulursa sistem ya gereksiz reddeder ya da korumasız kalır. Bu risk sözleşme testleriyle (her iki katmanı ayrı ayrı deneyen testler) yönetilir. Veritabanı taşınabilirliği azalır (PostgreSQL'e özgü PL/pgSQL). İleride gerçek bir düzeltme gerektiğinde (ör. yanlış kesilmiş `SETTLED` fiş) durum geri alınamaz; **ters kayıt** mekanizması gerekir (FG-KNT-09). |

---

## ADR yaşam döngüsü

Bir karar değiştiğinde eski ADR silinmez: durumu **"Yerini aldı: ADR-00X"** olarak güncellenir ve yeni bir ADR yazılır. Böylece kararın tarihçesi korunur. Bekleyen adaylar:

| Aday | Tetikleyen | İlgili |
|---|---|---|
| Çevrimdışı tartım kuyruğu (IndexedDB + mutabakat) | Müşterinin kesinti sıklığı ve fiyat kilidi kararları | ADR-002 |
| `Kurallar`'ın fiyat / hakediş / silo modüllerine bölünmesi | Sınıfın büyümesi, değişiklik sıklığı | ADR-001, [05](05_MODULERLIK_VE_MIMARI_C4.md) |
| Emanet fıstığın sevkiyatının yasaklanması | Müşteri cevabı ([04 açık soru](04_DURUM_MAKINELERI_VE_SOZLESMELER.md)) | D4 değişmezi |
| Kullanıcı hesap durumunun tek `enum`'a çevrilmesi | Minsky istisnası ([04 §4](04_DURUM_MAKINELERI_VE_SOZLESMELER.md)) | — |
