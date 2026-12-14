"""Belgeler ↔ kod tutarlılığı: yayına hazırlık ve güvenlik belgeleri kodla birlikte güncel kalır.

Kurallar docs/YAYINA_HAZIRLIK.md §5'te. Bu testler sunucu gerektirmez (dosya okur); her iki modda da çalışır.
Bir test kırmızıysa: ya kodu değiştirdiniz ve belgeyi güncellemediniz ya da tersi. İkisini birlikte düzeltin.
"""
import re
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent
JAVA = KOK / "java-backend/src/main/java/tr/edu/siirt/fistik"
BELGELER = {"yayin": KOK / "docs/YAYINA_HAZIRLIK.md", "guvenlik": KOK / "docs/GUVENLIK_KONTROLU.md"}


def oku(yol: Path) -> str:
    return yol.read_text(encoding="utf-8")


def bul(desen: str, metin: str, aciklama: str) -> str:
    m = re.search(desen, metin, re.S)
    assert m, f"Kodda bulunamadı: {aciklama}"
    return m.group(1)


def surum() -> str:
    return bul(r'SURUM = "([0-9.]+)"', oku(KOK / "scripts/java_panel_aktar.py"), "SURUM")


@pytest.mark.parametrize("belge", BELGELER)
def test_belgeler_gecerli_surumu_yazar(belge):
    metin = oku(BELGELER[belge])
    yazan = bul(r"\*\*Geçerli sürüm:\*\* ([0-9.]+)", metin, f"{belge}: Geçerli sürüm satırı")
    assert yazan == surum(), (f"{BELGELER[belge].name} 'Geçerli sürüm: {yazan}' diyor, kod {surum()}. "
                              "Sürümü artırdıysanız belgede bu sürümle gelen değişikliği de yazın.")


def test_belgedeki_sinirlar_koddakiyle_ayni():
    oturum, sorgu, kullanicilar = (oku(JAVA / f"api/{a}.java") for a in ("Oturum", "Sorgu", "Kullanicilar"))
    giris_k = bul(r"fistik\.giris\.kullanici-deneme:(\d+)", oturum, "giriş kullanıcı sınırı")
    giris_ip = bul(r"fistik\.giris\.ip-deneme:(\d+)", oturum, "giriş IP sınırı")
    giris_dk = bul(r"fistik\.giris\.pencere-dakika:(\d+)", oturum, "giriş penceresi")
    sorgu_tc = bul(r"fistik\.sorgu\.tc-deneme:(\d+)", sorgu, "sorgu T.C. sınırı")
    sorgu_ip = bul(r"fistik\.sorgu\.ip-deneme:(\d+)", sorgu, "sorgu IP sınırı")
    sorgu_dk = bul(r"fistik\.sorgu\.pencere-dakika:(\d+)", sorgu, "sorgu penceresi")
    talep = bul(r"talepSayaci\.say\(anahtar\) >= (\d+)", kullanicilar, "hesap talebi sınırı")
    assert "Duration.ofHours(1)" in kullanicilar, "hesap talebi penceresi 1 saat değil: belgeleri güncelleyin"

    guvenlik, yayin = oku(BELGELER["guvenlik"]), oku(BELGELER["yayin"])
    beklenen = {
        "guvenlik": [f"kullanıcı adı başına {giris_k}, IP başına {giris_ip} / {giris_dk} dk",
                     f"T.C. başına {sorgu_tc}, IP başına {sorgu_ip} / {sorgu_dk} dk",
                     f"IP başına {talep} / saat"],
        "yayin": [f"kullanıcı adı başına {giris_k}, IP başına {giris_ip} hatalı giriş / {giris_dk} dk"],
    }
    for belge, parcalar in beklenen.items():
        metin = guvenlik if belge == "guvenlik" else yayin
        for parca in parcalar:
            assert parca in metin, f"{BELGELER[belge].name} koddaki sınırı yazmıyor: '{parca}'"


def _java_dizesi(ad: str, metin: str) -> str:
    """Java'daki "a" + "b" ile bölünmüş sabit dizeyi birleştirir."""
    govde = bul(rf"{ad}\s*=\s*(.*?);\n", metin, ad)
    return "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', govde))


def test_guvenlik_ayarlari_python_ve_javada_ayni():
    """Site bir bütün: iki sürüm aynı başlıkları ve aramaya açık sayfaları kullanır."""
    from app import web
    java = oku(JAVA / "config/GuvenlikAyarlari.java")
    assert _java_dizesi("static final String CSP", java) == web.CSP, "CSP Python ve Java'da farklı"
    izinler = bul(r'"Permissions-Policy",\s*"([^"]+)"', java, "Permissions-Policy")
    assert izinler == web.GUVENLIK_BASLIKLARI["Permissions-Policy"], "Permissions-Policy Python ve Java'da farklı"
    java_acik = set(re.findall(r'"(/[^"]*)"', bul(r"INDEKSLENEBILIR = java\.util\.Set\.of\((.*?)\);", java, "INDEKSLENEBILIR")))
    # Java'da iç yönlendirme adları da listede (/index.html, /gizlilik.html …): asıl adresler Python'la aynı olmalı
    assert {y for y in java_acik if not y.endswith(".html")} == set(web.INDEKSLENEBILIR)
    sitemap = set(re.findall(r"<loc>https://[^/]+(/[^<]*)</loc>", oku(KOK / "app/templates/sitemap.xml")))
    assert sitemap == set(web.INDEKSLENEBILIR), "sitemap.xml ile aramaya açık sayfalar farklı"


@pytest.mark.parametrize("belge", BELGELER)
def test_belgelerde_adi_gecen_dosyalar_var(belge):
    metin = oku(BELGELER[belge])
    yollar = set(re.findall(r"`((?:app|tests|scripts|docs|java-backend|\.github)/[\w./-]+\.\w+)`", metin))
    eksik = sorted(y for y in yollar if not (KOK / y).exists())
    assert not eksik, f"{BELGELER[belge].name} var olmayan dosyalardan söz ediyor: {eksik}"


def test_guvenlik_belgesi_27_maddeyi_eksiksiz_listeler():
    satirlar = re.findall(r"^\| (\d+) \| [^|]+\| (✅|🔧|⚠️|➖) \|", oku(BELGELER["guvenlik"]), re.M)
    assert [int(n) for n, _ in satirlar] == list(range(1, 28)), "27 maddenin her biri tam bir kez ve durumuyla yazılmalı"
