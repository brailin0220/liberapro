"""Base de datos local de ordenes de liberacion (SQLite, sin servidor).

Cada orden guarda el cliente, el equipo, la via de liberacion, los montos
y el estado. Todo vive en un solo archivo .db junto a la aplicacion.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

ESTADOS = ["Recibido", "En proceso", "Codigo listo", "Entregado", "Cancelado"]
VIAS = ["Oficial gratis", "Codigo por IMEI (servidor)"]

_CAMPOS = [
    "cliente", "telefono", "marca", "modelo", "imei", "compania",
    "via", "costo", "precio", "anticipo", "estado", "codigo", "notas",
]


def ruta_db_por_defecto() -> Path:
    return Path(__file__).resolve().parent.parent / "liberapro.db"


class BaseDatos:
    def __init__(self, ruta: str | Path | None = None):
        self.ruta = Path(ruta) if ruta else ruta_db_por_defecto()
        self.con = sqlite3.connect(self.ruta)
        self.con.row_factory = sqlite3.Row
        self._crear_tablas()

    def _crear_tablas(self) -> None:
        self.con.execute(
            """
            CREATE TABLE IF NOT EXISTS ordenes (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente   TEXT NOT NULL,
                telefono  TEXT DEFAULT '',
                marca     TEXT DEFAULT '',
                modelo    TEXT DEFAULT '',
                imei      TEXT NOT NULL,
                compania  TEXT DEFAULT '',
                via       TEXT DEFAULT 'Codigo por IMEI (servidor)',
                costo     REAL DEFAULT 0,
                precio    REAL DEFAULT 0,
                anticipo  REAL DEFAULT 0,
                estado    TEXT DEFAULT 'Recibido',
                codigo    TEXT DEFAULT '',
                notas     TEXT DEFAULT '',
                creada    TEXT NOT NULL,
                actualizada TEXT NOT NULL
            )
            """
        )
        self.con.commit()

    # ---- CRUD ---------------------------------------------------------
    def crear_orden(self, datos: dict) -> int:
        ahora = datetime.now().isoformat(timespec="seconds")
        valores = {c: datos.get(c, "" if c not in ("costo", "precio", "anticipo") else 0) for c in _CAMPOS}
        if valores["estado"] not in ESTADOS:
            valores["estado"] = "Recibido"
        cols = ", ".join(_CAMPOS)
        ph = ", ".join("?" for _ in _CAMPOS)
        cur = self.con.execute(
            f"INSERT INTO ordenes ({cols}, creada, actualizada) VALUES ({ph}, ?, ?)",
            [valores[c] for c in _CAMPOS] + [ahora, ahora],
        )
        self.con.commit()
        return int(cur.lastrowid)

    def listar_ordenes(self, estado: str | None = None) -> list[dict]:
        if estado and estado != "Todas":
            filas = self.con.execute(
                "SELECT * FROM ordenes WHERE estado = ? ORDER BY id DESC", (estado,)
            ).fetchall()
        else:
            filas = self.con.execute("SELECT * FROM ordenes ORDER BY id DESC").fetchall()
        return [dict(f) for f in filas]

    def obtener_orden(self, orden_id: int) -> dict | None:
        fila = self.con.execute("SELECT * FROM ordenes WHERE id = ?", (orden_id,)).fetchone()
        return dict(fila) if fila else None

    def actualizar_orden(self, orden_id: int, datos: dict) -> bool:
        cambios = {c: datos[c] for c in _CAMPOS if c in datos}
        if not cambios:
            return False
        if "estado" in cambios and cambios["estado"] not in ESTADOS:
            raise ValueError(f"Estado no valido: {cambios['estado']}")
        ahora = datetime.now().isoformat(timespec="seconds")
        sets = ", ".join(f"{c} = ?" for c in cambios)
        cur = self.con.execute(
            f"UPDATE ordenes SET {sets}, actualizada = ? WHERE id = ?",
            list(cambios.values()) + [ahora, orden_id],
        )
        self.con.commit()
        return cur.rowcount > 0

    def cambiar_estado(self, orden_id: int, estado: str) -> bool:
        return self.actualizar_orden(orden_id, {"estado": estado})

    def eliminar_orden(self, orden_id: int) -> bool:
        cur = self.con.execute("DELETE FROM ordenes WHERE id = ?", (orden_id,))
        self.con.commit()
        return cur.rowcount > 0

    # ---- Cuentas ------------------------------------------------------
    def resumen(self) -> dict:
        """Totales del negocio: vendido, costos, ganancia y por cobrar.

        Las ordenes canceladas no cuentan en ningun total.
        """
        fila = self.con.execute(
            """
            SELECT
              COUNT(*)                                        AS total_ordenes,
              COALESCE(SUM(precio), 0)                        AS vendido,
              COALESCE(SUM(costo), 0)                         AS costos,
              COALESCE(SUM(anticipo), 0)                      AS cobrado,
              COALESCE(SUM(CASE WHEN estado != 'Entregado'
                                THEN precio - anticipo ELSE 0 END), 0) AS por_cobrar,
              COALESCE(SUM(CASE WHEN estado = 'Entregado' THEN 1 ELSE 0 END), 0) AS entregadas
            FROM ordenes WHERE estado != 'Cancelado'
            """
        ).fetchone()
        r = dict(fila)
        r["ganancia"] = r["vendido"] - r["costos"]
        return r

    def cerrar(self) -> None:
        self.con.close()
