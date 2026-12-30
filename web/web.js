// Copixts Co. · página web (30/12/2026)
const API = 'https://copixts-launcher.shenaopalacio8.workers.dev';
const REPO = 'shenaopalacio8-lab/Copixts-Co-Launcher';
const DL = `https://github.com/${REPO}/releases/latest/download`;
const $ = id => document.getElementById(id);
const el = (tag, props = {}, ...hijos) => { const e = Object.assign(document.createElement(tag), props); e.append(...hijos); return e; };
const icono = n => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = document.createElementNS('http://www.w3.org/2000/svg', 'use'); s.setAttribute('class', 'ic'); s.setAttribute('aria-hidden', 'true'); u.setAttribute('href', '#i-' + n); s.append(u); return s; };
const json = (u, o) => fetch(u, o).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const p2 = n => String(n).padStart(2, '0');
const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- barra y fondo ---------- */
const barra = document.querySelector('.barra');
const fijar = () => barra.classList.toggle('fija', scrollY > 40);
addEventListener('scroll', fijar, { passive: true }); fijar();
$('anio').textContent = new Date().getFullYear();

// Video de la portada: solo en pantallas grandes, con buena conexión y si no se pidió menos movimiento. Se para cuando no se ve
{
  const v = $('fondo'), red = navigator.connection || {};
  if (innerWidth >= 800 && !quieto && !red.saveData && !/2g/.test(red.effectiveType || '')) {
    addEventListener('load', () => {
      v.src = '/hero.mp4';
      v.addEventListener('playing', () => v.classList.add('on'), { once: true });
      new IntersectionObserver(([e]) => { if (e.isIntersecting) v.play().catch(() => {}); else v.pause(); }).observe(v);
    });
  }
}

/* ---------- teaser: no se descarga hasta que le das a reproducir ---------- */
{
  const v = $('tz'), b = $('tz-play'); let entero = false;
  const ya = () => v.play().catch(() => {});
  const empezar = () => { b.hidden = true; v.controls = true; ya(); };
  b.addEventListener('click', empezar);
  $('ver-teaser').addEventListener('click', () => { document.querySelector('.teaser').scrollIntoView({ behavior: quieto ? 'auto' : 'smooth', block: 'center' }); empezar(); });
  // si el navegador no puede leerlo por partes (Safari), se baja entero y se reproduce
  v.addEventListener('error', () => {
    if (entero) return; entero = true;
    fetch('/teaser.mp4').then(r => r.blob()).then(x => { v.src = URL.createObjectURL(new Blob([x], { type: 'video/mp4' })); ya(); }).catch(() => {});
  });
  v.addEventListener('ended', () => { v.controls = false; v.load(); b.hidden = false; });
}

/* ---------- descargas ---------- */
{
  const ua = navigator.userAgent, p = navigator.userAgentData?.platform || navigator.platform || '';
  const btn = $('principal'), txt = $('texto-principal');
  const movil = /Android|iPhone|iPad/i.test(ua) || (/Mac/i.test(p) && navigator.maxTouchPoints > 1);
  if (movil) {
    // en el móvil no se puede instalar: se manda el enlace al PC
    txt.textContent = 'Mandar el enlace a mi PC'; btn.removeAttribute('href'); btn.setAttribute('role', 'button'); btn.tabIndex = 0;
    btn.querySelector('use').setAttribute('href', '#i-sh');
    const ir = () => compartir(txt); btn.addEventListener('click', ir); btn.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); ir(); } });
  }
  else if (/Mac/i.test(p)) { btn.href = DL + '/Copixts-Co-Launcher-mac-universal.dmg'; txt.textContent = 'Descargar para macOS'; }
  else if (/Linux/i.test(p)) { btn.href = DL + '/Copixts-Co-Launcher-linux-x86_64.AppImage'; txt.textContent = 'Descargar para Linux'; }

  json(`https://api.github.com/repos/${REPO}/releases?per_page=15`).then(rs => {
    const l = rs.filter(r => !r.draft && !r.prerelease), d = l[0];
    if (!d) return;
    const tag = String(d.tag_name).replace(/[^\w.\-]/g, '');
    $('version').textContent = 'Versión ' + tag;
    // huella SHA-256 que GitHub calcula del instalador (para comprobar que el archivo es el oficial)
    const dg = /^sha256:([0-9a-f]{64})$/i.exec((d.assets || []).find(a => a.name === 'CopixtsCo-Launcher-Instalador.exe')?.digest || '');
    if (dg) { $('huella').textContent = dg[1].toUpperCase(); $('huella-ver').textContent = tag; $('huella-box').hidden = false; }
    // Mac: si la última versión todavía no lo tiene, se enlaza la más reciente que sí
    const dmg = l.flatMap(r => r.assets || []).find(a => /mac-universal\.dmg$/i.test(a.name));
    if (dmg) document.querySelectorAll('a[href$="mac-universal.dmg"]').forEach(a => { a.href = dmg.browser_download_url; });
  }).catch(() => {});
}

/* ---------- compartir ---------- */
async function compartir(txt) {
  const enlace = 'https://copixts-co.pages.dev', antes = txt.textContent;
  try { if (navigator.share) { await navigator.share({ title: 'Biohazard · Copixts Co.', text: '¿Sobrevivirías 3 días? El evento de zombis de Copixts en Minecraft', url: enlace }); return; } }
  catch (e) { if (e?.name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(enlace); txt.textContent = 'Enlace copiado'; setTimeout(() => { txt.textContent = antes; }, 2500); }
  catch { txt.textContent = 'copixts-co.pages.dev'; }
}
$('compartir').addEventListener('click', () => compartir($('compartir-txt')));

/* ---------- evento: lo que pongas en el panel → Evento ---------- */
json(API + '/launcher/config.json', { cache: 'no-store' }).then(cfg => {
  const ev = cfg.evento;
  if (!ev) return;
  const titulo = String(ev.titulo || 'Biohazard').trim(), biohazard = /biohazard/i.test(titulo);
  $('h-titulo').textContent = titulo;
  if (!biohazard) { document.title = `${titulo} | Copixts Co. Launcher`; $('ev-titulo').textContent = titulo; $('h-lema').textContent = 'El próximo evento de Copixts en Minecraft'; }
  if (ev.descripcion) $('ev-desc').textContent = ev.descripcion;
  if (Array.isArray(ev.reglas) && ev.reglas.length) $('ev-reglas').replaceChildren(...ev.reglas.map(r => el('li', { textContent: r })));
  if (ev.inscripcionCerrada) {
    $('ins-t').textContent = 'Inscripciones cerradas'; $('ins-bt').textContent = 'Entrar al Discord';
    $('ins-p').textContent = 'Ya no quedan cupos para este evento. En el Discord avisamos del próximo y puedes seguirlo en directo.';
  }
  pintarGente((Array.isArray(ev.participantes) ? ev.participantes : []).filter(n => typeof n === 'string' && n.trim()).map(n => n.trim()).slice(0, 200));
  const inicio = ev.activo && ev.inicio ? new Date(ev.inicio).getTime() : NaN;
  if (!isNaN(inicio)) cuentaAtras(inicio, titulo);
}).catch(() => {});

function cuentaAtras(inicio, titulo) {
  const d = new Date(inicio), h = d.getHours();
  const fecha = `${d.getDate()} de ${MESES[d.getMonth()]} de ${d.getFullYear()}`, hora = `${h % 12 || 12}:${p2(d.getMinutes())} ${h >= 12 ? 'p. m.' : 'a. m.'}, en tu hora`;
  const falta = inicio - Date.now();
  if (falta > 0) {
    // Google Calendar: 3 horas la primera noche; se puede cambiar al guardarlo
    const z = ms => new Date(ms).toISOString().replace(/[-:]|\.\d{3}/g, '');
    $('ev-cal').href = 'https://calendar.google.com/calendar/render?' + new URLSearchParams({ action: 'TEMPLATE', text: `${titulo} · Copixts Co.`, dates: `${z(inicio)}/${z(inicio + 3 * 3600000)}`, details: 'Empieza el evento. Abre el launcher con tiempo para que descargue todo: https://copixts-co.pages.dev' });
    $('ev-cal').hidden = false;
    // para que Google lo pueda enseñar como evento
    document.head.append(el('script', { type: 'application/ld+json', textContent: JSON.stringify({
      '@context': 'https://schema.org', '@type': 'Event', name: `${titulo} · evento de Minecraft de Copixts`, startDate: d.toISOString(), eventStatus: 'https://schema.org/EventScheduled',
      eventAttendanceMode: 'https://schema.org/OnlineEventAttendanceMode', location: { '@type': 'VirtualLocation', url: 'https://copixts-co.pages.dev/' }, image: 'https://copixts-co.pages.dev/portada.jpg',
      description: 'Evento de supervivencia zombi en Minecraft, gratis.', isAccessibleForFree: true, organizer: { '@id': 'https://copixts-co.pages.dev/#copixts' }
    }) }));
  }
  const pon = (g, f, reloj) => { $('ev-reloj').hidden = !reloj; $('ev-cuenta-g').textContent = g; $('ev-fecha').textContent = f; if (!reloj) $('ev-cal').hidden = true; };
  let modo = '';
  const tick = () => {
    const ms = inicio - Date.now(), m = ms > 0 ? 'falta' : ms > -3 * 86400000 ? 'ya' : 'fin';
    if (m !== modo) {
      modo = m;
      if (m === 'falta') pon(fecha, hora, true);
      if (m === 'ya') pon('¡Está en marcha!', 'Descarga el launcher y entra ya.', false);
      if (m === 'fin') {
        pon('El próximo evento se anunciará en el Discord', 'También sale en el launcher.', false);
        $('h-titulo').textContent = 'Copixts'; $('h-lema').textContent = 'El launcher de los eventos de Minecraft de Copixts';
      }
    }
    if (m === 'fin') return;
    if (m === 'falta') { const s = Math.floor(ms / 1000); $('r-d').textContent = Math.floor(s / 86400); $('r-h').textContent = p2(Math.floor(s % 86400 / 3600)); $('r-m').textContent = p2(Math.floor(s % 3600 / 60)); $('r-s').textContent = p2(s % 60); }
    setTimeout(tick, 1000 - (Date.now() % 1000));
  };
  tick();
}

// Si pusieron su skin en el launcher sale su cara; si no, su inicial
function pintarGente(l) {
  if (!l.length) return;
  $('par-lista').hidden = false;
  $('par-sub').textContent = `${l.length} ${l.length === 1 ? 'jugador va' : 'jugadores van'} a intentar sobrevivir.`;
  $('par-lista').replaceChildren(...l.map(n => {
    const cara = el('i', { textContent: [...n][0].toUpperCase() }), li = el('li', {}, cara, el('b', { textContent: n, title: n }));
    if (/^\w{3,16}$/.test(n)) fetch(`${API}/skins/${n}.png`).then(r => r.ok ? r.blob() : null).then(b => b && createImageBitmap(b)).then(im => {
      if (!im) return;
      const c = el('canvas', { width: 8, height: 8 }), g = c.getContext('2d');
      g.drawImage(im, 8, 8, 8, 8, 0, 0, 8, 8); g.drawImage(im, 40, 8, 8, 8, 0, 0, 8, 8);
      cara.replaceWith(c);
    }).catch(() => {});
    return li;
  }));
}

/* ---------- estado del servidor (lo consulta el servidor del launcher; la dirección no aparece aquí) ---------- */
const estado = () => json(API + '/launcher/estado.json').then(d => {
  if (d.online === null || d.configurado === false) throw 0;
  $('sv-punto').className = d.online ? 'on' : 'off';
  $('sv-txt').textContent = d.online ? `Servidor en línea: ${d.jugadores} de ${d.max}` : 'Servidor apagado hasta el evento';
}).catch(() => { $('sv-punto').className = ''; $('sv-txt').textContent = 'Estado del servidor no disponible'; });
estado(); setInterval(() => { if (!document.hidden) estado(); }, 60000);

/* ---------- últimos videos (sin cargar YouTube hasta que le des a reproducir) ---------- */
json(API + '/launcher/youtube.json').then(v => {
  v = (Array.isArray(v) ? v : []).filter(x => /^[\w-]{11}$/.test(x.id));
  if (!v.length) return;
  const limpio = t => String(t || '').replace(/\s*#[\p{L}\p{N}_]+/gu, '').trim() || String(t || '');
  const cuando = x => { const d = new Date(x.fecha); return (x.corto ? 'Short · ' : '') + (isNaN(d) ? '' : `${d.getDate()} de ${MESES[d.getMonth()]}`); };
  const [a, ...resto] = v, main = document.querySelector('.vid-main');
  const b = el('button', { type: 'button', ariaLabel: 'Reproducir: ' + a.titulo }, el('span', {}, icono('play')));
  b.style.backgroundImage = `url("https://i.ytimg.com/vi/${a.id}/hqdefault.jpg")`;
  b.addEventListener('click', () => main.replaceChildren(el('iframe', { src: `https://www.youtube-nocookie.com/embed/${a.id}?autoplay=1&rel=0`, title: a.titulo, allow: 'autoplay; encrypted-media; picture-in-picture; fullscreen' })));
  main.replaceChildren(b);
  const caja = el('div'); main.before(caja); caja.append(main, el('p', { className: 'vid-tit', textContent: limpio(a.titulo) }, ));
  caja.lastChild.append(el('span', { textContent: cuando(a) }));
  $('vid-lista').replaceChildren(...resto.slice(0, 4).map(x => el('a', { className: 'vid-mini', href: `https://www.youtube.com/${x.corto ? 'shorts/' : 'watch?v='}${x.id}`, target: '_blank', rel: 'noopener' },
    el('img', { loading: 'lazy', alt: '', width: 320, height: 180, src: `https://i.ytimg.com/vi/${x.id}/mqdefault.jpg` }), el('div', {}, el('b', { textContent: limpio(x.titulo) }), el('span', { textContent: cuando(x) })))));
}).catch(() => {});

// un enlace a #windows abre la guía, que está plegada
const abrirGuia = () => { if (location.hash === '#windows') $('windows').open = true; };
addEventListener('hashchange', abrirGuia); abrirGuia();
