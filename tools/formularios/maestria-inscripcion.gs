/* Inscripción a la Maestría en Ciencia de Datos, primera cohorte 2027
   (https://licdia.unlu.edu.ar/maestria-ciencia-datos/inscripcion-maestria-ciencia-datos/).

   Aplicación web de Apps Script ligada a la planilla «Inscripciones · MCD Cohorte 2027», en la cuenta
   licdia.unlu@gmail.com. La carpeta raíz de la cohorte es la carpeta donde está la planilla.

   Circuito:
   1. El aspirante completa el formulario (datos y documentación digital). El script crea su carpeta dentro de la
      carpeta raíz, agrega una fila a la planilla y le manda el acuse con su número de inscripción y su enlace personal.
   2. La Comisión Académica evalúa las inscripciones una vez por semana. En la planilla se completan «Documentación»,
      «Observaciones para el aspirante», «Dictamen» y «Nivelación».
   3. El viernes, el menú «Inscripciones» → «Comunicar resultados» manda a cada aspirante el correo que corresponde:
      documentación observada, admisión con los datos para pagar la matrícula, o no admisión.
   4. El aspirante sube el comprobante y los datos de facturación desde su enlace personal; queda en su carpeta.
   5. Con el pago verificado se marca «Matrícula: Acreditada» y el menú «Confirmar vacantes» asigna el número de
      vacante (de 1 a CUPO) y manda la confirmación.

   Instalación: ver tools/formularios/README.md. */

const COHORTE = '2027';
const PREFIJO = 'MCD27';
const CUPO = 40;
// A partir de esta cantidad de inscripciones, el formulario muestra «Quedan N de 40 vacantes». Las vacantes se
// descuentan con las confirmadas (matrícula acreditada), no con las inscripciones.
const MOSTRAR_VACANTES_DESDE = 15;
const AVISOS = 'licdia.unlu@gmail.com';        // recibe el aviso de cada inscripción, corrección y comprobante
const RESPONDER_A = 'licdia.unlu@gmail.com';   // a dónde van las respuestas de los aspirantes
const REMITENTE = 'Maestría en Ciencia de Datos · UNLu';
const SITIO = 'https://licdia.unlu.edu.ar/maestria-ciencia-datos/';
const ENLACE_PERSONAL = SITIO + 'mi-inscripcion/?t=';
// Cada comprobante de matrícula se reenvía a Aranceles de Posgrado con los datos para la factura (sale desde esta
// cuenta, así que queda registrado en «Enviados»). Vacío: el comprobante solo queda en la carpeta del aspirante.
const REENVIAR_COMPROBANTES_A = 'arancelesposgrado@unlu.edu.ar';
const MAX_ARCHIVO = 10 * 1024 * 1024;
// Arma la «Solicitud del aspirante» de la Dirección de Posgrado con los datos del formulario y la guarda en la carpeta
// del aspirante (y se la adjunta en el acuse). En false, no se genera.
const GENERAR_SOLICITUD = true;
const ZONA = 'America/Argentina/Buenos_Aires';
const NOMBRE_HOJA = 'Inscripciones';
const CARPETA_EN_CARGA = '_En carga (inscripciones sin terminar)';

const CATEGORIAS = {
  general: { nombre: 'Arancel general', matricula: 400000 },
  graduado: { nombre: 'Graduado/a de la UNLu · beca del 25 %', matricula: 300000 },
  unlu: { nombre: 'Docente o nodocente de la UNLu · beca del 50 %', matricula: 200000 }
};
const CUENTA = {
  titular: 'Universidad Nacional de Luján',
  cuenta: 'Cuenta corriente 3227770/64',
  banco: 'Banco de la Nación Argentina, sucursal 2300',
  cuit: '30-58676240-7',
  cbu: '0110032720003227770644'
};

const IMAGEN = ['jpg', 'jpeg', 'png'];
const DOC = ['pdf'];   // el formulario convierte en PDF las fotos de documentos antes de subirlas
// Documentos que se suben con el formulario (fase "inscripcion") y desde el enlace personal (fase "enlace")
const DOCUMENTOS = {
  foto: { orden: '01', etiqueta: 'Foto 4x4', tipos: IMAGEN, fase: 'inscripcion' },
  cv: { orden: '02', etiqueta: 'Currículum vitae', tipos: DOC, fase: 'inscripcion' },
  titulo: { orden: '03', etiqueta: 'Título de grado', tipos: DOC, fase: 'inscripcion' },
  doc_frente: { orden: '04', etiqueta: 'Documento (frente)', tipos: DOC, fase: 'inscripcion' },
  doc_dorso: { orden: '05', etiqueta: 'Documento (dorso)', tipos: DOC, fase: 'inscripcion' },
  analitico: { orden: '06', etiqueta: 'Certificado analítico', tipos: DOC, fase: 'inscripcion' },
  constancia_unlu: { orden: '07', etiqueta: 'Constancia de cargo en la UNLu', tipos: DOC, fase: 'inscripcion' },
  otros: { orden: '08', etiqueta: 'Otros títulos o certificaciones', tipos: DOC, fase: 'inscripcion', varios: true },
  correccion: { orden: '10', etiqueta: 'Documentación corregida', tipos: DOC, fase: 'enlace', varios: true },
  comprobante: { orden: '20', etiqueta: 'Comprobante de matrícula', tipos: DOC, fase: 'enlace', varios: true }
};

const PERFILES = ['Desarrollador / Ingeniero IT', 'Data / Ciberseguridad', 'Finanzas / Economía',
  'Abogado / Contador / Administrador', 'Funcionario público', 'Empresario / Consultor / Emprendedor',
  'Marketing / Comunicación', 'Docente / Investigador', 'Estudiante avanzado', 'Otro'];

// Columnas de la planilla: [encabezado, clave, grupo]. El orden es el de la planilla.
const COLUMNAS = [
  ['N.º', 'numero', 'datos'], ['Fecha', 'fecha', 'datos'], ['Apellido', 'apellido', 'datos'], ['Nombre', 'nombre', 'datos'],
  ['Documento', 'documentoTxt', 'datos'], ['CUIL', 'cuilInscripcion', 'datos'], ['Correo', 'correo', 'datos'],
  ['Teléfono', 'telefono', 'datos'], ['Nacimiento', 'nacimiento', 'datos'], ['Lugar de nacimiento', 'lugarNac', 'datos'],
  ['Nacionalidad', 'nacionalidad', 'datos'], ['Domicilio', 'domicilio', 'datos'], ['C.P.', 'cp', 'datos'], ['Localidad', 'localidad', 'datos'], ['Provincia', 'provincia', 'datos'], ['País', 'pais', 'datos'],
  ['Título de grado', 'titulo', 'datos'], ['Universidad', 'universidad', 'datos'], ['Egreso', 'egreso', 'datos'],
  ['Perfil', 'perfil', 'datos'], ['Trabajo actual', 'trabajoTxt', 'datos'], ['Categoría', 'categoriaTxt', 'datos'], ['Claustro UNLu', 'claustroTxt', 'datos'],
  ['Motivación', 'motivacion', 'datos'], ['Cómo conoció la maestría', 'conocio', 'datos'], ['Carpeta', 'carpeta', 'datos'],
  ['Documentación', 'documentacion', 'revision'], ['Observaciones para el aspirante', 'observaciones', 'revision'],
  ['Dictamen', 'dictamen', 'revision'], ['Nivelación', 'nivelacion', 'revision'], ['Resultado comunicado', 'comunicado', 'revision'],
  ['Comprobante', 'comprobante', 'matricula'], ['CUIL/CUIT para la factura', 'facturaCuit', 'matricula'],
  ['Condición frente al IVA', 'facturaIva', 'matricula'], ['Domicilio fiscal', 'facturaDomicilio', 'matricula'],
  ['Matrícula', 'matricula', 'matricula'], ['Vacante', 'vacante', 'matricula'], ['Confirmación enviada', 'confirmacion', 'matricula'],
  ['Notas internas', 'notas', 'interno'], ['Categoría (código)', 'categoria', 'interno'], ['Clave', 'clave', 'interno']
];
const ESTADOS_DOCUMENTACION = ['Recibida', 'Completa', 'Observada', 'Corregida'];
const DICTAMENES = ['Pendiente', 'Admitido', 'Admitido con nivelación', 'No admitido'];
const ESTADOS_MATRICULA = ['Pendiente', 'Acreditada'];
const COLORES_GRUPO = { datos: '#800020', revision: '#1f4e79', matricula: '#1e7e4a', interno: '#6c757d' };

/* ============================== Aplicación web ============================== */

function doGet(e) {
  const p = (e && e.parameter) || {};
  try {
    if (p.accion === 'cupo') return salida_(cupo_());
    if (p.accion === 'estado') return salida_(estado_(String(p.t || '')));
    return salida_({ ok: false, error: 'accion' });
  } catch (err) {
    return salida_({ ok: false, error: 'interno', detalle: String(err.message || err) });
  }
}

function doPost(e) {
  let p;
  try {
    p = JSON.parse(e.postData.contents);
  } catch (err) {
    return salida_({ ok: false, error: 'formato' });
  }
  try {
    if (p._honey) return salida_({ ok: true, token: 'x', numero: PREFIJO + '-0000' });  // trampa para robots
    if (p.accion === 'iniciar') return salida_(iniciar_(p.datos || {}));
    if (p.accion === 'archivo') return salida_(archivo_(p));
    if (p.accion === 'enviar') return salida_(enviar_(String(p.token || '')));
    if (p.accion === 'correccion') return salida_(correccion_(String(p.token || ''), String(p.mensaje || '')));
    if (p.accion === 'comprobante') return salida_(comprobante_(String(p.token || ''), p.factura || {}));
    if (p.accion === 'recuperar') return salida_(recuperar_(String(p.correo || ''), String(p.documento || '')));
    return salida_({ ok: false, error: 'accion' });
  } catch (err) {
    console.error(err);
    return salida_({ ok: false, error: 'interno', detalle: String(err.message || err) });
  }
}

/* --- 1. Inscripción: iniciar, subir archivos, enviar --- */

function iniciar_(d) {
  const datos = validarDatos_(d);
  if (datos.error) return { ok: false, error: 'datos', campo: datos.error };
  const token = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '').slice(0, 8);
  const carpeta = enCarga_().createFolder(token);
  carpeta.createFile('datos.json', JSON.stringify(datos), 'application/json');
  PropertiesService.getScriptProperties().setProperty('c_' + token, carpeta.getId());
  return { ok: true, token: token };
}

function validarDatos_(d) {
  const t = function (k, max) { return String(d[k] == null ? '' : d[k]).replace(/\s+/g, ' ').trim().slice(0, max || 200); };
  const datos = {
    nombre: t('nombre', 80), apellido: t('apellido', 80), tipoDoc: t('tipoDoc', 20), documento: t('documento', 20).replace(/[.\s]/g, ''),
    cuil: t('cuil', 20), nacimiento: t('nacimiento', 10), nacionalidad: t('nacionalidad', 60), correo: t('correo', 120).toLowerCase(),
    telefono: t('telefono', 40), localidad: t('localidad', 80), provincia: t('provincia', 80), pais: t('pais', 60),
    titulo: t('titulo', 160), universidad: t('universidad', 160), egreso: t('egreso', 4), perfil: t('perfil', 60),
    trabajo: t('trabajo', 160), categoria: t('categoria', 10), motivacion: String(d.motivacion || '').trim().slice(0, 2000),
    conocio: t('conocio', 80),
    // Datos de la solicitud del aspirante de la Dirección de Posgrado
    lugarNac: t('lugarNac', 120), nacionalizado: t('nacionalizado', 2), tramiteNac: t('tramiteNac', 60),
    calle: t('calle', 100), numero: t('numero', 10), piso: t('piso', 10), dpto: t('dpto', 10), barrio: t('barrio', 80), cp: t('cp', 10),
    trabaja: t('trabaja', 2), horas: t('horas', 2), claustro: t('claustro', 10), resolucion: t('resolucion', 80),
    otro1Titulo: t('otro1Titulo', 160), otro1Nivel: t('otro1Nivel', 40), otro1Inst: t('otro1Inst', 160),
    otro2Titulo: t('otro2Titulo', 160), otro2Nivel: t('otro2Nivel', 40), otro2Inst: t('otro2Inst', 160),
    estadoCivil: t('estadoCivil', 30), padre: t('padre', 120), padreNivel: t('padreNivel', 40), madre: t('madre', 120), madreNivel: t('madreNivel', 40)
  };
  const obligatorios = ['nombre', 'apellido', 'tipoDoc', 'documento', 'nacimiento', 'lugarNac', 'nacionalidad', 'correo', 'telefono',
    'calle', 'numero', 'cp', 'localidad', 'pais', 'titulo', 'universidad', 'egreso', 'perfil', 'trabaja', 'categoria', 'estadoCivil'];
  for (let i = 0; i < obligatorios.length; i++) if (!datos[obligatorios[i]]) return { error: obligatorios[i] };
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(datos.correo)) return { error: 'correo' };
  if (['DNI', 'Pasaporte', 'Otro'].indexOf(datos.tipoDoc) < 0) return { error: 'tipoDoc' };
  if (datos.tipoDoc === 'DNI' && !/^\d{7,8}$/.test(datos.documento)) return { error: 'documento' };
  if (!/^\d{4}-\d{2}-\d{2}$/.test(datos.nacimiento)) return { error: 'nacimiento' };
  if (!/^(19[4-9]\d|20[0-2]\d)$/.test(datos.egreso)) return { error: 'egreso' };
  if (!CATEGORIAS[datos.categoria]) return { error: 'categoria' };
  if (PERFILES.indexOf(datos.perfil) < 0) return { error: 'perfil' };
  if (['Sí', 'No'].indexOf(datos.trabaja) < 0) return { error: 'trabaja' };
  if (datos.trabaja === 'Sí' && !/^\d{1,2}$/.test(datos.horas)) return { error: 'horas' };
  if (datos.trabaja !== 'Sí') { datos.horas = ''; datos.trabajo = ''; }
  if (datos.categoria === 'unlu' && ['Docente', 'Nodocente'].indexOf(datos.claustro) < 0) return { error: 'claustro' };
  if (datos.categoria !== 'unlu') { datos.claustro = ''; datos.resolucion = ''; }
  return datos;
}

function archivo_(p) {
  const token = String(p.token || '');
  const campo = String(p.campo || '');
  const def = DOCUMENTOS[campo];
  if (!def) return { ok: false, error: 'campo' };
  // Durante la inscripción, la carpeta está en "en carga"; después, se busca por la clave en la planilla
  let carpeta;
  const enCurso = PropertiesService.getScriptProperties().getProperty('c_' + token);
  if (enCurso) {
    if (def.fase !== 'inscripcion') return { ok: false, error: 'campo' };
    carpeta = DriveApp.getFolderById(enCurso);
  } else {
    if (def.fase !== 'enlace') return { ok: false, error: 'campo' };
    const fila = buscarPorClave_(token);
    if (!fila) return { ok: false, error: 'token' };
    const etapa = etapa_(fila.v);
    if (campo === 'comprobante' && etapa !== 'admitido') return { ok: false, error: 'etapa' };
    if (campo === 'correccion' && ['observada', 'corregida'].indexOf(etapa) < 0) return { ok: false, error: 'etapa' };
    carpeta = DriveApp.getFolderById(idDeEnlace_(fila.v.carpeta));
  }
  const nombre = String(p.nombre || 'archivo');
  const ext = (nombre.match(/\.([a-z0-9]+)$/i) || ['', ''])[1].toLowerCase();
  if (def.tipos.indexOf(ext) < 0) return { ok: false, error: 'tipo' };
  const bytes = Utilities.base64Decode(String(p.b64 || ''));
  if (!bytes.length || bytes.length > MAX_ARCHIVO) return { ok: false, error: 'tamano' };

  let nombreFinal = def.orden + ' ' + def.etiqueta;
  if (def.varios) {
    let n = 0;
    const archivos = carpeta.getFiles();
    while (archivos.hasNext()) if (archivos.next().getDescription() === campo) n++;
    nombreFinal += ' ' + (n + 1);
  } else {
    // Si se vuelve a subir el mismo documento (un reintento), el anterior va a la papelera
    const archivos = carpeta.getFiles();
    while (archivos.hasNext()) {
      const a = archivos.next();
      if (a.getDescription() === campo) a.setTrashed(true);
    }
  }
  const blob = Utilities.newBlob(bytes, String(p.tipo || 'application/octet-stream'), nombreFinal + '.' + ext);
  const archivo = carpeta.createFile(blob);
  archivo.setDescription(campo);
  return { ok: true, nombre: archivo.getName() };
}

function enviar_(token) {
  const props = PropertiesService.getScriptProperties();
  const idCarpeta = props.getProperty('c_' + token);
  if (!idCarpeta) {
    // Un reenvío del mismo formulario (por ejemplo, si se cortó la conexión al recibir la respuesta)
    const ya = buscarPorClave_(token);
    return ya ? { ok: true, numero: ya.v.numero, correo: ya.v.correo } : { ok: false, error: 'token' };
  }
  const carpeta = DriveApp.getFolderById(idCarpeta);
  const datos = JSON.parse(carpeta.getFilesByName('datos.json').next().getBlob().getDataAsString());

  const presentes = {};
  const archivos = carpeta.getFiles();
  const lista = [];
  while (archivos.hasNext()) {
    const a = archivos.next();
    if (a.getDescription()) { presentes[a.getDescription()] = true; lista.push(a.getName()); }
  }
  const faltan = ['foto', 'cv', 'titulo', 'doc_frente'].concat(datos.tipoDoc === 'DNI' ? ['doc_dorso'] : [])
    .concat(datos.categoria === 'unlu' ? ['constancia_unlu'] : [])
    .filter(function (k) { return !presentes[k]; });
  if (faltan.length) return { ok: false, error: 'faltan', campos: faltan };

  const cerrojo = LockService.getScriptLock();
  cerrojo.waitLock(30000);
  let numero, hoja, registro, solicitud = null;
  try {
    const n = Number(props.getProperty('ULTIMO_NUMERO') || 0) + 1;
    props.setProperty('ULTIMO_NUMERO', String(n));
    numero = PREFIJO + '-' + ('000' + n).slice(-4);
    if (GENERAR_SOLICITUD) {
      try { solicitud = solicitud_(carpeta, datos, numero); } catch (err) { console.error('Solicitud ' + numero + ': ' + err); }
    }
    carpeta.setName(numero + ' · ' + datos.apellido + ', ' + datos.nombre + ' · ' + datos.tipoDoc + ' ' + datos.documento);
    carpeta.moveTo(raiz_());
    carpeta.getFilesByName('datos.json').next().setTrashed(true);

    hoja = hoja_();
    const duplicado = buscar_(hoja, function (v) { return v.documentoTxt === datos.tipoDoc + ' ' + datos.documento; });
    const v = Object.assign({}, datos, {
      numero: numero,
      fecha: new Date(),
      documentoTxt: datos.tipoDoc + ' ' + datos.documento,
      cuilInscripcion: datos.cuil,
      nacimiento: datos.nacimiento.split('-').reverse().join('/'),
      domicilio: domicilio_(datos),
      trabajoTxt: datos.trabaja === 'Sí' ? 'Sí, ' + datos.horas + ' h/semana' + (datos.trabajo ? ' · ' + datos.trabajo : '') : 'No',
      categoriaTxt: CATEGORIAS[datos.categoria].nombre,
      claustroTxt: datos.claustro ? datos.claustro + (datos.resolucion ? ' · ' + datos.resolucion : '') : '',
      carpeta: carpeta.getUrl(),
      documentacion: 'Recibida',
      dictamen: 'Pendiente',
      matricula: 'Pendiente',
      notas: duplicado ? 'Posible duplicado de ' + duplicado.v.numero : '',
      clave: token
    });
    agregarFila_(hoja, v);
    registro = { fila: hoja.getLastRow(), v: v, hoja: hoja };
    props.deleteProperty('c_' + token);
  } finally {
    cerrojo.releaseLock();
  }

  const acuse = correoAspirante_(datos.correo, 'Recibimos tu inscripción · ' + numero, [
    p_('Hola, ' + esc_(datos.nombre) + ':'),
    p_('Recibimos tu inscripción a la primera cohorte ' + COHORTE + ' de la Maestría en Ciencia de Datos. Tu número de inscripción es <strong>' + numero + '</strong>.'),
    p_('<strong>Documentación recibida</strong>'),
    '<ul style="margin:0 0 16px;padding-left:20px">' + lista.sort().map(function (x) { return '<li>' + esc_(x.replace(/^\d+ /, '')) + '</li>'; }).join('') + '</ul>',
    solicitud ? p_('Con tus datos armamos la <strong>solicitud del aspirante</strong> de la Dirección de Posgrado: va adjunta para que la tengas. No hace falta que la completes ni la envíes.') : '',
    p_('<strong>Cómo sigue</strong>'),
    pasos_(1),
    boton_('Ver el estado de mi inscripción', ENLACE_PERSONAL + token),
    nota_('Este enlace es personal: con él vas a poder seguir tu inscripción, completar la documentación si se te pide y subir el comprobante de la matrícula. No lo compartas.')
  ], solicitud ? [solicitud.getBlob()] : []);
  if (!acuse) actualizar_(registro, { notas: juntar_(registro.v.notas, 'El acuse no se pudo mandar (cuota diaria de correo): usar «Reenviar el enlace personal».') });
  aviso_('Nueva inscripción ' + numero + ' · ' + datos.apellido + ', ' + datos.nombre, [
    tabla_([['Número', numero], ['Nombre', datos.apellido + ', ' + datos.nombre], ['Documento', datos.tipoDoc + ' ' + datos.documento],
      ['Correo', datos.correo], ['Teléfono', datos.telefono], ['Título', datos.titulo + ' (' + datos.universidad + ', ' + datos.egreso + ')'],
      ['Perfil', datos.perfil], ['Categoría', CATEGORIAS[datos.categoria].nombre]]),
    boton_('Abrir la carpeta', carpeta.getUrl()) + ' ' + boton_('Abrir la planilla', hoja.getParent().getUrl(), true)
  ], datos.correo);
  return { ok: true, numero: numero, correo: datos.correo };
}

function domicilio_(d) {
  let s = (d.calle + ' ' + d.numero).trim();
  if (d.piso) s += ', piso ' + d.piso;
  if (d.dpto) s += ', dpto. ' + d.dpto;
  if (d.barrio) s += ', barrio ' + d.barrio;
  return s;
}

// «Solicitud del aspirante» con el formato de la Dirección de Posgrado de la UNLu (mismos campos y orden que el
// formulario de ingreso en Word), generada como PDF a partir de HTML
function solicitud_(carpeta, d, numero) {
  let foto = '';
  const it = carpeta.getFiles();
  while (it.hasNext()) {
    const a = it.next();
    if (a.getDescription() === 'foto') {
      const b = a.getBlob();
      foto = '<img src="data:' + b.getContentType() + ';base64,' + Utilities.base64Encode(b.getBytes()) + '" style="width:100%;height:100%">';
    }
  }
  const v = function (x) { return x ? esc_(x) : '<span style="color:#999">—</span>'; };
  const celda = function (etq, x, span) { return '<td' + (span ? ' colspan="' + span + '"' : '') + '><b>' + etq + '</b> ' + v(x) + '</td>'; };
  const tabla = function (filas) { return '<table class="t">' + filas.map(function (f) { return '<tr>' + f + '</tr>'; }).join('') + '</table>'; };
  const titulo = function (x) { return '<div class="s">' + x + '</div>'; };
  const extranjero = d.nacionalidad && !/^argentin[ao]$/i.test(d.nacionalidad);
  const otros = [1, 2].filter(function (i) { return d['otro' + i + 'Titulo']; }).map(function (i) {
    return celda('Título:', d['otro' + i + 'Titulo']) + celda('Nivel:', d['otro' + i + 'Nivel']) + celda('Institución:', d['otro' + i + 'Inst']);
  });
  const ahora = new Date();
  const html =
    '<html><head><meta charset="utf-8"><style>' +
    'body{font-family:Arial,Helvetica,sans-serif;font-size:10.5pt;color:#111;margin:0}' +
    '.cab{width:100%;border-collapse:collapse}.cab td{vertical-align:top}' +
    '.inst{font-size:10pt;line-height:1.4}.inst b{font-size:11pt}' +
    '.foto{width:3cm;height:3cm;border:1px solid #444;text-align:center;font-size:8pt;color:#666}' +
    'h1{font-size:13pt;text-align:center;margin:14px 0 10px;letter-spacing:.04em}' +
    '.s{font-weight:bold;font-size:10.5pt;margin:12px 0 4px;border-bottom:1px solid #800020;color:#800020}' +
    '.t{width:100%;border-collapse:collapse;margin:0 0 4px}.t td{border:1px solid #bbb;padding:4px 6px;vertical-align:top}' +
    '.t b{font-weight:bold}.p{margin:6px 0}.firma{margin-top:22px;border:1px solid #bbb;padding:10px 12px;font-size:9.5pt}' +
    '</style></head><body>' +
    '<table class="cab"><tr><td class="inst"><b>UNIVERSIDAD NACIONAL DE LUJÁN</b><br>Dirección General de Asuntos Académicos<br>Dirección de Posgrado</td>' +
    '<td style="width:3.2cm"><div class="foto">' + (foto || '<br><br>Foto 4x4') + '</div></td></tr></table>' +
    '<h1>SOLICITUD DEL ASPIRANTE – Año ' + COHORTE + '</h1>' +
    tabla([
      celda('CARRERA:', 'Maestría en Ciencia de Datos (UNLu – UADER) · primera cohorte ' + COHORTE, 3),
      celda('APELLIDO/S:', d.apellido, 3),
      celda('NOMBRE/S:', d.nombre, 3),
      celda('Documento:', d.tipoDoc) + celda('N°:', d.documento) + celda('CUIL/CUIT N°:', d.cuil),
      celda('Fecha de nacimiento:', d.nacimiento.split('-').reverse().join('/')) + celda('Lugar de nacimiento:', d.lugarNac, 2),
      celda('Nacionalidad:', d.nacionalidad) + celda('Solo para extranjeros. ¿Obtuvo la nacionalidad argentina?', extranjero ? d.nacionalizado : '') +
        celda('N° de trámite/resolución:', extranjero ? d.tramiteNac : ''),
      celda('Lugar de inscripción:', 'En línea (formulario web de la carrera)', 3)
    ]) +
    titulo('Datos de contacto') +
    tabla([
      celda('DOMICILIO ACTUAL · Calle:', d.calle) + celda('N°:', d.numero) + celda('Piso:', d.piso) + celda('Dpto.:', d.dpto),
      celda('Barrio:', d.barrio) + celda('Localidad:', d.localidad, 2) + celda('C.P.:', d.cp),
      celda('Provincia:', d.provincia, 2) + celda('País:', d.pais, 2),
      celda('Tel. particular/mensajes:', '', 2) + celda('Celular:', d.telefono, 2),
      celda('Correo electrónico:', d.correo, 4)
    ]) +
    titulo('Estudios cursados') +
    tabla([
      celda('Título:', d.titulo) + celda('Nivel:', 'Universitario de grado') + celda('Institución:', d.universidad + (d.egreso ? ' (egreso ' + d.egreso + ')' : '')),
      '<td colspan="3"><b>Otros estudios</b></td>'
    ].concat(otros.length ? otros : [celda('Título:', '') + celda('Nivel:', '') + celda('Institución:', '')])) +
    titulo('Datos familiares') +
    tabla([
      celda('Estado civil:', d.estadoCivil, 2),
      celda('Apellido/s y nombre/s del padre:', d.padre) + celda('Nivel de estudios alcanzado:', d.padreNivel),
      celda('Apellido/s y nombre/s de la madre:', d.madre) + celda('Nivel de estudios alcanzado:', d.madreNivel)
    ]) +
    titulo('Situación laboral') +
    tabla([
      celda('¿Trabaja actualmente?', d.trabaja === 'Sí' ? 'SÍ' : 'NO') + celda('¿Cuántas horas semanales?', d.trabaja === 'Sí' ? d.horas : ''),
      celda('¿Posee relación de dependencia con la Universidad Nacional de Luján?', d.categoria === 'unlu' ? 'SÍ' : 'NO', 2),
      celda('Claustro:', d.claustro ? d.claustro.toUpperCase() : '') + celda('Resolución de designación:', d.resolucion)
    ]) +
    '<p class="p">☑ Declaro conocer los términos establecidos en la RESHCS 632/2018, en referencia al alcance del Repositorio Institucional de Acceso Abierto.</p>' +
    '<p class="p">Los datos consignados precedentemente tienen carácter de <b>DECLARACIÓN JURADA</b>.</p>' +
    '<div class="firma"><b>Conformidad del aspirante:</b> declaración jurada aceptada en línea por ' + esc_(d.nombre + ' ' + d.apellido) +
    ' (' + esc_(d.tipoDoc + ' ' + d.documento) + ') el ' + Utilities.formatDate(ahora, ZONA, "dd/MM/yyyy 'a las' HH:mm") +
    ', al enviar la inscripción ' + numero + ' desde el formulario de la carrera.<br><br><br>' +
    '.............................................................<br>FIRMA DEL ASPIRANTE</div>' +
    '</body></html>';
  const pdf = Utilities.newBlob(html, 'text/html', 'solicitud.html').getAs('application/pdf')
    .setName('00 Solicitud del aspirante · ' + d.apellido + ', ' + d.nombre + '.pdf');
  const archivo = carpeta.createFile(pdf);
  archivo.setDescription('solicitud');
  return archivo;
}

/* --- 2. Enlace personal: estado, corrección y comprobante --- */

function estado_(token) {
  const fila = token && buscarPorClave_(token);
  if (!fila) return { ok: false, error: 'token' };
  const v = fila.v;
  const etapa = etapa_(v);
  const r = { ok: true, numero: v.numero, nombre: v.nombre, etapa: etapa, categoria: v.categoriaTxt, cupo: CUPO };
  if (etapa === 'observada' || etapa === 'no_admitido') r.observaciones = v.observaciones;
  if (etapa === 'admitido' || etapa === 'comprobante' || etapa === 'confirmada') {
    r.nivelacion = v.dictamen === 'Admitido con nivelación' ? v.nivelacion : '';
    r.matricula = (CATEGORIAS[v.categoria] || CATEGORIAS.general).matricula;
    r.cuenta = CUENTA;
  }
  if (etapa === 'confirmada') r.vacante = v.vacante;
  return r;
}

// La etapa que ve el aspirante sale de lo que ya se le comunicó, no de lo que se cargó en la semana
function etapa_(v) {
  if (v.vacante && v.confirmacion) return 'confirmada';
  const comunicado = String(v.comunicado || '');
  if (/^Admitido/.test(comunicado)) return v.comprobante ? 'comprobante' : 'admitido';
  if (/^No admitido/.test(comunicado)) return 'no_admitido';
  if (/^Observada/.test(comunicado)) return 'observada';
  // Tras una corrección, "Resultado comunicado" pasa a "Corrección recibida": así, si la Comisión vuelve a observar
  // la documentación, el menú detecta un resultado nuevo y lo comunica otra vez
  if (/^Corrección/.test(comunicado)) return 'corregida';
  return 'recibida';
}

function correccion_(token, mensaje) {
  const fila = buscarPorClave_(token);
  if (!fila) return { ok: false, error: 'token' };
  if (['observada', 'corregida'].indexOf(etapa_(fila.v)) < 0) return { ok: false, error: 'etapa' };
  const nota = 'Corrección enviada el ' + fecha_(new Date()) + (mensaje ? ': ' + mensaje.slice(0, 500) : '');
  actualizar_(fila, { documentacion: 'Corregida', comunicado: 'Corrección recibida · ' + fecha_(new Date()), notas: juntar_(fila.v.notas, nota) });
  aviso_('Corrección de documentación · ' + fila.v.numero + ' · ' + fila.v.apellido + ', ' + fila.v.nombre, [
    p_('El aspirante subió la documentación que se le pidió.' + (mensaje ? ' Mensaje: «' + esc_(mensaje.slice(0, 500)) + '»' : '')),
    boton_('Abrir la carpeta', fila.v.carpeta)
  ], fila.v.correo);
  return { ok: true };
}

function comprobante_(token, f) {
  const fila = buscarPorClave_(token);
  if (!fila) return { ok: false, error: 'token' };
  if (etapa_(fila.v) !== 'admitido') return { ok: false, error: 'etapa' };
  const factura = {
    facturaCuit: String(f.cuit || '').replace(/\D/g, '').slice(0, 11),
    facturaIva: String(f.iva || '').slice(0, 40),
    facturaDomicilio: String(f.domicilio || '').replace(/\s+/g, ' ').trim().slice(0, 200)
  };
  if (factura.facturaCuit.length !== 11 || !factura.facturaIva || !factura.facturaDomicilio) return { ok: false, error: 'factura' };
  const carpeta = DriveApp.getFolderById(idDeEnlace_(fila.v.carpeta));
  const comprobantes = [];
  const archivos = carpeta.getFiles();
  while (archivos.hasNext()) { const a = archivos.next(); if (a.getDescription() === 'comprobante') comprobantes.push(a); }
  if (!comprobantes.length) return { ok: false, error: 'faltan', campos: ['comprobante'] };
  actualizar_(fila, Object.assign({ comprobante: new Date() }, factura));

  const v = fila.v;
  correoAspirante_(v.correo, 'Recibimos tu comprobante · ' + v.numero, [
    p_('Hola, ' + esc_(v.nombre) + ':'),
    p_('Recibimos el comprobante de la matrícula' + (REENVIAR_COMPROBANTES_A ? ' y lo enviamos a Aranceles de Posgrado de la UNLu con tus datos para la factura' : '') +
      '. Cuando se acredite el pago te vamos a confirmar la vacante por correo.'),
    boton_('Ver el estado de mi inscripción', ENLACE_PERSONAL + token)
  ]);
  const filasFactura = [['Número', v.numero], ['Nombre', v.apellido + ', ' + v.nombre], ['Documento', v.documentoTxt],
    ['Carrera', 'Maestría en Ciencia de Datos (UNLu-UADER), cohorte ' + COHORTE], ['Categoría', v.categoriaTxt],
    ['Importe de la matrícula', pesos_((CATEGORIAS[v.categoria] || CATEGORIAS.general).matricula)],
    ['CUIL/CUIT para la factura', factura.facturaCuit], ['Condición frente al IVA', factura.facturaIva], ['Domicilio fiscal', factura.facturaDomicilio]];
  aviso_('Comprobante de matrícula · ' + v.numero + ' · ' + v.apellido + ', ' + v.nombre, [
    tabla_(filasFactura), boton_('Abrir la carpeta', v.carpeta)
  ], v.correo);
  if (REENVIAR_COMPROBANTES_A) {
    MailApp.sendEmail({
      to: REENVIAR_COMPROBANTES_A, replyTo: v.correo, name: REMITENTE,
      subject: 'Comprobante de matrícula · Maestría en Ciencia de Datos · ' + v.apellido + ', ' + v.nombre + ' · ' + v.documentoTxt,
      htmlBody: plantilla_('Comprobante de matrícula', [p_('Se adjunta el comprobante de pago de la matrícula, con los datos para la factura.'), tabla_(filasFactura)]),
      attachments: comprobantes.map(function (a) { return a.getBlob(); })
    });
  }
  return { ok: true };
}

/* ============================== Planilla y menú ============================== */

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Inscripciones')
    .addItem('Comunicar resultados de la semana…', 'comunicarResultados')
    .addItem('Confirmar vacantes…', 'confirmarVacantes')
    .addSeparator()
    .addItem('Reenviar el enlace personal (fila seleccionada)', 'reenviarEnlace')
    .addSeparator()
    .addItem('Configurar la planilla', 'configurar')
    .addToUi();
}

// Se corre una vez desde el editor del script ligado: guarda los ids, arma encabezados, listas, colores y anchos
function configurar() {
  const libro = SpreadsheetApp.getActiveSpreadsheet();
  const props = PropertiesService.getScriptProperties();
  props.setProperty('PLANILLA_ID', libro.getId());
  props.setProperty('RAIZ_ID', DriveApp.getFileById(libro.getId()).getParents().next().getId());
  libro.setSpreadsheetTimeZone(ZONA);
  let hoja = libro.getSheetByName(NOMBRE_HOJA);
  if (!hoja) { hoja = libro.getSheets()[0]; hoja.setName(NOMBRE_HOJA); }

  const n = COLUMNAS.length;
  hoja.getRange(1, 1, 1, n).setValues([COLUMNAS.map(function (c) { return c[0]; })])
    .setFontWeight('bold').setFontColor('#ffffff').setVerticalAlignment('middle').setWrap(true);
  COLUMNAS.forEach(function (c, i) { hoja.getRange(1, i + 1).setBackground(COLORES_GRUPO[c[2]]); });
  hoja.setRowHeight(1, 42);
  hoja.setFrozenRows(1);
  hoja.setFrozenColumns(4);
  const filas = Math.max(hoja.getMaxRows() - 1, 500);
  if (hoja.getMaxRows() < filas + 1) hoja.insertRowsAfter(hoja.getMaxRows(), filas + 1 - hoja.getMaxRows());
  const lista = function (clave, valores) {
    const r = hoja.getRange(2, col_(clave), filas, 1);
    r.setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(valores, true).setAllowInvalid(false).build());
    return r;
  };
  const doc = lista('documentacion', ESTADOS_DOCUMENTACION);
  const dic = lista('dictamen', DICTAMENES);
  const mat = lista('matricula', ESTADOS_MATRICULA);
  hoja.getRange(1, col_('nivelacion')).setNote('Cursos de nivelación que asigna la Comisión, separados por coma: Bases de Datos, Estadística y Probabilidad, Programación.');
  hoja.getRange(1, col_('observaciones')).setNote('Este texto le llega al aspirante en el correo de "documentación observada" o de "no admitido", y lo ve en su enlace personal.');
  hoja.getRange(1, col_('comunicado')).setNote('Lo completa el menú Inscripciones → Comunicar resultados. Si se borra, el correo se vuelve a mandar.');
  hoja.getRange(1, col_('vacante')).setNote('Lo completa el menú Inscripciones → Confirmar vacantes, en el orden en que se acreditan las matrículas.');

  const reglas = [];
  const color = function (rango, texto, fondo, letra) {
    reglas.push(SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo(texto).setBackground(fondo).setFontColor(letra || '#000000').setRanges([rango]).build());
  };
  color(doc, 'Completa', '#d4edda'); color(doc, 'Observada', '#fff3cd'); color(doc, 'Corregida', '#cfe2ff');
  color(dic, 'Admitido', '#d4edda'); color(dic, 'Admitido con nivelación', '#e2f0d9'); color(dic, 'No admitido', '#f8d7da');
  color(mat, 'Acreditada', '#1e7e4a', '#ffffff');
  hoja.setConditionalFormatRules(reglas);

  const anchos = { numero: 92, fecha: 120, apellido: 130, nombre: 130, documentoTxt: 120, correo: 210, motivacion: 260,
    titulo: 220, universidad: 200, carpeta: 90, observaciones: 260, dictamen: 170, nivelacion: 200, comunicado: 170, notas: 220 };
  COLUMNAS.forEach(function (c, i) { hoja.setColumnWidth(i + 1, anchos[c[1]] || 130); });
  hoja.getRange(2, col_('fecha'), filas, 1).setNumberFormat('dd/mm/yyyy hh:mm');
  hoja.getRange(2, col_('comprobante'), filas, 1).setNumberFormat('dd/mm/yyyy hh:mm');
  hoja.hideColumns(col_('categoria'), 2);
  if (!hoja.getFilter()) hoja.getRange(1, 1, filas + 1, n).createFilter();
  SpreadsheetApp.getActive().toast('Planilla configurada. Carpeta raíz: ' + raiz_().getName(), 'Inscripciones', 8);
}

function comunicarResultados() {
  const ui = SpreadsheetApp.getUi();
  const hoja = hoja_();
  const pendientes = filas_(hoja).filter(function (f) {
    const tipo = tipoAComunicar_(f.v);
    return tipo && String(f.v.comunicado || '').indexOf(tipo) !== 0;
  });
  if (!pendientes.length) { ui.alert('No hay resultados nuevos para comunicar.'); return; }
  const cuenta = {};
  pendientes.forEach(function (f) { const t = tipoAComunicar_(f.v); cuenta[t] = (cuenta[t] || 0) + 1; });
  const sinObs = pendientes.filter(function (f) { return tipoAComunicar_(f.v) === 'Observada' && !f.v.observaciones; });
  if (sinObs.length) {
    ui.alert('Faltan las observaciones para el aspirante en: ' + sinObs.map(function (f) { return f.v.numero; }).join(', ') + '. Completalas y volvé a intentar.');
    return;
  }
  const resumen = Object.keys(cuenta).map(function (t) { return '· ' + t + ': ' + cuenta[t]; }).join('\n');
  const cuota = MailApp.getRemainingDailyQuota();
  const aviso = pendientes.length > cuota
    ? '\n\nHoy quedan ' + cuota + ' correos en la cuota diaria de Gmail: se mandan los primeros ' + cuota + ' y el resto queda pendiente para volver a correr el menú mañana.'
    : '';
  if (ui.alert('Comunicar resultados', 'Se van a mandar ' + pendientes.length + ' correos:\n' + resumen + aviso + '\n\n¿Enviar?', ui.ButtonSet.YES_NO) !== ui.Button.YES) return;
  let enviados = 0;
  pendientes.slice(0, cuota).forEach(function (f) {
    const tipo = tipoAComunicar_(f.v);
    if (correoResultado_(tipo, f.v)) {
      actualizar_(f, { comunicado: tipo + ' · ' + fecha_(new Date()) });
      enviados++;
    }
  });
  const faltan = pendientes.length - enviados;
  SpreadsheetApp.getActive().toast('Se mandaron ' + enviados + ' correos.' + (faltan ? ' Quedan ' + faltan + ' pendientes.' : ''), 'Inscripciones', 8);
}

function tipoAComunicar_(v) {
  if (v.dictamen === 'Admitido' || v.dictamen === 'Admitido con nivelación' || v.dictamen === 'No admitido') return v.dictamen;
  if (v.documentacion === 'Observada') return 'Observada';
  return '';
}

function confirmarVacantes() {
  const ui = SpreadsheetApp.getUi();
  const hoja = hoja_();
  const todas = filas_(hoja);
  let ultima = todas.reduce(function (m, f) { return Math.max(m, Number(f.v.vacante) || 0); }, 0);
  // Matrículas acreditadas sin confirmación enviada, en el orden en que llegaron los comprobantes. Las que ya tienen
  // vacante (porque el correo falló la vez anterior) la conservan.
  const pendientes = todas.filter(function (f) {
    return f.v.matricula === 'Acreditada' && !f.v.confirmacion && /^Admitido/.test(String(f.v.comunicado || ''));
  }).sort(function (a, b) { return new Date(a.v.comprobante || 0) - new Date(b.v.comprobante || 0); });
  if (!pendientes.length) { ui.alert('No hay matrículas acreditadas sin confirmar.'); return; }
  const nuevas = pendientes.filter(function (f) { return !f.v.vacante; }).length;
  if (ultima + nuevas > CUPO) {
    ui.alert('Hay ' + nuevas + ' matrículas para confirmar y quedan ' + Math.max(CUPO - ultima, 0) + ' vacantes. Revisá la planilla antes de seguir.');
    return;
  }
  const cuota = MailApp.getRemainingDailyQuota();
  if (pendientes.length > cuota) {
    ui.alert('Hoy quedan ' + cuota + ' correos en la cuota diaria de Gmail y hay ' + pendientes.length + ' confirmaciones. Volvé a correr el menú mañana.');
    return;
  }
  if (ui.alert('Confirmar vacantes', 'Se van a confirmar ' + pendientes.length + ' vacantes' +
    (nuevas ? ' (se asignan de la ' + (ultima + 1) + ' a la ' + (ultima + nuevas) + ')' : '') + ' y mandar la confirmación. ¿Seguir?',
    ui.ButtonSet.YES_NO) !== ui.Button.YES) return;
  let enviadas = 0;
  pendientes.forEach(function (f) {
    if (!f.v.vacante) { ultima++; actualizar_(f, { vacante: ultima }); }
    if (correoVacante_(f.v)) { actualizar_(f, { confirmacion: new Date() }); enviadas++; }
  });
  SpreadsheetApp.getActive().toast('Confirmaciones enviadas: ' + enviadas + ' de ' + pendientes.length + '. Vacantes ocupadas: ' + ultima + ' de ' + CUPO + '.', 'Inscripciones', 8);
}

function reenviarEnlace() {
  const ui = SpreadsheetApp.getUi();
  const hoja = hoja_();
  const fila = SpreadsheetApp.getActiveRange().getRow();
  if (fila < 2) { ui.alert('Seleccioná una celda de la fila del aspirante.'); return; }
  const f = filas_(hoja).filter(function (x) { return x.fila === fila; })[0];
  if (!f || !f.v.clave) { ui.alert('Esa fila no tiene una inscripción.'); return; }
  if (ui.alert('Reenviar enlace', '¿Reenviar el enlace personal a ' + f.v.correo + '?', ui.ButtonSet.YES_NO) !== ui.Button.YES) return;
  mandarEnlace_(f.v);
  SpreadsheetApp.getActive().toast('Enlace reenviado a ' + f.v.correo, 'Inscripciones', 5);
}

function mandarEnlace_(v) {
  return correoAspirante_(v.correo, 'Tu enlace de inscripción · ' + v.numero, [
    p_('Hola, ' + esc_(v.nombre) + ':'),
    p_('Este es tu enlace personal para seguir la inscripción ' + v.numero + ' a la Maestría en Ciencia de Datos.'),
    boton_('Ver el estado de mi inscripción', ENLACE_PERSONAL + v.clave),
    nota_('Si no lo pediste, podés ignorar este correo: el enlace solo llega a la dirección con la que te inscribiste.')
  ]);
}

/* --- «¿Perdiste tu enlace?» ---
   Con el correo y el número de documento de una inscripción, manda el enlace personal a ESE correo; nunca lo devuelve
   en la respuesta. La respuesta es siempre la misma, coincida o no, para no revelar quién se inscribió. Un pedido por
   correo cada 10 minutos y hasta 30 por hora en total. */
function recuperar_(correo, documento) {
  const c = correo.trim().toLowerCase().slice(0, 120);
  const doc = documento.replace(/[^a-z0-9]/gi, '').toLowerCase().slice(0, 20);
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(c) || doc.length < 5) return { ok: false, error: 'datos' };
  const cache = CacheService.getScriptCache();
  if (cache.get('rec_' + c)) return { ok: true };
  const total = Number(cache.get('rec_total') || 0);
  if (total >= 30) return { ok: true };
  cache.put('rec_' + c, '1', 600);
  cache.put('rec_total', String(total + 1), 3600);
  const coinciden = filas_(hoja_()).filter(function (f) {
    const numero = String(f.v.documentoTxt || '').replace(/^\S+\s+/, '').replace(/[^a-z0-9]/gi, '').toLowerCase();
    return String(f.v.correo || '').toLowerCase() === c && numero === doc && f.v.clave;
  });
  if (coinciden.length) mandarEnlace_(coinciden[coinciden.length - 1].v);
  return { ok: true };
}

/* ============================== Correos ============================== */

function correoResultado_(tipo, v) {
  const enlace = ENLACE_PERSONAL + v.clave;
  const hola = p_('Hola, ' + esc_(v.nombre) + ':');
  if (tipo === 'Observada') {
    return correoAspirante_(v.correo, 'Tu inscripción necesita una corrección · ' + v.numero, [
      hola,
      p_('La Comisión Académica revisó tu inscripción a la Maestría en Ciencia de Datos y necesita que completes o corrijas lo siguiente:'),
      cita_(v.observaciones),
      p_('Podés subir la documentación desde tu enlace personal. La revisamos en la evaluación de la semana siguiente.'),
      boton_('Completar la documentación', enlace)
    ]);
  } else if (tipo === 'No admitido') {
    return correoAspirante_(v.correo, 'Resultado de tu inscripción · ' + v.numero, [
      hola,
      p_('La Comisión Académica evaluó tu inscripción a la Maestría en Ciencia de Datos y, en esta oportunidad, no fue admitida.'),
      v.observaciones ? cita_(v.observaciones) : '',
      p_('Te agradecemos el interés. Si tenés alguna consulta, respondé este correo.')
    ]);
  } else {
    const cat = CATEGORIAS[v.categoria] || CATEGORIAS.general;
    const nivel = tipo === 'Admitido con nivelación' && v.nivelacion
      ? p_('La Comisión te asignó los siguientes <strong>cursos de nivelación</strong>, que se dictan en abril de ' + COHORTE + ' y cuya aprobación es condición para iniciar la cursada: <strong>' + esc_(v.nivelacion) + '</strong>.')
      : '';
    return correoAspirante_(v.correo, '¡Fuiste admitido/a en la Maestría en Ciencia de Datos! · ' + v.numero, [
      hola,
      p_('La Comisión Académica aprobó tu admisión a la primera cohorte ' + COHORTE + ' de la Maestría en Ciencia de Datos. ¡Felicitaciones!'),
      nivel,
      p_('<strong>Para confirmar tu vacante, aboná la matrícula.</strong> Las vacantes se confirman por orden de acreditación del pago hasta completar las ' + CUPO + '.'),
      tabla_([['Importe de la matrícula', '<strong>' + pesos_(cat.matricula) + '</strong> (' + esc_(cat.nombre) + ')'],
        ['Titular', CUENTA.titular], ['Cuenta', CUENTA.cuenta + ' · ' + CUENTA.banco], ['CUIT', CUENTA.cuit], ['CBU', '<strong>' + CUENTA.cbu + '</strong>']], true),
      p_('Después de transferir, subí el comprobante y los datos para la factura desde tu enlace personal.'),
      boton_('Subir el comprobante', enlace),
      nota_('La matrícula equivale a una cuota y no es reembolsable, salvo que la cohorte no abra.')
    ]);
  }
}

function correoVacante_(v) {
  const nivel = v.dictamen === 'Admitido con nivelación' && v.nivelacion
    ? '<li>En abril de ' + COHORTE + ': cursos de nivelación (' + esc_(v.nivelacion) + ').</li>' : '';
  return correoAspirante_(v.correo, 'Tu vacante está confirmada · Maestría en Ciencia de Datos', [
    p_('Hola, ' + esc_(v.nombre) + ':'),
    p_('Se acreditó el pago de tu matrícula y tu vacante en la primera cohorte ' + COHORTE + ' de la Maestría en Ciencia de Datos está <strong>confirmada</strong> (vacante ' + v.vacante + ' de ' + CUPO + ').'),
    p_('<strong>Próximos pasos</strong>'),
    '<ul style="margin:0 0 16px;padding-left:20px">' + nivel +
      '<li>En mayo de ' + COHORTE + ': comienzo de la cursada. Antes te escribimos con el calendario y el acceso al aula virtual.</li>' +
      '<li>La factura de la matrícula la emite la Universidad una vez registrado el pago.</li></ul>',
    p_('¡Te esperamos!'),
    boton_('Ver mi inscripción', ENLACE_PERSONAL + v.clave)
  ]);
}

// Una cuenta de Gmail manda hasta 100 correos por día desde Apps Script, compartidos con el registro de la charla.
// Los avisos internos se dejan de mandar cuando quedan pocos, para reservar la cuota para los aspirantes.
const RESERVA_CUOTA = 20;

function correoAspirante_(para, asunto, bloques, adjuntos) {
  try {
    MailApp.sendEmail({ to: para, replyTo: RESPONDER_A, name: REMITENTE, subject: asunto, htmlBody: plantilla_(asunto.split(' · ')[0], bloques),
      attachments: adjuntos || [] });
    return true;
  } catch (err) {
    console.error('No se pudo mandar "' + asunto + '" a ' + para + ': ' + err);
    return false;
  }
}

function aviso_(asunto, bloques, responderA) {
  if (MailApp.getRemainingDailyQuota() <= RESERVA_CUOTA) return false;
  try {
    MailApp.sendEmail({ to: AVISOS, replyTo: responderA || RESPONDER_A, name: 'Inscripciones MCD', subject: asunto, htmlBody: plantilla_(asunto, bloques) });
    return true;
  } catch (err) {
    console.error('No se pudo mandar el aviso "' + asunto + '": ' + err);
    return false;
  }
}

function pasos_(actual) {
  const pasos = ['Recibimos tu inscripción', 'La Comisión Académica la evalúa en su reunión semanal',
    'El viernes te comunicamos el resultado por correo', 'Abonás la matrícula y subís el comprobante', 'Te confirmamos la vacante'];
  return '<ol style="margin:0 0 16px;padding-left:20px">' + pasos.map(function (x, i) {
    return '<li style="margin:0 0 4px;' + (i < actual ? 'color:#1e7e4a' : '') + '">' + x + (i < actual ? ' ✓' : '') + '</li>';
  }).join('') + '</ol>';
}

function plantilla_(titulo, bloques) {
  return '<div style="background:#f6f1f2;padding:24px 12px;font-family:\'Helvetica Neue\',Arial,sans-serif;color:#2b2b2b">' +
    '<div style="max-width:600px;margin:0 auto;background:#ffffff;border-radius:12px;overflow:hidden;border:1px solid #eadde0">' +
    '<div style="background:#800020;background:linear-gradient(135deg,#800020,#4d0013);padding:22px 28px;color:#ffffff">' +
    '<div style="font-size:12px;letter-spacing:.12em;text-transform:uppercase;opacity:.8">Maestría en Ciencia de Datos · UNLu – UADER</div>' +
    '<div style="font-family:Georgia,serif;font-size:22px;margin-top:6px">' + esc_(titulo) + '</div></div>' +
    '<div style="padding:24px 28px;font-size:15px;line-height:1.6">' + bloques.filter(Boolean).join('') + '</div>' +
    '<div style="padding:14px 28px;background:#faf6f7;font-size:12px;color:#7a6d70;border-top:1px solid #eadde0">' +
    'Maestría en Ciencia de Datos · Universidad Nacional de Luján y Universidad Autónoma de Entre Ríos<br>' +
    '<a href="' + SITIO + '" style="color:#800020">licdia.unlu.edu.ar/maestria-ciencia-datos</a></div></div></div>';
}

function p_(html) { return '<p style="margin:0 0 14px">' + html + '</p>'; }
function nota_(html) { return '<p style="margin:16px 0 0;font-size:13px;color:#7a6d70">' + html + '</p>'; }
function cita_(texto) {
  return '<div style="margin:0 0 16px;padding:12px 16px;border-left:4px solid #c9a227;background:#fffaf0;white-space:pre-wrap">' + esc_(texto || '') + '</div>';
}
function boton_(texto, url, secundario) {
  return '<a href="' + url + '" style="display:inline-block;margin:6px 6px 6px 0;padding:12px 22px;border-radius:999px;text-decoration:none;font-weight:bold;' +
    (secundario ? 'background:#ffffff;color:#800020;border:1px solid #800020' : 'background:#800020;color:#ffffff') + '">' + esc_(texto) + '</a>';
}
function tabla_(filas, html) {
  return '<table style="border-collapse:collapse;margin:0 0 16px;width:100%;font-size:14px">' + filas.map(function (f) {
    return '<tr><th align="left" style="padding:6px 12px 6px 0;color:#7a6d70;font-weight:normal;vertical-align:top;white-space:nowrap">' + esc_(f[0]) +
      '</th><td style="padding:6px 0;border-bottom:1px solid #f0e6e8">' + (html ? f[1] : esc_(f[1])) + '</td></tr>';
  }).join('') + '</table>';
}

/* ============================== Utilidades ============================== */

function hoja_() {
  const id = PropertiesService.getScriptProperties().getProperty('PLANILLA_ID');
  const libro = id ? SpreadsheetApp.openById(id) : SpreadsheetApp.getActiveSpreadsheet();
  return libro.getSheetByName(NOMBRE_HOJA) || libro.getSheets()[0];
}

function raiz_() {
  return DriveApp.getFolderById(PropertiesService.getScriptProperties().getProperty('RAIZ_ID'));
}

function enCarga_() {
  const raiz = raiz_();
  const it = raiz.getFoldersByName(CARPETA_EN_CARGA);
  return it.hasNext() ? it.next() : raiz.createFolder(CARPETA_EN_CARGA);
}

function col_(clave) {
  for (let i = 0; i < COLUMNAS.length; i++) if (COLUMNAS[i][1] === clave) return i + 1;
  throw new Error('columna ' + clave);
}

function filas_(hoja) {
  const ultima = hoja.getLastRow();
  if (ultima < 2) return [];
  const valores = hoja.getRange(2, 1, ultima - 1, COLUMNAS.length).getValues();
  return valores.map(function (fila, i) {
    const v = {};
    COLUMNAS.forEach(function (c, j) { v[c[1]] = fila[j]; });
    return { fila: i + 2, v: v, hoja: hoja };
  }).filter(function (f) { return f.v.numero; });
}

function buscar_(hoja, condicion) {
  const todas = filas_(hoja);
  for (let i = 0; i < todas.length; i++) if (condicion(todas[i].v)) return todas[i];
  return null;
}

function buscarPorClave_(clave) {
  if (!/^[a-f0-9]{40}$/.test(clave)) return null;
  return buscar_(hoja_(), function (v) { return v.clave === clave; });
}

function agregarFila_(hoja, v) {
  hoja.appendRow(COLUMNAS.map(function (c) { return celda_(v[c[1]]); }));
}

function actualizar_(f, cambios) {
  Object.keys(cambios).forEach(function (k) {
    f.hoja.getRange(f.fila, col_(k)).setValue(celda_(cambios[k]));
    f.v[k] = cambios[k];
  });
}

// Lo que escribe el aspirante no puede convertirse en una fórmula de la planilla (=IMPORTXML(...), +54 11..., etc.)
function celda_(x) {
  if (x == null) return '';
  return typeof x === 'string' && /^[=+\-@]/.test(x) ? "'" + x : x;
}

function idDeEnlace_(url) { return String(url).match(/[-\w]{25,}/)[0]; }
function juntar_(a, b) { return a ? a + '\n' + b : b; }
function fecha_(d) { return Utilities.formatDate(d, ZONA, 'dd/MM/yyyy HH:mm'); }
function pesos_(n) { return '$ ' + Number(n).toLocaleString('es-AR').replace(/,/g, '.'); }

function cupo_() {
  const todas = filas_(hoja_());
  const ocupadas = todas.filter(function (f) { return f.v.vacante; }).length;
  return { ok: true, cupo: CUPO, ocupadas: ocupadas, completo: ocupadas >= CUPO, mostrar: todas.length > MOSTRAR_VACANTES_DESDE };
}

function salida_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function esc_(s) {
  return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
}

// Prueba de punta a punta desde el editor: crea una inscripción de prueba con un PDF mínimo y manda el acuse a AVISOS
function probar() {
  const pdf = Utilities.base64Encode(Utilities.newBlob('%PDF-1.4\n%prueba\n', 'application/pdf').getBytes());
  const png = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==';
  const ini = iniciar_({ nombre: 'Prueba', apellido: 'Instalación', tipoDoc: 'DNI', documento: '12345678', nacimiento: '1990-01-01',
    nacionalidad: 'Argentina', correo: AVISOS, telefono: '-', localidad: 'Luján', provincia: 'Buenos Aires', pais: 'Argentina',
    titulo: 'Licenciatura de prueba', universidad: 'Universidad Nacional de Luján', egreso: '2015', perfil: 'Otro', categoria: 'general',
    lugarNac: 'Luján, Buenos Aires, Argentina', calle: 'Ruta 5 y Av. Constitución', numero: 'S/N', cp: '6700', trabaja: 'No', estadoCivil: 'Soltero/a' });
  Logger.log(JSON.stringify(ini));
  [['foto', 'foto.png', png, 'image/png'], ['cv', 'cv.pdf', pdf, 'application/pdf'], ['titulo', 'titulo.pdf', pdf, 'application/pdf'],
   ['doc_frente', 'frente.pdf', pdf, 'application/pdf'], ['doc_dorso', 'dorso.pdf', pdf, 'application/pdf']].forEach(function (a) {
    Logger.log(JSON.stringify(archivo_({ token: ini.token, campo: a[0], nombre: a[1], b64: a[2], tipo: a[3] })));
  });
  Logger.log(JSON.stringify(enviar_(ini.token)));
}
