"""Tira os prints (celular) dos sites-modelo para a vitrine /sites. Rodar depois de gerar_modelos.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 780}, device_scale_factor=2)
    for d in sorted((R / "sites-modelo").iterdir()):
        pg.goto((d / "index.html").as_uri(), wait_until="networkidle")
        pg.emulate_media(reduced_motion="reduce")
        pg.wait_for_timeout(1800)
        pg.screenshot(path=str(R / "img" / "modelos" / f"{d.name}.jpg"), type="jpeg", quality=78)
        print("ok", d.name)
    b.close()
