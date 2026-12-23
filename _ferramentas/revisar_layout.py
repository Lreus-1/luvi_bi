"""Procura bugs visuais numa página em vários tamanhos de tela: textos que se sobrepõem, partes que vazam
da seção ou do rodapé, e rolagem para o lado. Tira um print da página inteira em cada tamanho.

Uso (com o site servido em http://127.0.0.1:4321):
    python _ferramentas/revisar_layout.py /sites [pasta_dos_prints]
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGINA = sys.argv[1] if len(sys.argv) > 1 else "/sites"
PRINTS = Path(sys.argv[2]) if len(sys.argv) > 2 else None
TAMANHOS = [(1920, 1080), (1440, 900), (1366, 609), (1280, 720), (1249, 560), (1024, 768),
            (768, 1024), (390, 844), (375, 667)]

JS = r"""
() => {
  const vis = e => { const s = getComputedStyle(e); const r = e.getBoundingClientRect();
    return s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05 && r.width > 1 && r.height > 1; };
  const nome = e => (e.id ? '#' + e.id : e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/)[0] : ''))
                     + ' "' + (e.textContent || '').trim().slice(0, 30) + '"';
  const out = { vazando: [], sobrepostos: [], largura: document.documentElement.scrollWidth - innerWidth };
  // 1) partes que passam do fim do seu bloco (seção do main ou rodapé)
  for (const b of document.querySelectorAll('main > section, footer.closing')) {
    const rb = b.getBoundingClientRect();
    for (const e of b.querySelectorAll('*')) {
      if (!vis(e) || (e.closest('details:not([open])') && !e.closest('summary'))) continue;
      const r = e.getBoundingClientRect();
      if (r.bottom > rb.bottom + 2) { out.vazando.push(nome(b) + ' ← ' + nome(e) + ' (+' + Math.round(r.bottom - rb.bottom) + 'px)'); break; }
    }
  }
  // 2) textos que se sobrepõem (elementos com texto próprio, um não dentro do outro)
  const fechado = e => e.closest('details:not([open])') && !e.closest('summary');
  const txt = [...document.querySelectorAll('body *')].filter(e => vis(e) && !fechado(e) &&
    [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()));
  const rs = txt.map(e => { const rg = document.createRange(); rg.selectNodeContents(e); return [e, rg.getBoundingClientRect()]; });
  for (let i = 0; i < rs.length; i++) for (let j = i + 1; j < rs.length; j++) {
    const [a, ra] = rs[i], [b, rb] = rs[j];
    if (a.contains(b) || b.contains(a)) continue;
    if (getComputedStyle(a).position === 'fixed' || getComputedStyle(b).position === 'fixed') continue;
    if (a.closest('.nav') || b.closest('.nav')) continue;
    const w = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left);
    const h = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
    // só conta quando cobre parte real do texto menor (linhas bem juntas de um título se tocam sem se sobrepor)
    const menor = Math.min(ra.width * ra.height, rb.width * rb.height);
    if (w > 4 && h > 4 && (w * h) / menor > 0.25) out.sobrepostos.push(nome(a) + '  ×  ' + nome(b));
  }
  out.sobrepostos = out.sobrepostos.slice(0, 8);
  return out;
}
"""

with sync_playwright() as p:
    nav = p.chromium.launch()
    total = 0
    for w, h in TAMANHOS:
        pg = nav.new_page(viewport={"width": w, "height": h})
        pg.goto((sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:4321") + PAGINA, wait_until="networkidle")
        pg.wait_for_timeout(2800)  # as animações de entrada terminam (mo-safe em 2,5 s)
        # rola aos poucos, para os elementos que aparecem ao rolar (.rv) entrarem como para uma pessoa
        pg.evaluate("""async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight * .6) {
            window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } }""")
        pg.wait_for_timeout(1000)
        pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(300)
        r = pg.evaluate(JS)
        n = len(r["vazando"]) + len(r["sobrepostos"]) + (1 if r["largura"] > 0 else 0)
        total += n
        print(f"{w}x{h}: {'ok' if n == 0 else str(n) + ' problema(s)'}")
        for v in r["vazando"]:
            print("   vaza:", v)
        for s in r["sobrepostos"]:
            print("   sobrepõe:", s)
        if r["largura"] > 0:
            print(f"   rola para o lado: +{r['largura']}px")
        if PRINTS:
            PRINTS.mkdir(parents=True, exist_ok=True)
            pg.screenshot(path=str(PRINTS / f"{PAGINA.strip('/') or 'home'}_{w}x{h}.jpg"), full_page=True, type="jpeg", quality=60)
        pg.close()
    nav.close()
    print("TOTAL:", total)
