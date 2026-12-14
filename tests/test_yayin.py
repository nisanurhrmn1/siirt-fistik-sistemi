"""Yayına hazırlık (docs/YAYINA_HAZIRLIK.md, Faz 1): robots.txt, favicon, 404 sayfası, güvenlik ve önbellek
başlıkları, paylaşım önizlemesi. Python ve Java sürümlerinde (--java) aynı davranış beklenir."""

HTML = {"Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}


def test_robots_txt_api_yolunu_kapatir_paneli_engellemez(client):
    r = client.get("/robots.txt")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain")
    satirlar = [s.strip() for s in r.text.splitlines() if s.strip() and not s.startswith("#")]
    assert "User-agent: *" in satirlar and "Disallow: /api/" in satirlar
    # Panel robots.txt ile engellenirse Google noindex başlığını göremez
    assert "Disallow: /" not in satirlar
    assert r.text.isascii()  # Java sunucusu karakter setini bildirmiyor; Türkçe harf bozuk görünür


def test_favicon_ico_kokte_sunulur(client):
    r = client.get("/favicon.ico")
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/")
    assert r.content[:4] == b"\x00\x00\x01\x00"  # ICO dosya imzası


def test_tarayicida_olmayan_sayfa_markali_404_gosterir(client):
    r = client.get("/olmayan-sayfa-xyz", headers=HTML)
    assert r.status_code == 404 and r.headers["content-type"].startswith("text/html")
    assert "Aradığınız sayfa bulunamadı" in r.text and 'href="/"' in r.text and "logo-amblem.webp" in r.text


def test_api_istemcisi_olmayan_sayfada_json_alir(client):
    r = client.get("/olmayan-sayfa-xyz", headers={"Accept": "application/json"})
    assert r.status_code == 404 and r.headers["content-type"].startswith("application/json")


def test_guvenlik_ve_arama_motoru_basliklari(client):
    for yol in ("/", "/robots.txt", "/static/css/app.css"):
        h = client.get(yol).headers
        assert h["x-robots-tag"] == "noindex", yol
        assert h["referrer-policy"] == "strict-origin-when-cross-origin", yol
        izin = h["permissions-policy"]
        # Kantar indikatörü Web Serial ile okunur: serial bu siteye açık kalmalı
        assert "serial=(self)" in izin and "camera=()" in izin and "geolocation=()" in izin, yol
        assert h["x-content-type-options"] == "nosniff" and h["x-frame-options"] == "DENY", yol


def test_surumlu_dosyalar_uzun_digerleri_kisa_sure_onbellekte(client):
    uzun = "max-age=31536000"
    assert uzun in client.get("/static/js/app.js?v=1").headers["cache-control"]
    assert uzun in client.get("/static/vendor/alpinejs-3.14.1.min.js").headers["cache-control"]
    kisa = client.get("/static/img/logo-amblem.webp").headers["cache-control"]
    assert "max-age=86400" in kisa and uzun not in kisa
    # HTML her açılışta sunucudan gelir; yeni sürüm yeni ?v= adresini gösterir
    assert uzun not in client.get("/").headers.get("cache-control", "")
    # Olmayan dosya önbelleğe alınmaz
    r = client.get("/static/img/olmayan.png")
    assert r.status_code == 404 and uzun not in r.headers.get("cache-control", "")


def test_paylasim_onizlemesi_ve_meta_aciklama(client):
    html = client.get("/").text
    assert '<meta name="description" content="Siirt fıstığı alım merkezleri' in html
    for etiket in ('property="og:title"', 'property="og:description"', 'property="og:locale" content="tr_TR"',
                   'property="og:image" content="https://siirt-fistik.onrender.com/static/img/paylasim.png"',
                   'name="twitter:card" content="summary_large_image"'):
        assert etiket in html, etiket
    r = client.get("/static/img/paylasim.png")
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/png")


def test_giris_ekraninda_demo_uyarisi_ve_kunye(client):
    html = client.get("/").text
    assert "Bu bir demodur" in html and "Gerçek T.C. kimlik no, telefon veya IBAN girmeyin" in html
    assert "github.com/nisanurhrmn1/siirt-fistik-sistemi" in html
