"""Metodo 1: liberacion OFICIAL GRATIS por la propia operadora.

Si el equipo esta pago y cumple los requisitos, la compania lo libera sin
costo. Siempre es la primera via a revisar antes de gastar en un codigo.
"""

METODO = {
    "id": "oficial",
    "nombre": "Oficial gratis (operadora)",
    "orden": 1,
    "descripcion": (
        "La propia compania libera el equipo gratis si ya esta pago y cumple "
        "sus requisitos. Revisa primero esta via: ahorra el costo del codigo."
    ),
}

# Guia por operadora: requisitos resumidos y portal oficial.
OPERADORAS = [
    {
        "nombre": "AT&T (USA)",
        "portal": "https://www.att.com/deviceunlock/",
        "requisitos": (
            "Equipo pago por completo, cuenta al dia, sin reporte de robo/perdida. "
            "Se solicita en el portal con el IMEI; responden por correo."
        ),
    },
    {
        "nombre": "T-Mobile (USA)",
        "portal": "https://www.t-mobile.com/support/devices/unlock-your-mobile-wireless-device",
        "requisitos": (
            "Equipo pago, 40 dias de uso en la red (postpago) y cuenta al dia. "
            "En Android muchos modelos se liberan con la app T-Mobile Unlock."
        ),
    },
    {
        "nombre": "Verizon (USA)",
        "portal": "https://www.verizon.com/support/device-unlock-faqs/",
        "requisitos": (
            "Verizon libera automaticamente a los 60 dias de la compra/activacion. "
            "Si pasaron los 60 dias y sigue bloqueado, se llama a soporte."
        ),
    },
    {
        "nombre": "Claro (RD)",
        "portal": "https://www.claro.com.do/",
        "requisitos": (
            "Equipo propio y pago; el titular solicita el codigo de desbloqueo "
            "en tienda o por servicio al cliente con el IMEI."
        ),
    },
    {
        "nombre": "Altice (RD)",
        "portal": "https://www.altice.com.do/",
        "requisitos": (
            "Equipo propio y pago, sin compromiso vigente; se solicita el codigo "
            "de desbloqueo por tienda o servicio al cliente con el IMEI."
        ),
    },
    {
        "nombre": "Viva (RD)",
        "portal": "https://www.viva.com.do/",
        "requisitos": (
            "Equipo propio y pago; el titular pide el desbloqueo con el IMEI "
            "en tienda o servicio al cliente."
        ),
    },
]


def guia_operadora(nombre: str) -> dict | None:
    for op in OPERADORAS:
        if op["nombre"].lower() == nombre.lower():
            return op
    return None
