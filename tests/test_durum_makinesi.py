"""Durum makinesinin yasak geçişleri (docs/04_DURUM_MAKINELERI_VE_SOZLESMELER.md) — yalnızca Java sürümü.

Geçiş tablosundaki her "—" hücresi için iki kanıt: (1) API ile denenince iş kuralı hatası (HTTP 400 / 422),
(2) uygulama atlanıp doğrudan SQL ile denenince veritabanı reddi (CHECK kısıtı ya da tetikleyici).
Çalıştırma:  .\\.venv\\Scripts\\python.exe -m pytest --java http://127.0.0.1:8020 tests/test_durum_makinesi.py
"""
from decimal import Decimal as D

import pytest
from sqlalchemy import exc, text

from tests.conftest import fiyat_gir, tartim

API = "/api/v1"
KALITE = {"catlak_orani": 90, "randiman": 58, "bos_orani": 2, "curuk_orani": 1, "nem_orani": 6}


@pytest.fixture(autouse=True)
def _yalnizca_java(request):
    if not request.config.getoption("--java"):
        pytest.skip("Durum makinesi testleri Java sürümünün kurallarını dener (--java ile çalıştırın)")


def emanet(client, uretici_id, brut=4400, dara=3200):
    r = client.post(f"{API}/tartimlar", json={"uretici_id": uretici_id, "plaka": "56 ABC 123", "brut_kg": brut,
                                               "dara_kg": dara, "kalite": KALITE, "emanet": True})
    assert r.status_code == 201, r.text
    return r.json()


def cevir(client, fis_id, miktar=None):
    return client.post(f"{API}/tartimlar/{fis_id}/satisa-cevir", json={} if miktar is None else {"miktar_kg": miktar})


def sql_reddedilir(db_engine, komut, parametre, eslesen):
    with pytest.raises(exc.DBAPIError, match=eslesen):
        with db_engine.begin() as c:
            c.execute(text(komut), parametre)


@pytest.fixture
def satis(client, uretici):
    """Hemen satış: tek işlemde GROSS_WEIGHED → … → SETTLED olmuş fiş (1.000 kg, A, 300 ₺)."""
    fiyat_gir(client, A=300)
    t = tartim(client, uretici["id"]).json()
    assert t["durum"] == "SETTLED"
    return t


# ─── API: yasak olaylar ───

def test_settled_fis_satisa_cevrilemez(client, satis):
    r = cevir(client, satis["id"])
    assert r.status_code == 400 and "emanet" in r.json()["hata"].lower()


def test_fiyat_guncellemesi_settled_fisi_degistirmez(client, satis):
    fiyat_gir(client, A=350)
    t = client.get(f"{API}/tartimlar/{satis['id']}").json()
    assert t["durum"] == "SETTLED" and D(t["fiyat"]["birim_fiyat"]) == 300 and D(t["hakedis"]["brut_tutar"]) == 300000


def test_emanet_fisi_dogrudan_odenemez_ve_tamami_bozulunca_kapanir(client, uretici):
    fiyat_gir(client, A=300)
    e = emanet(client, uretici["id"])                                          # 1.200 kg
    assert e["durum"] == "DEPOSITED" and e["hakedis"] is None
    assert cevir(client, e["id"], 1200.01).status_code == 400                  # kalandan 1 dekagram fazla
    assert cevir(client, e["id"], 0).status_code in (400, 422)                 # sıfır
    assert cevir(client, e["id"], -5).status_code in (400, 422)                # eksi
    assert cevir(client, e["id"], 1200).status_code == 200                     # tam sınır: kalanın tamamı
    t = client.get(f"{API}/tartimlar/{e['id']}").json()
    assert t["durum"] == "DEPOSITED" and D(t["emanet_kalan_kg"]) == 0          # emanet belgesi durum değiştirmez
    r = cevir(client, e["id"], 1)
    assert r.status_code == 400 and "tamamı" in r.json()["hata"]


def test_bozdurma_fisi_tekrar_bozdurulamaz(client, uretici):
    fiyat_gir(client, A=300)
    e = emanet(client, uretici["id"])
    eb = cevir(client, e["id"], 400).json()
    assert eb["fis_no"].startswith("EB-") and eb["durum"] == "SETTLED"
    assert cevir(client, eb["id"]).status_code == 400


def test_tamamen_odenmis_hakedise_ikinci_odeme_yapilamaz(client, satis):
    h = satis["hakedis"]
    assert client.post(f"{API}/hakedisler/{h['id']}/odeme-yap", json={}).status_code == 201           # kalanın tamamı
    r = client.post(f"{API}/hakedisler/{h['id']}/odeme-yap", json={"tutar": 1})
    assert r.status_code == 400
    assert client.get(f"{API}/tartimlar/{satis['id']}").json()["hakedis"]["durum"] == "PAID"


def test_tukenmis_silodan_sevkiyat_yapilamaz(client, satis):
    silo = next(s for s in client.get(f"{API}/depo/stok-durumu").json()["silolar"] if s["silo_kodu"] == "S-A1")
    govde = {"musteri_adi": "Antep Fıstıkçılık A.Ş.", "plaka": "27 AF 270", "silo_id": silo["silo_id"],
             "dara_kg": 8200, "birim_fiyat": 420, "tahsilat": "BANK_TRANSFER"}
    assert client.post(f"{API}/sevkiyatlar", json=govde | {"brut_kg": 9200}).status_code == 201       # 1.000 kg: lot tükendi
    r = client.post(f"{API}/sevkiyatlar", json=govde | {"brut_kg": 8201})                              # 1 kg bile
    assert r.status_code == 400


# ─── Veritabanı: uygulama atlansa da yasak geçiş yazılamaz ───

@pytest.mark.parametrize("hedef", ["GRADED", "NET_WEIGHED", "GROSS_WEIGHED", "DEPOSITED", "CANCELLED"])
def test_veritabani_settled_fisten_cikisa_izin_vermez(client, satis, db_engine, hedef):
    sql_reddedilir(db_engine, "UPDATE weigh_tickets SET status = :h WHERE id = :i", {"h": hedef, "i": satis["id"]},
                   "Geçersiz fiş durumu geçişi")


@pytest.mark.parametrize("hedef", ["GRADED", "SETTLED", "CANCELLED"])
def test_veritabani_emanet_fisinden_cikisa_izin_vermez(client, uretici, db_engine, hedef):
    fiyat_gir(client, A=300)
    e = emanet(client, uretici["id"])
    sql_reddedilir(db_engine, "UPDATE weigh_tickets SET status = :h WHERE id = :i", {"h": hedef, "i": e["id"]},
                   "Geçersiz fiş durumu geçişi")


def test_veritabani_tanimsiz_durumu_reddeder(client, satis, db_engine):
    """'PARTIALLY_SETTLED' gibi tabloda olmayan bir durum yazılamaz (CHECK kısıtı)."""
    sql_reddedilir(db_engine, "UPDATE weigh_tickets SET status = 'PARTIALLY_SETTLED' WHERE id = :i", {"i": satis["id"]},
                   "ck_weigh_tickets_ticket_status|Geçersiz fiş durumu")


def test_veritabani_settled_fisin_fiyatini_degistirmeye_izin_vermez(client, satis, db_engine):
    sql_reddedilir(db_engine, "UPDATE weigh_tickets SET unit_price = 350, base_unit_price = 350 WHERE id = :i",
                   {"i": satis["id"]}, "dondurulmuş")


def test_veritabani_emanetten_satilan_miktari_geri_alamaz(client, uretici, db_engine):
    fiyat_gir(client, A=300)
    e = emanet(client, uretici["id"])
    cevir(client, e["id"], 400)
    sql_reddedilir(db_engine, "UPDATE weigh_tickets SET deposit_sold_kg = 300 WHERE id = :i", {"i": e["id"]}, "azaltılamaz")
    sql_reddedilir(db_engine, "UPDATE weigh_tickets SET deposit_sold_kg = 1200.01 WHERE id = :i", {"i": e["id"]},
                   "ck_weigh_tickets_deposit_sold")                         # neti aşamaz


def test_veritabani_satis_fisine_emanet_satisi_yazamaz(client, satis, db_engine):
    sql_reddedilir(db_engine, "UPDATE weigh_tickets SET deposit_sold_kg = 100 WHERE id = :i", {"i": satis["id"]},
                   "ck_weigh_tickets_deposit_sold")
