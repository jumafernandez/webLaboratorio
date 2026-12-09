#!/usr/bin/env python3
"""Revisa las páginas de publicación como las ve un indexador (Google Scholar): meta tags obligatorias, autores en
formato "Apellido, Nombre", fecha válida, PDF accesible en el mismo directorio que la página, título y autores en la
primera página del PDF, sitemap.xml y robots.txt.

Uso:
    python3 tools/publicaciones/validar.py                                  # archivos del repo
    python3 tools/publicaciones/validar.py --remoto https://licdia.unlu.edu.ar   # el sitio publicado (curl)

Errores: lo que impide que la página se indexe bien (sale con código 1). Avisos: lo que conviene completar.
"""

import argparse
import datetime
import html
import pathlib
import re
import subprocess
import sys
import unicodedata
import urllib.request
from html.parser import HTMLParser

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))

from gen_pubs_data import PUBS, SITIO, ruta, ruta_pdf  # noqa: E402

OBLIGATORIAS = ["citation_title", "citation_author", "citation_publication_date", "citation_abstract_html_url",
                "citation_language"]
SEDE = ["citation_journal_title", "citation_conference_title", "citation_book_title", "citation_inbook_title"]
AUTOR = re.compile(r"[^,;]+, [^,;]+")


class Metas(HTMLParser):
    def __init__(self):
        super().__init__()
        self.metas, self.canonical = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("name", "").startswith("citation_"):
            self.metas.append((a["name"], a.get("content", "")))
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")


def norm(s):
    s = unicodedata.normalize("NFKD", html.unescape(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s)


def fecha_valida(f):
    m = re.fullmatch(r"(\d{4})(?:/(\d{2})/(\d{2}))?", f)
    if not m:
        return False
    if m.group(2):
        try:
            datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return False
    return 1990 <= int(m.group(1)) <= datetime.date.today().year + 1


def bajar(url, solo_cabecera=False):
    req = urllib.request.Request(url, method="HEAD" if solo_cabecera else "GET",
                                 headers={"User-Agent": "Mozilla/5.0 (licdia validar.py)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.headers.get("Content-Type", ""), (b"" if solo_cabecera else r.read())


def leer_pagina(p, remoto):
    if remoto:
        estado, tipo, cuerpo = bajar(remoto + ruta(p))
        if estado != 200 or "text/html" not in tipo:
            raise RuntimeError(f"la página responde {estado} {tipo}")
        return cuerpo.decode("utf-8")
    return (RAIZ / ruta(p).lstrip("/") / "index.html").read_text(encoding="utf-8")


def texto_pdf(p, remoto):
    """Texto de la primera página del PDF (pdftotext; si no está, pypdf)."""
    if remoto:
        _e, _t, datos = bajar(remoto + ruta_pdf(p))
    else:
        datos = (RAIZ / ruta_pdf(p).lstrip("/")).read_bytes()
    try:
        return subprocess.run(["pdftotext", "-l", "1", "-", "-"], input=datos, capture_output=True,
                              check=True).stdout.decode("utf-8", "ignore")
    except (OSError, subprocess.CalledProcessError):
        import io
        from pypdf import PdfReader
        return PdfReader(io.BytesIO(datos)).pages[0].extract_text() or ""


def revisar(p, remoto):
    errores, avisos = [], []
    k = f"{p['anio']}-{p['slug']}"
    try:
        pagina = leer_pagina(p, remoto)
    except Exception as e:  # noqa: BLE001
        return [f"{k}: no se pudo leer la página ({e})"], []
    m = Metas()
    m.feed(pagina)
    tags = {}
    for n, v in m.metas:
        tags.setdefault(n, []).append(v)
    if p.get("scholar") is False:
        if tags:
            errores.append(f"{k}: lleva meta tags citation_ y el registro dice scholar=False")
        return errores, avisos
    for n in OBLIGATORIAS:
        if not tags.get(n):
            errores.append(f"{k}: falta {n}")
    if not any(tags.get(n) for n in SEDE):
        errores.append(f"{k}: falta la revista, el congreso o el libro (citation_journal_title / conference_title / ...)")
    for a in tags.get("citation_author", []):
        if not AUTOR.fullmatch(a):
            errores.append(f"{k}: autor fuera del formato «Apellido, Nombre»: {a}")
        elif re.fullmatch(r"[^,]+, (?:[A-ZÁÉÍÓÚÑ]\.\s?)+", a):
            avisos.append(f"{k}: autor solo con iniciales: {a}")
    for f in tags.get("citation_publication_date", []):
        if not fecha_valida(f):
            errores.append(f"{k}: fecha inválida: {f}")
    url = SITIO + ruta(p)
    if tags.get("citation_abstract_html_url") != [url]:
        errores.append(f"{k}: citation_abstract_html_url no es la URL de la página")
    if m.canonical != url:
        errores.append(f"{k}: el canonical no es la URL de la página")
    if norm(tags.get("citation_title", [""])[0]) != norm(p["titulo"]):
        errores.append(f"{k}: citation_title distinto del título del registro")
    if not p.get("resumen") and not p.get("pdf"):
        avisos.append(f"{k}: sin resumen ni PDF: Scholar no indexa una página sin texto del trabajo")
    pdfs = tags.get("citation_pdf_url", [])
    if p.get("pdf"):
        if pdfs != [SITIO + ruta_pdf(p)]:
            errores.append(f"{k}: citation_pdf_url no apunta al PDF del mismo directorio")
        elif remoto:
            try:
                estado, tipo, _ = bajar(remoto + ruta_pdf(p), solo_cabecera=True)
                if estado != 200 or not tipo.startswith("application/pdf"):
                    errores.append(f"{k}: el PDF responde {estado} {tipo}")
            except Exception as e:  # noqa: BLE001
                errores.append(f"{k}: el PDF no responde ({e})")
        elif not (RAIZ / ruta_pdf(p).lstrip("/")).read_bytes().startswith(b"%PDF"):
            errores.append(f"{k}: el archivo no es un PDF")
        if not errores:
            texto = norm(texto_pdf(p, remoto))
            if not texto:
                avisos.append(f"{k}: la primera página del PDF no tiene texto seleccionable")
            else:
                titulo = norm(p["titulo"])
                if titulo[:40] not in texto:
                    avisos.append(f"{k}: el título no se lee igual en la primera página del PDF")
                faltan = [a for a, _n in p["autores"] if norm(a) not in texto]
                if faltan:
                    avisos.append(f"{k}: en la primera página del PDF no se leen los apellidos {', '.join(faltan)}")
    elif pdfs:
        errores.append(f"{k}: citation_pdf_url sin PDF en el registro")
    return errores, avisos


def revisar_sitio(remoto):
    errores = []
    if remoto:
        sitemap = bajar(remoto + "/sitemap.xml")[2].decode()
        robots = bajar(remoto + "/robots.txt")[2].decode()
    else:
        sitemap = (RAIZ / "sitemap.xml").read_text(encoding="utf-8")
        robots = (RAIZ / "robots.txt").read_text(encoding="utf-8")
    for p in PUBS:
        if f"<loc>{SITIO}{ruta(p)}</loc>" not in sitemap:
            errores.append(f"sitemap.xml: falta {ruta(p)}")
    for linea in robots.splitlines():
        regla = linea.split("#")[0].strip()
        if regla.lower().startswith("disallow:"):
            camino = regla.split(":", 1)[1].strip()
            if camino and ("/publicaciones/".startswith(camino) or camino.startswith("/publicaciones")):
                errores.append(f"robots.txt bloquea las publicaciones: {regla}")
    return errores


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--remoto", help="URL base del sitio publicado, p. ej. https://licdia.unlu.edu.ar")
    ap.add_argument("--sin-avisos", action="store_true", help="mostrar solo los errores")
    args = ap.parse_args()
    remoto = args.remoto.rstrip("/") if args.remoto else None
    errores, avisos = revisar_sitio(remoto), []
    for p in PUBS:
        e, a = revisar(p, remoto)
        errores += e
        avisos += a
    con_pdf = sum(1 for p in PUBS if p.get("pdf"))
    print(f"{len(PUBS)} publicaciones ({con_pdf} con PDF en el sitio) - {'sitio ' + remoto if remoto else 'repo local'}")
    if not args.sin_avisos and avisos:
        print(f"\nAVISOS ({len(avisos)})")
        print("\n".join("  " + a for a in avisos))
    print(f"\nERRORES ({len(errores)})")
    print("\n".join("  " + e for e in errores) if errores else "  ninguno")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
