# Publicaciones del LICDIA

Las páginas de publicaciones no se editan a mano: se generan desde un único archivo de datos, `gen_pubs_data.py`.
Cada trabajo tiene su página en `/publicaciones/<anio>-<slug>/`, con las meta tags que leen Google Scholar y otros
indexadores, y su PDF (si se publica acá) en el mismo directorio. Así Scholar toma el trabajo con autores, año y sede
sin cargarlo a mano en ningún perfil.

| Archivo | Qué es |
|---|---|
| `gen_pubs_data.py` | **El archivo de datos.** `PUBS` (un registro por trabajo), `LINKS` (DOI o repositorio, verificados) y `CITAS`. |
| `enriquecer.py` | Área, sede, idioma y palabras clave por publicación. Se indexa por fragmento del título. |
| `render_pubs.py` | Arma el índice `/publicaciones/` (filtros, JSON-LD, export BibTeX) y al final corre `paginas.py`. |
| `paginas.py` | Una página por publicación, el bloque de publicaciones de `sitemap.xml`, los metadatos internos de los PDF y `redirecciones-pdf-nginx.conf`. |
| `plantillas/publicacion.html` | Plantilla de la página de cada publicación (usa la barra y el pie del blog). |
| `validar.py` | Revisa las páginas como las ve un indexador (local o en el sitio publicado). |
| `redirecciones-pdf-nginx.conf` | Generado: redirecciones 301 de los PDF que cambiaron de URL (ver abajo). |
| `gen_banner.py` | Dibuja el banner del masthead a partir del conteo por año (`SERIE`). |
| `barrido.py`, `faltantes.py` | Cruces con OpenAlex, Crossref y Semantic Scholar. No tocan la página: escriben un JSON al lado. |

## Alta de una publicación nueva

1. **Registro.** Sumar un `dict(...)` al principio de `PUBS` en `gen_pubs_data.py` (la lista va de la más nueva a la más
   vieja). Plantilla:

   ```python
   dict(
       slug="nombre-corto",            # URL permanente: /publicaciones/<anio>-<slug>/. No cambiarlo una vez publicado
       anio=2027,
       fecha="Octubre 2027",           # como se muestra
       fecha_pub="2027/10/14",         # opcional: AAAA/MM/DD si se conoce; si no, va el año
       tipo="congreso",                # congreso | revista | poster | libro
       estado="Trabajo distinguido",   # opcional: premio, modalidad, etc.
       titulo="Título exacto, como en el PDF",
       autores=[("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo")],  # (apellido, nombre), en el orden del trabajo
       venue="Sede tal como se muestra y se cita, con lugar, ISBN, etc.",
       evento="Nombre del congreso o jornada",  # congresos y pósters
       revista="Nombre de la revista",          # revistas (en vez de evento)
       libro="Título del libro de actas",       # opcional: capítulos en libros (Springer, etc.)
       lugar="Ciudad, Provincia",
       volumen="8", numero="2", paginas="155-162",   # los que haya
       isbn="978-...", issn="2451-7496", editorial="...", doi="10.xxxx/...",  # los que haya
       pdf="nombre-del-archivo.pdf",   # opcional: va en publicaciones/<anio>-<slug>/
       pdf_rotulo="Presentación (PDF)",   # opcional: si el PDF no es el texto completo ni un póster
       lineas=["dialogo"],             # claves de LINEAS
       proyectos=["agentes-neurosimbolicos"],  # slugs de tools/proyectos/proyectos.py (opcional)
       resumen="El resumen de los autores, copiado del trabajo.",
       scholar=False,                  # solo si no es un trabajo escrito (una charla): la página sale sin meta tags
   ),
   ```

   Autores: apellido y nombre por separado y con la grafía del trabajo; ojo con los apellidos compuestos
   (`("Matuk Herrera", "Rosana")`, `("De Giusti", "Armando Eduardo")`). Sin PDF ni resumen, Scholar no indexa la página.
2. **Metadatos de área.** Sumar su área, sede, idioma y palabras clave en `META` de `enriquecer.py` (si falta,
   `render_pubs.py` corta con un error que dice cuál). Si tiene DOI o depósito, sumarlo a `LINKS` (solo enlaces comprobados).
3. **PDF.** Copiarlo a `publicaciones/<anio>-<slug>/`, con un nombre sin espacios, mayúsculas ni caracteres especiales.
   El título y los autores tienen que estar en la primera página, como texto seleccionable (no imagen), con la misma
   grafía y orden que en el registro. El título y los autores de los metadatos internos del PDF los completa `paginas.py`.
4. **Generar.** `python3 tools/publicaciones/render_pubs.py` (necesita `pypdf` para los metadatos del PDF:
   `pip install pypdf`). Si cambió el conteo de algún año, actualizar `SERIE` en `gen_banner.py` y correrlo (necesita Pillow).
   Si la publicación pertenece a un proyecto, correr también `python3 tools/proyectos/generar.py`.
5. **Revisar.** `python3 tools/publicaciones/validar.py`: tiene que terminar sin errores.
6. **Desplegar.** Copiar a la VM `publicaciones/index.html`, la carpeta `publicaciones/<anio>-<slug>/` (página y PDF),
   `sitemap.xml` e `index.html` (la portada lleva la cuenta de publicaciones).
7. **Verificar en el sitio publicado:**

   ```bash
   python3 tools/publicaciones/validar.py --remoto https://licdia.unlu.edu.ar
   curl -s https://licdia.unlu.edu.ar/publicaciones/<anio>-<slug>/ | grep "citation_"
   curl -sI https://licdia.unlu.edu.ar/publicaciones/<anio>-<slug>/<archivo>.pdf | grep -i "^HTTP\|content-type"
   ```

   La página tiene que mostrar las meta tags `citation_` y el PDF responder 200 con `Content-Type: application/pdf`.

## Reglas que no se cambian

- La URL de una publicación ya publicada no se cambia (Scholar la guarda). Si un PDF cambia de lugar, se agrega la URL
  vieja a `PDF_ANTERIORES` en `paginas.py` y se reinstala el fragmento de nginx.
- Una sola publicación por página, con el contenido en el HTML (no generado con JavaScript).
- El índice `/publicaciones/` enlaza a las páginas, no directo a los PDF.
- `robots.txt` no bloquea `/publicaciones/` ni los PDF.

## Redirecciones 301 de los PDF que cambiaron de URL

`paginas.py` escribe `redirecciones-pdf-nginx.conf` con una línea por PDF movido. Se instala en la VM con sudo, una vez
(y de nuevo cada vez que cambie):

```bash
sudo cp redirecciones-pdf-nginx.conf /etc/nginx/snippets/licdia-publicaciones.conf
# una sola vez: agregar   include snippets/licdia-publicaciones.conf;   en el server de licdia.unlu.edu.ar (puerto 443)
sudo nginx -t && sudo systemctl reload nginx
```

Mientras no esté instalado, los PDF viejos siguen en su URL anterior en la VM (el despliegue no borra archivos).

Esta carpeta (`tools/`) está excluida del deploy.
