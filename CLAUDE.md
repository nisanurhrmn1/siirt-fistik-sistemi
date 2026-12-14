# FıstıkKantar · çalışma kuralları

Site tek bir bütün: tanıtım sayfası (`/`), panel (`/panel`), yasal sayfalar, Python (`app/`) ve Java (`java-backend/`) sürümleri, güvenlik ayarları ve iki takip belgesi birlikte değişir. Canlı: https://siirt-fistik.onrender.com (Render, `master`'a gönderimle otomatik yayın).

## Her değişiklikte

1. **Sürüm:** `scripts/java_panel_aktar.py` → `SURUM` artırılır; `docs/YAYINA_HAZIRLIK.md` ve `docs/GUVENLIK_KONTROLU.md` başındaki **Geçerli sürüm** aynı değere çekilir ve o sürümle gelen değişiklik ilgili belgeye işlenir.
2. **Belge seçimi:** yayın, SEO, hız, KVKK, erişilebilirlik → `YAYINA_HAZIRLIK.md`; giriş, yetki, sınırlar, başlıklar, bağımlılıklar, gizli bilgiler → `GUVENLIK_KONTROLU.md` (27 madde). İkisine dokunan değişiklik iki belgede aynı sayılarla yazılır.
3. **İki sürüm aynı:** CSP, güvenlik başlıkları, aramaya açık sayfalar `app/web.py` ile `config/GuvenlikAyarlari.java`'da birebir aynı.
4. **Panel kaynağı `app/templates` ve `app/static`'tir.** Java'daki `src/main/resources/static` elle düzenlenmez: `python -m scripts.java_panel_aktar` ile üretilir. Yeni Tailwind sınıfı ya da ikon → önce `npm run derle`.
5. **Test:** yeni davranış testle gelir. Gönderimden önce hepsi yeşil:
   - `.venv/Scripts/python.exe -m pytest -q` (Python + `tests/test_belgeler.py` belge tutarlılığı)
   - `cd java-backend && ./mvnw -q package` (JUnit)
   - Jar'ı 8020'de `TEST_DATABASE_URL` ile başlatıp `pytest -q --java http://127.0.0.1:8020` (sözleşme testleri)
6. GitHub "Testler" kontrolü (`.github/workflows/testler.yml`) Python, JUnit ve ön yüz çıktılarının güncelliğini her gönderimde denetler.

## Güvenlik

- `.env` (veritabanı adresleri, `JWT_SECRET`) asla commit'lenmez; Neon adresi ve Telegram token'ı sohbete ya da koda yazılmaz.
- Canlı demoda gerçek T.C., telefon, IBAN girilmez; gerçek şifre girilmez, hesap açılmaz.
- Commit öncesi `git diff --cached` gizli bilgi için gözden geçirilir. Gönderim (push) kullanıcı onayıyla yapılır.

## Dil

Kod adları, belgeler ve kullanıcıya dönük metinler Türkçe; commit mesajı `tür(alan): açıklama (vX.Y.Z)` biçiminde.
