/* Panel del asistente de la Maestría en Ciencia de Datos. Lo carga js/mcd-asistente.js al abrirlo.

   - A la derecha: desde 1400 px corre la página (no la tapa), entre 768 y 1399 px se apoya encima, y en el celular
     sube como una hoja desde abajo.
   - Sigue abierto mientras se navega por la maestría: la conversación y el estado quedan en sessionStorage.
   - Las citas llevan a la sección: en la misma página la resalta (y abre el acordeón o da vuelta la tarjeta del
     curso); en otra, navega y la resalta al llegar.
   - La cabecera dibuja el mapa real de las secciones del sitio (proyección PCA de sus embeddings, color por grupo de
     páginas). Al preguntar aparece la pregunta en ese mapa y las secciones recuperadas se acercan a ella, como en el
     k-medias del encabezado de la portada.
   Backend: tools/asistente-dev-ia, rutas /dev-ia/api/ con sitio "mcd". Sin dependencias. */
(function () {
    'use strict';
    if (window.mcdAsistente) return;

    var API = '/dev-ia/api', SITIO = 'mcd', RAIZ = '/maestria-ciencia-datos/';
    var K_ABIERTO = 'mcda-abierto', K_CHARLA = 'mcda-charla', K_RESALTAR = 'mcda-resaltar';
    var WHATSAPP = 'https://api.whatsapp.com/send?phone=%2B541123953895&text=' +
        encodeURIComponent('Hola, quería información sobre la Maestría en Ciencia de Datos');
    var reducir = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var celular = window.matchMedia('(max-width: 767.98px)');

    // Página actual: '' es la portada
    var ruta = location.pathname.replace(/index\.html$/, '');
    var pagina = ruta.indexOf(RAIZ) === 0 ? ruta.slice(RAIZ.length).replace(/\/$/, '') : '';

    // Preguntas sugeridas de cada página (ninguna sobre aranceles); están en ingesta/mcd/pruebas.json
    var SUGERENCIAS = {
        '': ['¿Qué título otorga y tiene validez nacional?', '¿Cómo es la cursada si trabajo todo el día?', '¿Qué se ve en Aprendizaje Automático?'],
        'plan-de-estudios': ['¿En qué orden se dictan los cursos?', '¿Qué cursos optativos hay?', '¿Cuándo empieza la tesis?'],
        'aranceles': ['¿Qué pasa después de inscribirme?', '¿Cuándo empieza la cursada?', '¿Qué documentación tengo que presentar?'],
        'requisitos': ['¿Puedo inscribirme si mi título no es de informática?', '¿Hay cursos de nivelación?', '¿Qué documentación tengo que presentar?'],
        'destinatarios': ['¿Necesito saber programar?', '¿Qué salida laboral tiene?', '¿Cómo es la cursada si trabajo todo el día?'],
        'enfoque': ['¿Qué se ve en Aprendizaje Automático?', '¿Quiénes son los docentes?', '¿Cómo es la tesis?'],
        'por-que-elegirnos': ['¿Quiénes son los docentes?', '¿Cómo es la tesis?', '¿El título tiene validez nacional?'],
        'inscripcion-maestria-ciencia-datos': ['¿Qué documentación tengo que subir?', '¿Qué pasa después de inscribirme?', '¿Hasta cuándo me puedo inscribir?']
    };
    // Grupos de páginas y sus colores: los de los grupos del encabezado de la portada (js/mcd-hero-fondo.js)
    var GRUPOS = {
        portada: { c: '255,201,214', n: 'Portada' },
        plan: { c: '187,168,247', n: 'Plan de estudios' },
        ingreso: { c: '242,196,109', n: 'Ingreso' },
        carrera: { c: '127,220,201', n: 'La carrera' }
    };
    var NOMBRE_PAGINA = {
        '': 'Portada', 'plan-de-estudios': 'Plan de estudios', 'aranceles': 'Aranceles', 'requisitos': 'Requisitos',
        'destinatarios': 'Destinatarios', 'enfoque': 'Enfoque', 'por-que-elegirnos': 'Por qué elegirnos',
        'inscripcion-maestria-ciencia-datos': 'Inscripción'
    };
    function paginaDe(url) { return (url || '').replace(RAIZ, '').replace(/\/$/, ''); }
    function grupoDe(url) {
        var p = paginaDe(url);
        return !p ? 'portada' : p === 'plan-de-estudios' ? 'plan'
            : /^(aranceles|requisitos|inscripcion)/.test(p) ? 'ingreso' : 'carrera';
    }

    function leer(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
    function guardar(k, v) { try { if (v == null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, v); } catch (e) { /* sin almacenamiento */ } }
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    function corto(s, n) { return s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…' : s; }
    function tituloCorto(s) {   // sin el nombre de la página adelante: lo dice el rótulo de la fuente
        return s.titulo.replace(/^(Plan de estudios|Aranceles|Requisitos|Destinatarios|Enfoque|Por qué elegirnos|Inscripción): /, '')
            .replace(/^Preguntas frecuentes: /, '');
    }

    // ---------- Estructura ----------
    var ICONO = {
        cerrar: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
        nueva: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.6-5.9"/><path d="M4 4v5h5"/></svg>',
        enviar: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg>'
    };
    var panel = document.createElement('aside');
    panel.id = 'mcdAsistente';
    panel.className = 'mcda-panel';
    panel.setAttribute('aria-label', 'Asistente de la Maestría en Ciencia de Datos');
    panel.hidden = true;
    panel.innerHTML =
        '<div class="mcda-cab">' +
            '<canvas class="mcda-mapa" aria-hidden="true"></canvas>' +
            '<ul class="mcda-leyenda" aria-hidden="true">' + Object.keys(GRUPOS).map(function (g) {
                return '<li><i style="background:rgb(' + GRUPOS[g].c + ')"></i>' + GRUPOS[g].n + '</li>';
            }).join('') + '</ul>' +
            '<div class="mcda-acciones">' +
                '<button type="button" class="mcda-nueva" aria-label="Empezar una conversación nueva" title="Conversación nueva">' + ICONO.nueva + '</button>' +
                '<button type="button" class="mcda-cerrar" aria-label="Cerrar el asistente" title="Cerrar">' + ICONO.cerrar + '</button>' +
            '</div>' +
            '<div class="mcda-cab-txt">' +
                '<p class="mcda-titulo">Asistente de la maestría</p>' +
                '<p class="mcda-estado"><i></i><span>Cada punto es una sección del sitio</span></p>' +
            '</div>' +
        '</div>' +
        '<div class="mcda-msjs"></div>' +
        '<form class="mcda-entrada">' +
            '<textarea rows="1" maxlength="600" placeholder="Escribí tu pregunta" aria-label="Tu pregunta sobre la maestría"></textarea>' +
            '<button type="submit" class="mcda-enviar" aria-label="Enviar la pregunta">' + ICONO.enviar + '</button>' +
        '</form>' +
        '<p class="mcda-aviso">Respuestas generadas con IA a partir del sitio, con la fuente de cada dato. Las preguntas se guardan sin datos de quién las hace.</p>';
    var fondo = document.createElement('div');
    fondo.className = 'mcda-fondo';
    fondo.hidden = true;
    document.body.appendChild(fondo);
    document.body.appendChild(panel);

    var msjs = panel.querySelector('.mcda-msjs'), form = panel.querySelector('.mcda-entrada');
    var campo = form.querySelector('textarea'), enviarBtn = form.querySelector('.mcda-enviar');
    var estadoTxt = panel.querySelector('.mcda-estado span'), estadoCab = panel.querySelector('.mcda-estado');
    var boton = window.mcdAsistenteBoton;

    // ---------- Abrir y cerrar ----------
    var abierto = false, esperaCierre = null;
    function avisarCambioDeAncho() {
        // Los gráficos de la página (encabezado, nube, recorrido, temas) se redibujan con el ancho nuevo
        setTimeout(function () {
            window.dispatchEvent(new Event('resize'));
            if (window.AOS && window.AOS.refresh) window.AOS.refresh();
        }, reducir ? 0 : 380);
    }
    function abrir(animado) {
        if (abierto) { campo.focus(); return; }
        abierto = true;
        clearTimeout(esperaCierre);
        guardar(K_ABIERTO, '1');
        panel.hidden = false;
        fondo.hidden = !celular.matches;
        if (!animado) panel.classList.add('mcda-sin-animar');
        requestAnimationFrame(function () {
            document.documentElement.classList.add('mcda-abierto');
            requestAnimationFrame(function () { panel.classList.remove('mcda-sin-animar'); });
        });
        if (!celular.matches) avisarCambioDeAncho();
        iniciar();
        medirMapa();
        arrancar();
        if (animado && window.matchMedia('(pointer: fine)').matches) setTimeout(function () { campo.focus({ preventScroll: true }); }, 320);
    }
    function cerrar(devolverFoco) {
        if (!abierto) return;
        abierto = false;
        guardar(K_ABIERTO, '0');
        document.documentElement.classList.remove('mcda-abierto');
        esperaCierre = setTimeout(function () { panel.hidden = true; fondo.hidden = true; }, reducir ? 0 : 360);
        if (!celular.matches) avisarCambioDeAncho();
        if (devolverFoco && boton) boton.focus({ preventScroll: true });
    }
    panel.querySelector('.mcda-cerrar').addEventListener('click', function () { cerrar(true); });
    fondo.addEventListener('click', function () { cerrar(true); });
    panel.addEventListener('keydown', function (e) { if (e.key === 'Escape') cerrar(true); });
    panel.querySelector('.mcda-nueva').addEventListener('click', function () {
        if (ocupado) return;
        charla = [];
        guardar(K_CHARLA, null);
        citados = {};
        pregunta = null; topIds = []; enfoqueObj = 0;
        pintarInicio();
        campo.focus();
    });

    // ---------- Mapa de las secciones (cabecera) ----------
    var porId = {}, puntos = [], lineas = [], indicePuntos = {}, escala = [1, 1, 1], mapaListo = false, iniciado = false;
    var lienzo = panel.querySelector('.mcda-mapa'), ctx = lienzo.getContext('2d'), W = 0, H = 0;
    var pregunta = null, topIds = [], citados = {}, apuntado = null, enfoque = 0, enfoqueObj = 0, pulso = 0;
    var t0 = performance.now(), cuadroId = null;

    function iniciar() {
        if (iniciado) return;
        iniciado = true;
        fetch(API + '/mapa?sitio=' + SITIO).then(function (r) {
            if (!r.ok) throw new Error(r.status);
            return r.json();
        }).then(function (m) {
            if (!m.secciones || !m.secciones.length) throw new Error('sin secciones');
            prepararMapa(m.secciones);
            mapaListo = true;
            pintarInicio(true);
            arrancar();   // con movimiento reducido no hay cuadros: el mapa se dibuja acá
        }).catch(function () {
            msjs.innerHTML = '<div class="mcda-msj mcda-msj-asistente"><div class="mcda-cuerpo"><p>' +
                enlazar(esc('El asistente no está disponible en este momento. Escribinos a licdia@unlu.edu.ar o por WhatsApp y te respondemos.')) +
                '</p></div></div>';
            campo.disabled = enviarBtn.disabled = true;
        });
    }

    function prepararMapa(secciones) {
        // Cada eje se escala por su propio máximo, así la nube ocupa la cabecera
        var max = [1e-6, 1e-6, 1e-6];
        secciones.forEach(function (s) { for (var k = 0; k < 3; k++) max[k] = Math.max(max[k], Math.abs(s.xyz[k])); });
        escala = max;
        puntos = secciones.map(function (s, i) {
            porId[s.id] = s;
            return { s: s, x: s.xyz[0] / max[0], y: s.xyz[1] / max[1], z: s.xyz[2] / max[2], g: grupoDe(s.url),
                     aqui: paginaDe(s.url) === pagina, fase: (i * 2.399) % 6.283, px: 0, py: 0, pz: 0 };
        });
        // Constelación: cada sección unida a su vecina más cercana en el espacio de los embeddings proyectado
        var vistas = {};
        puntos.forEach(function (p, i) {
            var mejor = -1, d = 1e9;
            puntos.forEach(function (q, j) {
                if (i === j) return;
                var dd = (p.x - q.x) * (p.x - q.x) + (p.y - q.y) * (p.y - q.y) + (p.z - q.z) * (p.z - q.z);
                if (dd < d) { d = dd; mejor = j; }
            });
            var k = Math.min(i, mejor) + '-' + Math.max(i, mejor);
            if (mejor >= 0 && !vistas[k]) { vistas[k] = 1; lineas.push([i, mejor]); }
        });
        indicePuntos = {};
        puntos.forEach(function (p) { indicePuntos[p.s.id] = p; });
    }

    function medirMapa() {
        var r = lienzo.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
        if (!r.width) return;
        W = r.width; H = r.height;
        lienzo.width = Math.round(W * dpr);
        lienzo.height = Math.round(H * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        if (reducir) dibujar(performance.now());
    }
    function proyectar(x, y, z, ang) {
        var c = Math.cos(ang), s = Math.sin(ang), X = x * c + z * s, Z = -x * s + z * c;
        // La nube va a la derecha y arriba: abajo a la izquierda están el título y el estado
        return { x: W * 0.60 + X * W * 0.36, y: H * 0.47 + y * H * 0.34, z: Z };
    }
    function arrancar() {
        if (reducir) { enfoque = enfoqueObj; dibujar(performance.now()); return; }
        if (cuadroId == null && abierto && !document.hidden) cuadroId = requestAnimationFrame(cuadro);
    }
    function cuadro(ahora) {
        cuadroId = null;
        if (!abierto || document.hidden) return;
        dibujar(ahora);
        cuadroId = requestAnimationFrame(cuadro);
    }
    document.addEventListener('visibilitychange', arrancar);
    window.addEventListener('resize', function () { if (abierto) medirMapa(); });
    celular.addEventListener && celular.addEventListener('change', function () { fondo.hidden = !(abierto && celular.matches); });

    function dibujar(ahora) {
        if (!W || !puntos.length) return;
        var t = (ahora - t0) / 1000, ang = reducir ? 0.55 : 0.55 + t * 0.07;
        if (reducir) enfoque = enfoqueObj; else enfoque += (enfoqueObj - enfoque) * 0.05;
        pulso *= 0.93;
        ctx.clearRect(0, 0, W, H);
        var q = pregunta ? proyectar(pregunta.x, pregunta.y, pregunta.z, ang) : null;
        var enTop = {};
        topIds.forEach(function (id) { enTop[id] = 1; });
        puntos.forEach(function (p) {
            var r = proyectar(p.x, p.y, p.z, ang);
            if (q && enTop[p.s.id]) {   // las recuperadas se acercan a la pregunta
                r.x += (q.x - r.x) * 0.42 * enfoque;
                r.y += (q.y - r.y) * 0.42 * enfoque;
            }
            p.px = r.x; p.py = r.y; p.pz = r.z;
        });
        // Constelación
        ctx.lineWidth = 1;
        ctx.strokeStyle = 'rgba(255,214,224,' + (0.13 * (1 - 0.55 * enfoque)).toFixed(3) + ')';
        ctx.beginPath();
        lineas.forEach(function (l) {
            ctx.moveTo(puntos[l[0]].px, puntos[l[0]].py);
            ctx.lineTo(puntos[l[1]].px, puntos[l[1]].py);
        });
        ctx.stroke();
        // De la pregunta a las secciones recuperadas
        if (q && enfoque > 0.02) {
            ctx.save();
            ctx.setLineDash([3, 4]);
            ctx.lineDashOffset = reducir ? 0 : -t * 18;
            topIds.forEach(function (id, k) {
                var p = indicePuntos[id];
                if (!p) return;
                var a = (0.28 + 0.5 * pulso) * enfoque * (1 - k * 0.08);
                ctx.strokeStyle = 'rgba(' + GRUPOS[p.g].c + ',' + a.toFixed(3) + ')';
                ctx.lineWidth = 1.2;
                ctx.beginPath(); ctx.moveTo(q.x, q.y); ctx.lineTo(p.px, p.py); ctx.stroke();
            });
            ctx.restore();
        }
        // Puntos, de atrás hacia adelante
        puntos.slice().sort(function (a, b) { return a.pz - b.pz; }).forEach(function (p) {
            var prof = (p.pz + 1) / 2, top = enTop[p.s.id], cit = citados[p.s.id];
            var r = 1.5 + prof * 1.5 + (top ? 1.6 * enfoque : 0) + (cit ? 0.8 : 0);
            var a = (0.42 + 0.45 * prof) * (reducir ? 1 : 0.85 + 0.15 * Math.sin(t * 1.4 + p.fase));
            if (q && !top) a *= 1 - 0.6 * enfoque;
            if (top || cit) {
                ctx.fillStyle = 'rgba(' + GRUPOS[p.g].c + ',' + (0.18 * (top ? enfoque : 0.6)).toFixed(3) + ')';
                ctx.beginPath(); ctx.arc(p.px, p.py, r + 5, 0, 6.283); ctx.fill();
            }
            ctx.fillStyle = 'rgba(' + GRUPOS[p.g].c + ',' + Math.min(1, a + (top ? 0.4 * enfoque : 0)).toFixed(3) + ')';
            ctx.beginPath(); ctx.arc(p.px, p.py, r, 0, 6.283); ctx.fill();
            if (p.aqui) {   // las secciones de la página en la que se está
                ctx.strokeStyle = 'rgba(255,255,255,' + (0.35 * a).toFixed(3) + ')';
                ctx.lineWidth = 0.8;
                ctx.beginPath(); ctx.arc(p.px, p.py, r + 2.6, 0, 6.283); ctx.stroke();
            }
        });
        // La pregunta: un punto blanco con ondas
        if (q) {
            if (!reducir) {
                for (var k = 0; k < 2; k++) {
                    var f = ((t - pregunta.t + k * 0.9) % 1.8) / 1.8;
                    if (f < 0) continue;
                    ctx.strokeStyle = 'rgba(255,255,255,' + (0.45 * (1 - f)).toFixed(3) + ')';
                    ctx.lineWidth = 1;
                    ctx.beginPath(); ctx.arc(q.x, q.y, 4 + f * 20, 0, 6.283); ctx.stroke();
                }
            }
            ctx.fillStyle = '#fff';
            ctx.shadowColor = 'rgba(255,255,255,.9)';
            ctx.shadowBlur = 10;
            ctx.beginPath(); ctx.arc(q.x, q.y, 3.6, 0, 6.283); ctx.fill();
            ctx.shadowBlur = 0;
        }
        // La sección señalada en la conversación: anillo y nombre
        var ap = apuntado && indicePuntos[apuntado];
        if (ap) {
            ctx.strokeStyle = '#fff';
            ctx.lineWidth = 1.5;
            ctx.beginPath(); ctx.arc(ap.px, ap.py, 8, 0, 6.283); ctx.stroke();
            var txt = corto(tituloCorto(ap.s), 34);
            ctx.font = "600 11px 'Source Sans 3', 'Helvetica Neue', Arial, sans-serif";
            var w = ctx.measureText(txt).width + 12, x = Math.max(6, Math.min(W - w - 6, ap.px - w / 2)), y = ap.py - 26 < 6 ? ap.py + 14 : ap.py - 26;
            ctx.fillStyle = 'rgba(40,0,10,.82)';
            ctx.beginPath();
            if (ctx.roundRect) ctx.roundRect(x, y, w, 18, 9); else ctx.rect(x, y, w, 18);
            ctx.fill();
            ctx.fillStyle = '#fff';
            ctx.fillText(txt, x + 6, y + 12.5);
        }
    }

    // ---------- Conversación ----------
    var charla = [], ocupado = false;
    try { charla = JSON.parse(leer(K_CHARLA) || '[]') || []; } catch (e) { charla = []; }
    function guardarCharla() { guardar(K_CHARLA, JSON.stringify(charla.slice(-20))); }

    function estado(txt, activo) {
        estadoTxt.textContent = txt;
        estadoCab.classList.toggle('activo', !!activo);
    }

    function pintarInicio(restaurar) {
        msjs.innerHTML = '';
        var hola = document.createElement('div');
        hola.className = 'mcda-msj mcda-msj-asistente mcda-hola';
        hola.innerHTML = '<div class="mcda-cuerpo"><p>Hola, ¿qué querés saber de la maestría? Cada respuesta trae el enlace a la parte del sitio de donde sale.</p></div>';
        msjs.appendChild(hola);
        if (restaurar && charla.length) {
            charla.forEach(function (m) {
                if (m.rol === 'usuario') msjs.appendChild(burbujaUsuario(m.texto));
                else msjs.appendChild(respuesta(m));
            });
            var ultima = charla[charla.length - 1];
            if (ultima && ultima.rol === 'asistente' && ultima.top) {
                (ultima.citas || []).forEach(function (id) { citados[id] = 1; });
            }
            requestAnimationFrame(function () { msjs.scrollTop = msjs.scrollHeight; });
        } else {
            msjs.appendChild(sugerencias());
        }
        estado('Cada punto es una sección del sitio');
    }
    function sugerencias() {
        var d = document.createElement('div');
        d.className = 'mcda-sugerencias';
        (SUGERENCIAS[pagina] || SUGERENCIAS['']).forEach(function (q) {
            var b = document.createElement('button');
            b.type = 'button';
            b.textContent = q;
            b.addEventListener('click', function () { enviar(q); });
            d.appendChild(b);
        });
        return d;
    }
    function burbujaUsuario(txt) {
        var u = document.createElement('div');
        u.className = 'mcda-msj mcda-msj-usuario';
        u.textContent = txt;
        return u;
    }

    function enlazar(h) {
        return h.replace(/[\w.+-]+@[\w-]+(?:\.[\w-]+)+/g, function (c) { return '<a href="mailto:' + c + '">' + c + '</a>'; })
            .replace(/(^|[\s(])(\/(?:[a-z0-9-]+\/)+)(?=[\s).,;:]|$)/g, function (_, a, r) { return a + '<a href="' + r + '">' + r + '</a>'; })
            .replace(/\bWhats ?App\b/gi, function (w) { return '<a href="' + WHATSAPP + '" target="_blank" rel="noopener">' + w + '</a>'; });
    }
    function numero(citas, id) {
        if (!porId[id]) return 0;
        if (!citas.num[id]) { citas.orden.push(id); citas.num[id] = citas.orden.length; }
        return citas.num[id];
    }
    function formatear(txt, citas, enCurso) {
        if (enCurso) txt = txt.replace(/\[[^\]]{0,12}$/, '');   // una cita que todavía no terminó de llegar
        var h = enlazar(esc(txt).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>'));
        h = h.replace(/\s*\[((?:S\d+[\s,;]*)+)\]/g, function (_, g) {
            return g.split(/[\s,;]+/).filter(Boolean).map(function (id) {
                var n = numero(citas, id);
                return n ? '<button type="button" class="mcda-cita" data-id="' + id + '" title="' + esc(porId[id].titulo) + '">' + n + '</button>' : '';
            }).join('');
        });
        var out = [], lista = null;
        h.split('\n').forEach(function (l) {
            var li = l.match(/^\s*(?:[-*•]|\d+[.)])\s+(.*)$/);
            if (li) { (lista = lista || []).push('<li>' + li[1] + '</li>'); return; }
            if (lista) { out.push('<ul>' + lista.join('') + '</ul>'); lista = null; }
            if (l.trim()) out.push('<p>' + l + '</p>');
        });
        if (lista) out.push('<ul>' + lista.join('') + '</ul>');
        var html = out.join('');
        if (enCurso) html = html.replace(/(<\/(?:p|li)>(?:<\/ul>)?)$/, '<span class="mcda-cursor"></span>$1');
        return html;
    }
    function fuentes(ids, numeradas) {
        var d = document.createElement('div');
        d.className = 'mcda-fuentes';
        d.innerHTML = '<p class="mcda-fuentes-tit">Fuentes</p>' + ids.filter(function (id) { return porId[id]; }).map(function (id, i) {
            var s = porId[id], p = paginaDe(s.url), t = tituloCorto(s), nombre = NOMBRE_PAGINA[p] || 'Maestría';
            var donde = p === pagina ? 'En esta página' : t === nombre ? 'Ir a la página' : 'Página: ' + nombre;
            return '<a class="mcda-fuente" href="' + esc(s.url + (s.ancla ? '#' + s.ancla : '')) + '" data-id="' + id + '">' +
                '<b style="--c:' + GRUPOS[grupoDe(s.url)].c + '">' + (numeradas ? i + 1 : '') + '</b>' +
                '<span>' + esc(corto(t, 56)) + '<small>' + esc(donde) + '</small></span></a>';
        }).join('');
        return d;
    }
    // Respuesta ya terminada (también al restaurar la conversación en otra página)
    function respuesta(m) {
        var el = document.createElement('div');
        el.className = 'mcda-msj mcda-msj-asistente';
        var citas = { orden: [], num: {} };
        el.innerHTML = '<div class="mcda-cuerpo">' + formatear(m.texto, citas, false) + '</div>';
        var ids = citas.orden.length ? citas.orden : (m.top || []).slice(0, 2);
        if (ids.length) el.appendChild(fuentes(ids, citas.orden.length > 0));
        if (m.clave) el.appendChild(opinion(m));
        m.citas = citas.orden;
        return el;
    }
    function opinion(m) {
        var d = document.createElement('div');
        d.className = 'mcda-opinion';
        d.innerHTML = '<span>¿Te sirvió?</span>' +
            '<button type="button" data-voto="1" aria-label="Me sirvió" title="Me sirvió" aria-pressed="' + (m.voto === 1) + '">' +
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 11v9H4v-9zM7 11l4-7c1.5 0 2.5 1 2.2 2.6L12.6 10H19a2 2 0 0 1 2 2.3l-1.2 6A2 2 0 0 1 17.8 20H7"/></svg></button>' +
            '<button type="button" data-voto="-1" aria-label="No me sirvió" title="No me sirvió" aria-pressed="' + (m.voto === -1) + '">' +
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17 13V4h3v9zM17 13l-4 7c-1.5 0-2.5-1-2.2-2.6l.6-3.4H5a2 2 0 0 1-2-2.3l1.2-6A2 2 0 0 1 6.2 4H17"/></svg></button>' +
            '<form class="mcda-comentario" hidden><input type="text" maxlength="500" aria-label="Qué faltó o estuvo mal" placeholder="¿Qué faltó o estuvo mal? (opcional)"><button type="submit">Enviar</button></form>';
        var comentario = d.querySelector('form');
        function opinar(voto, txt) {
            return fetch(API + '/opinion', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ clave: m.clave, voto: voto, comentario: txt || '' })
            }).catch(function () { /* la opinión es opcional */ });
        }
        d.addEventListener('click', function (e) {
            var b = e.target.closest('button[data-voto]');
            if (!b) return;
            m.voto = +b.getAttribute('data-voto');
            guardarCharla();
            d.querySelectorAll('button[data-voto]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
            opinar(m.voto);
            comentario.hidden = m.voto !== -1;
            if (m.voto === -1) comentario.querySelector('input').focus();
        });
        comentario.addEventListener('submit', function (e) {
            e.preventDefault();
            var txt = comentario.querySelector('input').value.trim();
            if (txt) opinar(-1, txt);
            comentario.innerHTML = '<span class="mcda-gracias">Gracias, lo vamos a revisar.</span>';
        });
        return d;
    }

    function leerSSE(cuerpo, cb) {
        var lector = cuerpo.getReader(), dec = new TextDecoder(), buf = '';
        function paso() {
            return lector.read().then(function (r) {
                if (r.done) return;
                buf += dec.decode(r.value, { stream: true });
                var i;
                while ((i = buf.indexOf('\n\n')) >= 0) {
                    var bloque = buf.slice(0, i), ev = 'message', data = '';
                    buf = buf.slice(i + 2);
                    bloque.split('\n').forEach(function (l) {
                        if (l.indexOf('event:') === 0) ev = l.slice(6).trim();
                        else if (l.indexOf('data:') === 0) data += l.slice(5).trim();
                    });
                    if (data) cb(ev, JSON.parse(data));
                }
                return paso();
            });
        }
        return paso();
    }
    function seguir() {
        if (msjs.scrollHeight - msjs.scrollTop - msjs.clientHeight < 140) msjs.scrollTop = msjs.scrollHeight;
    }

    function enviar(q) {
        q = (q || '').trim();
        if (!q || ocupado || !mapaListo) return;
        ocupado = true;
        enviarBtn.disabled = true;
        msjs.querySelectorAll('.mcda-sugerencias').forEach(function (x) { x.remove(); });
        msjs.appendChild(burbujaUsuario(q));
        charla.push({ rol: 'usuario', texto: q });
        var m = document.createElement('div');
        m.className = 'mcda-msj mcda-msj-asistente';
        m.setAttribute('aria-busy', 'true');
        m.innerHTML = '<div class="mcda-pensando"><i></i><i></i><i></i></div>';
        msjs.appendChild(m);
        msjs.scrollTop = msjs.scrollHeight;
        campo.value = '';
        ajustarAlto();
        citados = {};
        pregunta = null; topIds = []; enfoqueObj = 0;
        estado('Ubicando tu pregunta entre las secciones…', true);
        arrancar();

        var acumulado = '', citas = { orden: [], num: {} }, fin = null, top = [];
        fetch(API + '/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mensajes: charla.slice(-9).map(function (x) { return { rol: x.rol, texto: x.texto }; }), sitio: SITIO })
        }).then(function (res) {
            if (!res.ok || !res.body) throw new Error(res.status);
            return leerSSE(res.body, function (ev, d) {
                if (ev === 'embedding') {
                    pregunta = { x: d.xyz[0] / escala[0], y: d.xyz[1] / escala[1], z: d.xyz[2] / escala[2], t: (performance.now() - t0) / 1000 };
                    estado('Buscando las secciones más parecidas…', true);
                    arrancar();
                } else if (ev === 'secciones') {
                    top = d.top.map(function (x) { return x.id; });
                    topIds = top.slice();
                    enfoqueObj = 1;
                    estado('Leyendo las ' + top.length + ' secciones más cercanas…', true);
                    arrancar();
                } else if (ev === 'texto') {
                    if (!acumulado) { m.innerHTML = '<div class="mcda-cuerpo"></div>'; estado('Respondiendo…', true); }
                    acumulado += d.t;
                    pulso = Math.min(1, pulso + 0.25);
                    m.firstChild.innerHTML = formatear(acumulado, citas, true);
                    if (reducir) arrancar();
                    seguir();
                } else if (ev === 'fin') {
                    fin = d;
                } else if (ev === 'error') {
                    var e = new Error('modelo');
                    e.mensaje = d.mensaje;   // por ejemplo, el tope diario de preguntas
                    throw e;
                }
            });
        }).then(function () {
            if (!acumulado) throw new Error('vacío');
            var registro = { rol: 'asistente', texto: acumulado, top: top, clave: fin && fin.clave };
            charla.push(registro);
            var nuevo = respuesta(registro);
            m.replaceWith(nuevo);
            (registro.citas || []).forEach(function (id) { citados[id] = 1; });
            topIds = registro.citas && registro.citas.length ? registro.citas.slice() : topIds;
            guardarCharla();
            var n = (registro.citas || []).length;
            estado(n ? 'Respuesta con ' + n + (n === 1 ? ' fuente' : ' fuentes') + ' del sitio' : 'Respuesta lista');
            seguir();
        }).catch(function (err) {
            charla.pop();
            m.removeAttribute('aria-busy');
            m.innerHTML = '<div class="mcda-error">' + (err && err.mensaje ? enlazar(esc(err.mensaje))
                : 'No pude responder en este momento. Probá de nuevo en un rato, o escribinos a ' + enlazar('licdia@unlu.edu.ar') + '.') + '</div>';
            pregunta = null; topIds = []; enfoqueObj = 0;
            estado('Cada punto es una sección del sitio');
        }).then(function () {
            ocupado = false;
            enviarBtn.disabled = false;
            arrancar();
        });
    }

    function ajustarAlto() {
        campo.style.height = 'auto';
        campo.style.height = Math.min(campo.scrollHeight, 132) + 'px';
    }
    campo.addEventListener('input', ajustarAlto);
    campo.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); enviar(campo.value); }
    });
    form.addEventListener('submit', function (e) { e.preventDefault(); enviar(campo.value); });

    // ---------- Citas y fuentes: ir a la sección ----------
    function irA(id) {
        var s = porId[id];
        if (!s) return;
        if (paginaDe(s.url) === pagina) {
            if (celular.matches) cerrar(false);
            resaltar(s.ancla);
        } else {
            guardar(K_RESALTAR, s.ancla || '-');
            if (celular.matches) guardar(K_ABIERTO, '0');   // en el celular, la sección se ve sin el panel encima
            location.href = s.url + (s.ancla ? '#' + s.ancla : '');
        }
    }
    msjs.addEventListener('click', function (e) {
        var a = e.target.closest('.mcda-cita, .mcda-fuente');
        if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        irA(a.getAttribute('data-id'));
    });
    function apuntar(e) {
        var a = e.target.closest && e.target.closest('.mcda-cita, .mcda-fuente');
        var id = a ? a.getAttribute('data-id') : null;
        if (id !== apuntado) { apuntado = id; if (reducir) arrancar(); }
    }
    msjs.addEventListener('mouseover', apuntar);
    msjs.addEventListener('focusin', apuntar);
    msjs.addEventListener('mouseleave', function () { apuntado = null; if (reducir) arrancar(); });

    function resaltar(ancla) {
        var el = ancla && ancla !== '-' ? document.getElementById(ancla) : null;
        if (!el) { window.scrollTo({ top: 0, behavior: reducir ? 'auto' : 'smooth' }); return; }
        // Pregunta de un acordeón cerrada: se abre. Contenidos mínimos de un curso: se da vuelta la tarjeta.
        var colapso = el.classList.contains('collapse');   // se mira antes de abrir: al abrirse pasa a "collapsing"
        var abriendo = colapso && !el.classList.contains('show') && window.bootstrap && window.bootstrap.Collapse;
        if (abriendo) window.bootstrap.Collapse.getOrCreateInstance(el, { toggle: false }).show();
        var tarjeta = el.closest('.mcd-flip');
        if (tarjeta && !tarjeta.classList.contains('is-flipped')) {
            var b = tarjeta.querySelector('.mcd-flip-btn');
            if (b) b.click();
        }
        var blanco = tarjeta || (colapso ? el.closest('.accordion-item') || el : el);
        function ir() {
            var nav = document.getElementById('mainNav'), arriba = nav ? nav.getBoundingClientRect().height : 0;
            var y = blanco.getBoundingClientRect().top + window.scrollY - arriba - 18;
            window.scrollTo({ top: Math.max(0, y), behavior: reducir ? 'auto' : 'smooth' });
            blanco.classList.remove('mcda-resaltado');
            void blanco.offsetWidth;
            blanco.classList.add('mcda-resaltado');
            setTimeout(function () { blanco.classList.remove('mcda-resaltado'); }, 2800);
        }
        if (!abriendo) { setTimeout(ir, 60); return; }
        // Se mide cuando terminó de abrirse: al mismo tiempo se cierra la pregunta abierta de más arriba y todo sube
        var hecho = false;
        function una() { if (!hecho) { hecho = true; requestAnimationFrame(ir); } }
        el.addEventListener('shown.bs.collapse', una, { once: true });
        setTimeout(una, 1200);
    }

    // ---------- Al cargar la página ----------
    window.mcdAsistente = { abrir: abrir, cerrar: cerrar };
    var pendiente = leer(K_RESALTAR);
    if (pendiente) {
        guardar(K_RESALTAR, null);
        var hacer = function () { setTimeout(function () { resaltar(pendiente); }, 250); };
        if (document.readyState === 'complete') hacer(); else window.addEventListener('load', hacer);
    }
    if (leer(K_ABIERTO) === '1') abrir(false);
})();
