# Formularios propios

`maestria-registro.gs` recibe los formularios de la Maestría en Ciencia de Datos (charla informativa y preinscripción),
guarda cada envío en una planilla y avisa por correo a licdia.unlu@gmail.com. Es una aplicación web de Apps Script en
esa misma cuenta: los datos no pasan por servidores de terceros ni por la VM, que no tiene salida para correo.

Está instalado en licdia.unlu@gmail.com como el proyecto de Apps Script "Registro maestría" (implementación
"Formularios de la maestría"); su URL es la de `REGISTRO_URL`.

## Instalación (una vez, con la sesión de licdia.unlu@gmail.com)

1. Entrar a https://script.google.com/home, "Nuevo proyecto", y pegar el contenido de `maestria-registro.gs` en
   lugar del código de ejemplo. Guardar con el nombre "Registro maestría".
2. Elegir la función `probar` y "Ejecutar". Google pide autorizar el acceso a Hojas de cálculo y Gmail de la cuenta:
   aceptar (el aviso de "app no verificada" es normal en scripts propios: "Configuración avanzada" → "Ir a …").
   Tiene que llegar un correo de prueba y aparecer la planilla "Registros · Maestría en Ciencia de Datos" en el Drive.
3. "Implementar" → "Nueva implementación" → tipo "Aplicación web". Ejecutar como: "Yo"; quién tiene acceso:
   "Cualquier persona". Implementar y copiar la URL que termina en `/exec`.
4. Esa URL va en `REGISTRO_URL` de `maestria-ciencia-datos/index.html` y de
   `maestria-ciencia-datos/inscripcion-maestria-ciencia-datos/index.html`. Sin URL, los formularios siguen enviando al
   webhook anterior.

Si se cambia el script, hay que publicar una versión nueva en "Implementar" → "Administrar implementaciones" (la URL
se mantiene).

## Sumate al LICDIA

`sumate-registro.gs` es la misma aplicación con otra planilla («Registros · Sumate al LICDIA»): recibe el formulario
de la sección «Sumate» de la portada y avisa a licdia@unlu.edu.ar (que reenvía a la cuenta de Gmail). Está instalada en licdia.unlu@gmail.com como el proyecto "Registro Sumate" (implementación "Formulario Sumate de la
portada", 20/11/2026) y su URL `/exec` está en `SUMATE_URL` de `js/sumate.js`. Sin URL, el formulario abre el correo de quien escribe con el mensaje listo para licdia@unlu.edu.ar.

## Inscripción a la Maestría (cohorte 2027)

`maestria-inscripcion.gs` recibe las inscripciones del formulario por pasos de
`maestria-ciencia-datos/inscripcion-maestria-ciencia-datos/` (`js/mcd-inscripcion.js`) y atiende la página personal
de cada aspirante, `maestria-ciencia-datos/mi-inscripcion/?t=CLAVE` (`js/mcd-mi-inscripcion.js`). Los dos usan
`js/mcd-inscripcion-api.js`, donde va la URL de la aplicación (`URL_API`). Mientras esté vacía, en localhost o con
`?demo` en la dirección todo funciona con un servidor simulado; en el sitio publicado el formulario avisa que todavía
no está conectado. En la página personal, `?t=demo-recibida`, `demo-observada`, `demo-corregida`, `demo-admitido`,
`demo-nivelacion`, `demo-comprobante`, `demo-confirmada` y `demo-no_admitido` muestran cada etapa.

Por cada inscripción, el script:

- crea la carpeta «MCD27-0007 - Apellido, Nombre - DNI …» dentro de la carpeta de la cohorte, con la documentación
  numerada (foto en JPG; el resto en PDF: el navegador convierte las fotos de documentos en PDF antes de subirlas);
- genera la «Solicitud del aspirante» de la Dirección de Posgrado con los datos del formulario (mismos campos que el
  formulario de ingreso en Word) y la guarda en la carpeta (`GENERAR_SOLICITUD`);
- agrega la fila en la planilla y manda el acuse al aspirante (con la solicitud adjunta y su enlace personal) y un
  aviso a `AVISOS`.

### Circuito semanal

1. En la planilla se completan «Documentación», «Observaciones para el aspirante», «Dictamen» y «Nivelación».
2. El viernes, menú «Inscripciones» → «Comunicar resultados de la semana…»: manda el correo de documentación
   observada, de admisión (con el importe según la categoría y los datos de la cuenta) o de no admisión. Lo que el
   aspirante ve en su enlace sale de lo ya comunicado, no de lo que se cargó en la semana.
3. El admitido sube el comprobante y los datos de la factura desde su enlace. El script lo reenvía a
   arancelesposgrado@unlu.edu.ar con esos datos (`REENVIAR_COMPROBANTES_A`; sale desde licdia.unlu@gmail.com, así
   que queda en «Enviados»).
4. Con el pago verificado se pone «Matrícula: Acreditada» y el menú «Confirmar vacantes…» asigna las vacantes (de 1 a
   `CUPO`, por orden de llegada del comprobante) y manda la confirmación.

### Enlace perdido

El enlace personal no se muestra nunca en pantalla. Si alguien lo pierde, entra a `mi-inscripcion/` sin enlace (desde
«¿Ya te inscribiste? Consultá tu inscripción» en el formulario, o desde un enlace que no corresponde), escribe el correo
y el número de documento, y si coinciden con una inscripción el script le manda el enlace a ese correo (el mismo
correo que el menú «Reenviar el enlace personal»). La respuesta es la misma coincidan o no, para no revelar quién se
inscribió. Se acepta un pedido por correo cada 10 minutos y hasta 30 por hora en total.

Gmail permite 100 correos por día desde Apps Script en una cuenta personal, compartidos con `maestria-registro.gs`.
Los avisos internos se dejan de mandar cuando quedan 20, y los menús mandan solo lo que entra en la cuota y dejan el
resto pendiente para el día siguiente.

### Instalación (una vez, con la sesión de licdia.unlu@gmail.com)

1. En el Drive, crear la carpeta «Maestría en Ciencia de Datos» y adentro «Cohorte 2027»; en esta, crear la planilla
   «Inscripciones - MCD Cohorte 2027». La carpeta donde queda la planilla es la raíz de la cohorte: ahí se crean las
   carpetas de los aspirantes.
2. En la planilla, «Extensiones» → «Apps Script»; pegar el contenido de `maestria-inscripcion.gs` y guardar con el
   nombre «Inscripciones MCD 2027».
3. Ejecutar `configurar` y autorizar (Hojas de cálculo, Drive y Gmail; el aviso de "app no verificada" es normal):
   arma encabezados, listas, colores y filtros, y guarda los identificadores de la planilla y de la carpeta.
4. Ejecutar `probar`: crea la inscripción MCD27-0001 de prueba con su carpeta y su solicitud, y manda el acuse a
   `AVISOS`. Revisar la carpeta y el correo, y después borrar la fila, la carpeta y, en «Configuración del proyecto»
   → «Propiedades del script», `ULTIMO_NUMERO` (para que la primera inscripción real sea la 0001).
5. «Implementar» → «Nueva implementación» → «Aplicación web». Ejecutar como: «Yo»; acceso: «Cualquier persona».
   Copiar la URL que termina en `/exec` en `URL_API` de `js/mcd-inscripcion-api.js`.
6. La Comisión Académica trabaja sobre la planilla; la carpeta de la cohorte se comparte con quien corresponda.

Si se cambia el script, publicar una versión nueva en «Implementar» → «Administrar implementaciones» (la URL se
mantiene).
