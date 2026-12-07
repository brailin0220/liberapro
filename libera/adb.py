"""Deteccion de telefonos por USB usando ADB (Android Debug Bridge).

Lee solo informacion basica del equipo conectado: marca, modelo, version
de Android y numero de serie. En Android moderno el IMEI ya no se entrega
por USB sin privilegios, por eso la herramienta lo pide escrito a mano y
lo valida con el modulo imei.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

_PROPS = {
    "marca": "ro.product.manufacturer",
    "modelo": "ro.product.model",
    "android": "ro.build.version.release",
    "sdk": "ro.build.version.sdk",
}


def ruta_adb() -> str | None:
    """Busca adb: primero junto a la aplicacion (carpeta platform-tools), luego en el PATH."""
    base = Path(__file__).resolve().parent.parent
    for cand in (base / "platform-tools" / "adb.exe", base / "adb.exe",
                 base / "platform-tools" / "adb", base / "adb"):
        if cand.exists():
            return str(cand)
    return shutil.which("adb")


def _run(args: list[str], timeout: int = 10) -> str:
    adb = ruta_adb()
    if not adb:
        raise RuntimeError("ADB no encontrado. Instala platform-tools o colocalo junto a la aplicacion.")
    res = subprocess.run([adb] + args, capture_output=True, text=True, timeout=timeout)
    return (res.stdout or "").strip()


def dispositivos() -> list[dict]:
    """Lista de dispositivos conectados: [{'serial': ..., 'estado': 'device'|'unauthorized'|...}]."""
    salida = _run(["devices"])
    lista = []
    for linea in salida.splitlines()[1:]:
        partes = linea.split()
        if len(partes) >= 2:
            lista.append({"serial": partes[0], "estado": partes[1]})
    return lista


def info_dispositivo(serial: str) -> dict:
    """Informacion basica del equipo con ese serial."""
    info = {"serial": serial}
    for clave, prop in _PROPS.items():
        try:
            info[clave] = _run(["-s", serial, "shell", "getprop", prop])
        except Exception:
            info[clave] = ""
    return info


def detectar() -> list[dict]:
    """Dispositivos listos (estado 'device') con su informacion."""
    return [info_dispositivo(d["serial"]) for d in dispositivos() if d["estado"] == "device"]


def disponible() -> bool:
    return ruta_adb() is not None
