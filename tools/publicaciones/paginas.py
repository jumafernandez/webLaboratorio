#!/usr/bin/env python3
"""Genera una página por publicación en /publicaciones/<anio>-<slug>/index.html, con las meta tags Highwire Press que
leen Google Scholar y otros indexadores; el bloque de publicaciones de sitemap.xml; y las redirecciones 301 de los PDF
que cambiaron de lugar, como fragmento de nginx (redirecciones-pdf-nginx.conf, lo instala alguien con sudo en la VM).

Uso:  python3 tools/publicaciones/paginas.py   (también lo llama render_pubs.py al final)

Los datos salen de gen_pubs_data.py (PUBS) y de enriquecer.py (idioma y palabras clave). Si está instalado pypdf,
completa además el título y los autores en los metadatos internos de cada PDF publicado. Usa la barra y el pie del
blog (tools/blog/plantillas), css/blog.css, css/proyectos.css y css/publicacion.css.
"""

import html
import json
import pathlib
import re
import string
import sys
import unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))

import enriquecer as E  # noqa: E402
from gen_pubs_data import LINEAS, PUBS, SITIO, autores_cita, buscar_link, ruta, ruta_pdf  # noqa: E402

VERSION_CSS = "2026-12-09b"
TIPO = {"congreso": "Congreso", "revista": "Revista", "poster": "Póster", "libro": "Libro"}
IDIOMA = {"es": "Español", "en": "Inglés"}
SANGRIA = "                    "

# PDF que estaban en otra URL antes de tener página propia: URL vieja -> "<anio>-<slug>" de la publicación.
# Las URL viejas tienen que seguir respondiendo: el fragmento de nginx las redirige (301) al PDF nuevo.
PDF_ANTERIORES = {
    "/assets/poster-peft-vs-galore-nlp-school-2026.pdf": "2026-peft-vs-galore-nlp-school",
    "/assets/posters/jornadas-2026/contabilidad-pymes.pdf": "2026-contabilidad-pymes-jornadas",
    "/assets/posters/jornadas-2026/credenciales-soulbound.pdf": "2026-credenciales-soulbound-jornadas",
    "/assets/posters/jornadas-2026/embeddings-turnos.pdf": "2026-embeddings-turnos-jornadas",
    "/assets/posters/jornadas-2026/inferhive.pdf": "2026-inferhive-jornadas",
    "/assets/posters/jornadas-2026/lidia.pdf": "2026-lidia-jornadas",
    "/assets/posters/jornadas-2026/peft-vs-fft.pdf": "2026-peft-vs-fft-jornadas",
    "/assets/posters/jornadas-2026/rag-sudocu.pdf": "2026-rag-sudocu-jornadas",
    "/assets/posters/jornadas-2026/reclamos-distribuidoras.pdf": "2026-reclamos-distribuidoras-jornadas",
    "/assets/posters/jornadas-2026/restauracion-fachadas.pdf": "2026-restauracion-fachadas-jornadas",
    "/assets/posters/jornadas-2026/suelos-geoespaciales.pdf": "2026-suelos-geoespaciales-jornadas",
    "/publicaciones/pdf/abandono-unlu-wicc2023.pdf": "2023-abandono-unlu-wicc",
    "/publicaciones/pdf/defense-in-depth-jcc2026.pdf": "2026-defense-in-depth-jcc",
    "/publicaciones/pdf/dm-ai-cacic2026.pdf": "2026-dm-ai",
    "/publicaciones/pdf/rag-gmp-cacic2026.pdf": "2026-rag-auditorias-gmp",
    "/publicaciones/pdf/rag-sudocu-cacic2026.pdf": "2026-rag-sudocu",
    "/publicaciones/pdf/remembering-the-flow-cacic2026.pdf": "2026-remembering-the-flow",
}


def esc(s):
    return html.escape(html.unescape(str(s)), quote=True)


def plano(s):
    return html.unescape(str(s))


def clave(p):
    return f"{p['anio']}-{p['slug']}"


def meta_de(p):
    meta = E.buscar_meta(p["titulo"])
    if meta is None:
        raise SystemExit(f"falta en enriquecer.py (META): {p['titulo'][:60]}")
    area, idioma, _sede, tags = meta
    return area, idioma, tags


def paginas_rango(p):
    m = re.fullmatch(r"(\w+)\s*-\s*(\w+)", p.get("paginas", ""))
    return (m.group(1), m.group(2)) if m else (p.get("paginas"), None)


def nombre_natural(a):
    apellido, nombre = a
    return f"{nombre} {apellido}"


def lista_natural(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " y " + items[-1]


# ------------------------------------------------------------------ validación de los registros
FECHA = re.compile(r"\d{4}(/\d{2}/\d{2})?")


def validar():
    vistos = set()
    for p in PUBS:
        k = clave(p) if "slug" in p else p["titulo"][:50]
        for campo in ("slug", "anio", "tipo", "titulo", "autores", "venue"):
            if not p.get(campo):
                raise SystemExit(f"{k}: falta {campo}")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p["slug"]):
            raise SystemExit(f"{k}: el slug va en minúsculas, sin acentos, con guiones")
        if k in vistos:
            raise SystemExit(f"{k}: hay dos publicaciones con el mismo año y slug")
        vistos.add(k)
        if p["tipo"] not in TIPO:
            raise SystemExit(f"{k}: tipo desconocido {p['tipo']}")
        for a in p["autores"]:
            if not (isinstance(a, tuple) and len(a) == 2 and all(x.strip() for x in a)):
                raise SystemExit(f"{k}: cada autor va como (apellido, nombre): {a!r}")
        fecha = p.get("fecha_pub", str(p["anio"]))
        if not FECHA.fullmatch(fecha):
            raise SystemExit(f"{k}: fecha_pub va como AAAA/MM/DD (o se omite y va el año): {fecha}")
        if not any(p.get(c) for c in ("evento", "revista", "libro")):
            raise SystemExit(f"{k}: falta evento, revista o libro")
        if p.get("pdf"):
            if not re.fullmatch(r"[a-z0-9]+([-_.][a-z0-9]+)*\.pdf", p["pdf"]):
                raise SystemExit(f"{k}: el PDF va sin espacios ni mayúsculas ni caracteres especiales: {p['pdf']}")
            if not (RAIZ / ruta_pdf(p).lstrip("/")).is_file():
                raise SystemExit(f"{k}: no está el PDF en {ruta_pdf(p)}")
        for c in p.get("lineas", []):
            if c not in LINEAS:
                raise SystemExit(f"{k}: línea desconocida {c}")
        meta_de(p)
    claves = {clave(p) for p in PUBS}
    for vieja, destino in PDF_ANTERIORES.items():
        if destino not in claves:
            raise SystemExit(f"PDF_ANTERIORES: {vieja} apunta a una publicación que no existe: {destino}")


# ------------------------------------------------------------------ cabecera: Highwire Press y JSON-LD
def highwire(p):
    if p.get("scholar") is False:
        return "    <!-- sin meta tags citation_: no es un trabajo escrito -->"
    _area, idioma, tags = meta_de(p)
    t = [("citation_title", plano(p["titulo"]))]
    t += [("citation_author", f"{a}, {n}") for a, n in p["autores"]]
    t.append(("citation_publication_date", p.get("fecha_pub", str(p["anio"]))))
    if p.get("revista"):
        t.append(("citation_journal_title", p["revista"]))
        for campo, tag in (("volumen", "citation_volume"), ("numero", "citation_issue")):
            if p.get(campo):
                t.append((tag, p[campo]))
    elif p.get("evento"):
        t.append(("citation_conference_title", p["evento"]))
    if p.get("libro"):
        t.append(("citation_book_title" if p["tipo"] == "libro" else "citation_inbook_title", p["libro"]))
    primera, ultima = paginas_rango(p)
    if primera:
        t.append(("citation_firstpage", primera))
    if ultima:
        t.append(("citation_lastpage", ultima))
    for campo in ("isbn", "issn", "doi"):
        if p.get(campo):
            t.append((f"citation_{campo}", p[campo]))
    if p.get("editorial"):
        t.append(("citation_publisher", p["editorial"]))
    if p.get("pdf"):
        t.append(("citation_pdf_url", SITIO + ruta_pdf(p)))
    t.append(("citation_abstract_html_url", SITIO + ruta(p)))
    t.append(("citation_language", idioma))
    if tags:
        t.append(("citation_keywords", "; ".join(tags)))
    return "\n".join(f'    <meta name="{n}" content="{esc(v)}" />' for n, v in t)


def jsonld(p):
    _area, idioma, tags = meta_de(p)
    tipo = "Book" if p["tipo"] == "libro" else "ScholarlyArticle" if p.get("scholar") is not False else "CreativeWork"
    ld = {"@context": "https://schema.org", "@type": tipo, "name": plano(p["titulo"]),
          "url": SITIO + ruta(p), "datePublished": p.get("fecha_pub", str(p["anio"])).replace("/", "-"),
          "inLanguage": idioma}
    rol = "editor" if p.get("editores") else "author"
    ld[rol] = [{"@type": "Person", "familyName": a, "givenName": n, "name": nombre_natural((a, n))}
               for a, n in p["autores"]]
    if p.get("resumen"):
        ld["abstract"] = p["resumen"]
    if tags:
        ld["keywords"] = ", ".join(tags)
    if p.get("revista"):
        ld["isPartOf"] = {"@type": "Periodical", "name": p["revista"]}
        if p.get("issn"):
            ld["isPartOf"]["issn"] = p["issn"]
    elif p.get("libro") and p["tipo"] != "libro":
        ld["isPartOf"] = {"@type": "Book", "name": p["libro"]}
    elif p.get("evento"):
        ld["isPartOf"] = {"@type": "Event", "name": p["evento"]}
    if p.get("isbn"):
        ld["isbn"] = p["isbn"]
    if p.get("paginas"):
        ld["pagination"] = p["paginas"]
    if p.get("editorial"):
        ld["publisher"] = {"@type": "Organization", "name": p["editorial"]}
    if p.get("doi"):
        ld["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": p["doi"]}
    if p.get("pdf"):
        ld["encoding"] = {"@type": "MediaObject", "encodingFormat": "application/pdf",
                          "contentUrl": SITIO + ruta_pdf(p)}
    return json.dumps(ld, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ cuerpo de la página
def acciones(p):
    botones = []
    if p.get("pdf"):
        texto = p.get("pdf_rotulo") or ("Póster (PDF)" if p["tipo"] == "poster" else "Texto completo (PDF)")
        botones.append(f'<a class="pb-boton pb-boton-pdf" href="{esc(ruta_pdf(p))}">'
                       f'<i class="fas fa-file-pdf"></i> {texto}</a>')
    link = buscar_link(p["titulo"], p.get("venue", ""))
    if link:
        botones.append(f'<a class="pb-boton" href="{esc(link[0])}" target="_blank" rel="noopener">'
                       f'<i class="fas fa-up-right-from-square"></i> {esc(link[1])}</a>')
    if not botones:
        return ""
    return f'                <p class="pb-acciones">{"".join(botones)}</p>'


def version_publicada(p):
    """Dónde está publicado el trabajo fuera del sitio (repositorio, revista o editorial), según LINKS."""
    link = buscar_link(p["titulo"], p.get("venue", ""))
    if not link:
        return None
    url, etiqueta = link
    if "sedici.unlp.edu.ar" in url:
        texto = "Libro de actas, en SEDICI (UNLP)" if etiqueta == "Libro de actas" else "SEDICI, repositorio de la UNLP"
    else:
        texto = p.get("revista") or p.get("editorial") or etiqueta
    return texto, url


def ficha(p):
    _area, idioma, _tags = meta_de(p)
    filas = [("Tipo", esc(TIPO[p["tipo"]]))]
    if p.get("revista"):
        filas.append(("Revista", esc(p["revista"])))
        if p.get("evento"):
            filas.append(("Evento", esc(p["evento"])))
    elif p.get("evento"):
        filas.append(("Evento", esc(p["evento"])))
    if p.get("libro"):
        filas.append(("Libro" if p["tipo"] != "libro" else "Título del libro", esc(p["libro"])))
    publicada = version_publicada(p)
    if publicada:
        filas.append(("Versión publicada", f'<a href="{esc(publicada[1])}" target="_blank" rel="noopener">'
                                           f'{esc(publicada[0])} <i class="fas fa-up-right-from-square"></i></a>'))
    if p.get("lugar"):
        filas.append(("Lugar", esc(p["lugar"])))
    filas.append(("Fecha", esc(p["fecha"])))
    vol = " - ".join(x for x in (p.get("volumen") and f"Vol. {p['volumen']}", p.get("numero") and f"Núm. {p['numero']}") if x)
    if vol:
        filas.append(("Volumen y número", esc(vol)))
    if p.get("paginas"):
        filas.append(("Páginas", esc(p["paginas"])))
    if p.get("editorial"):
        filas.append(("Editorial", esc(p["editorial"])))
    if p.get("isbn"):
        filas.append(("ISBN", esc(p["isbn"])))
    if p.get("issn"):
        filas.append(("ISSN", esc(p["issn"])))
    if p.get("doi"):
        filas.append(("DOI", f'<a href="https://doi.org/{esc(p["doi"])}" target="_blank" rel="noopener">{esc(p["doi"])}</a>'))
    filas.append(("Idioma", IDIOMA[idioma]))
    if p.get("lineas"):
        filas.append(("Líneas de I+D", ", ".join(
            f'<a href="/publicaciones/?linea={c}">{esc(LINEAS[c])}</a>' for c in p["lineas"])))
    if p.get("proyectos"):
        filas.append(("Proyectos", ", ".join(f'<a href="/proyectos/{s}/">{esc(nombre_proyecto(s))}</a>'
                                              for s in p["proyectos"])))
    return "\n".join(f"                    <div><dt>{esc(t)}</dt><dd>{v}</dd></div>" for t, v in filas)


def nombre_proyecto(slug):
    sys.path.insert(0, str(RAIZ / "tools" / "proyectos"))
    from proyectos import PROYECTOS  # noqa: E402
    for x in PROYECTOS:
        if x["slug"] == slug:
            return x["titulo"].split(":")[0]
    raise SystemExit(f"proyecto desconocido: {slug}")


def cita(p):
    return f"{autores_cita(p)} ({p['anio']}). {plano(p['titulo'])}. {plano(p['venue'])}."


def bibtex(p):
    primer = p["autores"][0][0].split()[0].lower()
    primer = unicodedata.normalize("NFKD", html.unescape(primer))
    primer = re.sub(r"[^a-z]", "", primer.encode("ascii", "ignore").decode()) or "licdia"
    clave_bib = f"{primer}{p['anio']}{p['slug'].split('-')[0]}"
    tipo = {"revista": "article", "libro": "book"}.get(p["tipo"], "inproceedings")
    autores = " and ".join(f"{a}, {n}" for a, n in p["autores"])
    campos = [("title", plano(p["titulo"])), ("editor" if p.get("editores") else "author", autores),
              ("year", str(p["anio"]))]
    if p.get("revista"):
        campos.append(("journal", p["revista"]))
    elif p["tipo"] != "libro":
        campos.append(("booktitle", p.get("libro") or p.get("evento")))
    for campo, bib in (("volumen", "volume"), ("numero", "number"), ("paginas", "pages"), ("editorial", "publisher"),
                       ("isbn", "isbn"), ("issn", "issn"), ("doi", "doi")):
        if p.get(campo):
            campos.append((bib, p[campo].replace("-", "--") if campo == "paginas" else p[campo]))
    campos.append(("url", SITIO + ruta(p)))
    return f"@{tipo}{{{clave_bib},\n" + ",\n".join(f"  {k} = {{{v}}}" for k, v in campos) + "\n}"


def cuerpo(p):
    _area, idioma, tags = meta_de(p)
    partes = []
    if p.get("resumen"):
        lang = ' lang="en"' if idioma == "en" else ""
        partes += ['<h2>Resumen</h2>', f"<p{lang}>{esc(p['resumen'])}</p>"]
    if tags:
        partes.append('<p class="pb-tags">' + "".join(f'<span>{esc(x)}</span>' for x in tags) + "</p>")
    if p.get("nota"):
        partes.append(f'<p class="pb-nota">{esc(p["nota"])}</p>')
    partes += ['<h2>Cómo citar</h2>', f'<p class="pb-cita">{esc(cita(p))}</p>',
               f'<details class="pb-bibtex"><summary>BibTeX</summary><pre>{esc(bibtex(p))}</pre></details>']
    return "\n".join(SANGRIA + x for x in partes)


def descripcion(p):
    texto = p.get("resumen") or f"{autores_cita(p)} ({p['anio']}). {plano(p['venue'])}."
    return texto if len(texto) <= 300 else texto[:297].rsplit(" ", 1)[0] + "…"


def pagina(p):
    _area, idioma, _tags = meta_de(p)
    nav = (RAIZ / "tools/blog/plantillas/nav.html").read_text(encoding="utf-8").replace(" activo", "")
    nav = nav.replace('<a class="nav-link" href="/publicaciones/">', '<a class="nav-link activo" href="/publicaciones/">')
    estado = f'<span class="pb-estado">{esc(p["estado"])}</span>' if p.get("estado") else ""
    sufijo = " (eds.)" if p.get("editores") else ""
    plantilla = string.Template((AQUI / "plantillas" / "publicacion.html").read_text(encoding="utf-8"))
    return plantilla.substitute(
        titulo=esc(p["titulo"]), titulo_corto=esc(plano(p["titulo"]).split(":")[0]), descripcion=esc(descripcion(p)),
        url=SITIO + ruta(p), highwire=highwire(p), jsonld=jsonld(p), version_css=VERSION_CSS,
        tipo_nombre=esc(TIPO[p["tipo"]]), anio=p["anio"], estado=estado,
        lang_titulo=' lang="en"' if idioma == "en" else "",
        autores=esc(lista_natural(nombre_natural(a) for a in p["autores"])) + sufijo, venue=esc(p["venue"]),
        acciones=acciones(p), ficha=ficha(p), cuerpo=cuerpo(p), nav=nav,
        pie=(RAIZ / "tools/blog/plantillas/pie.html").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ sitemap, nginx y metadatos de los PDF
def reemplazar_bloque(ruta_archivo, bloque):
    texto = ruta_archivo.read_text(encoding="utf-8")
    m = re.search(r"[ \t]*<!-- PUBLICACIONES:INICIO.*?<!-- PUBLICACIONES:FIN -->", texto, re.S)
    if not m:
        raise SystemExit(f"{ruta_archivo}: faltan las marcas <!-- PUBLICACIONES:INICIO --> y <!-- PUBLICACIONES:FIN -->")
    ruta_archivo.write_text(texto[:m.start()] + bloque + texto[m.end():], encoding="utf-8")


def nginx():
    por_clave = {clave(p): p for p in PUBS}
    lineas = ["# Redirecciones 301 de los PDF de publicaciones que cambiaron de URL. Lo genera tools/publicaciones/paginas.py:",
              "# no editar a mano. Se instala una vez en la VM (sudo) como /etc/nginx/snippets/licdia-publicaciones.conf",
              "# con un `include snippets/licdia-publicaciones.conf;` en el server de licdia.unlu.edu.ar (puerto 443).", ""]
    for vieja, destino in sorted(PDF_ANTERIORES.items()):
        lineas.append(f"location = {vieja} {{ return 301 {ruta_pdf(por_clave[destino])}; }}")
    (AQUI / "redirecciones-pdf-nginx.conf").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def xmp_titulo(lector):
    """Título del XMP del PDF; None si no tiene XMP; '' si el XMP está roto."""
    try:
        xmp = lector.xmp_metadata
    except Exception:  # noqa: BLE001 - XMP mal formado
        return ""
    if xmp is None:
        return None
    return (xmp.dc_title or {}).get("x-default", "")


def metadatos_pdf():
    """Título y autores en los metadatos internos de cada PDF (diccionario Info). Si el PDF trae además un XMP con
    otro título (p. ej. el de la plantilla del póster), lo saca, para que no haya dos títulos distintos.
    Solo reescribe los PDF que difieren; el contenido de las páginas no cambia."""
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        print("aviso: sin pypdf no se revisan los metadatos internos de los PDF (pip install pypdf)")
        return 0
    cambiados = 0
    for p in PUBS:
        if not p.get("pdf"):
            continue
        archivo = RAIZ / ruta_pdf(p).lstrip("/")
        titulo = plano(p["titulo"])
        autores = "; ".join(nombre_natural(a) for a in p["autores"])
        lector = PdfReader(archivo)
        info = lector.metadata or {}
        xmp = xmp_titulo(lector)
        if info.get("/Title") == titulo and info.get("/Author") == autores and xmp in (None, titulo):
            continue
        w = PdfWriter(clone_from=archivo)
        w.add_metadata({"/Title": titulo, "/Author": autores})
        if xmp not in (None, titulo) and "/Metadata" in w.root_object:
            del w.root_object["/Metadata"]
        with open(archivo, "wb") as f:
            w.write(f)
        cambiados += 1
    return cambiados


def main():
    validar()
    for p in PUBS:
        destino = RAIZ / ruta(p).lstrip("/") / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(p), encoding="utf-8")
    lineas = ["  <!-- PUBLICACIONES:INICIO (lo escribe tools/publicaciones/paginas.py) -->"]
    lineas += [f"  <url><loc>{SITIO}{ruta(p)}</loc><priority>0.6</priority></url>" for p in PUBS]
    lineas.append("  <!-- PUBLICACIONES:FIN -->")
    reemplazar_bloque(RAIZ / "sitemap.xml", "\n".join(lineas))
    nginx()
    n = metadatos_pdf()
    print(f"{len(PUBS)} páginas de publicación, sitemap.xml, {len(PDF_ANTERIORES)} redirecciones de PDF para nginx"
          + (f", metadatos completados en {n} PDF" if n else ""))


if __name__ == "__main__":
    main()
