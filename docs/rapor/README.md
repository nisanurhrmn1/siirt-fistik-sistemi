# Proje raporunun kaynakları

`docs/Siirt_Fistik_Proje_Raporu.pdf` bu klasördeki dosyalardan üretilir.

| Dosya | Görevi |
|---|---|
| `kapak.html` | Kapak sayfası (hazırlayanlar, danışman, sürüm) |
| `govde.html` | Rapor gövdesi; içindekiler sayfa numaraları `{{...}}` yer tutucularıdır |
| `stil.css` | Ortak biçim; yazı tipi `app/static/vendor/fonts` altındaki Inter |
| `ekran.mjs` | Ekran görüntülerini `ekran/` klasörüne alır (demo sunucusu 8020'de açık olmalı) |
| `pdf.mjs` | Tek bir HTML'i headless Chrome ile PDF'e basar |
| `birlestir.py` | Gövdeyi iki kez basar (sayfa numaralarını gerçek PDF'ten okur), kapakla birleştirir, Türkçe harfleri denetler |
| `salkim.jpg` | Kapak fotoğrafı — Sarah Stierch, CC BY 4.0 (Wikimedia Commons) |

## Yeniden üretmek

Gerekenler: Google Chrome, Node.js 22+, Python'da `pypdf`.

1. Demo verili sunucuyu başlatın (boş bir test veritabanında):

   ```powershell
   $env:DATABASE_URL = "<test veritabanı adresi>"; $env:DEMO_VERISI = "true"; java -jar java-backend\target\siirt-fistik.jar --server.port=8020
   ```

2. Ekran görüntülerini alın:

   ```powershell
   node docs\rapor\ekran.mjs "C:\Program Files\Google\Chrome\Application\chrome.exe" "$env:USERPROFILE\fistik-rapor-profil"
   ```

3. PDF'i üretin:

   ```powershell
   python docs\rapor\birlestir.py "C:\Program Files\Google\Chrome\Application\chrome.exe"
   ```

Betik sonunda sayfa sayısını, içindekiler numaralarını ve bozuk karakter sayısını (0 olmalı) yazar.
