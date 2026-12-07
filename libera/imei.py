"""Validacion de IMEI.

Un IMEI valido tiene 15 digitos y cumple el algoritmo de Luhn (el ultimo
digito es el verificador). Validar antes de pedir un codigo a un servidor
evita perder dinero por un numero mal copiado.
"""

from __future__ import annotations


def limpiar(imei: str) -> str:
    """Deja solo los digitos (quita espacios, guiones, etc.)."""
    return "".join(ch for ch in str(imei or "") if ch.isdigit())


def _luhn_ok(digitos: str) -> bool:
    total = 0
    # Se recorre de derecha a izquierda; se duplica cada segundo digito
    # empezando por el penultimo.
    for i, ch in enumerate(reversed(digitos)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def validar(imei: str) -> tuple[bool, str]:
    """Devuelve (es_valido, mensaje). El mensaje explica el problema si lo hay."""
    d = limpiar(imei)
    if not d:
        return False, "El IMEI esta vacio."
    if len(d) != 15:
        return False, f"El IMEI debe tener 15 digitos y tiene {len(d)}."
    if not _luhn_ok(d):
        return False, "El digito verificador no cuadra (Luhn): revisa el numero, puede estar mal copiado."
    return True, "IMEI valido."


def es_valido(imei: str) -> bool:
    return validar(imei)[0]


def formatear(imei: str) -> str:
    """Presenta el IMEI en grupos legibles: 35 123456 789012 3."""
    d = limpiar(imei)
    if len(d) != 15:
        return d
    return f"{d[0:2]} {d[2:8]} {d[8:14]} {d[14]}"
