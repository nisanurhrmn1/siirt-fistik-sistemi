"""Web yönetim paneli ve API dokümantasyon sayfaları.

Panel (Jinja2 + Alpine.js + Tailwind) tüm verisini /api/v1 üzerinden çeker. Swagger UI ve ReDoc da dahil
olmak üzere bütün dış kütüphaneler app/static/vendor/ altındadır; uygulama internetsiz çalışır.
"""
from pathlib import Path

from fastapi import APIRouter, FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")
router = APIRouter(include_in_schema=False)

VENDOR = "/static/vendor"
LOGO = "/static/img/favicon-64.png"

# Yayın başlıkları (Java sürümündeki GuvenlikAyarlari ile aynı). Kantar indikatörü Web Serial ile okunduğundan
# "serial" yalnızca bu siteye açıktır.
GUVENLIK_BASLIKLARI = {
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=(), serial=(self)",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}
# Sürüm numarası adreste olan dosyalar (?v=… ya da vendor/ad-1.2.3.js) değişmez: 1 yıl önbellek.
# Diğer statik dosyalar (logo, ikon) 1 gün; HTML ve API her seferinde sunucudan.
# Arama motorunda görünecek herkese açık sayfalar; geri kalan her şey (panel, API, doküman) noindex alır.
# İçerik güvenlik politikası: her şey yalnızca bu siteden yüklenir. Alpine.js ifadeleri new Function ile
# çalıştığı için 'unsafe-eval' gerekir; satır içi betik yasaktır (stil öznitelikleri için 'unsafe-inline' stilde açık).
# API dokümanları (Swagger/ReDoc) kendi satır içi betikleriyle gelir: bu adreslere CSP uygulanmaz.
CSP = ("default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; worker-src 'self' blob:; "
       "manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'")
CSP_DISI = ("/docs", "/redoc", "/swagger-ui", "/openapi.json")

INDEKSLENEBILIR = frozenset({"/", "/gizlilik", "/kullanim-kosullari"})
UZUN_ONBELLEK = "public, max-age=31536000, immutable"
KISA_ONBELLEK = "public, max-age=86400"


@router.get("/", response_class=HTMLResponse)
def tanitim(request: Request):
    """Herkese açık tanıtım sayfası (arama motoruna açık); panel /panel adresinde."""
    return templates.TemplateResponse(request, "tanitim.html", {"surum": request.app.version})


@router.get("/panel", response_class=HTMLResponse)
def panel(request: Request):
    return templates.TemplateResponse(request, "index.html", {"surum": request.app.version})


@router.get("/gizlilik", response_class=HTMLResponse)
def gizlilik(request: Request):
    return templates.TemplateResponse(request, "gizlilik.html", {"surum": request.app.version})


@router.get("/kullanim-kosullari", response_class=HTMLResponse)
def kullanim_kosullari(request: Request):
    return templates.TemplateResponse(request, "kullanim_kosullari.html", {"surum": request.app.version})


@router.get("/sitemap.xml")
def sitemap(request: Request):
    return templates.TemplateResponse(request, "sitemap.xml", {}, media_type="application/xml")


@router.get("/llms.txt", response_class=PlainTextResponse)
def llms(request: Request):
    return templates.TemplateResponse(request, "llms.txt", {}, media_type="text/plain; charset=utf-8")


@router.get("/robots.txt", response_class=PlainTextResponse)
def robots(request: Request):
    return templates.TemplateResponse(request, "robots.txt", {}, media_type="text/plain")


@router.get("/favicon.ico")
def favicon():
    return FileResponse(BASE_DIR / "static" / "img" / "favicon.ico", media_type="image/x-icon")


@router.get("/sw.js")
def service_worker(request: Request):
    """Kök kapsamlı service worker (önbellek adı sürüme bağlı; yeni sürümde eskisi silinir)."""
    return templates.TemplateResponse(request, "sw.js", {"surum": request.app.version},
                                      media_type="application/javascript", headers={"Cache-Control": "no-cache"})


@router.get("/docs", response_class=HTMLResponse)
def swagger(request: Request):
    return get_swagger_ui_html(
        openapi_url=request.app.openapi_url, title=f"{request.app.title} — Swagger",
        swagger_js_url=f"{VENDOR}/swagger-ui-5.17.14/swagger-ui-bundle.js",
        swagger_css_url=f"{VENDOR}/swagger-ui-5.17.14/swagger-ui.css",
        swagger_favicon_url=LOGO,
    )


@router.get("/redoc", response_class=HTMLResponse)
def redoc(request: Request):
    return get_redoc_html(
        openapi_url=request.app.openapi_url, title=f"{request.app.title} — ReDoc",
        redoc_js_url=f"{VENDOR}/redoc-2.1.5.standalone.js", redoc_favicon_url=LOGO, with_google_fonts=False,
    )


def onbellek_politikasi(yol: str, sorgu: str) -> str | None:
    """Statik dosya için Cache-Control değeri; statik değilse None (varsayılan davranış)."""
    if not yol.startswith("/static/"):
        return None
    surumlu = "v=" in sorgu or (yol.startswith("/static/vendor/") and any(c.isdigit() for c in yol.rsplit("/", 1)[-1]))
    return UZUN_ONBELLEK if surumlu else KISA_ONBELLEK


def html_istiyor(request: Request) -> bool:
    return not request.url.path.startswith("/api/") and "text/html" in request.headers.get("accept", "")


def mount_web(app: FastAPI) -> None:
    """FastAPI(docs_url=None, redoc_url=None) ile oluşturulmuş uygulamaya panel ve yerel doküman sayfalarını ekler."""
    app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
    app.include_router(router)

    @app.middleware("http")
    async def yayin_basliklari(request: Request, call_next):
        yanit = await call_next(request)
        for ad, deger in GUVENLIK_BASLIKLARI.items():
            yanit.headers.setdefault(ad, deger)
        if request.url.path not in INDEKSLENEBILIR:
            yanit.headers.setdefault("X-Robots-Tag", "noindex")
        if not request.url.path.startswith(CSP_DISI):
            yanit.headers.setdefault("Content-Security-Policy", CSP)
        onbellek = onbellek_politikasi(request.url.path, request.url.query)
        if onbellek and yanit.status_code in (200, 304):
            yanit.headers["Cache-Control"] = onbellek
        return yanit

    @app.exception_handler(StarletteHTTPException)
    async def bulunamadi_sayfasi(request: Request, hata: StarletteHTTPException):
        """Tarayıcıda olmayan bir adres markalı 404 sayfası gösterir; API ve diğer istemciler JSON almaya devam eder."""
        if hata.status_code == 404 and html_istiyor(request):
            return templates.TemplateResponse(request, "404.html", {}, status_code=404)
        return await http_exception_handler(request, hata)
