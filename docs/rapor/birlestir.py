"""Proje raporunu üretir: içindekiler sayfa numaralarını gerçek PDF'ten okur, iki geçişte gövdeyi basar, kapakla birleştirir.

Kullanım (proje kökünde; Chrome kurulu, pypdf yüklü olmalı):
    python docs/rapor/birlestir.py "C:/Program Files/Google/Chrome/Application/chrome.exe"
Çıktı: docs/Siirt_Fistik_Proje_Raporu.pdf
"""
import os
import re
import subprocess
import sys
import tempfile

from pypdf import PdfReader, PdfWriter

KLASOR = os.path.dirname(os.path.abspath(__file__))
CHROME = sys.argv[1] if len(sys.argv) > 1 else r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFIL = os.path.join(tempfile.gettempdir(), "fistik-pdf-profil")
GECICI = tempfile.mkdtemp(prefix="fistik-rapor-")
CIKTI = os.path.join(KLASOR, "..", "Siirt_Fistik_Proje_Raporu.pdf")

BASLIKLAR = {
    "ozet": "1.Özet", "amac": "2.ProjeninAmacıveKapsamı", "mimari": "3.SistemMimarisi",
    "moduller": "4.ModüllerveEkranlar", "m-giris": "4.1Girişekranıveroller", "m-kantar": "4.2Anapanelvekantartartımı",
    "m-fis": "4.3Kantarfişivegünlükteslimatlar", "m-uretici": "4.4Üreticivefinans", "m-fiyat": "4.5Fiyat,çatlakprimivedepo",
    "m-emanet": "4.6Emanetfıstık", "m-sevkiyat": "4.7Sevkiyatvealıcılar", "m-raporlar": "4.8Grafikliraporlar(sezonanalizi)",
    "m-sorgu": "4.9Üreticibakiyesorgulama(mobil)", "m-kullanici": "4.10KullanıcıyönetimiveTelegrambildirimi",
    "cerceve": "5.YazılımMühendisliğiÇerçevesi(BMH-405)", "teknoloji": "6.KullanılanTeknolojiler", "guvenlik": "7.Güvenlik",
    "testler": "8.Testler", "yayin": "9.YayınlamaveAltyapı", "surec": "10.GeliştirmeSüreci",
    "sonuc": "11.SonuçveGelecekÇalışmalar", "ek": "Ek:GörselKaynakları",
}


def pdf_yap(html, pdf, altbilgi):
    subprocess.run(["node", os.path.join(KLASOR, "pdf.mjs"), CHROME, PROFIL, html, pdf, altbilgi], check=True)


def sayfalar(pdf):
    metinler = [re.sub(r"\s+", "", s.extract_text() or "") for s in PdfReader(pdf).pages]
    sonuc = {}
    for anahtar, aranan in BASLIKLAR.items():
        bulunan = [i + 1 for i, m in enumerate(metinler) if i > 0 and aranan in m]
        if not bulunan:
            sys.exit(f"başlık bulunamadı: {anahtar} ({aranan})")
        sonuc[anahtar] = bulunan[0]
    return sonuc


kaynak = open(os.path.join(KLASOR, "govde.html"), encoding="utf-8").read()
ilk_html = os.path.join(KLASOR, "_govde1.html")
open(ilk_html, "w", encoding="utf-8").write(kaynak)
pdf_yap(ilk_html, os.path.join(GECICI, "govde1.pdf"), "1")
ilk = sayfalar(os.path.join(GECICI, "govde1.pdf"))
ikinci_html = os.path.join(KLASOR, "_govde2.html")
open(ikinci_html, "w", encoding="utf-8").write(re.sub(r"\{\{([a-z-]+)\}\}", lambda m: str(ilk[m.group(1)]), kaynak))
pdf_yap(ikinci_html, os.path.join(GECICI, "govde2.pdf"), "1")
ikinci = sayfalar(os.path.join(GECICI, "govde2.pdf"))
assert ilk == ikinci, (ilk, ikinci)
pdf_yap(os.path.join(KLASOR, "kapak.html"), os.path.join(GECICI, "kapak.pdf"), "0")
for f in (ilk_html, ikinci_html):
    os.remove(f)
print("içindekiler:", ikinci)

yazici = PdfWriter()
for dosya in ("kapak.pdf", "govde2.pdf"):
    for sayfa in PdfReader(os.path.join(GECICI, dosya)).pages:
        yazici.add_page(sayfa)
yazici.add_metadata({"/Title": "Siirt Fıstığı Alım ve Üretici Ödeme Sistemi — Proje Raporu",
                     "/Author": "Fatma Nisanur Harman, Vesile Karademir", "/Subject": "BMH-405 Yazılım Mühendisliği dönem projesi raporu"})
with open(CIKTI, "wb") as f:
    yazici.write(f)
okuyucu = PdfReader(CIKTI)
print("PDF:", os.path.abspath(CIKTI), os.path.getsize(CIKTI) // 1024, "KB,", len(okuyucu.pages), "sayfa")
tum = "".join(s.extract_text() or "" for s in okuyucu.pages)
print("Türkçe harfler:", {h: tum.count(h) for h in "çÇğĞıİöÖşŞüÜ"}, "bozuk karakter:", tum.count("\ufffd"))
