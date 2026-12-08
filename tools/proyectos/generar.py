#!/usr/bin/env python3
"""Genera /proyectos/<slug>/index.html para cada proyecto de proyectos.py, las redirecciones de las páginas
viejas de proyectos, el bloque de proyectos de sitemap.xml y el color de las tarjetas de proyectos de la portada
(data-linea, la primera línea de I+D de cada proyecto).

Uso:  python3 tools/proyectos/generar.py

Usa la barra y el pie del blog (tools/blog/plantillas) y css/blog.css, más css/proyectos.css. Las publicaciones
vinculadas salen de tools/publicaciones/gen_pubs_data.py (campo `proyectos` de cada publicación).
"""

import html
import json
import pathlib
import re
import string
import sys
from urllib.parse import urljoin

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(RAIZ / "tools" / "publicaciones"))

from proyectos import PERSONAS, PROYECTOS, REDIRECCIONES, TIPOS  # noqa: E402
from gen_pubs_data import LINEAS, PUBS, buscar_link  # noqa: E402

SITIO = "https://licdia.unlu.edu.ar"
VERSION_CSS = "2026-12-08b"
ACTUALIZADO = "2026-12-08"  # lastmod de las páginas de proyectos en sitemap.xml
TIPO_PUB = {"congreso": "Congreso", "revista": "Revista", "poster": "Póster", "libro": "Libro"}
SANGRIA = "                    "


def esc(s):
    return html.escape(html.unescape(str(s)), quote=True)


def plantilla(nombre, **vals):
    return string.Template((AQUI / "plantillas" / nombre).read_text(encoding="utf-8")).substitute(**vals)


def miembros(p):
    return [m for _, grupo in p.get("equipo", []) for m in grupo]


def nombre(m):
    return PERSONAS[m["clave"]][0] if "clave" in m else m["nombre"]


def validar():
    slugs = [p["slug"] for p in PROYECTOS]
    if len(set(slugs)) != len(slugs):
        raise SystemExit("hay dos proyectos con el mismo slug")
    for p in PUBS:
        for s in p.get("proyectos", []):
            if s not in slugs:
                raise SystemExit(f"la publicación «{p['titulo'][:60]}» apunta a un proyecto que no existe: {s}")
    for p in PROYECTOS:
        for clave in p.get("lineas", []):
            if clave not in LINEAS:
                raise SystemExit(f"{p['slug']}: línea desconocida {clave}")
        for m in miembros(p):
            if "clave" in m and m["clave"] not in PERSONAS:
                raise SystemExit(f"{p['slug']}: persona desconocida {m['clave']}")
    for vieja, slug in REDIRECCIONES.items():
        if slug not in slugs:
            raise SystemExit(f"la redirección de /{vieja}/ apunta a un proyecto que no existe: {slug}")


def persona(m):
    detalle = f'<span class="pr-rol">{esc(m["rol"])}</span>' if m.get("rol") else ""
    if m.get("inst"):
        detalle += f'<span class="pr-inst">{esc(m["inst"])}</span>'
    if "clave" in m:
        foto = f'<img src="{PERSONAS[m["clave"]][1]}" alt="" loading="lazy">'
    else:
        palabras = [w for w in m["nombre"].split() if not w.endswith(".")]  # sin el título (Mg., Lic.)
        iniciales = palabras[0][0] + (palabras[-1][0] if len(palabras) > 1 else "")
        foto = f'<span class="pr-iniciales" aria-hidden="true">{esc(iniciales)}</span>'
    return f'<li class="pr-persona">{foto}<span class="pr-nombre">{esc(nombre(m))}</span>{detalle}</li>'


def bloque_equipo(p):
    cuerpo = "".join(f'<h3>{esc(t)}</h3><ul class="pr-personas">{"".join(persona(m) for m in grupo)}</ul>'
                     for t, grupo in p.get("equipo", []))
    return f'                <section class="pr-seccion" id="equipo"><h2>Equipo</h2>{cuerpo}</section>'


def bloque_publicaciones(p):
    pubs = [x for x in PUBS if p["slug"] in x.get("proyectos", [])]
    if not pubs:
        return ""
    items = []
    for x in pubs:  # PUBS ya viene de la más nueva a la más vieja
        acciones = []
        link = buscar_link(x["titulo"], x.get("venue", ""))
        if link:
            acciones.append(f'<a href="{esc(link[0])}" target="_blank" rel="noopener">{esc(link[1])}</a>')
        if x.get("pdf"):
            # las rutas de gen_pubs_data son relativas a /publicaciones/
            acciones.append(f'<a href="{esc(urljoin("/publicaciones/", x["pdf"]))}" target="_blank" rel="noopener">'
                            f'{"Póster" if x["tipo"] == "poster" else "Texto completo"} (PDF)</a>')
        estado = f' <span class="pr-estado">{esc(x["estado"])}</span>' if x.get("estado") else ""
        items.append(
            f'<li><span class="pr-pub-tipo">{TIPO_PUB[x["tipo"]]} - {x["anio"]}</span>'
            f'<span class="pr-pub-titulo">{esc(x["titulo"])}</span>{estado}'
            f'<span class="pr-pub-autores">{esc(x["autores"])}</span>'
            f'<span class="pr-pub-sede">{esc(x["venue"])}</span>'
            + (f'<span class="pr-pub-acciones">{" - ".join(acciones)}</span>' if acciones else "")
            + "</li>")
    return (f'                <section class="pr-seccion" id="publicaciones"><h2>Publicaciones vinculadas</h2>'
            f'<ol class="pr-pubs">{"".join(items)}</ol>'
            f'<p class="pr-mas"><a href="/publicaciones/">Todas las publicaciones del laboratorio</a></p></section>')


def lista(items, ordenada=False):
    etiqueta = "ol" if ordenada else "ul"
    return f"<{etiqueta}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{etiqueta}>"


def parrafos(valor):
    """Párrafos de un campo: un texto, un par (rótulo, texto) o una lista de ambos."""
    if not valor:
        return []
    if isinstance(valor, (str, tuple)):
        valor = [valor]
    return [f"<p><strong>{esc(x[0])}</strong> {esc(x[1])}</p>" if isinstance(x, tuple) else f"<p>{esc(x)}</p>"
            for x in valor]


def cuerpo(p):
    partes = []
    if p.get("resumen"):
        partes.append(f'<h2>{esc(p.get("resumen_rotulo", "Resumen"))}</h2>')
        if p.get("resumen_cita"):
            partes.append(f'<blockquote>{"".join(parrafos(p["resumen"]))}<footer>{esc(p["resumen_cita"])}</footer>'
                          '</blockquote>')
        else:
            partes += parrafos(p["resumen"])
    if any(p.get(c) for c in ("objetivo_general", "objetivos_texto", "objetivos_especificos", "objetivos_lista")):
        partes.append("<h2>Objetivos</h2>")
        general = p.get("objetivo_general") or []
        general = [general] if isinstance(general, str) else general
        if general:
            partes.append(f"<p><strong>Objetivo general.</strong> {esc(general[0])}</p>")
            partes += parrafos(general[1:])
        partes += parrafos(p.get("objetivos_texto"))
        if p.get("objetivos_especificos"):
            partes.append("<p><strong>Objetivos específicos.</strong></p>")
            partes.append(lista(esc(o) for o in p["objetivos_especificos"]))
        if p.get("objetivos_lista"):
            partes.append(lista(esc(o) for o in p["objetivos_lista"]))
        partes += parrafos(p.get("objetivos_cierre"))
    if p.get("metodologia") or p.get("metodologia_texto"):
        partes.append(f'<h2>{esc(p.get("metodologia_rotulo", "Metodología"))}</h2>')
        partes += parrafos(p.get("metodologia_texto"))
        etapas = p.get("metodologia", [])
        if etapas and isinstance(etapas[0], tuple):
            partes.append(lista((f"<strong>{esc(t)}.</strong> {esc(d)}" for t, d in etapas), ordenada=True))
        elif etapas:
            partes.append(lista((esc(x) for x in etapas), ordenada=p.get("metodologia_ordenada", False)))
        partes += parrafos(p.get("metodologia_cierre"))
    if p.get("resultados") or p.get("resultados_texto"):
        partes.append("<h2>Resultados esperados</h2>")
        partes += parrafos(p.get("resultados_texto"))
        if p.get("resultados"):
            partes.append(lista(esc(r) for r in p["resultados"]))
        partes += parrafos(p.get("resultados_cierre"))
    for s in p.get("secciones", []):
        partes.append(f'<h2 id="{s["id"]}">{esc(s["titulo"])}</h2>{s["html"]}')
    if p.get("enlaces"):
        partes += ['<h2 id="enlaces">Enlaces</h2>', lista(
            f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a>' for t, u in p["enlaces"])]
    return "\n".join(SANGRIA + x for x in partes)


def estado(p):
    texto = "Vigente" if p["vigente"] else "Finalizado"
    if p.get("inicio") and p.get("fin"):
        texto += f' - {p["inicio"][:4]}-{p["fin"][:4]}'
    return texto


def ficha(p):
    filas = [("Tipo", esc(TIPOS[p["tipo"]])), ("Convocatoria", esc(p["convocatoria"]))]
    if p.get("resolucion"):
        filas.append((p.get("resolucion_rotulo", "Aprobación"), esc(p["resolucion"])))
    if p.get("institucion"):
        filas.append(("Institución", esc(p["institucion"])))
    if p.get("articulacion"):
        filas.append(("Articulación", esc(p["articulacion"])))
    if p.get("vigencia"):
        filas.append(("Vigencia", esc(p["vigencia"])))
    filas += [(r, esc(t)) for r, t in p.get("ficha_extra", [])]
    if p.get("lineas"):
        filas.append(("Líneas de I+D", ", ".join(
            f'<a href="/publicaciones/?linea={c}">{esc(LINEAS[c])}</a>' for c in p["lineas"])))
    return "\n".join(f"                    <div><dt>{esc(t)}</dt><dd>{v}</dd></div>" for t, v in filas)


def descripcion(p):
    general = p.get("objetivo_general")
    if p.get("resumen"):
        texto = p["resumen"][0]
    elif general:
        texto = general if isinstance(general, str) else general[0]
    else:
        texto = f'{TIPOS[p["tipo"]]} del LICDIA (Universidad Nacional de Luján). {p["convocatoria"]}.'
    texto = texto[1] if isinstance(texto, tuple) else texto
    return texto if len(texto) <= 300 else texto[:297].rsplit(" ", 1)[0] + "…"


def pagina(p):
    url = f"{SITIO}/proyectos/{p['slug']}/"
    con_rol = [m for m in miembros(p) if m.get("rol")]
    meta = " - ".join(f'{m["rol"]}: {nombre(m)}' for m in con_rol)
    ld = {"@context": "https://schema.org", "@type": "ResearchProject", "name": p["titulo"], "url": url,
          "description": descripcion(p)}
    if p.get("inicio"):
        ld["startDate"] = p["inicio"]
    if p.get("fin"):
        ld["endDate"] = p["fin"]
    if p.get("institucion"):
        ld["funder"] = {"@type": "Organization", "name": p["institucion"]}
    ld["parentOrganization"] = {"@type": "Organization", "name": "LICDIA - Universidad Nacional de Luján",
                                "url": SITIO + "/"}
    ld["member"] = [{"@type": "Person", "name": nombre(m)} for m in miembros(p)]
    return plantilla(
        "proyecto.html",
        titulo=esc(p["titulo"]), titulo_corto=esc(p["titulo"].split(":")[0]), descripcion=esc(descripcion(p)),
        url=url, jsonld=json.dumps(ld, ensure_ascii=False, indent=1), version_css=VERSION_CSS,
        tipo=p["tipo"], tipo_nombre=esc(TIPOS[p["tipo"]]), estado=estado(p),
        convocatoria=esc(p["convocatoria"]),
        direccion_meta=f'<p class="bl-meta">{esc(meta)}</p>' if meta else "",
        ficha=ficha(p), cuerpo=cuerpo(p), equipo=bloque_equipo(p), publicaciones=bloque_publicaciones(p),
        nav=(RAIZ / "tools/blog/plantillas/nav.html").read_text(encoding="utf-8").replace(" activo", ""),
        pie=(RAIZ / "tools/blog/plantillas/pie.html").read_text(encoding="utf-8"))


def reemplazar_bloque(ruta, bloque):
    texto = ruta.read_text(encoding="utf-8")
    m = re.search(r"[ \t]*<!-- PROYECTOS:INICIO.*?<!-- PROYECTOS:FIN -->", texto, re.S)
    if not m:
        raise SystemExit(f"{ruta}: faltan las marcas <!-- PROYECTOS:INICIO --> y <!-- PROYECTOS:FIN -->")
    ruta.write_text(texto[:m.start()] + bloque + texto[m.end():], encoding="utf-8")


def colorear_tarjetas(ruta):
    """Pone en cada tarjeta de proyecto de la portada data-linea con su primera línea de I+D (el color lo da
    css/que-hacemos.css); sin línea, la tarjeta queda con el color general. Corta si falta la tarjeta de un proyecto."""
    texto = ruta.read_text(encoding="utf-8")
    for p in PROYECTOS:
        patron = re.compile(r'<a class="qh-proy"(?: data-linea="[a-z]+")? href="/proyectos/' + re.escape(p["slug"]) + '/"')
        if len(patron.findall(texto)) != 1:
            raise SystemExit(f"{ruta}: no hay una (y solo una) tarjeta para /proyectos/{p['slug']}/")
        linea = f' data-linea="{p["lineas"][0]}"' if p.get("lineas") else ""
        texto = patron.sub(f'<a class="qh-proy"{linea} href="/proyectos/{p["slug"]}/"', texto)
    ruta.write_text(texto, encoding="utf-8")


def main():
    validar()
    por_slug = {p["slug"]: p for p in PROYECTOS}
    for p in PROYECTOS:
        destino = RAIZ / "proyectos" / p["slug"] / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(p), encoding="utf-8")
    for vieja, slug in REDIRECCIONES.items():
        (RAIZ / vieja / "index.html").write_text(plantilla(
            "redireccion.html", titulo=esc(por_slug[slug]["titulo"]), destino=f"/proyectos/{slug}/",
            canonical=f"{SITIO}/proyectos/{slug}/"), encoding="utf-8")
    lineas = ["  <!-- PROYECTOS:INICIO (lo escribe tools/proyectos/generar.py) -->"]
    lineas += [f"  <url><loc>{SITIO}/proyectos/{p['slug']}/</loc><priority>0.6</priority>"
               f"<lastmod>{ACTUALIZADO}</lastmod></url>" for p in PROYECTOS]
    lineas.append("  <!-- PROYECTOS:FIN -->")
    reemplazar_bloque(RAIZ / "sitemap.xml", "\n".join(lineas))
    colorear_tarjetas(RAIZ / "index.html")
    print(f"{len(PROYECTOS)} páginas, {len(REDIRECCIONES)} redirecciones, sitemap.xml y colores de las tarjetas")


if __name__ == "__main__":
    main()
