"""Sistema de metodos de liberacion por modulos.

Cada metodo vive en su propio archivo dentro de este paquete y expone un
diccionario METODO con: id, nombre, descripcion. La herramienta descubre
los metodos automaticamente al arrancar: para agregar uno nuevo basta con
crear un archivo nuevo aqui (copiar uno existente como plantilla) y la
interfaz lo mostrara solo, sin tocar el resto del programa.
"""

from __future__ import annotations

import importlib
import pkgutil


def descubrir_metodos() -> list[dict]:
    """Recorre los modulos del paquete y recoge los que exponen METODO."""
    metodos = []
    for mod in pkgutil.iter_modules(__path__):
        if mod.name.startswith("_"):
            continue
        modulo = importlib.import_module(f"{__name__}.{mod.name}")
        datos = getattr(modulo, "METODO", None)
        if isinstance(datos, dict) and "id" in datos:
            metodos.append(datos)
    metodos.sort(key=lambda m: m.get("orden", 99))
    return metodos
