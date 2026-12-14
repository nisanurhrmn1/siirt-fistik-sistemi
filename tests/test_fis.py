"""80 mm termal kantar / emanet fişi: fişin dayandığı veri ve şablonun bu veriyi bağladığı alanlar.

Fiş tarayıcıda Alpine.js ile çizilir ve window.print() ile basılır. Testler iki katmanı denetler:
  1. API (yalnızca Java): fişin ihtiyaç duyduğu alanlar doğru gelir — fiş no, net kg, işlem türü,
     kilitli birim fiyat, maskeli telefon, ağırlığın kaynağı (K/E).
  2. Şablon (her sürüm): fiş modalı bu alanları bağlar ve işlem türü etiketleri tanımlıdır.
Çalıştırma:  .\\.venv\\Scripts\\python.exe -m pytest --java http://127.0.0.1:8020 tests/test_fis.py
"""
from decimal import Decimal

import pytest

from tests.conftest import fiyat_gir

API = "/api/v1"
KALITE = {"catlak_orani": 90, "randiman": 58, "bos_orani": 2, "curuk_orani": 1, "nem_orani": 6}


def yalnizca_java(request):
    if not request.config.getoption("--java"):
        pytest.skip("Fiş API alanları (maskeli telefon, emanet) yalnızca Java sürümünde var (--java ile çalıştırın)")


def teslim(client, uretici_id, emanet=False, kantardan=True):
    kaynak = "SCALE" if kantardan else "MANUAL"
    r = client.post(f"{API}/tartimlar", json={
        "uretici_id": uretici_id, "plaka": "56 ABC 123", "brut_kg": 4800, "dara_kg": 3800, "kalite": KALITE,
        "emanet": emanet, "brut_kaynagi": kaynak, "dara_kaynagi": kaynak})
    assert r.status_code == 201, r.text
    return r.json()


def test_satis_fisi_alanlari(request, client, uretici):
    yalnizca_java(request)
    fiyat_gir(client, A=300)
    t = teslim(client, uretici["id"])
    r = client.get(f"{API}/tartimlar/{t['id']}")
    assert r.status_code == 200, r.text
    f = r.json()
    # Başlık ve işlem türü: hakediş var → [ SATIŞ / KESİM FİŞİ ]
    assert f["fis_no"].startswith("KF-") and f["lot_no"] and f["tartim_zamani"]
    assert f["emanet"] is False and f["hakedis"] is not None
    # Tartım ve numune
    assert Decimal(f["brut_kg"]) == 4800 and Decimal(f["arac_darasi_kg"]) == 3800 and Decimal(f["net_kg"]) == 1000
    assert f["brut_kaynagi"] == "SCALE" and f["dara_kaynagi"] == "SCALE"     # "kantardan kilitlendi" ibaresi basılır
    assert Decimal(f["kalite"]["catlak_orani"]) == 90 and Decimal(f["kalite"]["bos_orani"]) == 2
    # Finans: kilitli fiyat ve net ödenecek
    assert Decimal(f["fiyat"]["birim_fiyat"]) == 300 and f["fiyat"]["kilitlenme_zamani"]
    assert Decimal(f["hakedis"]["brut_tutar"]) == 300000 and Decimal(f["hakedis"]["net_odenecek"]) > 0
    # Telefon fişe maskeli basılır. Numaranın tamamı yalnızca SMS durum satırında var: o satır personel
    # ekranında görünür ama yazdırılmaz (no-print; bkz. test_fis_sablonu_alanlari_baglar).
    assert f["uretici_telefon_maskeli"] == "0532 *** ** 67"
    yazdirilan = {k: v for k, v in f.items() if k != "sms"}
    assert "05321234567" not in str(yazdirilan) and "123 45" not in str(yazdirilan)


def test_fiyat_sonradan_degisse_de_fiste_kilitli_fiyat_kalir(request, client, uretici):
    yalnizca_java(request)
    fiyat_gir(client, A=300)
    t = teslim(client, uretici["id"])
    fiyat_gir(client, A=350)
    f = client.get(f"{API}/tartimlar/{t['id']}").json()
    assert Decimal(f["fiyat"]["birim_fiyat"]) == 300


def test_emanet_fisi_fiyatsiz_ve_elle_tartim_isaretli(request, client, uretici):
    yalnizca_java(request)
    t = teslim(client, uretici["id"], emanet=True, kantardan=False)
    f = client.get(f"{API}/tartimlar/{t['id']}").json()
    # [ EMANET TESLİM FİŞİ ]: hakediş ve fiyat yok
    assert f["emanet"] is True and f["hakedis"] is None and f["fiyat"] is None
    assert f["durum"] == "DEPOSITED" and Decimal(f["net_kg"]) == 1000 and Decimal(f["emanet_kalan_kg"]) == 1000
    # Elle girilen ağırlık: fiş "kantardan kilitlendi" demez
    assert f["brut_kaynagi"] == "MANUAL" and f["dara_kaynagi"] == "MANUAL"


def test_fis_sablonu_alanlari_baglar(client):
    """Fiş modalı gerekli alanları bağlar; işlem türü etiketleri ve tartım ibaresi kodda tanımlı."""
    html = client.get("/panel").text
    fis = html[html.index("<!-- ─── Kantar fişi"):]
    baglar = {
        "islem-turu": 'x-text="fisIslemTuru(fis)"',
        "fis-no": 'x-text="fis.fis_no"',
        "net-kg": 'x-text="kg(fis.net_kg)"',
        "kilitli-fiyat": "x-text=\"tl(fis.fiyat?.birim_fiyat) + '/kg'\"",
        "tartim-ibaresi": 'x-text="fisTartimIbaresi(fis)"',
    }
    for alan, baglama in baglar.items():
        i = fis.index(f'data-fis-alan="{alan}"')
        etiket = fis[fis.rindex("<", 0, i):fis.index(">", i)]
        assert baglama in etiket, (alan, etiket)
    assert "Fiyat kesilmemiştir. Ürün üretici adına emanet stokta tutulmaktadır." in fis
    assert "Teslim Eden" in fis and "(Üretici İmza)" in fis and "Teslim Alan" in fis and "(Kantar Memuru İmza/Kaşe)" in fis
    assert "uretici_telefon_maskeli" in fis and "Termal Fiş Yazdır" in fis
    # Tam telefonu içeren SMS durum satırı yazdırılmaz; basılan alanda yalnızca maskeli telefon var
    sms = fis[fis.rindex("<div", 0, fis.index('x-show="fis?.sms"')):fis.index('x-show="fis?.sms"')]
    assert "no-print" in sms
    basilan = fis[fis.index('class="print-area fis-termal"'):fis.index('<div class="modal-alt no-print')]
    assert "sms" not in basilan
    assert "Tartım onaylandığında yazdırma penceresini otomatik aç" in fis
    js = client.get("/static/js/app.js").text
    assert "'[ EMANET TESLİM FİŞİ ]'" in js and "'[ SATIŞ / KESİM FİŞİ ]'" in js
    assert "Tartım dijital kantar indikatöründen kilitlenerek alınmıştır." in js
    # "@page { size: 80mm auto }" geçersiz CSS'tir (tarayıcı yok sayar, A4/Letter basar): yükseklik ölçülerek verilir
    assert "mm auto;" not in js and "size: ${genislik}mm ${Math.max(mm, 60)}mm; margin: 0;" in js
    css = client.get("/static/css/app.css").text
    assert ".fis-termal {" in css and "width: 72mm" in css and "@media print" in css
