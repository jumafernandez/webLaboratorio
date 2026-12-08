#!/usr/bin/env python3
"""Genera /proyectos/<slug>/index.html para cada proyecto de proyectos.py que tenga contenido.

Uso:  python3 tools/proyectos/generar.py

Usa la barra y el pie del blog (tools/blog/plantillas) y css/blog.css, más css/proyectos.css. Las publicaciones
vinculadas salen de tools/publicaciones/gen_pubs_data.py (campo `proyectos` de cada publicación).
"""

import html
import json
import pathlib
import string
import sys
from urllib.parse import urljoin

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(RAIZ / "tools" / "publicaciones"))

from proyectos import PERSONAS, PROYECTOS, TIPOS  # noqa: E402
from gen_pubs_data import LINEAS, PUBS, buscar_link  # noqa: E402

SITIO = "https://licdia.unlu.edu.ar"
VERSION_CSS = "2026-12-08"
TIPO_PUB = {"congreso": "Congreso", "revista": "Revista", "poster": "Póster", "libro": "Libro"}


def esc(s):
    return html.escape(html.unescape(str(s)), quote=True)


def plantilla(ruta, **vals):
    return string.Template(ruta.read_text(encoding="utf-8")).substitute(**vals)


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


def persona(clave, rol=None, institucion=None):
    nombre, foto = PERSONAS[clave]
    detalle = f'<span class="pr-rol">{esc(rol)}</span>' if rol else ""
    if institucion:
        detalle += f'<span class="pr-inst">{esc(institucion)}</span>'
    return (f'<li class="pr-persona"><img src="{foto}" alt="" loading="lazy">'
            f'<span class="pr-nombre">{esc(nombre)}</span>{detalle}</li>')


def externo(nombre, institucion, clave):
    if clave:
        return persona(clave, institucion=institucion)
    iniciales = "".join(w[0] for w in nombre.split()[:2])
    return (f'<li class="pr-persona"><span class="pr-iniciales" aria-hidden="true">{esc(iniciales)}</span>'
            f'<span class="pr-nombre">{esc(nombre)}</span><span class="pr-inst">{esc(institucion)}</span></li>')


def bloque_equipo(p):
    grupos = [("Dirección", [persona(c, rol) for c, rol in p["direccion"]])]
    if p.get("integrantes"):
        grupos.append(("Integrantes", [persona(c) for c in p["integrantes"]]))
    if p.get("colaboradores"):
        grupos.append(("Colaboradores externos", [externo(*c) for c in p["colaboradores"]]))
    cuerpo = "".join(f'<h3>{t}</h3><ul class="pr-personas">{"".join(items)}</ul>' for t, items in grupos)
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


def cuerpo(p):
    partes = ['<h2>Resumen</h2>'] + [f"<p>{esc(par)}</p>" for par in p["resumen"]]
    partes += ['<h2>Objetivos</h2>', f'<p><strong>Objetivo general.</strong> {esc(p["objetivo_general"])}</p>',
               '<p><strong>Objetivos específicos.</strong></p>',
               "<ul>" + "".join(f"<li>{esc(o)}</li>" for o in p["objetivos_especificos"]) + "</ul>"]
    if p.get("metodologia"):
        partes += ['<h2>Metodología</h2>', "<ol>" + "".join(
            f"<li><strong>{esc(t)}.</strong> {esc(d)}</li>" for t, d in p["metodologia"]) + "</ol>"]
    if p.get("resultados"):
        partes += ['<h2>Resultados esperados</h2>', "<ul>" + "".join(f"<li>{esc(r)}</li>" for r in p["resultados"]) + "</ul>"]
    return "\n".join("                    " + x for x in partes)


def ficha(p):
    filas = [("Tipo", esc(TIPOS[p["tipo"]])), ("Convocatoria", esc(p["convocatoria"])),
             ("Aprobación", esc(p["resolucion"])), ("Institución", esc(p["institucion"])),
             ("Vigencia", esc(p["vigencia"]))]
    if p.get("lineas"):
        filas.append(("Líneas de I+D", ", ".join(
            f'<a href="/publicaciones/?linea={c}">{esc(LINEAS[c])}</a>' for c in p["lineas"])))
    return "\n".join(f"                    <div><dt>{t}</dt><dd>{v}</dd></div>" for t, v in filas)


def pagina(p):
    url = f"{SITIO}/proyectos/{p['slug']}/"
    direccion = " - ".join(f"{rol}: {PERSONAS[c][0]}" for c, rol in p["direccion"])
    miembros = [PERSONAS[c][0] for c, _ in p["direccion"]] + [PERSONAS[c][0] for c in p.get("integrantes", [])]
    miembros += [n for n, _, _ in p.get("colaboradores", [])]
    ld = {"@context": "https://schema.org", "@type": "ResearchProject", "name": p["titulo"], "url": url,
          "description": p["resumen"][0], "startDate": p["inicio"], "endDate": p["fin"],
          "funder": {"@type": "Organization", "name": p["institucion"]},
          "parentOrganization": {"@type": "Organization", "name": "LICDIA - Universidad Nacional de Luján",
                                 "url": SITIO + "/"},
          "member": [{"@type": "Person", "name": n} for n in miembros]}
    corto = p["titulo"].split(":")[0]
    return plantilla(
        AQUI / "plantillas" / "proyecto.html",
        titulo=esc(p["titulo"]), titulo_corto=esc(corto), descripcion=esc(p["resumen"][0][:300]), url=url,
        jsonld=json.dumps(ld, ensure_ascii=False, indent=1), version_css=VERSION_CSS,
        tipo=p["tipo"], tipo_nombre=esc(TIPOS[p["tipo"]]),
        estado=f'{"Vigente" if p["vigente"] else "Finalizado"} - {p["inicio"][:4]}-{p["fin"][:4]}',
        convocatoria=esc(p["convocatoria"]), direccion_meta=esc(direccion),
        ficha=ficha(p), cuerpo=cuerpo(p), equipo=bloque_equipo(p), publicaciones=bloque_publicaciones(p),
        nav=(RAIZ / "tools/blog/plantillas/nav.html").read_text(encoding="utf-8").replace(" activo", ""),
        pie=(RAIZ / "tools/blog/plantillas/pie.html").read_text(encoding="utf-8"))


def main():
    validar()
    hechas = []
    for p in PROYECTOS:
        if not p.get("resumen"):
            continue
        destino = RAIZ / "proyectos" / p["slug"] / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(p), encoding="utf-8")
        hechas.append(p["slug"])
    print(f"{len(hechas)} páginas: " + ", ".join(hechas))


if __name__ == "__main__":
    main()
