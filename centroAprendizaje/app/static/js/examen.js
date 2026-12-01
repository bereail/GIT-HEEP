// examen.js — Examen profesional de Compras: casos en orden y opciones al azar,
// sin corrección hasta entregar; al final, nota por área y cada caso explicado con su norma.
(function () {
  const raiz = document.getElementById('ex');
  if (!raiz) return;
  const X = JSON.parse(document.getElementById('ex-datos').textContent);
  const DOCS = JSON.parse(document.getElementById('ex-docs').textContent);
  const vista = document.getElementById('ex-vista');
  const AREAS = Object.fromEntries(X.areas.map((a) => [a.id, a.nombre]));
  let casos = [];     // [{caso, orden: [índices de opciones mezclados]}]
  let resp = [];      // índice original de la opción elegida, o null
  let actual = 0;

  function e(s) { const d = document.createElement('div'); d.textContent = s == null ? '' : String(s); return d.innerHTML; }
  function mezclar(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  function fuentes(ids) {
    return (ids || []).map((i) => DOCS[i]
      ? `<a href="${e(DOCS[i].url)}" target="_blank" rel="noopener">${e(DOCS[i].titulo.split(' — ')[0])} ↗</a>` : e(i)).join(' · ');
  }

  function inicio() {
    const cuenta = (id) => X.casos.filter((c) => c.area === id).length;
    vista.innerHTML = `<div class="card" style="margin-bottom:14px;padding:16px 18px"><b>Examen completo</b>
        <p style="margin:6px 0 10px">${X.casos.length} casos de todas las áreas, en orden al azar.</p>
        <button type="button" class="btn btn--primary" data-empezar="todo">Empezar el examen</button></div>
      <h2 class="section__title">O practicá un área</h2>
      <div class="ex-elegir">${X.areas.map((a) => `<button type="button" class="card sim-escenario" data-empezar="${e(a.id)}"><b>${e(a.nombre)}</b><small>${cuenta(a.id)} casos</small></button>`).join('')}</div>`;
  }

  function empezar(area) {
    const lista = X.casos.filter((c) => area === 'todo' || c.area === area);
    casos = mezclar(lista).map((c) => ({ caso: c, orden: mezclar(c.opciones.map((_, i) => i)) }));
    resp = casos.map(() => null);
    actual = 0;
    render();
  }

  function render() {
    const { caso, orden } = casos[actual];
    const hechas = resp.filter((r) => r != null).length;
    let html = `<div class="sim-barra ex-no-imprimir"><button type="button" class="btn btn--ghost btn--sm" id="ex-salir">← Salir</button>
      <span class="sim-puntaje">Caso ${actual + 1} de ${casos.length} · respondidos ${hechas}</span><span></span></div>
      <div class="sim-progreso" aria-label="Progreso"><span style="width:${Math.round(100 * hechas / casos.length)}%"></span></div>
      <div class="card sim-pregunta"><span class="sim-paso">${e(AREAS[caso.area])}</span>
      <p class="ex-situacion">${e(caso.situacion)}</p><h2>${e(caso.pregunta)}</h2><div class="sim-opciones">`;
    orden.forEach((i) => {
      html += `<button type="button" class="sim-opcion${resp[actual] === i ? ' ex-opcion--elegida' : ''}" data-op="${i}" aria-pressed="${resp[actual] === i}">${e(caso.opciones[i].texto)}</button>`;
    });
    html += `</div><div class="ex-nav"><button type="button" class="btn btn--ghost" id="ex-anterior" ${actual === 0 ? 'disabled' : ''}>← Anterior</button>`;
    html += actual < casos.length - 1
      ? `<button type="button" class="btn btn--primary" id="ex-siguiente">Siguiente →</button>`
      : `<button type="button" class="btn btn--primary" id="ex-entregar">Entregar${hechas < casos.length ? ` (faltan ${casos.length - hechas})` : ''}</button>`;
    html += '</div></div>';
    vista.innerHTML = html;
  }

  function resultado() {
    const bien = (k) => resp[k] != null && casos[k].caso.opciones[resp[k]].correcta;
    const total = casos.length;
    const nota = casos.filter((_, k) => bien(k)).length;
    const porArea = X.areas.map((a) => {
      const ks = casos.map((c, k) => (c.caso.area === a.id ? k : -1)).filter((k) => k >= 0);
      return { nombre: a.nombre, n: ks.length, ok: ks.filter(bien).length };
    }).filter((a) => a.n);
    const repasar = porArea.filter((a) => a.ok < a.n);
    let html = `<div class="card sim-resultado"><div class="sim-resultado__nota">${nota}/${total}</div>
      <h2>${nota === total ? 'Todos los casos bien resueltos.' : `Resolviste bien el ${Math.round(100 * nota / total)} % de los casos.`}</h2>
      <p class="text-muted" style="font-size:13px">El porcentaje es solo para orientarte: no hay una nota de aprobación oficial.</p>`;
    if (porArea.length > 1) {
      html += `<table class="ex-areas"><thead><tr><th>Área</th><th>Bien</th></tr></thead><tbody>${porArea.map((a) =>
        `<tr><td>${a.ok < a.n ? '⚠️ ' : '✔ '}${e(a.nombre)}</td><td>${a.ok} de ${a.n}</td></tr>`).join('')}</tbody></table>`;
    }
    if (repasar.length) html += `<p>Para repasar: ${repasar.map((a) => e(a.nombre)).join(' · ')}.</p>`;
    html += `<div class="sim-acciones ex-no-imprimir"><button type="button" class="btn btn--primary" id="ex-repetir">↺ Hacerlo de nuevo</button>
      <button type="button" class="btn btn--ghost" id="ex-salir">Elegir otra área</button>
      <button type="button" class="btn btn--ghost" data-imprimir>🖨️ Imprimir la corrección</button></div></div>`;
    html += '<h2 class="section__title">Corrección caso por caso</h2><div class="ex-correccion">';
    casos.forEach(({ caso }, k) => {
      const ok = bien(k);
      const buena = caso.opciones.find((o) => o.correcta);
      const elegida = resp[k] != null ? caso.opciones[resp[k]] : null;
      html += `<details ${ok ? '' : 'open'}><summary>${ok ? '✔' : '✖'} <b>Caso ${k + 1}.</b> ${e(caso.pregunta)} <small class="text-muted">(${e(AREAS[caso.area])})</small></summary>
        <p>${e(caso.situacion)}</p>
        <p><b>Tu respuesta:</b> ${elegida ? e(elegida.texto) : '<i>sin responder</i>'}${elegida && !ok ? ` — ${e(elegida.explicacion)}` : ''}</p>
        <div class="sim-explicacion ${ok ? 'sim-explicacion--bien' : 'sim-explicacion--mal'}"><b>La respuesta correcta:</b> ${e(buena.texto)}.<p>${e(buena.explicacion)}</p></div>
        <p class="ex-cita">📘 ${e(caso.cita)} — ${fuentes(caso.fuentes)}</p></details>`;
    });
    vista.innerHTML = html + '</div>';
    window.scrollTo(0, 0);
  }

  let areaElegida = 'todo';
  raiz.addEventListener('click', (ev) => {
    const t = ev.target.closest('button');
    if (!t || t.hasAttribute('data-imprimir')) return;
    if (t.dataset.empezar) { areaElegida = t.dataset.empezar; empezar(areaElegida); return; }
    if (t.dataset.op != null) { resp[actual] = Number(t.dataset.op); render(); return; }
    if (t.id === 'ex-siguiente') { actual += 1; render(); return; }
    if (t.id === 'ex-anterior') { actual -= 1; render(); return; }
    if (t.id === 'ex-entregar') {
      const sin = resp.map((r, k) => (r == null ? k : -1)).filter((k) => k >= 0);
      // Si faltan, primero lleva al primer caso sin responder; un segundo «Entregar» entrega igual.
      if (sin.length && !t.dataset.confirmar) {
        t.dataset.confirmar = '1';
        t.textContent = `Entregar igual (${sin.length} sin responder)`;
        const aviso = document.createElement('p');
        aviso.className = 'text-muted';
        aviso.innerHTML = `Te faltan los casos ${sin.map((k) => k + 1).join(', ')}. <button type="button" class="btn btn--ghost btn--sm" data-ir="${sin[0]}">Ir al caso ${sin[0] + 1}</button>`;
        t.closest('.sim-pregunta').appendChild(aviso);
        return;
      }
      resultado(); return;
    }
    if (t.dataset.ir != null) { actual = Number(t.dataset.ir); render(); return; }
    if (t.id === 'ex-repetir') { empezar(areaElegida); return; }
    if (t.id === 'ex-salir') { inicio(); }
  });

  inicio();
})();
