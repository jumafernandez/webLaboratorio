/* Página personal de seguimiento de la inscripción (maestria-ciencia-datos/mi-inscripcion/?t=CLAVE).
   Muestra la etapa, permite subir la documentación que pida la Comisión y, con la admisión, el comprobante de la
   matrícula y los datos para la factura. Necesita mcd-inscripcion-api.js. */
(function () {
  'use strict';
  var M = window.MCDI;
  var raiz = document.getElementById('mcdiMia');
  if (!raiz || !M) return;
  var $ = function (sel, r) { return (r || document).querySelector(sel); };
  var token = (location.search.match(/[?&]t=([^&]+)/) || ['', ''])[1];
  token = decodeURIComponent(token);
  var DOC = ['pdf', 'jpg', 'jpeg', 'png'];
  var datos = null;

  var ESTADOS = {
    recibida: ['En evaluación', ''],
    observada: ['Falta documentación', 'atencion'],
    corregida: ['Corrección recibida', ''],
    admitido: ['Admitido/a', 'ok'],
    comprobante: ['Pago en verificación', 'ok'],
    confirmada: ['Vacante confirmada', 'ok'],
    no_admitido: ['No admitida', 'cerrado']
  };

  if (!token) {
    mensaje('Para ver tu inscripción usá el enlace que te llegó por correo.', 'Si no lo encontrás, escribinos y te lo reenviamos.');
    return;
  }
  cargar();

  function cargar() {
    M.get({ accion: 'estado', t: token }).then(function (r) {
      if (!r || !r.ok) {
        mensaje('No encontramos una inscripción con este enlace.', 'Revisá que el enlace esté completo, tal como llegó en el correo. Si el problema sigue, respondé ese correo y te ayudamos.');
        return;
      }
      datos = r;
      pintar();
    }, function () {
      mensaje('No pudimos consultar tu inscripción.', 'Puede ser un problema de conexión. Probá de nuevo en unos minutos.', true);
    });
  }

  function mensaje(titulo, texto, reintentar) {
    raiz.innerHTML = '<div class="mcdi-panel text-center"><h3>' + M.esc(titulo) + '</h3><p class="mb-0">' + M.esc(texto) + '</p>' +
      (reintentar ? '<button type="button" class="mcdi-btn mcdi-btn-primario mt-3" id="mcdiOtraVez"><i class="fas fa-rotate-right"></i>Reintentar</button>' : '') +
      '</div>';
    if (reintentar) $('#mcdiOtraVez').addEventListener('click', function () {
      raiz.innerHTML = '<div class="mcdi-cargando"><div class="mcdi-giro"></div>Buscando tu inscripción…</div>';
      cargar();
    });
  }

  /* ============================== Vista ============================== */

  function pintar() {
    var e = datos.etapa;
    var est = ESTADOS[e] || ESTADOS.recibida;
    raiz.innerHTML =
      (M.demo ? '<div class="mcdi-aviso atencion mb-4"><i class="fas fa-clock"></i><div class="mcdi-aviso-texto">Modo de prueba: datos de ejemplo.</div></div>' : '') +
      '<div class="mcdi-mia-cab"><div><h2>Hola, ' + M.esc(datos.nombre) + '</h2>' +
      '<div class="mcdi-mia-num">Inscripción <strong>' + M.esc(datos.numero) + '</strong> · Primera cohorte 2027</div></div>' +
      '<span class="mcdi-estado ' + est[1] + '">' + est[0] + '</span></div>' +
      '<div class="mcdi-mia-grilla"><div class="mcdi-panel">' + linea(e) + '</div><div id="mcdiDetalle">' + detalle(e) + '</div></div>';
    conectar(e);
  }

  function linea(e) {
    var orden = ['recibida', 'evaluacion', 'resultado', 'pago', 'vacante'];
    var estado = {};
    estado.recibida = 'hecho';
    if (e === 'recibida' || e === 'corregida') { estado.evaluacion = 'activo'; }
    else if (e === 'observada') { estado.evaluacion = 'atencion'; }
    else if (e === 'no_admitido') { estado.evaluacion = 'hecho'; estado.resultado = 'cerrado'; }
    else {
      estado.evaluacion = 'hecho'; estado.resultado = 'hecho';
      estado.pago = e === 'confirmada' ? 'hecho' : 'activo';
      if (e === 'confirmada') estado.vacante = 'hecho';
    }
    var textos = {
      recibida: ['Inscripción recibida', 'Tu legajo está completo en nuestro sistema.'],
      evaluacion: ['Evaluación de la Comisión', e === 'observada' ? 'Te pedimos que completes la documentación.' : 'Se reúne una vez por semana.'],
      resultado: ['Resultado', e === 'no_admitido' ? 'Comunicado por correo.' : 'Se comunica por correo los viernes.'],
      pago: ['Pago de la matrícula', e === 'comprobante' ? 'Comprobante recibido: se está verificando.' : 'Con la admisión llegan los datos de la cuenta.'],
      vacante: ['Vacante confirmada', 'Al acreditarse el pago.']
    };
    return '<ol class="mcdi-linea">' + orden.map(function (k, i) {
      var c = estado[k] || '';
      var punto = c === 'hecho' ? '<i class="fas fa-check"></i>' : c === 'atencion' ? '!' : c === 'cerrado' ? '<i class="fas fa-xmark"></i>' : String(i + 1);
      return '<li class="' + c + '"><span class="mcdi-linea-punto">' + punto + '</span><div class="mcdi-linea-texto"><strong>' +
        textos[k][0] + '</strong><span>' + textos[k][1] + '</span></div></li>';
    }).join('') + '</ol>';
  }

  function detalle(e) {
    if (e === 'recibida') {
      return panel('Tu inscripción está en evaluación',
        '<p>La Comisión Académica evalúa las inscripciones una vez por semana y el resultado se comunica por correo los viernes.</p>' +
        '<p class="mb-0">Mientras tanto no hace falta hacer nada. Si la Comisión necesita algo más, te lo va a pedir por correo y vas a poder subirlo desde esta página.</p>');
    }
    if (e === 'corregida') {
      return panel('Recibimos tu corrección',
        '<p class="mb-0">La documentación que subiste se revisa en la próxima reunión de la Comisión Académica. El resultado te llega por correo un viernes.</p>');
    }
    if (e === 'observada') {
      return panel('La Comisión necesita que completes la documentación',
        '<div class="mcdi-cita">' + M.esc(datos.observaciones || '') + '</div>' +
        '<form id="mcdiCorreccion" novalidate>' +
        zona('correccion', 'Documentación', 'PDF o fotos · las fotos se unen en un PDF · hasta 6 archivos') +
        '<div class="mcdi-campo mt-3"><label for="f-mensaje">Comentario para la Comisión<span class="mcdi-opc">opcional</span></label>' +
        '<textarea id="f-mensaje" class="form-control" maxlength="500" rows="3"></textarea></div>' +
        '<div id="mcdiFormAviso"></div>' +
        '<div class="mt-3 text-end"><button type="submit" class="mcdi-btn mcdi-btn-primario"><i class="fas fa-paper-plane"></i>Enviar la documentación</button></div>' +
        '</form>');
    }
    if (e === 'admitido') {
      return panel('¡Felicitaciones! Fuiste admitido/a',
        '<p>La Comisión Académica aprobó tu admisión a la primera cohorte 2027. Para confirmar tu vacante, aboná la matrícula: las vacantes se confirman por orden de acreditación del pago, hasta completar las ' + datos.cupo + '.</p>' +
        nivelacion() + pago() +
        '<form id="mcdiComprobante" novalidate>' +
        '<div class="mcdi-subtitulo">Comprobante y datos para la factura</div>' +
        zona('comprobante', 'Comprobante de la transferencia', 'PDF o captura legible · se guarda en PDF') +
        '<div class="row g-3 mt-1">' +
        '<div class="col-sm-6 mcdi-campo"><label for="f-cuit">CUIL o CUIT<span class="mcdi-req">*</span></label>' +
        '<input id="f-cuit" class="form-control" inputmode="numeric" maxlength="13" placeholder="20-12345678-3"></div>' +
        '<div class="col-sm-6 mcdi-campo"><label for="f-iva">Condición frente al IVA<span class="mcdi-req">*</span></label>' +
        '<select id="f-iva" class="form-select"><option value="" selected disabled>Elegir</option><option>Consumidor final</option>' +
        '<option>Monotributista</option><option>Responsable inscripto</option><option>Exento</option></select></div>' +
        '<div class="col-12 mcdi-campo"><label for="f-domicilio">Domicilio fiscal<span class="mcdi-req">*</span></label>' +
        '<input id="f-domicilio" class="form-control" maxlength="200" placeholder="Calle, número, localidad y provincia"></div>' +
        '</div>' +
        '<div id="mcdiFormAviso"></div>' +
        '<div class="mt-3 text-end"><button type="submit" class="mcdi-btn mcdi-btn-primario mcdi-btn-enviar"><i class="fas fa-paper-plane"></i>Enviar el comprobante</button></div>' +
        '</form>' +
        '<p class="mcdi-ayuda mt-3 mb-0">La matrícula equivale a una cuota y no es reembolsable, salvo que la cohorte no abra.</p>');
    }
    if (e === 'comprobante') {
      return panel('Recibimos tu comprobante',
        '<p>Lo enviamos a Aranceles de Posgrado de la UNLu con tus datos para la factura. Cuando se acredite el pago te confirmamos la vacante por correo. No hace falta que hagas nada más.</p>' +
        nivelacion() + '<details class="mt-2"><summary>Ver los datos del pago</summary><div class="mt-3">' + pago() + '</div></details>');
    }
    if (e === 'confirmada') {
      return panel('', '<div class="mcdi-celebra">' +
        '<div class="mcdi-sello"><svg viewBox="0 0 52 52" aria-hidden="true"><path d="M14 27 l8 8 l16 -18"/></svg></div>' +
        '<h3>Tu vacante está confirmada</h3>' +
        '<div class="mcdi-vacante">' + M.esc(datos.vacante) + ' <small>de ' + datos.cupo + '</small></div>' +
        '<p class="mt-3">Ya sos parte de la primera cohorte 2027 de la Maestría en Ciencia de Datos.</p></div>' +
        nivelacion() +
        '<div class="mcdi-subtitulo">Próximos pasos</div><ul class="mb-0">' +
        (datos.nivelacion ? '<li>Abril de 2027: cursos de nivelación.</li>' : '') +
        '<li>Mayo de 2027: comienzo de la cursada. Antes te escribimos con el calendario y el acceso al aula virtual.</li>' +
        '<li>La factura de la matrícula la emite la Universidad una vez registrado el pago.</li></ul>');
    }
    if (e === 'no_admitido') {
      return panel('Resultado de la evaluación',
        '<p>La Comisión Académica evaluó tu inscripción y, en esta oportunidad, no fue admitida.</p>' +
        (datos.observaciones ? '<div class="mcdi-cita">' + M.esc(datos.observaciones) + '</div>' : '') +
        '<p class="mb-0">Te agradecemos el interés. Si tenés alguna consulta, respondé el correo que te enviamos.</p>');
    }
    return panel('Tu inscripción', '<p class="mb-0">Estado: ' + M.esc(e) + '.</p>');
  }

  function panel(titulo, html) {
    return '<div class="mcdi-panel">' + (titulo ? '<h3>' + titulo + '</h3>' : '') + html + '</div>';
  }

  function nivelacion() {
    if (!datos.nivelacion) return '';
    return '<div class="mcdi-aviso info mb-3"><i class="fas fa-book-open"></i><div class="mcdi-aviso-texto">' +
      'La Comisión te asignó <strong>cursos de nivelación</strong>, que se dictan en abril de 2027 y son condición para iniciar la cursada: <strong>' +
      M.esc(datos.nivelacion) + '</strong>.</div></div>';
  }

  function pago() {
    var c = datos.cuenta || {};
    var fila = function (etq, valor, copiable) {
      return '<div class="mcdi-cuenta-fila"><dt>' + etq + '</dt><dd>' + M.esc(valor) + '</dd>' +
        (copiable ? '<button type="button" class="mcdi-copiar" data-copiar="' + M.esc(copiable) + '"><i class="far fa-copy"></i> Copiar</button>' : '') + '</div>';
    };
    return '<div class="mcdi-importe"><strong>' + M.pesos(datos.matricula) + '</strong><span>' + M.esc(datos.categoria || '') + '</span>' +
      '<button type="button" class="mcdi-copiar" data-copiar="' + datos.matricula + '"><i class="far fa-copy"></i> Copiar importe</button></div>' +
      '<dl class="mcdi-cuenta">' +
      fila('CBU', c.cbu, c.cbu) + fila('CUIT', c.cuit, c.cuit) + fila('Titular', c.titular) +
      fila('Cuenta', c.cuenta) + fila('Banco', c.banco) + '</dl>';
  }

  /* ============================== Formularios ============================== */

  function zona(campo, nombre, pista) {
    return '<div class="mcdi-doc ancho" data-campo="' + campo + '"><div class="mcdi-doc-cab"><span class="mcdi-doc-icono"><i class="fas fa-paperclip"></i></span>' +
      '<div><div class="mcdi-doc-nombre">' + nombre + '</div><span class="mcdi-doc-pista">' + pista + '</span></div>' +
      '<span class="mcdi-insignia">Obligatorio</span></div><div class="mcdi-doc-lista"></div>' +
      '<label class="mcdi-zona"><input type="file" multiple accept=".pdf,.jpg,.jpeg,.png" aria-label="' + nombre + '">' +
      '<i class="fas fa-cloud-arrow-up"></i><span>Arrastrá los archivos acá o <u>elegilos</u></span></label><div class="mcdi-error"></div></div>';
  }

  function conectar(e) {
    raiz.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-copiar]');
      if (b) M.copiar(b.getAttribute('data-copiar'), b);
    });
    if (e === 'observada') conectarForm('mcdiCorreccion', 'correccion', 6, DOC, function () {
      return { accion: 'correccion', token: token, mensaje: $('#f-mensaje').value.trim() };
    }, function () { return ''; }, 'corregida');
    if (e === 'admitido') conectarForm('mcdiComprobante', 'comprobante', 3, DOC, function () {
      return { accion: 'comprobante', token: token, factura: { cuit: $('#f-cuit').value, iva: $('#f-iva').value, domicilio: $('#f-domicilio').value.trim() } };
    }, function () {
      var errores = [];
      var cuit = $('#f-cuit').value.replace(/\D/g, '');
      marcar('f-cuit', cuit.length === 11 ? '' : 'El CUIL o CUIT tiene 11 números.');
      marcar('f-iva', $('#f-iva').value ? '' : 'Elegí la condición frente al IVA.');
      marcar('f-domicilio', $('#f-domicilio').value.trim().length >= 6 ? '' : 'Escribí el domicilio fiscal.');
      ['f-cuit', 'f-iva', 'f-domicilio'].forEach(function (id) { if ($('#' + id).closest('.mcdi-campo').classList.contains('invalido')) errores.push(id); });
      return errores.length ? 'Revisá los datos para la factura.' : '';
    }, 'comprobante');
  }

  function marcar(id, msg) {
    var caja = $('#' + id).closest('.mcdi-campo');
    var err = $('.mcdi-error', caja);
    if (!err) { err = document.createElement('div'); err.className = 'mcdi-error'; caja.appendChild(err); }
    err.textContent = msg;
    caja.classList.toggle('invalido', !!msg);
  }

  function conectarForm(idForm, campo, max, tipos, cuerpo, validarExtra, siguiente) {
    var form = $('#' + idForm);
    var doc = $('.mcdi-doc', form);
    var lista = [];
    var subidos = {};
    var zonaEl = $('.mcdi-zona', doc);
    var input = $('input', zonaEl);
    var err = $('.mcdi-error', doc);

    function pintar() {
      var cont = $('.mcdi-doc-lista', doc);
      cont.innerHTML = '';
      lista.forEach(function (a, i) {
        var f = document.createElement('div');
        f.className = 'mcdi-archivo';
        f.innerHTML = (a.vista ? '<img class="mcdi-miniatura" alt="" src="' + a.vista + '">' : '<span class="mcdi-miniatura">' + M.esc(a.ext.toUpperCase()) + '</span>') +
          '<div class="mcdi-archivo-dato"><div class="mcdi-archivo-nombre">' + M.esc(a.nombre) + '</div><div class="mcdi-archivo-peso">' + M.peso(a.peso) + '</div></div>' +
          '<button type="button" class="mcdi-quitar" aria-label="Quitar ' + M.esc(a.nombre) + '"><i class="fas fa-xmark"></i></button>';
        $('.mcdi-quitar', f).addEventListener('click', function () { lista.splice(i, 1); subidos = {}; pintar(); });
        cont.appendChild(f);
      });
      var ins = $('.mcdi-insignia', doc);
      ins.className = 'mcdi-insignia' + (lista.length ? ' ok' : '');
      ins.textContent = lista.length ? 'Listo' : 'Obligatorio';
      doc.classList.toggle('listo', lista.length > 0);
      zonaEl.hidden = lista.length >= max;
    }

    function agregar(files) {
      err.classList.remove('visible');
      doc.classList.remove('invalido');
      var nuevos = Array.prototype.slice.call(files || []).slice(0, max - lista.length);
      Promise.all(nuevos.map(function (f) {
        return M.preparar(f, { tipos: tipos }).then(function (a) { return a; }, function (x) { return { error: x.message }; });
      })).then(function (r) {
        r.forEach(function (a) { if (!a.error) lista.push(a); });
        var malo = r.filter(function (a) { return a.error; })[0];
        if (malo) { err.textContent = malo.error; err.classList.add('visible'); }
        subidos = {};
        pintar();
      });
    }

    input.addEventListener('change', function () { agregar(input.files); input.value = ''; });
    ['dragenter', 'dragover'].forEach(function (ev) { zonaEl.addEventListener(ev, function (x) { x.preventDefault(); zonaEl.classList.add('arrastrando'); }); });
    ['dragleave', 'drop'].forEach(function (ev) { zonaEl.addEventListener(ev, function (x) { x.preventDefault(); zonaEl.classList.remove('arrastrando'); }); });
    zonaEl.addEventListener('drop', function (x) { if (x.dataTransfer) agregar(x.dataTransfer.files); });

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var avisoEl = $('#mcdiFormAviso', form);
      avisoEl.innerHTML = '';
      var problema = '';
      if (!lista.length) {
        doc.classList.add('invalido');
        err.textContent = 'Adjuntá al menos un archivo.';
        err.classList.add('visible');
        problema = 'Falta adjuntar el archivo.';
      }
      var extra = validarExtra();
      if (problema || extra) {
        avisoEl.innerHTML = '<div class="mcdi-aviso error"><i class="fas fa-triangle-exclamation"></i><div class="mcdi-aviso-texto">' + M.esc(problema || extra) + '</div></div>';
        return;
      }
      var boton = $('button[type="submit"]', form);
      var original = boton.innerHTML;
      boton.disabled = true;
      boton.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Preparando…';
      M.empaquetar(lista, true, campo).then(function (paquetes) {
        return paquetes.reduce(function (cadena, a, i) {
          return cadena.then(function () {
            if (subidos[i]) return;
            boton.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Subiendo ' + (i + 1) + ' de ' + paquetes.length + '…';
            return M.subir(token, campo, a).then(function () { subidos[i] = true; });
          });
        }, Promise.resolve());
      }).then(function () {
        boton.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Enviando…';
        return M.post(cuerpo());
      }).then(function (r) {
        if (!r.ok) throw new Error(r.error === 'factura' ? 'Revisá los datos para la factura.' : r.error === 'etapa' ? 'Esta inscripción ya cambió de etapa: recargá la página.' : 'No se pudo enviar.');
        datos.etapa = siguiente;
        pintar_();
        window.scrollTo({ top: raiz.getBoundingClientRect().top + window.pageYOffset - 100, behavior: 'smooth' });
      }).catch(function (x) {
        boton.disabled = false;
        boton.innerHTML = original;
        avisoEl.innerHTML = '<div class="mcdi-aviso error"><i class="fas fa-triangle-exclamation"></i><div class="mcdi-aviso-texto">' +
          M.esc(x && x.message && !/^http|Failed|NetworkError|Load failed/.test(x.message) ? x.message : 'No se pudo enviar: puede ser un problema de conexión. Lo ya subido se conserva; probá de nuevo.') + '</div></div>';
      });
    });
  }

  function pintar_() { pintar(); }
})();
