"""Tira os prints dos sites-modelo para a vitrine /sites: celular (390x780) e computador (1280x800).
Rodar depois de gerar_modelos.py. Saída: img/modelos/<slug>.jpg (celular) e <slug>-pc.jpg (computador)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent
TAMANHOS = {"": (390, 780, 2), "-pc": (1280, 800, 1.25)}
with sync_playwright() as p:
    b = p.chromium.launch()
    for suf, (w, h, esc) in TAMANHOS.items():
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=esc)
        pg.emulate_media(reduced_motion="reduce")
        for d in sorted((R / "sites-modelo").iterdir()):
            pg.goto((d / "index.html").as_uri(), wait_until="networkidle")
            pg.wait_for_timeout(1800)
            pg.screenshot(path=str(R / "img" / "modelos" / f"{d.name}{suf}.jpg"), type="jpeg", quality=78)
            print("ok", d.name + suf)
        pg.close()
    b.close()
