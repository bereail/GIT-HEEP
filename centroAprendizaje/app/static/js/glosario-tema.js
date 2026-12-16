// glosario-tema.js — términos del glosario propio del tema (miHospital)
// explicados sin salir de la página. En cada zona [data-glosario-tema]
// (la lección, cada situación de «Tengo un problema») se marca solo la
// primera aparición de cada término, para no llenar el texto de subrayados.
(function () {
  const datos = document.getElementById('glosario-tema-datos');
  const pop = document.getElementById('glosario-popover');
  if (!datos || !pop) return;
  const terminos = JSON.parse(datos.textContent);
  const porNombre = new Map();
  terminos.forEach((t) => t.nombres.forEach((n) => {
    if (!porNombre.has(n.toLowerCase())) porNombre.set(n.toLowerCase(), t);
  }));
  const nombres = Array.from(porNombre.keys()).sort((a, b) => b.length - a.length)
    .map((n) => n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  if (!nombres.length) return;
  const LETRA = 'A-Za-z0-9_ÁÉÍÓÚáéíóúÑñÜü';
  const patron = new RegExp('(^|[^' + LETRA + '])(' + nombres.join('|') + ')(?![' + LETRA + '])', 'i');
  const FUERA = 'a, button, summary, h1, h2, h3, h4, code, script, figcaption, .step__image, .rec-term';

  document.querySelectorAll('[data-glosario-tema]').forEach((zona) => {
    const usados = new Set();
    const walker = document.createTreeWalker(zona, NodeFilter.SHOW_TEXT, {
      acceptNode: (n) => (n.parentElement.closest(FUERA) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
    });
    const nodos = [];
    while (walker.nextNode()) nodos.push(walker.currentNode);
    nodos.forEach((nodo) => {
      // Un mismo texto puede tener más de un término: se sigue con lo que queda.
      let actual = nodo;
      while (actual) {
        const m = actual.nodeValue.match(patron);
        if (!m) return;
        const t = porNombre.get(m[2].toLowerCase());
        const inicio = m.index + m[1].length;
        const termino = actual.splitText(inicio);
        const resto = termino.splitText(m[2].length);
        if (!usados.has(t.termino)) {
          usados.add(t.termino);
          const boton = document.createElement('button');
          boton.type = 'button';
          boton.className = 'rec-term';
          boton.dataset.termino = t.termino;
          boton.setAttribute('aria-haspopup', 'dialog');
          boton.textContent = termino.nodeValue;
          termino.replaceWith(boton);
        }
        actual = resto;
      }
    });
  });

  const cuerpo = pop.querySelector('.rec-popover__cuerpo');
  const porTermino = new Map(terminos.map((t) => [t.termino, t]));
  let origen = null;
  function texto(s) { const d = document.createElement('div'); d.textContent = s || ''; return d.innerHTML; }
  function abrir(b) {
    const t = porTermino.get(b.dataset.termino);
    cuerpo.innerHTML = `<b id="glosario-popover-titulo">${texto(t.termino)}</b><p>${texto(t.definicion)}</p>`;
    pop.hidden = false;
    origen = b;
    const r = b.getBoundingClientRect();
    pop.style.top = `${window.scrollY + r.bottom + 6}px`;
    pop.style.left = `${Math.max(8, Math.min(window.scrollX + r.left, window.scrollX + document.documentElement.clientWidth - pop.offsetWidth - 8))}px`;
  }
  function cerrar(devolverFoco) {
    if (pop.hidden) return;
    pop.hidden = true;
    if (devolverFoco && origen) origen.focus();
    origen = null;
  }
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('.rec-term');
    if (b && b.closest('[data-glosario-tema]')) {
      abrir(b);
      return;
    }
    if (ev.target.closest('#glosario-popover .rec-popover__cerrar')) { cerrar(true); return; }
    if (!ev.target.closest('#glosario-popover')) cerrar(false);
  });
  document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') cerrar(true); });
  // Con mouse, también se abre al pasar por encima y se cierra al irse
  // (salvo que el mouse pase a la tarjeta).
  let porMouse = false;
  let espera = null;
  document.addEventListener('pointerover', (ev) => {
    if (ev.pointerType !== 'mouse') return;
    const b = ev.target.closest('[data-glosario-tema] .rec-term');
    if (b || ev.target.closest('#glosario-popover')) clearTimeout(espera);
    if (b && (b !== origen || pop.hidden)) { abrir(b); porMouse = true; }
  });
  document.addEventListener('pointerout', (ev) => {
    if (ev.pointerType !== 'mouse' || !porMouse || pop.hidden) return;
    if (!ev.target.closest('[data-glosario-tema] .rec-term, #glosario-popover')) return;
    clearTimeout(espera);
    espera = setTimeout(() => { if (porMouse) { cerrar(false); porMouse = false; } }, 250);
  });
  document.addEventListener('click', () => { porMouse = false; }, true);
})();
