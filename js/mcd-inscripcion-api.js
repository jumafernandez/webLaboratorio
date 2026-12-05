/* Conexión con la aplicación web de inscripciones (tools/formularios/maestria-inscripcion.gs) y utilidades que
   comparten el formulario (mcd-inscripcion.js) y la página personal (mcd-mi-inscripcion.js).

   URL_API: la de la implementación de Apps Script (termina en /exec). Mientras esté vacía, en localhost o con ?demo
   en la dirección se usa un servidor simulado para probar el recorrido completo sin escribir en Drive. */
window.MCDI = (function () {
  'use strict';

  var URL_API = 'https://script.google.com/macros/s/AKfycbxOXeVOsq03Cq6ihe8s5HuvOKip8ULLfPlerwleENyB-lX9nkV3dmrqkiU4L4KECh8u/exec';
  var MAX_ARCHIVO = 10 * 1024 * 1024;
  var demo = !URL_API && (/^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname) || /[?&]demo\b/.test(location.search));

  var CATEGORIAS = {
    general: { nombre: 'Arancel general', corto: 'Arancel general', matricula: 400000, beca: '' },
    graduado: { nombre: 'Graduado/a de la UNLu', corto: 'Graduado/a UNLu', matricula: 300000, beca: 'Beca del 25 %' },
    unlu: { nombre: 'Docente o nodocente de la UNLu', corto: 'Docente/nodocente UNLu', matricula: 200000, beca: 'Beca del 50 %' }
  };

  function pesos(n) {
    return '$ ' + Number(n).toLocaleString('es-AR', { maximumFractionDigits: 0 });
  }

  function peso(bytes) {
    if (bytes < 1024 * 1024) return Math.max(1, Math.round(bytes / 1024)) + ' KB';
    return (bytes / 1024 / 1024).toFixed(1).replace('.', ',') + ' MB';
  }

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  /* --- Llamadas a la aplicación web ---
     El cuerpo va como text/plain para que el navegador no haga la consulta previa de CORS, que Apps Script no atiende. */
  function post(datos) {
    if (demo) return simulado(datos);
    if (!URL_API) return Promise.reject(new Error('sin-url'));
    return fetch(URL_API, { method: 'POST', body: JSON.stringify(datos), redirect: 'follow' })
      .then(function (r) { if (!r.ok) throw new Error('http-' + r.status); return r.json(); });
  }

  function get(params) {
    if (demo) return simuladoGet(params);
    if (!URL_API) return Promise.reject(new Error('sin-url'));
    var q = Object.keys(params).map(function (k) { return k + '=' + encodeURIComponent(params[k]); }).join('&');
    return fetch(URL_API + '?' + q, { redirect: 'follow' }).then(function (r) { if (!r.ok) throw new Error('http-' + r.status); return r.json(); });
  }

  /* --- Archivos ---
     La foto 4x4 queda como imagen; el resto de la documentación se guarda siempre en PDF. Las fotos y escaneos en
     imagen se achican en el navegador (lado mayor de 2000 px, o 1200 px la foto 4x4), se pasan a JPEG y, antes de
     subirse, se convierten en PDF (una página por imagen). Una foto de celular de 6 MB queda en unos 500 KB. */
  function preparar(file, opciones) {
    opciones = opciones || {};
    var ext = (file.name.match(/\.([a-z0-9]+)$/i) || ['', ''])[1].toLowerCase();
    if (opciones.tipos && opciones.tipos.indexOf(ext) < 0) {
      if (ext === 'doc' || ext === 'docx') return Promise.reject(new Error('Tiene que estar en PDF. Desde Word: Archivo → Guardar como → PDF.'));
      return Promise.reject(new Error('Formato no admitido (.' + (ext || '?') + '). Se aceptan: ' + opciones.tipos.join(', ').toUpperCase() + '.'));
    }
    var esImagen = ['jpg', 'jpeg', 'png'].indexOf(ext) >= 0;
    var lado = opciones.lado || 2000;
    var base = { original: file.size, nombre: file.name, ext: ext, tipo: file.type || tipoPorExt(ext), imagen: esImagen };
    if (!esImagen) {
      if (file.size > MAX_ARCHIVO) return Promise.reject(new Error('El archivo pesa ' + peso(file.size) + ' y el máximo es 10 MB. Probá exportarlo o escanearlo con menor resolución.'));
      return Promise.resolve(Object.assign(base, { blob: file, peso: file.size }));
    }
    return cargarImagen(file).then(function (img) {
      var w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
      var escala = Math.min(1, lado / Math.max(w, h));
      // La foto 4x4 chica se sube tal cual; los documentos se recodifican siempre en JPEG para poder armar el PDF
      if (opciones.foto && escala === 1 && file.size <= 1.2 * 1024 * 1024) {
        return Object.assign(base, { blob: file, peso: file.size, vista: img.src, ancho: w, alto: h });
      }
      var canvas = document.createElement('canvas');
      canvas.width = Math.round(w * escala);
      canvas.height = Math.round(h * escala);
      var ctx = canvas.getContext('2d');
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
      return new Promise(function (ok) { canvas.toBlob(ok, 'image/jpeg', 0.84); }).then(function (blob) {
        if (!blob) throw new Error('jpeg');
        var nombre = file.name.replace(/\.[a-z0-9]+$/i, '') + '.jpg';
        return Object.assign(base, { blob: blob, peso: blob.size, ext: 'jpg', tipo: 'image/jpeg', nombre: nombre,
          vista: URL_objeto(blob), ancho: canvas.width, alto: canvas.height });
      });
    }).catch(function () {
      throw new Error('No se pudo leer la imagen. Probá con otra foto o con un PDF.');
    });
  }

  // Arma un PDF con una página A4 por imagen (JPEG embebido, sin recomprimir), centrada y con margen
  function pdfDeImagenes(imgs) {
    return Promise.all(imgs.map(function (i) { return i.blob.arrayBuffer(); })).then(function (bufs) {
      var enc = new TextEncoder();
      var partes = [], offs = [], largo = 0;
      var agregar = function (x) { var b = typeof x === 'string' ? enc.encode(x) : new Uint8Array(x); partes.push(b); largo += b.length; };
      var obj = function (n, cuerpo) { offs[n] = largo; agregar(n + ' 0 obj\n' + cuerpo + '\nendobj\n'); };
      var f = function (x) { return (Math.round(x * 100) / 100).toString(); };
      agregar('%PDF-1.4\n%\u00e2\u00e3\u00cf\u00d3\n');
      var n = imgs.length, kids = [];
      for (var i = 0; i < n; i++) kids.push((3 + i * 3) + ' 0 R');
      obj(1, '<< /Type /Catalog /Pages 2 0 R >>');
      obj(2, '<< /Type /Pages /Kids [' + kids.join(' ') + '] /Count ' + n + ' >>');
      imgs.forEach(function (im, i) {
        var p = 3 + i * 3, x = p + 1, c = p + 2;
        var horizontal = im.ancho > im.alto;
        var W = horizontal ? 841.89 : 595.28, H = horizontal ? 595.28 : 841.89, m = 28;
        var e = Math.min((W - 2 * m) / im.ancho, (H - 2 * m) / im.alto);
        var w = im.ancho * e, h = im.alto * e;
        obj(p, '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ' + f(W) + ' ' + f(H) + '] /Resources << /XObject << /Im' + i + ' ' + x +
          ' 0 R >> >> /Contents ' + c + ' 0 R >>');
        offs[x] = largo;
        agregar(x + ' 0 obj\n<< /Type /XObject /Subtype /Image /Width ' + im.ancho + ' /Height ' + im.alto +
          ' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ' + bufs[i].byteLength + ' >>\nstream\n');
        agregar(bufs[i]);
        agregar('\nendstream\nendobj\n');
        var cont = 'q ' + f(w) + ' 0 0 ' + f(h) + ' ' + f((W - w) / 2) + ' ' + f((H - h) / 2) + ' cm /Im' + i + ' Do Q';
        obj(c, '<< /Length ' + cont.length + ' >>\nstream\n' + cont + '\nendstream');
      });
      var total = 3 + n * 3, xref = largo;
      var tabla = 'xref\n0 ' + total + '\n0000000000 65535 f \n';
      for (var k = 1; k < total; k++) tabla += ('0000000000' + offs[k]).slice(-10) + ' 00000 n \n';
      agregar(tabla + 'trailer\n<< /Size ' + total + ' /Root 1 0 R >>\nstartxref\n' + xref + '\n%%EOF\n');
      return new Blob(partes, { type: 'application/pdf' });
    });
  }

  // Convierte lo que eligió el aspirante en lo que se sube: los PDF pasan tal cual; las imágenes se convierten en PDF,
  // todas juntas en uno solo (unir) o una por archivo. Devuelve [{ nombre, tipo, blob, peso }].
  function empaquetar(lista, unir, nombreBase) {
    var pdfs = lista.filter(function (a) { return !a.imagen; });
    var imgs = lista.filter(function (a) { return a.imagen; });
    var salida = pdfs.map(function (a) { return Promise.resolve({ nombre: a.nombre, tipo: 'application/pdf', blob: a.blob, peso: a.peso }); });
    var grupos = !imgs.length ? [] : unir ? [imgs] : imgs.map(function (a) { return [a]; });
    grupos.forEach(function (g, i) {
      salida.push(pdfDeImagenes(g).then(function (blob) {
        if (blob.size > MAX_ARCHIVO) throw new Error('El PDF armado con las fotos supera los 10 MB: probá con menos páginas o fotos más livianas.');
        var nombre = (nombreBase || g[0].nombre.replace(/\.[a-z0-9]+$/i, '')) + (grupos.length > 1 ? ' ' + (i + 1) : '') + '.pdf';
        return { nombre: nombre, tipo: 'application/pdf', blob: blob, peso: blob.size };
      }));
    });
    return Promise.all(salida);
  }

  function URL_objeto(blob) { return window.URL.createObjectURL(blob); }

  function cargarImagen(file) {
    return new Promise(function (ok, mal) {
      var img = new Image();
      img.onload = function () { ok(img); };
      img.onerror = mal;
      img.src = URL_objeto(file);
    });
  }

  function tipoPorExt(ext) {
    return { pdf: 'application/pdf', jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', doc: 'application/msword',
      docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' }[ext] || 'application/octet-stream';
  }

  function base64(blob) {
    return new Promise(function (ok, mal) {
      var lector = new FileReader();
      lector.onload = function () { ok(String(lector.result).split(',')[1] || ''); };
      lector.onerror = mal;
      lector.readAsDataURL(blob);
    });
  }

  // Sube un archivo preparado. "avance" recibe la fracción estimada (0 a 1) mientras dura la subida: Apps Script no
  // admite la consulta previa que exigiría medir el progreso real, así que se estima con la velocidad de la conexión.
  function subir(token, campo, archivo, avance) {
    var inicio = Date.now();
    var kbps = (navigator.connection && navigator.connection.downlink ? navigator.connection.downlink * 1000 / 8 * 0.35 : 350);
    var esperado = Math.max(1.2, archivo.peso * 1.37 / 1024 / kbps + 1.2);
    var reloj = avance ? setInterval(function () {
      var t = (Date.now() - inicio) / 1000;
      avance(Math.min(0.94, 1 - Math.exp(-t / esperado * 1.6)));
    }, 120) : null;
    return base64(archivo.blob).then(function (b64) {
      return post({ accion: 'archivo', token: token, campo: campo, nombre: archivo.nombre, tipo: archivo.tipo, b64: b64 });
    }).then(function (r) {
      if (reloj) clearInterval(reloj);
      if (!r.ok) throw new Error(r.error === 'tamano' ? 'Un archivo supera los 10 MB.' : r.error === 'tipo' ? 'Un archivo tiene un formato no admitido.' : 'No se pudo subir ' + archivo.nombre + '.');
      if (avance) avance(1);
      return r;
    }, function (e) {
      if (reloj) clearInterval(reloj);
      throw e;
    });
  }

  function copiar(texto, boton) {
    var listo = function () {
      if (!boton) return;
      var antes = boton.innerHTML;
      boton.classList.add('copiado');
      boton.textContent = 'Copiado';
      setTimeout(function () { boton.classList.remove('copiado'); boton.innerHTML = antes; }, 1800);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(texto).then(listo, function () { copiarViejo(texto); listo(); });
    } else { copiarViejo(texto); listo(); }
  }

  function copiarViejo(texto) {
    var t = document.createElement('textarea');
    t.value = texto; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0';
    document.body.appendChild(t); t.select();
    try { document.execCommand('copy'); } catch (e) { /* sin portapapeles */ }
    document.body.removeChild(t);
  }

  /* --- Servidor simulado (modo de prueba) ---
     En la página personal, ?t=demo-recibida | demo-observada | demo-corregida | demo-admitido | demo-nivelacion |
     demo-comprobante | demo-confirmada | demo-no_admitido muestra cada etapa. */
  var pausa = function (ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); };
  var CUENTA = { titular: 'Universidad Nacional de Luján', cuenta: 'Cuenta corriente 3227770/64',
    banco: 'Banco de la Nación Argentina, sucursal 2300', cuit: '30-58676240-7', cbu: '0110032720003227770644' };

  function simulado(d) {
    if (d.accion === 'iniciar') {
      var hex = ''; while (hex.length < 40) hex += Math.random().toString(16).slice(2);
      return pausa(700).then(function () { return { ok: true, token: hex.slice(0, 40) }; });
    }
    if (d.accion === 'archivo') {
      return pausa(500 + Math.min(2500, (d.b64 || '').length / 2000)).then(function () { return { ok: true, nombre: d.nombre }; });
    }
    if (d.accion === 'enviar') {
      return pausa(900).then(function () { return { ok: true, numero: 'MCD27-0007', correo: 'tu correo' }; });
    }
    if (d.accion === 'correccion' || d.accion === 'comprobante' || d.accion === 'recuperar') return pausa(800).then(function () { return { ok: true }; });
    return Promise.resolve({ ok: false, error: 'accion' });
  }

  function simuladoGet(p) {
    if (p.accion === 'cupo') return pausa(300).then(function () { return { ok: true, cupo: 40, ocupadas: 9, completo: false, mostrar: true }; });
    var etapa = String(p.t || '').replace(/^demo-/, '');
    var base = { ok: true, numero: 'MCD27-0007', nombre: 'Ana', categoria: 'Graduado/a de la UNLu - beca del 25 %', cupo: 40 };
    var pago = { matricula: 300000, cuenta: CUENTA, nivelacion: '' };
    var casos = {
      recibida: {},
      observada: { observaciones: 'La imagen del título está cortada: falta el dorso con las legalizaciones. Subí el título completo, de frente y dorso, en un solo PDF o en dos imágenes.' },
      corregida: {},
      admitido: pago,
      nivelacion: Object.assign({}, pago, { nivelacion: 'Estadística y Probabilidad, Programación' }),
      comprobante: pago,
      confirmada: Object.assign({ vacante: 12 }, pago),
      no_admitido: { observaciones: 'El título presentado corresponde a una tecnicatura de pregrado; la Maestría requiere un título de grado universitario.' }
    };
    if (!casos[etapa]) return pausa(400).then(function () { return { ok: false, error: 'token' }; });
    return pausa(600).then(function () {
      return Object.assign(base, casos[etapa], { etapa: etapa === 'nivelacion' ? 'admitido' : etapa });
    });
  }

  return {
    demo: demo, conectado: !!URL_API || demo, MAX_ARCHIVO: MAX_ARCHIVO, CATEGORIAS: CATEGORIAS,
    post: post, get: get, preparar: preparar, empaquetar: empaquetar, pdfDeImagenes: pdfDeImagenes, subir: subir, copiar: copiar, pesos: pesos, peso: peso, esc: esc
  };
})();
