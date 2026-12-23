"""Gera os arquivos da marca a partir dos SVG de img/marca/ (rodar da raiz do site):
    python _ferramentas/logo/exportar_marca.py
Saídas em img/marca/: ícones PNG (180 e 512), foto de perfil do WhatsApp (640), logo deitada com fundo
transparente (para documentos e propostas) e imagem de compartilhamento da /sites (1200x630)."""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

R = Path(__file__).resolve().parents[2]
M = R / "img" / "marca"
FONTES = ('<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800'
          '&family=Plus+Jakarta+Sans:wght@500;600&family=IBM+Plex+Mono:wght@500&display=swap" rel="stylesheet">')


def dado(caminho):
    return "data:image/jpeg;base64," + base64.b64encode((R / caminho).read_bytes()).decode()


def svg(nome):
    return (M / nome).read_text(encoding="utf-8")


def pagina(corpo, css=""):
    return f"""<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>
    html,body{{margin:0;background:transparent}} *{{box-sizing:border-box}}
    .wm{{font:800 120px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.045em;display:flex;align-items:center}}
    .wm span{{font-weight:500;opacity:.6}} .wm i{{width:22px;height:22px;border-radius:50%;margin:0 0 0 6px;align-self:flex-end;margin-bottom:16px;
      background:linear-gradient(135deg,#f6d98a,#c98d1a)}} {css}</style></head><body>{corpo}</body></html>"""


with sync_playwright() as p:
    nav = p.chromium.launch()

    def tira(html, w, h, saida, transparente=False, tipo="png"):
        pg = nav.new_page(viewport={"width": w, "height": h})
        pg.set_content(html, wait_until="networkidle")
        pg.wait_for_timeout(400)
        kw = {"omit_background": True} if transparente else {}
        if tipo == "jpeg":
            kw = {"type": "jpeg", "quality": 88}
        pg.screenshot(path=str(M / saida), **kw)
        pg.close()
        print("ok", saida)

    for marca in ("sites", "bi"):
        icone = svg(f"luvi-{marca}-icone.svg").replace("<svg ", '<svg width="100%" height="100%" ', 1)
        for t in (180, 512):
            tira(pagina(f'<div style="width:{t}px;height:{t}px">{icone}</div>'), t, t, f"luvi-{marca}-{t}.png", transparente=True)
        # logo deitada, texto claro (fundo escuro) e escuro (fundo claro)
        for tom, cor in (("clara", "#eef2f8"), ("escura", "#13233d")):
            tira(pagina(f'<div style="display:flex;align-items:center;gap:34px;padding:40px 50px;color:{cor}">'
                        f'<div style="width:150px;height:150px;flex:none">{icone}</div>'
                        f'<div class="wm">luvi<span>{marca}</span><i></i></div></div>'),
                 860 if marca == "sites" else 640, 230, f"luvi-{marca}-logo-{tom}.png", transparente=True)

    # foto de perfil do WhatsApp da Luvi Sites: o ícone ocupa o centro de um círculo dourado
    janela = svg("luvi-sites-icone.svg")
    i0 = janela.index("<rect x=\"10\"")
    miolo = janela[i0:janela.rindex("</svg>")]
    defs = janela[janela.index("<defs>"):janela.index("</defs>") + 7]
    foto = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="640" height="640">{defs}'
            '<rect width="64" height="64" fill="url(#o)"/><rect width="64" height="64" fill="url(#b)"/>'
            f'<g transform="translate(32 32) scale(.82) translate(-32 -32)">{miolo}</g></svg>')
    tira(pagina(foto), 640, 640, "luvi-sites-whatsapp-640.png")

    # imagem de compartilhamento da /sites (aparece quando o link é enviado no WhatsApp)
    og = pagina(f"""
      <div style="width:1200px;height:630px;position:relative;overflow:hidden;color:#eef2f8;font-family:'Plus Jakarta Sans',sans-serif;
        background:radial-gradient(ellipse 70% 60% at 85% 10%,rgba(61,123,255,.28),transparent 60%),radial-gradient(ellipse 50% 50% at 0% 100%,rgba(230,181,60,.16),transparent 60%),linear-gradient(160deg,#0d1730,#070b14)">
        <div style="position:absolute;left:80px;top:80px;display:flex;align-items:center;gap:22px">
          <div style="width:86px;height:86px">{{icone_sites}}</div>
          <div class="wm" style="font-size:64px">luvi<span>sites</span><i style="width:13px;height:13px;margin-bottom:9px"></i></div></div>
        <div style="position:absolute;left:80px;top:230px;font:800 74px/1.02 'Bricolage Grotesque',sans-serif;letter-spacing:-.035em;max-width:640px">
          Site pronto para o seu negócio, <span style="background:linear-gradient(100deg,#f6d98a,#e6b53c);-webkit-background-clip:text;color:transparent">antes de você pagar.</span></div>
        <div style="position:absolute;left:80px;bottom:70px;font:500 22px/1 'IBM Plex Mono',monospace;color:#9aa8bd">salões · barbearias · clínicas · escritórios</div>
        <img src="{dado('img/modelos/barbearia-navalha-de-ouro.jpg')}" style="position:absolute;right:250px;top:110px;width:230px;border-radius:30px;border:8px solid #0b1220;box-shadow:0 30px 70px rgba(0,0,0,.6);transform:rotate(-5deg)">
        <img src="{dado('img/modelos/olhar-lash-studio.jpg')}" style="position:absolute;right:60px;top:70px;width:230px;border-radius:30px;border:8px solid #0b1220;box-shadow:0 30px 70px rgba(0,0,0,.6);transform:rotate(4deg)">
      </div>""".replace("{icone_sites}", svg("luvi-sites-icone.svg").replace("<svg ", '<svg width="100%" height="100%" ', 1)))
    tira(og, 1200, 630, "luvi-sites-og.jpg", tipo="jpeg")
    nav.close()
