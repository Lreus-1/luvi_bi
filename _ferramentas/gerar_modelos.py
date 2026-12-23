"""Gera os sites-modelo (negócios fictícios) da vitrine Luvi Sites em ../sites-modelo/<slug>/.

Usa o gerador de Desktop/Sites Clientes sem mexer na planilha, no CRM nem na pasta sites/ de lá.
Rodar: python _ferramentas/gerar_modelos.py
"""
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parent / "sites-modelo"
GERADOR = Path.home() / "Desktop" / "Sites Clientes" / "gerador"
sys.path.insert(0, str(GERADOR))

import gerar_sites as G  # noqa: E402

G.CFG["mostrar_faixa_previa"] = False          # a faixa "Prévia criada para..." não vale para modelo
G.IDENT = {}                                    # nenhum modelo usa identidade de cliente real

TEL = "(49) 8874-6675"  # WhatsApp da Luvi Sites: o botão do modelo cai na conversa com o Lucas

MODELOS = [
    dict(nome="Barbearia Navalha de Ouro", categoria="barbearia",
         servicos="Corte masculino|Barba na toalha quente|Corte + barba|Pigmentação|Sobrancelha",
         horario="Ter a Sex 9h às 20h / Sáb 8h às 17h"),
    dict(nome="Studio Bella Cabelos", categoria="salao",
         servicos="Corte feminino|Escova|Coloração|Mechas e luzes|Hidratação|Penteados",
         horario="Seg a Sex 9h às 19h / Sáb 9h às 16h"),
    dict(nome="Unhas da Clara", categoria="manicure",
         servicos="Manicure e pedicure|Alongamento em gel|Esmaltação em gel|Nail art|Spa dos pés",
         horario="Seg a Sáb 8h às 18h"),
    dict(nome="Olhar Lash Studio", categoria="lash",
         servicos="Extensão fio a fio|Volume russo|Lash lifting|Design de sobrancelha|Manutenção",
         horario="Seg a Sex 9h às 19h / Sáb 9h às 13h"),
]

FAIXA = ('<div style="background:#1e2a38;color:#fff;text-align:center;font:500 13px/1.4 system-ui,sans-serif;'
         'padding:8px 12px">Modelo de demonstração da <a href="/sites" style="color:#f0c964">Luvi Sites</a> · '
         'negócio fictício, fotos ilustrativas · '
         '<a href="https://wa.me/554988746675?text=Oi%2C%20vi%20os%20modelos%20no%20site%20da%20Luvi%20e%20quero%20um%20site%20assim" '
         'style="color:#f0c964">quero um assim</a></div>')


def main():
    for m in MODELOS:
        n = {k: "" for k in ("status", "cidade", "bairro", "endereco", "nota", "avaliacoes", "instagram",
                             "depoimentos", "link_maps", "data_contato", "resposta", "observacoes")}
        n.update(m, telefone=TEL, cidade="Santa Catarina")
        pasta = SAIDA / G.slug(m["nome"])
        pasta.mkdir(parents=True, exist_ok=True)
        html = G.gerar_site(n, pasta)
        html = re.sub(r"(<body[^>]*>)", lambda mm: mm.group(1) + FAIXA, html, count=1)
        url = f"https://luvibi.com.br/sites-modelo/{pasta.name}"
        html = html.replace(f"https://{pasta.name}.luvibi.com.br/og.jpg", url + "/og.jpg")
        html = html.replace(f"https://{pasta.name}.luvibi.com.br/", url)
        html = html.replace("<head>", '<head><meta name="robots" content="noindex">', 1)
        (pasta / "index.html").write_text(html, encoding="utf-8")
        print("ok", pasta.name)


if __name__ == "__main__":
    main()
