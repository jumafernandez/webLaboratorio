/* Asistente de la Maestría en Ciencia de Datos: el botón flotante y la carga del panel.
   Es lo único que baja cada página. El panel (js/mcd-asistente-panel.js y css/mcd-asistente.css) se baja recién al
   abrirlo, o al cargar la página si quedó abierto en la anterior o hay una sección para resaltar: la conversación
   sigue mientras se navega (sessionStorage). No va en la página personal (mi-inscripcion), que lleva la clave del
   aspirante en la dirección. Backend: tools/asistente-dev-ia (sitio "mcd"). */
(function () {
    'use strict';
    if (/\/mi-inscripcion\//.test(location.pathname) || window.mcdAsistenteBoton) return;
    var yo = document.currentScript;
    if (!yo) return;
    var js = yo.src.replace(/[^/]*$/, ''), v = yo.src.indexOf('?') >= 0 ? yo.src.slice(yo.src.indexOf('?')) : '';
    function leer(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }

    var estilo = document.createElement('style');
    estilo.textContent =
        '.mcda-boton{position:fixed;right:25px;bottom:104px;z-index:1044;display:flex;align-items:center;gap:.65rem;' +
        'height:56px;padding:0 1.2rem 0 .4rem;border:0;border-radius:999px;cursor:pointer;color:#fff;' +
        'background:linear-gradient(135deg,#800020 0%,#5A0016 100%);box-shadow:0 10px 28px rgba(90,0,22,.38);' +
        "font:600 .98rem/1 'Source Sans 3','Helvetica Neue',Arial,sans-serif;letter-spacing:.01em;" +
        'transition:transform .3s cubic-bezier(.2,.7,.2,1),box-shadow .3s,opacity .3s}' +
        '.mcda-boton:hover{transform:translateY(-2px);box-shadow:0 14px 34px rgba(90,0,22,.48)}' +
        '.mcda-boton:focus-visible{outline:3px solid #FBEAEC;outline-offset:3px}' +
        '.mcda-orbe{position:relative;flex:none;width:46px;height:46px;border-radius:50%;' +
        'background:radial-gradient(circle at 34% 30%,#ffb3c3 0,#c0123f 42%,#4a0012 100%);' +
        'box-shadow:inset 0 0 0 1px rgba(255,255,255,.28),0 0 0 3px rgba(255,201,214,.14)}' +
        '.mcda-orbe i{position:absolute;left:50%;top:50%;width:6px;height:6px;margin:-3px;border-radius:50%;' +
        'animation:mcda-orbita 7s linear infinite}' +
        '.mcda-orbe i:nth-child(1){background:#ffc9d6;--r:16px}' +
        '.mcda-orbe i:nth-child(2){background:#bba8f7;--r:10px;animation-duration:4.6s;animation-direction:reverse}' +
        '.mcda-orbe i:nth-child(3){background:#7fdcc9;--r:18px;animation-duration:9s;animation-delay:-3s}' +
        '.mcda-orbe i:nth-child(4){background:#f2c46d;--r:13px;animation-duration:5.8s;animation-delay:-1.5s}' +
        '@keyframes mcda-orbita{from{transform:rotate(0) translateX(var(--r))}to{transform:rotate(360deg) translateX(var(--r))}}' +
        '.mcda-boton.mcda-cargando .mcda-orbe{animation:mcda-latido .9s ease-in-out infinite alternate}' +
        '@keyframes mcda-latido{to{box-shadow:inset 0 0 0 1px rgba(255,255,255,.28),0 0 0 9px rgba(255,201,214,.25)}}' +
        'html.mcda-abierto .mcda-boton{opacity:0;pointer-events:none;transform:scale(.85)}' +
        '@media (max-width:767.98px){.mcda-boton{right:26px;bottom:98px;padding:0 .4rem;height:58px}.mcda-boton-txt{display:none}}' +
        '@media (prefers-reduced-motion:reduce){.mcda-orbe i,.mcda-boton.mcda-cargando .mcda-orbe{animation:none}' +
        '.mcda-orbe i:nth-child(1){transform:translate(12px,-6px)}.mcda-orbe i:nth-child(2){transform:translate(-9px,4px)}' +
        '.mcda-orbe i:nth-child(3){transform:translate(4px,13px)}.mcda-orbe i:nth-child(4){transform:translate(-4px,-12px)}}' +
        '@media print{.mcda-boton{display:none}}';
    document.head.appendChild(estilo);

    var boton = document.createElement('button');
    boton.type = 'button';
    boton.className = 'mcda-boton';
    boton.id = 'mcdaBoton';
    boton.setAttribute('aria-label', 'Abrir el asistente de la maestría');
    boton.innerHTML = '<span class="mcda-orbe" aria-hidden="true"><i></i><i></i><i></i><i></i></span>' +
        '<span class="mcda-boton-txt">Preguntale a la maestría</span>';
    window.mcdAsistenteBoton = boton;

    var carga = null;
    function cargar() {
        if (carga) return carga;
        carga = new Promise(function (listo, fallo) {
            var css = document.createElement('link'), panel = document.createElement('script'), n = 0;
            function uno() { if (++n === 2) listo(); }
            function error() { carga = null; fallo(); }
            css.rel = 'stylesheet';
            css.href = js.replace(/js\/$/, 'css/') + 'mcd-asistente.css' + v;
            panel.src = js + 'mcd-asistente-panel.js' + v;
            css.onload = panel.onload = uno;
            css.onerror = panel.onerror = error;
            document.head.appendChild(css);
            document.head.appendChild(panel);
        });
        return carga;
    }
    boton.addEventListener('click', function () {
        boton.classList.add('mcda-cargando');
        cargar().then(function () {
            boton.classList.remove('mcda-cargando');
            window.mcdAsistente.abrir(true);
        }, function () { boton.classList.remove('mcda-cargando'); });
    });
    // Al acercarse al botón ya se empieza a bajar el panel
    ['pointerenter', 'touchstart', 'focus'].forEach(function (ev) {
        boton.addEventListener(ev, function () { cargar().catch(function () { /* se reintenta al hacer clic */ }); },
            { once: true, passive: true });
    });

    document.body.appendChild(boton);
    if (leer('mcda-abierto') === '1' || leer('mcda-resaltar')) cargar().catch(function () { /* queda el botón */ });
})();
