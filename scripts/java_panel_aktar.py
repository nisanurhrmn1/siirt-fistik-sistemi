"""Web panelini Java (Spring Boot) projesine aktarır.

Jinja2 şablonunu (app/templates) düz bir index.html'e çevirir ve app/static klasörünü
java-backend/src/main/resources/static/static altına kopyalar. Panelde değişiklik yaptıktan sonra çalıştırın:

    .\\.venv\\Scripts\\python.exe -m scripts.java_panel_aktar
"""
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parents[1]
HEDEF = ROOT / "java-backend" / "src" / "main" / "resources" / "static"
SURUM = "2.21.0"

REDOC = """<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <title>Siirt Fıstığı Alım ve Üretici Ödeme Sistemi — ReDoc</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" href="/static/img/favicon-64.png" type="image/png">
  <style>body { margin: 0; padding: 0; }</style>
</head>
<body>
  <redoc spec-url="/openapi.json"></redoc>
  <script src="/static/vendor/redoc-2.1.5.standalone.js"></script>
</body>
</html>
"""


def main() -> None:
    env = Environment(loader=FileSystemLoader(ROOT / "app" / "templates"), autoescape=True)
    env.globals["url_for"] = lambda _ad, path: f"/static/{path}"
    HEDEF.mkdir(parents=True, exist_ok=True)
    # Kök: herkese açık tanıtım sayfası (Spring Boot karşılama sayfası); panel /panel → panel.html (YayinSayfalari)
    for sablon, hedef in (("tanitim.html", "index.html"), ("index.html", "panel.html"), ("gizlilik.html", "gizlilik.html"),
                          ("kullanim_kosullari.html", "kullanim-kosullari.html"), ("sitemap.xml", "sitemap.xml"),
                          ("llms.txt", "llms.txt")):
        (HEDEF / hedef).write_text(env.get_template(sablon).render(surum=SURUM), encoding="utf-8")
    (HEDEF / "redoc.html").write_text(REDOC, encoding="utf-8")
    (HEDEF / "sw.js").write_text(env.get_template("sw.js").render(surum=SURUM), encoding="utf-8")
    # robots.txt ve favicon.ico kökte; 404.html Spring Boot'un tarayıcı hata sayfası (static/error/)
    (HEDEF / "robots.txt").write_text((ROOT / "app" / "templates" / "robots.txt").read_text(encoding="utf-8"), encoding="utf-8")
    (HEDEF / "error").mkdir(exist_ok=True)
    (HEDEF / "error" / "404.html").write_text((ROOT / "app" / "templates" / "404.html").read_text(encoding="utf-8"), encoding="utf-8")
    shutil.copyfile(ROOT / "app" / "static" / "img" / "favicon.ico", HEDEF / "favicon.ico")
    shutil.rmtree(HEDEF / "static", ignore_errors=True)
    # Windows bazen boşalan klasörü bir süre kilitli tutar: üzerine kopyala (eski dosyalar rmtree ile silindi)
    shutil.copytree(ROOT / "app" / "static", HEDEF / "static", dirs_exist_ok=True)
    print(f"Panel aktarıldı → {HEDEF.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
