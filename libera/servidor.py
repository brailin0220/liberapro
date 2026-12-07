"""Backend en SERVIDOR: guarda las ordenes en Firebase Firestore (nube),
igual que la app de lavanderia de Brailin, en vez de un archivo local.

Expone la misma interfaz que db.BaseDatos (crear_orden, listar_ordenes,
obtener_orden, actualizar_orden, cambiar_estado, eliminar_orden, resumen)
para que la interfaz no distinga donde viven los datos.

Se activa creando el archivo servidor_config.json junto a la aplicacion:
    {
      "project_id": "tu-proyecto",
      "api_key": "clave-web-de-firebase",
      "correo": "tu@correo.com"
    }
La contrasena NO se guarda: la herramienta la pide al abrir (inicio de
sesion con Firebase Authentication, correo/contrasena) y usa el token de
sesion para hablar con Firestore. Las reglas de Firestore deben exigir
usuario autenticado.
"""

from __future__ import annotations

import json
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

from .db import ESTADOS, _CAMPOS

COLECCION = "liberapro_ordenes"


# ---------- Conversion de documentos Firestore <-> dict ----------------

def a_documento(datos: dict) -> dict:
    """Convierte un dict simple al formato de campos de Firestore."""
    campos = {}
    for clave, valor in datos.items():
        if isinstance(valor, bool):
            campos[clave] = {"booleanValue": valor}
        elif isinstance(valor, int):
            campos[clave] = {"integerValue": str(valor)}
        elif isinstance(valor, float):
            campos[clave] = {"doubleValue": valor}
        elif valor is None:
            campos[clave] = {"nullValue": None}
        else:
            campos[clave] = {"stringValue": str(valor)}
    return {"fields": campos}


def de_documento(doc: dict) -> dict:
    """Convierte un documento de Firestore a dict simple (con su 'id')."""
    salida = {}
    nombre = doc.get("name", "")
    salida["id"] = nombre.rsplit("/", 1)[-1] if nombre else ""
    for clave, envoltura in doc.get("fields", {}).items():
        if "stringValue" in envoltura:
            salida[clave] = envoltura["stringValue"]
        elif "integerValue" in envoltura:
            salida[clave] = int(envoltura["integerValue"])
        elif "doubleValue" in envoltura:
            salida[clave] = float(envoltura["doubleValue"])
        elif "booleanValue" in envoltura:
            salida[clave] = envoltura["booleanValue"]
        elif "nullValue" in envoltura:
            salida[clave] = None
    return salida


# ---------- Cliente REST ------------------------------------------------

class ErrorServidor(Exception):
    pass


def _peticion(url: str, metodo: str = "GET", cuerpo: dict | None = None,
              token: str | None = None) -> dict:
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            texto = res.read().decode("utf-8")
            return json.loads(texto) if texto else {}
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", errors="replace")[:300]
        raise ErrorServidor(f"El servidor respondio {e.code}: {detalle}") from e
    except urllib.error.URLError as e:
        raise ErrorServidor(f"No se pudo conectar con el servidor: {e.reason}") from e


def iniciar_sesion(api_key: str, correo: str, contrasena: str) -> str:
    """Firebase Authentication (correo/contrasena). Devuelve el idToken."""
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={api_key}"
    res = _peticion(url, "POST", {"email": correo, "password": contrasena,
                                  "returnSecureToken": True})
    token = res.get("idToken")
    if not token:
        raise ErrorServidor("Inicio de sesion sin token: revisa correo y contrasena.")
    return token


class BaseServidor:
    """Misma interfaz que db.BaseDatos, pero contra Firestore."""

    def __init__(self, project_id: str, api_key: str, token: str):
        self.base = (f"https://firestore.googleapis.com/v1/projects/"
                     f"{project_id}/databases/(default)/documents/{COLECCION}")
        self.project_id = project_id
        self.api_key = api_key
        self.token = token

    # ---- CRUD ---------------------------------------------------------
    def crear_orden(self, datos: dict) -> str:
        ahora = datetime.now().isoformat(timespec="seconds")
        valores = {c: datos.get(c, "" if c not in ("costo", "precio", "anticipo") else 0)
                   for c in _CAMPOS}
        if valores["estado"] not in ESTADOS:
            valores["estado"] = "Recibido"
        valores["creada"] = ahora
        valores["actualizada"] = ahora
        doc = _peticion(self.base, "POST", a_documento(valores), self.token)
        return doc.get("name", "").rsplit("/", 1)[-1]

    def listar_ordenes(self, estado: str | None = None) -> list[dict]:
        res = _peticion(f"{self.base}?pageSize=300", "GET", None, self.token)
        ordenes = [de_documento(d) for d in res.get("documents", [])]
        ordenes.sort(key=lambda o: o.get("creada", ""), reverse=True)
        if estado and estado != "Todas":
            ordenes = [o for o in ordenes if o.get("estado") == estado]
        return ordenes

    def obtener_orden(self, orden_id: str) -> dict | None:
        try:
            doc = _peticion(f"{self.base}/{orden_id}", "GET", None, self.token)
        except ErrorServidor:
            return None
        return de_documento(doc)

    def actualizar_orden(self, orden_id: str, datos: dict) -> bool:
        cambios = {c: datos[c] for c in _CAMPOS if c in datos}
        if not cambios:
            return False
        if "estado" in cambios and cambios["estado"] not in ESTADOS:
            raise ValueError(f"Estado no valido: {cambios['estado']}")
        cambios["actualizada"] = datetime.now().isoformat(timespec="seconds")
        mascara = "&".join(f"updateMask.fieldPaths={c}" for c in cambios)
        _peticion(f"{self.base}/{orden_id}?{mascara}", "PATCH",
                  a_documento(cambios), self.token)
        return True

    def cambiar_estado(self, orden_id: str, estado: str) -> bool:
        return self.actualizar_orden(orden_id, {"estado": estado})

    def eliminar_orden(self, orden_id: str) -> bool:
        _peticion(f"{self.base}/{orden_id}", "DELETE", None, self.token)
        return True

    # ---- Cuentas --------------------------------------------------------
    def resumen(self) -> dict:
        ordenes = [o for o in self.listar_ordenes() if o.get("estado") != "Cancelado"]
        vendido = sum(float(o.get("precio", 0) or 0) for o in ordenes)
        costos = sum(float(o.get("costo", 0) or 0) for o in ordenes)
        por_cobrar = sum(float(o.get("precio", 0) or 0) - float(o.get("anticipo", 0) or 0)
                         for o in ordenes if o.get("estado") != "Entregado")
        return {
            "total_ordenes": len(ordenes),
            "vendido": vendido,
            "costos": costos,
            "cobrado": sum(float(o.get("anticipo", 0) or 0) for o in ordenes),
            "por_cobrar": por_cobrar,
            "entregadas": sum(1 for o in ordenes if o.get("estado") == "Entregado"),
            "ganancia": vendido - costos,
        }

    def cerrar(self) -> None:
        pass


# ---------- Selector de modo ---------------------------------------------

def ruta_config() -> Path:
    return Path(__file__).resolve().parent.parent / "servidor_config.json"


def hay_config_servidor() -> bool:
    ruta = ruta_config()
    if not ruta.exists():
        return False
    try:
        cfg = json.loads(ruta.read_text(encoding="utf-8"))
    except Exception:
        return False
    return bool(cfg.get("project_id") and cfg.get("api_key") and cfg.get("correo"))


def crear_almacen(contrasena: str | None = None):
    """Devuelve el almacen activo: servidor si hay config (y contrasena),
    o la base local SQLite en caso contrario."""
    if hay_config_servidor():
        cfg = json.loads(ruta_config().read_text(encoding="utf-8"))
        if not contrasena:
            raise ErrorServidor("Modo servidor: falta la contrasena de inicio de sesion.")
        token = iniciar_sesion(cfg["api_key"], cfg["correo"], contrasena)
        return BaseServidor(cfg["project_id"], cfg["api_key"], token)
    from .db import BaseDatos
    return BaseDatos()
