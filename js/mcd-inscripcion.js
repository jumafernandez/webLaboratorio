/* Formulario de inscripción por pasos de la Maestría en Ciencia de Datos
   (maestria-ciencia-datos/inscripcion-maestria-ciencia-datos/). Necesita mcd-inscripcion-api.js. */
(function () {
  'use strict';
  var M = window.MCDI;
  var form = document.getElementById('mcdiForm');
  if (!form || !M) return;

  var $ = function (sel, raiz) { return (raiz || document).querySelector(sel); };
  var $$ = function (sel, raiz) { return Array.prototype.slice.call((raiz || document).querySelectorAll(sel)); };
  var TOTAL = 4;
  var BORRADOR = 'mcd27-inscripcion-borrador';
  var IMAGEN = ['jpg', 'jpeg', 'png'];
  var DOCUMENTO = ['pdf', 'jpg', 'jpeg', 'png'];
  var actual = 1;
  var archivos = {};           // campo → [archivo preparado]
  var sesion = null;           // { token, subidos: {clave: true} } mientras dura un envío, para poder reintentar

  // paginas: se aceptan un PDF o hasta N fotos, que se unen en un solo PDF (una página por foto)
  // varios: se aceptan hasta N archivos independientes
  var DOCS = [
    { campo: 'foto', nombre: 'Foto 4x4', pista: 'Reciente, de frente y con fondo claro - JPG o PNG', icono: 'fa-user', tipos: IMAGEN, lado: 1200, foto: true, oblig: true },
    { campo: 'cv', nombre: 'Currículum vitae', pista: 'En PDF', icono: 'fa-file-lines', tipos: ['pdf'], oblig: true },
    { campo: 'titulo', nombre: 'Título de grado', pista: 'Frente y dorso - Si está en trámite, la constancia de egreso - PDF o fotos', icono: 'fa-graduation-cap', tipos: DOCUMENTO, paginas: 4, oblig: true },
    { campo: 'analitico', nombre: 'Certificado analítico', pista: 'Si lo tenés - PDF o una foto por página', icono: 'fa-list-check', tipos: DOCUMENTO, paginas: 10, oblig: false },
    { campo: 'doc_frente', nombre: 'Documento - frente', pista: 'PDF o foto legible, sin reflejos', icono: 'fa-id-card', tipos: DOCUMENTO, oblig: true },
    { campo: 'doc_dorso', nombre: 'Documento - dorso', pista: 'PDF o foto legible, sin reflejos', icono: 'fa-id-card', tipos: DOCUMENTO,
      oblig: function () { return valor('tipoDoc') === 'DNI'; }, visible: function () { return valor('tipoDoc') !== 'Pasaporte'; } },
    { campo: 'constancia_unlu', nombre: 'Constancia de cargo en la UNLu', pista: 'Recibo de haberes o certificación de servicios - PDF o fotos', icono: 'fa-building-columns',
      tipos: DOCUMENTO, paginas: 4, oblig: true, ancho: true, visible: function () { return valor('categoria') === 'unlu'; } },
    { campo: 'otros', nombre: 'Otros títulos o certificaciones', pista: 'Posgrados, cursos o certificaciones - hasta 5 archivos', icono: 'fa-award',
      tipos: DOCUMENTO, oblig: false, varios: 5, ancho: true }
  ];
  var NIVELES = ['Terciario', 'Universitario de pregrado', 'Universitario de grado', 'Especialización', 'Maestría', 'Doctorado'];
  var NIVELES_FAMILIA = ['Sin estudios', 'Primario incompleto', 'Primario completo', 'Secundario incompleto', 'Secundario completo',
    'Terciario o universitario incompleto', 'Terciario o universitario completo', 'Posgrado', 'No lo sé'];

  /* ============================== Valores y validación ============================== */

  function campo(nombre) { return form.elements[nombre]; }
  function valor(nombre) {
    var c = campo(nombre);
    if (!c) return '';
    if (c instanceof RadioNodeList || (c.length && c[0] && c[0].type === 'radio')) {
      var marcado = $$('input[name="' + nombre + '"]', form).filter(function (r) { return r.checked; })[0];
      return marcado ? marcado.value : '';
    }
    return String(c.value || '').trim();
  }

  var hoy = new Date();
  var anioActual = hoy.getFullYear();
  var maxNac = new Date(anioActual - 18, hoy.getMonth(), hoy.getDate()).toISOString().slice(0, 10);
  campo('nacimiento').max = maxNac;
  campo('nacimiento').min = (anioActual - 90) + '-01-01';

  var REGLAS = {
    nombre: function (v) { return v ? '' : 'Escribí tu nombre.'; },
    apellido: function (v) { return v ? '' : 'Escribí tu apellido.'; },
    documento: function (v) {
      if (!v) return 'Escribí el número de documento.';
      var limpio = v.replace(/[.\s-]/g, '');
      if (valor('tipoDoc') === 'DNI' && !/^\d{7,8}$/.test(limpio)) return 'El DNI tiene 7 u 8 números, sin puntos.';
      if (!/^[a-z0-9]{5,20}$/i.test(limpio)) return 'Revisá el número de documento.';
      return '';
    },
    cuil: function (v) {
      if (!v) return '';
      return /^\d{11}$/.test(v.replace(/\D/g, '')) && /^[\d\s-]+$/.test(v) ? '' : 'El CUIL tiene 11 números (por ejemplo, 20-12345678-3).';
    },
    nacimiento: function (v) {
      if (!v) return 'Indicá tu fecha de nacimiento.';
      if (!/^\d{4}-\d{2}-\d{2}$/.test(v) || v > maxNac || v < campo('nacimiento').min) return 'Revisá la fecha de nacimiento.';
      return '';
    },
    lugarNac: function (v) { return v.length >= 3 ? '' : 'Indicá ciudad, provincia y país de nacimiento.'; },
    nacionalidad: function (v) { return v ? '' : 'Indicá tu nacionalidad.'; },
    telefono: function (v) { return (v.replace(/\D/g, '').length >= 8) ? '' : 'Escribí un teléfono con código de área.'; },
    correo: function (v) {
      if (!v) return 'Escribí tu correo.';
      return /^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v) ? '' : 'Ese correo no parece válido.';
    },
    correo2: function (v) {
      if (!v) return 'Repetí el correo.';
      return v.toLowerCase() === valor('correo').toLowerCase() ? '' : 'Los dos correos no coinciden.';
    },
    pais: function (v) { return v ? '' : 'Indicá el país.'; },
    provincia: function (v) { return (v || !esArgentina()) ? '' : 'Indicá la provincia.'; },
    localidad: function (v) { return v ? '' : 'Indicá la localidad.'; },
    calle: function (v) { return v ? '' : 'Indicá la calle.'; },
    numero: function (v) { return v ? '' : 'Indicá el número (o «S/N»).'; },
    cp: function (v) { return /^[a-z0-9 -]{4,10}$/i.test(v) ? '' : 'Indicá el código postal.'; },
    trabaja: function (v) { return v ? '' : 'Elegí una opción.'; },
    horas: function (v) {
      if (valor('trabaja') !== 'Sí') return '';
      var n = Number(v);
      return (/^\d{1,2}$/.test(v) && n >= 1 && n <= 80) ? '' : 'Indicá las horas semanales (entre 1 y 80).';
    },
    claustro: function (v) { return (v || valor('categoria') !== 'unlu') ? '' : 'Elegí el claustro.'; },
    estadoCivil: function (v) { return v ? '' : 'Elegí el estado civil.'; },
    titulo: function (v) { return v.length >= 4 ? '' : 'Escribí el nombre completo del título.'; },
    universidad: function (v) { return v ? '' : 'Indicá la universidad.'; },
    egreso: function (v) {
      var n = Number(v);
      return (/^\d{4}$/.test(v) && n >= 1950 && n <= anioActual + 1) ? '' : 'Escribí el año con cuatro cifras.';
    },
    perfil: function (v) { return v ? '' : 'Elegí el perfil que más se parezca al tuyo.'; },
    categoria: function (v) { return v ? '' : 'Elegí la categoría de arancel.'; }
  };
  var POR_PASO = {
    1: ['nombre', 'apellido', 'documento', 'cuil', 'nacimiento', 'lugarNac', 'nacionalidad', 'telefono', 'correo', 'correo2',
      'calle', 'numero', 'cp', 'pais', 'provincia', 'localidad'],
    2: ['titulo', 'universidad', 'egreso', 'perfil', 'trabaja', 'horas', 'categoria', 'claustro', 'estadoCivil']
  };

  function esArgentina() { return /^argentina$/i.test(valor('pais')); }

  function contenedor(nombre) {
    if (nombre === 'categoria') return $('[data-grupo="categoria"]', form);
    var c = campo(nombre);
    return c && c.closest ? c.closest('.mcdi-campo') : null;
  }

  function mostrarError(nombre, mensaje) {
    var caja = contenedor(nombre);
    if (!caja) return;
    var err = $('.mcdi-error', caja);
    if (!err) {
      err = document.createElement('div');
      err.className = 'mcdi-error';
      err.id = 'err-' + nombre;
      err.setAttribute('aria-live', 'polite');
      caja.appendChild(err);
    }
    err.textContent = mensaje || '';
    caja.classList.toggle('invalido', !!mensaje);
    caja.classList.toggle('valido', !mensaje && !!valor(nombre));
    var input = nombre === 'categoria' ? null : campo(nombre);
    if (input) {
      input.setAttribute('aria-invalid', mensaje ? 'true' : 'false');
      if (mensaje) input.setAttribute('aria-describedby', err.id); else input.removeAttribute('aria-describedby');
    }
  }

  function validar(nombre) {
    var regla = REGLAS[nombre];
    if (!regla) return true;
    var mensaje = regla(valor(nombre));
    mostrarError(nombre, mensaje);
    return !mensaje;
  }

  function validarPaso(n) {
    var primero = null;
    if (POR_PASO[n]) {
      POR_PASO[n].forEach(function (nombre) {
        if (!validar(nombre) && !primero) primero = nombre;
      });
      if (primero) {
        var foco = primero === 'categoria' ? $('input[name="categoria"]', form) : campo(primero);
        foco.focus({ preventScroll: true });
        contenedor(primero).scrollIntoView({ behavior: 'smooth', block: 'center' });
        return false;
      }
      return true;
    }
    if (n === 3) {
      var faltan = docsVisibles().filter(function (d) { return esOblig(d) && !(archivos[d.campo] || []).length; });
      $$('.mcdi-doc', form).forEach(function (el) { el.classList.remove('invalido'); });
      faltan.forEach(function (d) {
        var el = $('.mcdi-doc[data-campo="' + d.campo + '"]', form);
        el.classList.add('invalido');
        var err = $('.mcdi-error', el);
        err.textContent = 'Falta este documento.';
        err.classList.add('visible');
      });
      if (faltan.length) {
        $('.mcdi-doc[data-campo="' + faltan[0].campo + '"]', form).scrollIntoView({ behavior: 'smooth', block: 'center' });
        aviso('error', 'Falta adjuntar: ' + faltan.map(function (d) { return d.nombre; }).join(', ') + '.', 'docs');
        return false;
      }
      quitarAviso('docs');
      return true;
    }
    if (n === 4) {
      var ok = true;
      ['declaracion', 'consentimiento', 'repositorio'].forEach(function (k) {
        var marcado = campo(k).checked;
        $('[data-check="' + k + '"]', form).classList.toggle('invalido', !marcado);
        if (!marcado) ok = false;
      });
      if (!ok) aviso('error', 'Para enviar la inscripción hay que aceptar las tres declaraciones.', 'checks');
      else quitarAviso('checks');
      return ok;
    }
    return true;
  }

  // Valida al salir de cada campo y, si ya mostraba un error, mientras se escribe
  form.addEventListener('focusout', function (e) {
    var n = e.target.name;
    if (REGLAS[n] && n !== 'categoria' && (e.target.value || contenedor(n).classList.contains('invalido'))) validar(n);
  });
  form.addEventListener('input', function (e) {
    var n = e.target.name;
    if (REGLAS[n] && contenedor(n) && contenedor(n).classList.contains('invalido')) validar(n);
    if (n === 'correo' && valor('correo2')) validar('correo2');
    if (n === 'pais') actualizarProvincia();
    if (n === 'nacionalidad') condicionales();
    if (n === 'motivacion') contar();
    if (n === 'declaracion' || n === 'consentimiento' || n === 'repositorio') $('[data-check="' + n + '"]', form).classList.remove('invalido');
    guardarBorrador();
  });
  form.addEventListener('change', function (e) {
    if (e.target.name === 'categoria') { validar('categoria'); condicionales(); renderDocs(); }
    if (e.target.name === 'trabaja') { condicionales(); validar('trabaja'); }
    if (e.target.name === 'tipoDoc') {
      campo('documento').setAttribute('inputmode', valor('tipoDoc') === 'DNI' ? 'numeric' : 'text');
      if (valor('documento')) validar('documento');
      renderDocs();
    }
    if (e.target.tagName === 'SELECT') guardarBorrador();
  });

  function actualizarProvincia() {
    var req = $('#mcdiProvReq');
    if (req) req.hidden = !esArgentina();
    var label = $('label[for="f-provincia"]');
    if (label && label.firstChild) label.firstChild.nodeValue = esArgentina() ? 'Provincia' : 'Provincia, estado o región';
  }

  function condicionales() {
    var si = {
      extranjero: !!valor('nacionalidad') && !/^argentin[ao]$/i.test(valor('nacionalidad')),
      trabaja: valor('trabaja') === 'Sí',
      unlu: valor('categoria') === 'unlu'
    };
    $$('[data-si]', form).forEach(function (el) {
      var visible = !!si[el.getAttribute('data-si')];
      el.hidden = !visible;
      if (!visible) $$('.mcdi-campo', el).concat(el.classList.contains('mcdi-campo') ? [el] : []).forEach(function (c) { c.classList.remove('invalido'); });
    });
  }

  function llenarNiveles() {
    var opciones = function (lista) {
      return '<option value="" selected>Elegir</option>' + lista.map(function (x) { return '<option>' + x + '</option>'; }).join('');
    };
    $$('[data-niveles]', form).forEach(function (s) { s.innerHTML = opciones(NIVELES); });
    $$('[data-niveles-familia]', form).forEach(function (s) { s.innerHTML = opciones(NIVELES_FAMILIA); });
  }

  function contar() {
    var c = $('#mcdiContador');
    if (c) c.textContent = valor('motivacion').length + ' / 1000';
  }

  /* ============================== Pasos ============================== */

  function irA(n, sinFoco) {
    actual = n;
    $$('.mcdi-paso', form).forEach(function (p) { p.classList.toggle('activo', Number(p.dataset.paso) === n); });
    $$('#mcdiPasos li').forEach(function (li) {
      var k = Number(li.dataset.paso);
      li.classList.toggle('activo', k === n);
      li.classList.toggle('hecho', k < n);
      if (k === n) li.setAttribute('aria-current', 'step'); else li.removeAttribute('aria-current');
    });
    $('#mcdiAtras').hidden = n === 1;
    $('#mcdiSiguiente').hidden = n === TOTAL;
    $('#mcdiEnviar').hidden = n !== TOTAL;
    if (n === 3) renderDocs();
    if (n === TOTAL) renderResumen();
    if (!sinFoco) {
      var tarjeta = $('#mcdiTarjeta');
      var arriba = tarjeta.getBoundingClientRect().top + window.pageYOffset - 90;
      if (Math.abs(window.pageYOffset - arriba) > 40) window.scrollTo({ top: arriba, behavior: 'smooth' });
      var titulo = $('.mcdi-paso.activo .mcdi-paso-titulo', form);
      if (titulo) setTimeout(function () { titulo.focus({ preventScroll: true }); }, 350);
    }
    guardarBorrador();
  }

  $('#mcdiSiguiente').addEventListener('click', function () {
    if (validarPaso(actual)) irA(actual + 1);
  });
  $('#mcdiAtras').addEventListener('click', function () { irA(actual - 1); });
  $('#mcdiPasos').addEventListener('click', function (e) {
    var li = e.target.closest('li.hecho');
    if (li) irA(Number(li.dataset.paso));
  });

  /* ============================== Documentación ============================== */

  function esOblig(d) { return typeof d.oblig === 'function' ? d.oblig() : d.oblig; }
  function esVisible(d) { return d.visible ? d.visible() : true; }
  function docsVisibles() { return DOCS.filter(esVisible); }

  function renderDocs() {
    var cont = $('#mcdiDocs');
    if (!cont.children.length) {
      DOCS.forEach(function (d) { cont.appendChild(crearDoc(d)); });
    }
    DOCS.forEach(function (d) {
      var el = $('.mcdi-doc[data-campo="' + d.campo + '"]', cont);
      el.hidden = !esVisible(d);
      var ins = $('.mcdi-insignia', el);
      var tiene = (archivos[d.campo] || []).length > 0;
      ins.className = 'mcdi-insignia' + (tiene ? ' ok' : esOblig(d) ? '' : ' opcional');
      ins.textContent = tiene ? 'Listo' : esOblig(d) ? 'Obligatorio' : 'Opcional';
      el.classList.toggle('listo', tiene);
    });
  }

  function crearDoc(d) {
    var el = document.createElement('div');
    el.className = 'mcdi-doc' + (d.ancho ? ' ancho' : '');
    el.dataset.campo = d.campo;
    var accept = d.tipos.map(function (t) { return '.' + t; }).join(',');
    el.innerHTML =
      '<div class="mcdi-doc-cab"><span class="mcdi-doc-icono"><i class="fas ' + d.icono + '"></i></span>' +
      '<div><div class="mcdi-doc-nombre">' + M.esc(d.nombre) + '</div><span class="mcdi-doc-pista">' + M.esc(d.pista) + '</span></div>' +
      '<span class="mcdi-insignia"></span></div>' +
      '<div class="mcdi-doc-cuerpo"><div class="mcdi-doc-lista"></div>' +
      '<label class="mcdi-zona"><input type="file" accept="' + accept + '"' + (d.varios || d.paginas ? ' multiple' : '') + ' aria-label="' + M.esc(d.nombre) + '">' +
      '<i class="fas fa-cloud-arrow-up"></i><span>Arrastrá el archivo acá o <u>elegilo</u></span></label>' +
      '<div class="mcdi-error"></div></div>';
    var zona = $('.mcdi-zona', el);
    var input = $('input', zona);
    input.addEventListener('change', function () { agregar(d, input.files); input.value = ''; });
    ['dragenter', 'dragover'].forEach(function (ev) {
      zona.addEventListener(ev, function (e) { e.preventDefault(); zona.classList.add('arrastrando'); });
    });
    ['dragleave', 'drop'].forEach(function (ev) {
      zona.addEventListener(ev, function (e) { e.preventDefault(); zona.classList.remove('arrastrando'); });
    });
    zona.addEventListener('drop', function (e) { if (e.dataTransfer && e.dataTransfer.files) agregar(d, e.dataTransfer.files); });
    return el;
  }

  function agregar(d, lista) {
    var el = $('.mcdi-doc[data-campo="' + d.campo + '"]', form);
    var err = $('.mcdi-error', el);
    var falla = function (msg) { err.textContent = msg; err.classList.add('visible'); };
    err.classList.remove('visible');
    el.classList.remove('invalido');
    var nuevos = Array.prototype.slice.call(lista || []);
    if (!nuevos.length) return;
    var previos = archivos[d.campo] || [];
    var esPdf = function (f) { return /\.pdf$/i.test(f.name || f.nombre || ''); };
    if (d.paginas) {
      var hayPdf = previos.some(function (a) { return !a.imagen; }) || nuevos.some(esPdf);
      if (hayPdf && (nuevos.length + previos.length > 1)) {
        return falla('Subí un solo PDF, o hasta ' + d.paginas + ' fotos (una por página), que se unen en un PDF.');
      }
      nuevos = nuevos.slice(0, Math.max(0, d.paginas - previos.length));
      if (!nuevos.length) return falla('Se pueden adjuntar hasta ' + d.paginas + ' fotos.');
    } else if (d.varios) {
      nuevos = nuevos.slice(0, Math.max(0, d.varios - previos.length));
      if (!nuevos.length) return falla('Se pueden adjuntar hasta ' + d.varios + ' archivos.');
    } else {
      nuevos = nuevos.slice(0, 1);
    }
    var espera = document.createElement('div');
    espera.className = 'mcdi-procesando';
    espera.textContent = 'Preparando el archivo…';
    $('.mcdi-doc-lista', el).appendChild(espera);
    Promise.all(nuevos.map(function (f) {
      return M.preparar(f, { tipos: d.tipos, lado: d.lado, foto: d.foto }).then(function (a) { return a; }, function (e) { return { error: e.message }; });
    })).then(function (preparados) {
      espera.remove();
      var errores = preparados.filter(function (a) { return a.error; });
      var buenos = preparados.filter(function (a) { return !a.error; });
      if (buenos.length) {
        archivos[d.campo] = (d.varios || d.paginas) ? previos.concat(buenos) : buenos;
        sesion = null;   // cambió la documentación: un envío nuevo empieza de cero
      }
      if (errores.length) falla(errores[0].error);
      pintarArchivos(d);
      renderDocs();
      if (buenos.length) quitarAviso('docs');
    });
  }

  function pintarArchivos(d) {
    var el = $('.mcdi-doc[data-campo="' + d.campo + '"]', form);
    var lista = $('.mcdi-doc-lista', el);
    lista.innerHTML = '';
    var propios = archivos[d.campo] || [];
    propios.forEach(function (a, i) {
      var fila = document.createElement('div');
      fila.className = 'mcdi-archivo';
      var ahorro = a.original > a.peso * 1.15 ? ' <span class="ahorro">- optimizado desde ' + M.peso(a.original) + '</span>' : '';
      fila.innerHTML = (a.vista ? '<img class="mcdi-miniatura" alt="" src="' + a.vista + '">' : '<span class="mcdi-miniatura">' + M.esc(a.ext.toUpperCase()) + '</span>') +
        '<div class="mcdi-archivo-dato"><div class="mcdi-archivo-nombre" title="' + M.esc(a.nombre) + '">' + M.esc(a.nombre) + '</div>' +
        '<div class="mcdi-archivo-peso">' + M.peso(a.peso) + ahorro + '</div></div>' +
        '<button type="button" class="mcdi-quitar" aria-label="Quitar ' + M.esc(a.nombre) + '"><i class="fas fa-xmark"></i></button>';
      $('.mcdi-quitar', fila).addEventListener('click', function () {
        archivos[d.campo].splice(i, 1);
        sesion = null;
        pintarArchivos(d);
        renderDocs();
      });
      lista.appendChild(fila);
    });
    var soloPdf = propios.some(function (a) { return !a.imagen; });
    var max = d.paginas ? (soloPdf ? 1 : d.paginas) : (d.varios || 1);
    $('.mcdi-zona', el).hidden = propios.length >= max;
    var zonaTexto = $('.mcdi-zona span', el);
    if (zonaTexto) zonaTexto.innerHTML = d.paginas && propios.length ? 'Agregar otra página (foto) o <u>elegirla</u>' : 'Arrastrá el archivo acá o <u>elegilo</u>';
    if (d.paginas && propios.length > 1) {
      var nota = document.createElement('div');
      nota.className = 'mcdi-ayuda';
      nota.innerHTML = '<i class="fas fa-file-pdf me-1"></i>Las ' + propios.length + ' fotos se unen en un PDF de ' + propios.length + ' páginas.';
      lista.appendChild(nota);
    } else if (propios.some(function (a) { return a.imagen; }) && !d.foto) {
      var n2 = document.createElement('div');
      n2.className = 'mcdi-ayuda';
      n2.innerHTML = '<i class="fas fa-file-pdf me-1"></i>Se convierte a PDF al enviar.';
      lista.appendChild(n2);
    }
  }

  // Evita que soltar un archivo fuera de una zona lo abra en la pestaña y se pierda lo cargado
  ['dragover', 'drop'].forEach(function (ev) {
    window.addEventListener(ev, function (e) { if (!e.target.closest || !e.target.closest('.mcdi-zona')) e.preventDefault(); });
  });

  /* ============================== Revisión ============================== */

  function fila(etiqueta, v) { return v ? '<dt>' + M.esc(etiqueta) + '</dt><dd>' + M.esc(v) + '</dd>' : ''; }
  function bloque(titulo, paso, contenido) {
    return '<div class="mcdi-bloque"><div class="mcdi-bloque-cab"><h4>' + titulo + '</h4>' +
      '<button type="button" class="mcdi-editar" data-ir="' + paso + '"><i class="fas fa-pen"></i> Editar</button></div>' + contenido + '</div>';
  }
  function fechaLarga(iso) {
    if (!iso) return '';
    var p = iso.split('-');
    return p[2] + '/' + p[1] + '/' + p[0];
  }

  function domicilio() {
    var d = valor('calle') + ' ' + valor('numero');
    if (valor('piso')) d += ', piso ' + valor('piso');
    if (valor('dpto')) d += ', dpto. ' + valor('dpto');
    if (valor('barrio')) d += ', barrio ' + valor('barrio');
    if (valor('cp')) d += ' - CP ' + valor('cp');
    return d.trim();
  }

  function otrosEstudios() {
    return [1, 2].map(function (i) {
      var t = valor('otro' + i + 'Titulo');
      if (!t) return '';
      return t + [valor('otro' + i + 'Nivel'), valor('otro' + i + 'Inst')].filter(Boolean).map(function (x) { return ' (' + x + ')'; }).join('');
    }).filter(Boolean);
  }

  function renderResumen() {
    var cat = M.CATEGORIAS[valor('categoria')] || {};
    var lugar = [valor('localidad'), valor('provincia'), valor('pais')].filter(Boolean).join(', ');
    var docs = docsVisibles().map(function (d) {
      var n = (archivos[d.campo] || []).length;
      if (!n && !esOblig(d)) return '';
      var detalle = n > 1 ? (d.paginas ? ' (' + n + ' páginas)' : ' (' + n + ')') : '';
      return '<span class="mcdi-chip' + (n ? '' : ' falta') + '"><i class="fas ' + (n ? 'fa-check' : 'fa-xmark') + '"></i>' + M.esc(d.nombre) + detalle + '</span>';
    }).join('');
    $('#mcdiResumen').innerHTML =
      bloque('Datos personales', 1, '<dl class="mcdi-dl">' +
        fila('Nombre', valor('nombre') + ' ' + valor('apellido')) +
        fila('Documento', valor('tipoDoc') + ' ' + valor('documento')) +
        fila('CUIL', valor('cuil')) +
        fila('Nacimiento', fechaLarga(valor('nacimiento')) + (valor('lugarNac') ? ' - ' + valor('lugarNac') : '')) +
        fila('Nacionalidad', valor('nacionalidad') + (valor('nacionalizado') ? ' - nacionalizado/a: ' + valor('nacionalizado') : '')) +
        fila('Correo', valor('correo')) +
        fila('Teléfono', valor('telefono')) +
        fila('Domicilio', domicilio()) +
        fila('Residencia', lugar) + '</dl>') +
      bloque('Formación y perfil', 2, '<dl class="mcdi-dl">' +
        fila('Título', valor('titulo')) +
        fila('Universidad', valor('universidad') + (valor('egreso') ? ' - ' + valor('egreso') : '')) +
        fila('Perfil', valor('perfil')) +
        fila('Otros estudios', otrosEstudios().join(' - ')) +
        fila('Trabaja', valor('trabaja') === 'Sí' ? 'Sí, ' + valor('horas') + ' h semanales' + (valor('trabajo') ? ' - ' + valor('trabajo') : '') : valor('trabaja')) +
        fila('Categoría', (cat.nombre || '') + (cat.beca ? ' - ' + cat.beca : '')) +
        fila('Claustro', valor('categoria') === 'unlu' ? valor('claustro') + (valor('resolucion') ? ' - ' + valor('resolucion') : '') : '') +
        fila('Matrícula', cat.matricula ? M.pesos(cat.matricula) : '') +
        fila('Estado civil', valor('estadoCivil')) +
        fila('Padre', [valor('padre'), valor('padreNivel')].filter(Boolean).join(' - ')) +
        fila('Madre', [valor('madre'), valor('madreNivel')].filter(Boolean).join(' - ')) + '</dl>') +
      bloque('Documentación', 3, '<div class="mcdi-chips">' + docs + '</div>');
  }

  $('#mcdiResumen').addEventListener('click', function (e) {
    var b = e.target.closest('[data-ir]');
    if (b) irA(Number(b.dataset.ir));
  });

  /* ============================== Borrador ============================== */

  var CAMPOS_BORRADOR = ['nombre', 'apellido', 'tipoDoc', 'documento', 'cuil', 'nacimiento', 'lugarNac', 'nacionalidad', 'nacionalizado', 'tramiteNac',
    'telefono', 'correo', 'correo2', 'calle', 'numero', 'piso', 'dpto', 'barrio', 'cp', 'pais', 'provincia', 'localidad',
    'titulo', 'universidad', 'egreso', 'perfil', 'trabaja', 'trabajo', 'horas', 'otro1Titulo', 'otro1Nivel', 'otro1Inst', 'otro2Titulo', 'otro2Nivel', 'otro2Inst',
    'categoria', 'claustro', 'resolucion', 'estadoCivil', 'padre', 'padreNivel', 'madre', 'madreNivel', 'motivacion', 'conocio'];
  var reloj = null;

  function guardarBorrador() {
    clearTimeout(reloj);
    reloj = setTimeout(function () {
      var datos = { paso: actual, guardado: Date.now() };
      CAMPOS_BORRADOR.forEach(function (k) { datos[k] = valor(k); });
      try {
        localStorage.setItem(BORRADOR, JSON.stringify(datos));
        var g = $('#mcdiGuardado');
        g.textContent = 'Borrador guardado en este dispositivo';
        g.classList.add('visible');
      } catch (e) { /* almacenamiento no disponible */ }
    }, 500);
  }

  function restaurarBorrador() {
    var datos;
    try { datos = JSON.parse(localStorage.getItem(BORRADOR) || 'null'); } catch (e) { datos = null; }
    if (!datos || Date.now() - (datos.guardado || 0) > 1000 * 60 * 60 * 24 * 60) return;
    var algo = CAMPOS_BORRADOR.some(function (k) { return datos[k] && k !== 'tipoDoc' && k !== 'pais' && k !== 'nacionalidad'; });
    if (!algo) return;
    CAMPOS_BORRADOR.forEach(function (k) {
      if (datos[k] == null) return;
      if (k === 'categoria') {
        var r = $('input[name="categoria"][value="' + datos[k] + '"]', form);
        if (r) r.checked = true;
      } else if (campo(k)) campo(k).value = datos[k];
    });
    actualizarProvincia();
    condicionales();
    contar();
    aviso('info', 'Recuperamos los datos que habías cargado en este dispositivo. Los archivos hay que volver a adjuntarlos. ' +
      '<button type="button" id="mcdiDeCero">Empezar de cero</button>', 'borrador', true);
    $('#mcdiDeCero').addEventListener('click', function () {
      try { localStorage.removeItem(BORRADOR); } catch (e) { /* nada */ }
      form.reset();
      $$('.mcdi-campo').forEach(function (c) { c.classList.remove('invalido', 'valido'); });
      quitarAviso('borrador');
      actualizarProvincia();
      condicionales();
      contar();
      irA(1, true);
      $('#mcdiGuardado').textContent = '';
    });
    var paso = Math.min(Math.max(1, Number(datos.paso) || 1), 3);
    if (paso > 1) irA(paso, true);
  }

  /* ============================== Avisos ============================== */

  function aviso(tipo, html, id, esHtml) {
    var cont = $('#mcdiAvisos');
    var el = id ? $('[data-aviso="' + id + '"]', cont) : null;
    if (!el) {
      el = document.createElement('div');
      if (id) el.dataset.aviso = id;
      cont.appendChild(el);
    }
    var iconos = { info: 'fa-circle-info', error: 'fa-triangle-exclamation', atencion: 'fa-clock', ok: 'fa-circle-check' };
    el.className = 'mcdi-aviso ' + tipo;
    el.setAttribute('role', tipo === 'error' ? 'alert' : 'status');
    el.innerHTML = '<i class="fas ' + (iconos[tipo] || 'fa-circle-info') + '"></i><div class="mcdi-aviso-texto">' + (esHtml ? html : M.esc(html)) + '</div>';
    return el;
  }
  function quitarAviso(id) {
    var el = $('[data-aviso="' + id + '"]', $('#mcdiAvisos'));
    if (el) el.remove();
  }

  /* ============================== Envío ============================== */

  var capa = $('#mcdiEnvio');
  var barra = $('#mcdiProgreso span');

  function etapa(nombre, estado) {
    var li = $('#mcdiEnvioPasos li[data-etapa="' + nombre + '"]');
    li.classList.remove('activo', 'hecho');
    if (estado) li.classList.add(estado);
  }
  function progreso(f) {
    var pct = Math.round(Math.max(0, Math.min(1, f)) * 100);
    barra.style.width = pct + '%';
    $('#mcdiProgreso').setAttribute('aria-valuenow', pct);
  }

  function datosParaEnviar() {
    var d = {};
    CAMPOS_BORRADOR.forEach(function (k) { if (k !== 'correo2') d[k] = valor(k); });
    d.documento = d.documento.replace(/[.\s-]/g, '');
    return d;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (actual !== TOTAL) { if (validarPaso(actual)) irA(actual + 1); return; }
    for (var n = 1; n <= TOTAL; n++) {
      if (!validarPaso(n)) { if (n !== actual) irA(n); return; }
    }
    if (valor('_honey')) { mostrarListo('MCD27-0000', valor('correo'), ''); return; }
    if (!M.conectado) {
      aviso('error', 'El formulario todavía no está conectado. Escribinos por WhatsApp o desde la página principal y te avisamos apenas se habilite.', 'conexion');
      return;
    }
    enviar();
  });

  function enviar() {
    capa.classList.add('visible');
    document.body.style.overflow = 'hidden';
    $('#mcdiEnvioError').innerHTML = '';
    $('#mcdiEnvioGiro').hidden = false;
    $('#mcdiEnvioTitulo').textContent = 'Enviando tu inscripción';
    $('#mcdiEnvioTexto').textContent = 'No cierres esta página. Puede tardar un minuto.';
    ['iniciar', 'archivos', 'enviar'].forEach(function (k) { etapa(k, ''); });

    var lista = [], total = 1;
    // El progreso se reparte: 6 % para iniciar, 86 % para los archivos según su peso y 8 % para registrar
    var hecho = 0.06;
    progreso(sesion ? hecho : 0.02);

    // Cada documento se convierte en lo que se sube: la foto tal cual; el resto, en PDF
    var cadena = Promise.all(docsVisibles().map(function (d) {
      var propios = archivos[d.campo] || [];
      if (!propios.length) return [];
      var listos = d.foto
        ? Promise.resolve(propios.map(function (a) { return { nombre: a.nombre, tipo: a.tipo, blob: a.blob, peso: a.peso }; }))
        : M.empaquetar(propios, !!d.paginas, d.campo);
      return listos.then(function (arr) {
        return arr.map(function (a, i) { return { clave: d.campo + '-' + i, campo: d.campo, archivo: a }; });
      });
    })).then(function (grupos) {
      lista = [].concat.apply([], grupos);
      total = lista.reduce(function (s, x) { return s + x.archivo.peso; }, 0) || 1;
    });
    if (!sesion) {
      etapa('iniciar', 'activo');
      cadena = cadena.then(function () { return M.post({ accion: 'iniciar', datos: datosParaEnviar() }); }).then(function (r) {
        if (!r.ok) throw { tipo: r.error, campo: r.campo };
        sesion = { token: r.token, subidos: {} };
      });
    }
    cadena = cadena.then(function () {
      etapa('iniciar', 'hecho');
      etapa('archivos', 'activo');
      progreso(hecho);
      var base = 0;
      return lista.reduce(function (p, x, i) {
        return p.then(function () {
          var parte = x.archivo.peso / total * 0.86;
          if (sesion.subidos[x.clave]) { base += parte; progreso(hecho + base); return; }
          $('#mcdiEnvioTexto').textContent = 'Subiendo ' + (i + 1) + ' de ' + lista.length + ': ' + nombreDoc(x.campo) + '…';
          return M.subir(sesion.token, x.campo, x.archivo, function (f) { progreso(hecho + base + parte * f); }).then(function () {
            sesion.subidos[x.clave] = true;
            base += parte;
          });
        });
      }, Promise.resolve());
    }).then(function () {
      etapa('archivos', 'hecho');
      etapa('enviar', 'activo');
      $('#mcdiEnvioTexto').textContent = 'Registrando la inscripción…';
      progreso(0.94);
      return M.post({ accion: 'enviar', token: sesion.token });
    }).then(function (r) {
      if (!r.ok) throw { tipo: r.error, campos: r.campos };
      etapa('enviar', 'hecho');
      progreso(1);
      var token = sesion.token;
      sesion = null;
      setTimeout(function () { mostrarListo(r.numero, valor('correo'), token); }, 450);
    }).catch(function (err) {
      falla(err || {});
    });
  }

  function nombreDoc(c) { var d = DOCS.filter(function (x) { return x.campo === c; })[0]; return d ? d.nombre : c; }

  function falla(err) {
    $('#mcdiEnvioGiro').hidden = true;
    $$('#mcdiEnvioPasos li.activo').forEach(function (li) { li.classList.remove('activo'); });
    var volver = function (paso) {
      capa.classList.remove('visible');
      document.body.style.overflow = '';
      if (paso) irA(paso);
    };
    if (err.tipo === 'datos') {
      volver(1);
      var nombre = err.campo;
      var paso = POR_PASO[2].indexOf(nombre) >= 0 ? 2 : 1;
      condicionales();
      irA(paso);
      mostrarError(nombre, 'Revisá este dato.');
      return;
    }
    if (err.tipo === 'faltan') {
      sesion = null;
      volver(3);
      aviso('error', 'Falta adjuntar: ' + (err.campos || []).map(nombreDoc).join(', ') + '.', 'docs');
      return;
    }
    $('#mcdiEnvioTitulo').textContent = 'No se pudo completar el envío';
    $('#mcdiEnvioTexto').textContent = err.message && /^(Un archivo|No se pudo subir)/.test(err.message)
      ? err.message : 'Puede ser un problema de conexión. Lo ya subido se conserva: el reintento sigue desde donde quedó.';
    $('#mcdiEnvioError').innerHTML = '<div class="d-flex gap-2 justify-content-center mt-4 flex-wrap">' +
      '<button type="button" class="mcdi-btn mcdi-btn-primario" id="mcdiReintentar"><i class="fas fa-rotate-right"></i>Reintentar</button>' +
      '<button type="button" class="mcdi-btn mcdi-btn-secundario" id="mcdiVolver">Volver al formulario</button></div>';
    $('#mcdiReintentar').addEventListener('click', enviar);
    $('#mcdiVolver').addEventListener('click', function () { volver(); });
  }

  function mostrarListo(numero, correo, token) {
    capa.classList.remove('visible');
    document.body.style.overflow = '';
    try { localStorage.removeItem(BORRADOR); } catch (e) { /* nada */ }
    var enlace = token ? '../mi-inscripcion/?t=' + encodeURIComponent(token) : '';
    if (M.demo && token) enlace = '../mi-inscripcion/?t=demo-recibida&demo';
    $('#mcdiContenido').innerHTML =
      '<div class="mcdi-listo" tabindex="-1" id="mcdiListo">' +
      '<div class="mcdi-sello"><svg viewBox="0 0 52 52" aria-hidden="true"><path d="M14 27 l8 8 l16 -18"/></svg></div>' +
      '<h3>¡Inscripción enviada!</h3>' +
      '<div class="mcdi-listo-numero">' + M.esc(numero) + '</div>' +
      '<p>Te mandamos un correo a <strong>' + M.esc(correo) + '</strong> con el número de inscripción y tu enlace personal. Si no lo ves en unos minutos, revisá la carpeta de correo no deseado.</p>' +
      '<ol class="mcdi-linea">' +
      paso_('hecho', '<i class="fas fa-check"></i>', 'Inscripción recibida', 'La documentación ya está en tu legajo.') +
      paso_('activo', '2', 'Evaluación de la Comisión Académica', 'Se reúne una vez por semana.') +
      paso_('', '3', 'Resultado por correo', 'Los viernes. Si falta algo, te lo pedimos por el enlace personal.') +
      paso_('', '4', 'Pago de la matrícula', 'Con la admisión te mandamos los datos de la cuenta.') +
      paso_('', '5', 'Vacante confirmada', 'Por orden de acreditación del pago, hasta completar las 40 vacantes.') +
      '</ol>' +
      (enlace ? '<div class="mt-4"><a class="mcdi-btn mcdi-btn-primario text-white" href="' + enlace + '"><i class="fas fa-route"></i>Ver el estado de mi inscripción</a></div>' : '') +
      '</div>';
    var listo = $('#mcdiListo');
    var arriba = $('#mcdiTarjeta').getBoundingClientRect().top + window.pageYOffset - 90;
    window.scrollTo({ top: arriba, behavior: 'smooth' });
    setTimeout(function () { listo.focus({ preventScroll: true }); }, 400);
    if (!M.demo && token && typeof window.fbq === 'function') window.fbq('track', 'SubmitApplication');
  }

  function paso_(clase, punto, titulo, texto) {
    return '<li class="' + clase + '"><span class="mcdi-linea-punto">' + punto + '</span><div class="mcdi-linea-texto"><strong>' +
      titulo + '</strong><span>' + texto + '</span></div></li>';
  }

  /* ============================== Inicio ============================== */

  if (M.demo) aviso('atencion', 'Modo de prueba: el formulario funciona completo pero no envía nada.', 'demo');
  llenarNiveles();
  actualizarProvincia();
  condicionales();
  contar();
  restaurarBorrador();
  M.get({ accion: 'cupo' }).then(function (r) {
    if (!r || !r.ok) return;
    var quedan = r.cupo - r.ocupadas;
    if (r.completo) {
      $('#mcdiContenido').innerHTML = '<div class="mcdi-listo"><h3>Se completaron las ' + r.cupo + ' vacantes</h3>' +
        '<p>La primera cohorte ya tiene todas sus vacantes confirmadas. Si querés que te avisemos de la próxima, escribinos desde la página principal.</p>' +
        '<div class="mt-3"><a class="mcdi-btn mcdi-btn-secundario" href="../#contact">Ir al contacto</a></div></div>';
      return;
    }
    if (r.mostrar) {
      var q = $('#mcdiQuedan');
      q.innerHTML = '<i class="fas fa-hourglass-half"></i><span>Quedan <strong>' + quedan + '</strong> de ' + r.cupo + ' vacantes</span>';
      q.hidden = false;
    }
  }, function () { /* sin conexión con la planilla: el formulario sigue disponible */ });
})();
