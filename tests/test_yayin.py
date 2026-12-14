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
    assert "Sitemap: https://siirt-fistik.onrender.com/sitemap.xml" in satirlar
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
    for yol in ("/", "/panel", "/robots.txt", "/static/css/app.css"):
        h = client.get(yol).headers
        assert h["referrer-policy"] == "strict-origin-when-cross-origin", yol
        izin = h["permissions-policy"]
        # Kantar indikatörü Web Serial ile okunur: serial bu siteye açık kalmalı
        assert "serial=(self)" in izin and "camera=()" in izin and "geolocation=()" in izin, yol
        assert h["x-content-type-options"] == "nosniff" and h["x-frame-options"] == "DENY", yol


def test_yalnizca_tanitim_ve_yasal_sayfalar_aramaya_acik(client):
    for yol in ("/", "/gizlilik", "/kullanim-kosullari"):
        r = client.get(yol)
        assert r.status_code == 200 and "x-robots-tag" not in r.headers, yol
    for yol in ("/panel", "/robots.txt", "/static/css/app.css", "/saglik"):
        assert client.get(yol).headers.get("x-robots-tag") == "noindex", yol
    r = client.get("/olmayan-sayfa-xyz", headers=HTML)
    assert r.headers.get("x-robots-tag") == "noindex"


def test_surumlu_dosyalar_uzun_digerleri_kisa_sure_onbellekte(client):
    uzun = "max-age=31536000"
    assert uzun in client.get("/static/js/app.js?v=1").headers["cache-control"]
    assert uzun in client.get("/static/vendor/alpinejs-3.14.1.min.js").headers["cache-control"]
    kisa = client.get("/static/img/logo-amblem.webp").headers["cache-control"]
    assert "max-age=86400" in kisa and uzun not in kisa
    # HTML her açılışta sunucudan gelir; yeni sürüm yeni ?v= adresini gösterir
    for yol in ("/", "/panel"):
        assert uzun not in client.get(yol).headers.get("cache-control", ""), yol
    # Olmayan dosya önbelleğe alınmaz
    r = client.get("/static/img/olmayan.png")
    assert r.status_code == 404 and uzun not in r.headers.get("cache-control", "")


def test_paylasim_onizlemesi_ve_meta_aciklama(client):
    for yol in ("/", "/panel"):
        html = client.get(yol).text
        assert '<meta name="description" content="Siirt fıstığı alım merkezleri' in html, yol
        for etiket in ('property="og:title"', 'property="og:description"', 'property="og:locale" content="tr_TR"',
                   'property="og:image" content="https://siirt-fistik.onrender.com/static/img/paylasim.png"',
                   'name="twitter:card" content="summary_large_image"'):
            assert etiket in html, (yol, etiket)
    r = client.get("/static/img/paylasim.png")
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/png")


def test_giris_ekraninda_demo_uyarisi_ve_kunye(client):
    html = client.get("/panel").text
    assert "Bu bir demodur" in html and "Gerçek T.C. kimlik no, telefon veya IBAN girmeyin" in html
    assert "github.com/nisanurhrmn1/siirt-fistik-sistemi" in html


# ─── Faz 2: tanıtım sayfası ve SEO ───

def test_tanitim_sayfasi_tek_ana_cta_ve_bolumler(client):
    r = client.get("/")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    html = r.text
    assert 'x-data="panel"' not in html            # panel /panel adresinde
    assert html.count("<h1") == 1 and "Canlı demoyu aç" in html and 'href="/panel"' in html
    for bolum in ('id="nasil"', 'id="ozellikler"', 'id="sss"', 'id="iletisim"', 'class="mobil-cta"'):
        assert bolum in html, bolum
    assert html.count("<details") >= 6                       # sık sorulan sorular
    assert '<link rel="canonical" href="https://siirt-fistik.onrender.com/">' in html
    assert '"@type": "SoftwareApplication"' in html
    assert 'href="/gizlilik"' in html and 'href="/kullanim-kosullari"' in html
    assert 'href="/panel#sorgu"' in html
    # Tanıtım sayfası panelin ağır betiklerini yüklemez
    assert "tailwindcss" not in html and "alpinejs" not in html
    for yol in ("/static/css/tanitim.css", "/static/js/tanitim.js", "/static/img/tanitim/panel.webp", "/static/img/tanitim/fis.webp"):
        assert client.get(yol).status_code == 200, yol


def test_tanitim_gorselleri_boyutlu_ve_alt_metinli(client):
    import re
    html = client.get("/").text
    for img in re.findall(r"<img\b[^>]*>", html):
        assert "alt=" in img and "width=" in img and "height=" in img, img


def test_sitemap_yalnizca_herkese_acik_sayfalari_listeler(client):
    r = client.get("/sitemap.xml")
    assert r.status_code == 200 and "xml" in r.headers["content-type"]
    import re
    adresler = re.findall(r"<loc>([^<]+)</loc>", r.text)
    taban = "https://siirt-fistik.onrender.com"
    assert adresler == [f"{taban}/", f"{taban}/gizlilik", f"{taban}/kullanim-kosullari"]


def test_llms_txt_turkce_ve_bicimli(client):
    r = client.get("/llms.txt")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain")
    assert "charset=utf-8" in r.headers["content-type"].lower().replace(" ", "")
    satirlar = r.text.splitlines()
    assert satirlar[0] == "# FıstıkKantar" and any(s.startswith("> ") for s in satirlar)
    assert "## Sayfalar" in r.text and "(https://siirt-fistik.onrender.com/panel)" in r.text


def test_panel_bakiye_sorgu_baglantisini_destekler(client):
    js = client.get("/static/js/app.js").text
    assert "location.hash === '#sorgu'" in js and "sorguEkraniAc()" in js
    m = client.get("/static/manifest.json").json()
    assert m["start_url"] == "/panel"
    sw = client.get("/sw.js").text
    assert "'/panel'" in sw and "caches.match('/panel')" in sw


# ─── Faz 3: KVKK ve hukuki metinler ───

def test_gizlilik_aydinlatma_metni_zorunlu_basliklari_icerir(client):
    r = client.get("/gizlilik")
    assert r.status_code == 200
    html = r.text
    for parca in ("Veri sorumlusu", "hukuki sebep", "aktarılması", "Saklama süresi", "11. madde",
                  "çerez kullanmaz", "sessionStorage", "Amerika Birleşik Devletleri", "hukuki görüş değildir"):
        assert parca.lower() in html.lower(), parca
    assert '<link rel="canonical" href="https://siirt-fistik.onrender.com/gizlilik">' in html


def test_kullanim_kosullari_sayfasi(client):
    r = client.get("/kullanim-kosullari")
    assert r.status_code == 200
    for parca in ("Kullanım Koşulları", "Demo sürümü", "Sorumluluğun sınırı", 'href="/gizlilik"'):
        assert parca in r.text, parca


def test_giris_ekrani_ve_sorgu_yasal_metinlere_baglanir(client):
    html = client.get("/panel").text
    giris = html[html.index("<!-- ─── Giriş ekranı"):]
    assert 'href="/gizlilik"' in giris and 'href="/kullanim-kosullari"' in giris
