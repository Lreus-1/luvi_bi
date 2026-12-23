/* Script comum da Luvi (index.html e sites.html): menu, aparecer ao rolar, palavra que troca e rede de pontos da capa. */
(function () {
  var calmo = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* menu ganha fundo ao rolar */
  var nav = document.getElementById('nav');
  function rolou() { nav.classList.toggle('is-scrolled', window.scrollY > 20); }
  rolou(); window.addEventListener('scroll', rolou, { passive: true });

  /* elementos aparecem ao entrar na tela */
  var rvs = [].slice.call(document.querySelectorAll('.rv'));
  if ('IntersectionObserver' in window && !calmo) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    rvs.forEach(function (el) { io.observe(el); });
  } else { rvs.forEach(function (el) { el.classList.add('is-in'); }); }

  /* palavra que troca no título */
  var palavras = [].slice.call(document.querySelectorAll('.troca > span'));
  var w = 0;
  if (!calmo && palavras.length > 1) setInterval(function () {
    var atual = palavras[w]; w = (w + 1) % palavras.length; var prox = palavras[w];
    atual.classList.remove('is-on'); atual.classList.add('is-out');
    atual.setAttribute('aria-hidden', 'true'); prox.removeAttribute('aria-hidden');
    prox.classList.remove('is-out'); prox.classList.add('is-on');
    setTimeout(function () { atual.classList.remove('is-out'); }, 600);
  }, 2200);

  /* campo de pontos da capa: uma rede dourada e azul que se aproxima do mouse */
  var cv = document.getElementById('campo'); if (!cv || !cv.getContext) return;
  var ctx = cv.getContext('2d'), pts = [], W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
  var mouse = { x: -9999, y: -9999 };
  function monta() {
    var r = cv.getBoundingClientRect(); W = r.width; H = r.height;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.round(Math.min(110, W * H / 13000)); pts = [];
    for (var i = 0; i < n; i++) pts.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .25, vy: (Math.random() - .5) * .25, o: Math.random() < .25 });
  }
  function quadro() {
    ctx.clearRect(0, 0, W, H);
    for (var i = 0; i < pts.length; i++) {
      var p = pts[i];
      if (!calmo) { p.x += p.vx; p.y += p.vy; if (p.x < 0 || p.x > W) p.vx *= -1; if (p.y < 0 || p.y > H) p.vy *= -1; }
      var dx = mouse.x - p.x, dy = mouse.y - p.y, dm = Math.sqrt(dx * dx + dy * dy);
      if (dm < 180 && !calmo) { p.x += dx * .006; p.y += dy * .006; }
      for (var j = i + 1; j < pts.length; j++) {
        var q = pts[j], ex = p.x - q.x, ey = p.y - q.y, d = ex * ex + ey * ey;
        if (d < 15000) { var a = (1 - d / 15000) * .28; ctx.strokeStyle = p.o || q.o ? 'rgba(230,181,60,' + a + ')' : 'rgba(110,160,255,' + a + ')'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke(); }
      }
      var g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.o ? 3.2 : 2.4);
      g.addColorStop(0, p.o ? 'rgba(246,217,138,.95)' : 'rgba(150,190,255,.9)'); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, p.o ? 3.2 : 2.4, 0, Math.PI * 2); ctx.fill();
    }
    if (!calmo) requestAnimationFrame(quadro);
  }
  var hero = cv.parentElement;
  hero.addEventListener('pointermove', function (e) { var r = cv.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top; });
  hero.addEventListener('pointerleave', function () { mouse.x = mouse.y = -9999; });
  var t; window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(monta, 150); });
  monta(); quadro();
})();
