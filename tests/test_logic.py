"""Pruebas de la logica de LiberaPro (sin interfaz): IMEI, base de datos,
sistema de metodos y guias. Se ejecutan con: python -m pytest tests/ o
directamente: python tests/test_logic.py
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from libera import imei
from libera.db import BaseDatos
from libera.metodos import descubrir_metodos
from libera.metodos.oficial import OPERADORAS, guia_operadora
from libera.metodos.codigo_imei import instrucciones_marcado, texto_solicitud

# IMEI de ejemplo con Luhn valido (documentado por la GSMA para pruebas).
IMEI_OK = "352099001761481"
IMEI_MAL_LUHN = "352099001761482"


def test_imei():
    assert imei.es_valido(IMEI_OK)
    assert imei.es_valido("3520 9900 1761 481")  # con espacios
    assert not imei.es_valido(IMEI_MAL_LUHN)
    assert not imei.es_valido("12345")
    assert not imei.es_valido("")
    ok, _ = imei.validar(IMEI_OK)
    assert ok
    assert imei.formatear(IMEI_OK) == "35 209900 176148 1"


def test_db():
    with tempfile.TemporaryDirectory() as tmp:
        db = BaseDatos(Path(tmp) / "t.db")
        oid = db.crear_orden({
            "cliente": "Juan Perez", "telefono": "809-555-0101",
            "marca": "Samsung", "modelo": "Galaxy A14", "imei": IMEI_OK,
            "compania": "Claro (RD)", "via": "Codigo por IMEI (servidor)",
            "costo": 300, "precio": 800, "anticipo": 400,
        })
        assert oid == 1
        orden = db.obtener_orden(oid)
        assert orden["cliente"] == "Juan Perez" and orden["estado"] == "Recibido"

        db.cambiar_estado(oid, "Codigo listo")
        db.actualizar_orden(oid, {"codigo": "12345678"})
        orden = db.obtener_orden(oid)
        assert orden["estado"] == "Codigo listo" and orden["codigo"] == "12345678"

        oid2 = db.crear_orden({
            "cliente": "Maria", "imei": IMEI_OK, "precio": 1000,
            "costo": 200, "anticipo": 1000,
        })
        db.cambiar_estado(oid2, "Entregado")
        r = db.resumen()
        assert r["total_ordenes"] == 2
        assert r["vendido"] == 1800 and r["costos"] == 500
        assert r["ganancia"] == 1300
        assert r["por_cobrar"] == 400  # solo la orden no entregada
        assert r["entregadas"] == 1

        assert len(db.listar_ordenes()) == 2
        assert len(db.listar_ordenes("Entregado")) == 1
        assert db.eliminar_orden(oid2)
        assert len(db.listar_ordenes()) == 1
        db.cerrar()


def test_metodos():
    metodos = descubrir_metodos()
    ids = [m["id"] for m in metodos]
    assert ids == ["oficial", "codigo_imei"]  # ordenados por campo 'orden'
    assert len(OPERADORAS) >= 6
    att = guia_operadora("AT&T (USA)")
    assert att and "att.com/deviceunlock" in att["portal"]
    orden = {"marca": "Samsung", "modelo": "A14", "imei": IMEI_OK,
             "compania": "Claro (RD)", "id": 7}
    txt = texto_solicitud(orden)
    assert IMEI_OK in txt and "Claro (RD)" in txt
    assert "SIM de OTRA compania" in instrucciones_marcado()


def test_servidor_conversion():
    from libera.servidor import a_documento, de_documento
    original = {"cliente": "Ana", "precio": 800.5, "anticipo": 400,
                "veces": 3, "notas": None}
    doc = a_documento(original)
    doc["name"] = "projects/x/databases/(default)/documents/liberapro_ordenes/ABC123"
    vuelta = de_documento(doc)
    assert vuelta["id"] == "ABC123"
    assert vuelta["cliente"] == "Ana"
    assert vuelta["precio"] == 800.5 and vuelta["anticipo"] == 400
    assert vuelta["veces"] == 3 and vuelta["notas"] is None


def test_catalogo_remoto():
    from libera.metodos_remotos import buscar_por_modelo
    catalogo = [
        {"nombre": "Codigo Samsung A14", "marca": "Samsung", "modelos": "SM-A145, SM-A146"},
        {"nombre": "Codigo Xiaomi", "marca": "Xiaomi", "modelos": "Redmi Note 12"},
        {"nombre": "Oficial gratis", "marca": "Todas", "modelos": "Todos"},
    ]
    assert len(buscar_por_modelo(catalogo, "A145")) == 1
    assert len(buscar_por_modelo(catalogo, "xiaomi")) == 1
    assert len(buscar_por_modelo(catalogo, "")) == 3


if __name__ == "__main__":
    test_imei()
    test_db()
    test_metodos()
    test_servidor_conversion()
    test_catalogo_remoto()
    print("TODAS LAS PRUEBAS PASARON")
