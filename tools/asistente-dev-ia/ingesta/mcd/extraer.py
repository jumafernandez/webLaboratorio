"""Extrae el contenido del sitio de la Maestría en Ciencia de Datos en secciones citables para su asistente.

Lee solo el sitio publicado, así que sirve igual sobre el repo que sobre /var/www/html de la VM (ver
despliegue/reindexar.sh). Cada sección lleva la URL de su página y el ancla a la que lleva la cita:
- cada curso del plan (las tarjetas que se dan vuelta, con sus contenidos mínimos) y cada pregunta de los acordeones
  (preguntas frecuentes de la portada y de «Por qué elegirnos», cursos de la página del plan) son secciones propias;
- las tablas se escriben fila por fila con el nombre de cada columna (cuotas por perfil, recorrido de la cursada);
- el resto de cada página se parte por sus títulos de segundo nivel.
Quedan afuera la página personal (lleva la clave de cada aspirante), las de agradecimiento, las de los docentes (son
redirecciones), los formularios y lo decorativo (aria-hidden, la nube de términos y el mapa de temas, que repiten los
contenidos mínimos). Los bloques largos se cortan en tramos con el mismo título, como en las otras extracciones.

Uso: .venv/bin/python ingesta/mcd/extraer.py <raíz del sitio>   (el repo webLaboratorio o /var/www/html)
Escribe indice-mcd/secciones.json.
"""

import json
import pathlib
import re
import sys

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

RAIZ = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "ingesta"))
from extraer_sitio import limpio, tramos  # noqa: E402  (mismas reglas de corte)

BASE = "maestria-ciencia-datos"
NOMBRE = "Maestría en Ciencia de Datos"
PAGINAS = {"": NOMBRE, "plan-de-estudios": "Plan de estudios", "aranceles": "Aranceles", "requisitos": "Requisitos",
           "destinatarios": "Destinatarios", "enfoque": "Enfoque", "por-que-elegirnos": "Por qué elegirnos",
           "inscripcion-maestria-ciencia-datos": "Inscripción"}
QUITAR = ["script", "style", "nav", "footer", "form", "noscript", "iframe", "svg", "select", "input", "textarea"]
# Lo decorativo o repetido: la nube de términos y el mapa de temas repiten los contenidos mínimos de los cursos; los
# accesos a las páginas (#lic-ia) son navegación; el pedido de información (#contact) es un formulario.
OMITIR = [".mcd-terminos", ".mcd-temas", "#lic-ia", "#contact", "[hidden]", "[aria-hidden=true]", ".visually-hidden",
          ".breadcrumb", ".mcd-hero-programa", ".masthead-heading", "a.btn", "a.mcdi-btn", "#mcdiTarjeta"]
# Rótulos en línea (insignias, etiquetas): sin un espacio antes quedan pegados a la palabra anterior
EN_LINEA = ("span", "small", "sup")
BLOQUES = ("p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "br", "div", "dt", "dd", "section", "article",
           "header", "caption", "table", "ul", "ol")


def texto_de(el):
    """Texto legible: los bloques y los ítems quedan separados y los saltos de línea del HTML no cortan oraciones."""
    partes = []
    for d in el.descendants:
        if isinstance(d, Comment):
            continue
        if isinstance(d, NavigableString):
            partes.append(re.sub(r"\s+", " ", str(d)))
        elif isinstance(d, Tag) and d.name in BLOQUES:
            partes.append("\n")
        elif isinstance(d, Tag) and d.name in EN_LINEA:
            partes.append(" ")
    return "\n".join(x for x in (limpio(x) for x in "".join(partes).split("\n")) if x)


def agregar(salida, titulo, texto, url, ancla=""):
    texto = texto.strip()
    if len(texto.split()) < 6:
        return
    for k, tramo in enumerate(tramos(texto)):
        salida.append({"titulo": titulo + (f" ({k + 1})" if k else ""), "url": url, "ancla": ancla, "tipo": "texto",
                       "texto": tramo})


def tabla_en_texto(t):
    """Una línea por fila: «fila: columna valor; columna valor». Sin los nombres de las columnas, los importes de una
    tabla por perfil quedan sueltos y el modelo no sabe a qué perfil corresponde cada uno."""
    cab = [limpio(th.get_text(" ")) for th in t.select("thead th")]
    lineas = []
    cap = t.find("caption")
    if cap:
        lineas.append(limpio(cap.get_text(" ")) + ".")
    for tr in t.select("tbody tr") or t.select("tr"):
        celdas = [limpio(c.get_text(" ")) for c in tr.find_all(["th", "td"])]
        if not any(celdas):
            continue
        if cab and len(cab) == len(celdas):
            pares = [f"{h}: {v}" for h, v in zip(cab[1:], celdas[1:]) if v]
            linea = celdas[0] + (" - " + "; ".join(pares) if pares else "")
        else:
            linea = "; ".join(c for c in celdas if c)
        if tr.get("data-inst"):   # recorrido de la cursada: qué universidad dicta cada curso
            linea += f"; a cargo de: {tr['data-inst']}"
        lineas.append(linea + ".")
    return "\n".join(lineas)


def ancla_de(el):
    """El id del propio elemento o del contenedor más cercano que lo tenga (salvo el cuerpo y el menú)."""
    if el.get("id"):
        return el["id"]
    c = el.find_parent(id=True)
    return c["id"] if c and c.name != "body" and c["id"] != "navbarResponsive" else ""


def pagina(sitio, sub, salida):
    ruta = sitio / BASE / sub / "index.html" if sub else sitio / BASE / "index.html"
    html = ruta.read_text(encoding="utf-8")
    if 'http-equiv="refresh"' in html:
        return
    s = BeautifulSoup(html, "html.parser")
    for t in s(QUITAR):
        t.decompose()
    for sel in OMITIR:
        for t in s.select(sel):
            t.decompose()
    url = f"/{BASE}/{sub}/" if sub else f"/{BASE}/"
    nombre = PAGINAS[sub]

    def titulo(t):
        t = limpio(t).strip(" :")
        return nombre if not t or t.lower() == nombre.lower() else (t if not sub else f"{nombre}: {t}")

    # 1. Cursos del plan: cada tarjeta, con sus contenidos mínimos del dorso
    for f in s.select(".mcd-flip"):
        n = f.select_one(".mcd-curso-nombre")
        if not n:
            continue
        num = f.select_one(".mcd-curso-num")
        hs = f.select_one(".mcd-curso-hs")
        sub_t = f.select_one(".mcd-flip-sub")
        dorso = f.select_one(".mcd-flip-dorso")
        for x in dorso.select(".mcd-flip-eyebrow, .mcd-flip-pista") if dorso else []:
            x.decompose()
        cab = limpio(n.get_text(" "))
        etiqueta = (f"Curso {limpio(num.get_text(' '))}: " if num and limpio(num.get_text(" ")).isdigit() else "") + cab
        texto = (f"{cab}, curso del plan de estudios de la maestría"
                 + (f" ({limpio(hs.get_text(' '))})" if hs else "") + "."
                 + (f" {limpio(sub_t.get_text(' ')).rstrip('.')}." if sub_t else "")
                 + ("\nContenidos mínimos: " + texto_de(dorso) if dorso else ""))
        agregar(salida, f"Plan de estudios: {etiqueta}", texto, url, dorso.get("id", "") if dorso else "")
        f.decompose()

    # 2. Acordeones: cada pregunta o curso es una sección propia, con el título del bloque que la contiene
    for item in s.select(".accordion-item"):
        boton = item.select_one(".accordion-button") or item.select_one(".accordion-header")
        cuerpo = item.select_one(".accordion-collapse") or item.select_one(".accordion-body")
        if not boton or not cuerpo:
            continue
        q = re.sub(r"^\d+\s+", "", limpio(boton.get_text(" ")))   # sin el número del ítem
        h2 = item.find_previous("h2")
        bloque = limpio(h2.get_text(" ")) if h2 else ""
        t = titulo(bloque) if bloque and bloque.lower() != "plan de estudios" else nombre
        agregar(salida, f"{t}: {q}" if t != q else q, q + "\n" + texto_de(cuerpo), url, cuerpo.get("id", ""))
        item.decompose()
    for t in s("button"):
        t.decompose()

    # 3. Tablas: fila por fila con los nombres de las columnas
    for t in s.find_all("table"):
        d = s.new_tag("div")
        for linea in tabla_en_texto(t).split("\n"):
            p = s.new_tag("p")
            p.string = linea
            d.append(p)
        t.replace_with(d)

    # 4. El resto, partido por los h2: cada h2 abre una sección hasta el siguiente
    cuerpo = s.find("main") or s.body
    actual = {"t": "Datos generales" if not sub else "", "ancla": "containerInfo" if not sub else "", "buf": []}

    def cerrar():
        texto = "\n".join(x for x in (limpio(l) for l in "".join(actual["buf"]).split("\n")) if x)
        agregar(salida, titulo(actual["t"]), texto, url, actual["ancla"])

    for d in cuerpo.descendants:
        if isinstance(d, Tag) and d.name == "h2":
            cerrar()
            # La etiqueta «En trámite» del título pasa al texto: es un dato, no parte del nombre de la sección
            tramite = d.select_one(".tag-tramite")
            t = d.get_text(" ")
            if tramite:
                t = t.replace(tramite.get_text(), "")
            actual = {"t": t, "ancla": ancla_de(d), "buf": ["Estado: en trámite.\n"] if tramite else []}
        elif isinstance(d, Tag) and d.name in BLOQUES:
            actual["buf"].append("\n")
        elif isinstance(d, Tag) and d.name in EN_LINEA:
            actual["buf"].append(" ")
        elif isinstance(d, NavigableString) and not isinstance(d, Comment):
            if d.find_parent("h2"):
                continue
            actual["buf"].append(re.sub(r"\s+", " ", str(d)))
    cerrar()


def main():
    sitio = pathlib.Path(sys.argv[1]).expanduser()
    salida = []
    for sub in PAGINAS:
        pagina(sitio, sub, salida)
    vistos, unicas = set(), []
    for s in salida:
        clave = s["texto"][:200]
        if clave not in vistos:
            vistos.add(clave)
            unicas.append(s)
    for i, s in enumerate(unicas, 1):
        s["id"] = f"S{i}"
    destino = RAIZ / "indice-mcd"
    destino.mkdir(exist_ok=True)
    (destino / "secciones.json").write_text(json.dumps({"secciones": unicas, "videos": []}, ensure_ascii=False, indent=1),
                                            encoding="utf-8")
    palabras = sum(len(s["texto"].split()) for s in unicas)
    print(f"{len(unicas)} secciones, {palabras} palabras")


if __name__ == "__main__":
    main()
