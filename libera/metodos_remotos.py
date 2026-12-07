"""Catalogo de metodos DESDE EL SERVIDOR (regla de Brailin, 2026-11-03):
la herramienta no guarda ningun metodo; al abrir, descarga el catalogo
desde Firestore (coleccion 'liberapro_metodos') y lo muestra.

Cada metodo en el servidor es un documento con campos:
  nombre       (texto)  - nombre visible del metodo
  descripcion  (texto)  - que hace y como funciona
  marca        (texto)  - marca(s) que cubre, o 'Todas'
  modelos      (texto)  - modelos compatibles (para el buscador)
  via          (texto)  - 'Oficial gratis' | 'Codigo por IMEI (servidor)'
  costo_creditos (numero) - creditos que cuesta usarlo (0 = sin creditos)
  activo       (booleano) - si aparece en la herramienta
  orden        (numero) - posicion en la lista

Los metodos que Brailin compre se dan de alta en el servidor y aparecen
en la herramienta sin reinstalar nada.
"""

from __future__ import annotations

from .servidor import _peticion, de_documento, ErrorServidor

COLECCION_METODOS = "liberapro_metodos"


def cargar_catalogo(project_id: str, token: str) -> list[dict]:
    """Descarga los metodos activos del servidor, ordenados."""
    url = (f"https://firestore.googleapis.com/v1/projects/{project_id}"
           f"/databases/(default)/documents/{COLECCION_METODOS}?pageSize=300")
    res = _peticion(url, "GET", None, token)
    metodos = [de_documento(d) for d in res.get("documents", [])]
    metodos = [m for m in metodos if m.get("activo", True)]
    metodos.sort(key=lambda m: (m.get("orden", 99), m.get("nombre", "")))
    return metodos


def buscar_por_modelo(metodos: list[dict], texto: str) -> list[dict]:
    """'Fast checker': filtra el catalogo por modelo o marca (como la referencia)."""
    t = (texto or "").strip().lower()
    if not t:
        return list(metodos)
    return [m for m in metodos
            if t in str(m.get("modelos", "")).lower()
            or t in str(m.get("marca", "")).lower()
            or t in str(m.get("nombre", "")).lower()]
