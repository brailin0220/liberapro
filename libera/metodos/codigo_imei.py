"""Metodo 2: codigo de desbloqueo (NCK) por IMEI, comprado en un servidor.

El codigo NO se genera en esta herramienta: lo calcula el servidor del
proveedor (con las bases de datos de las marcas) y se cobra por creditos.
Este modulo ayuda a preparar la solicitud, registrar el codigo cuando
llega y guiar el marcado en el telefono.
"""

METODO = {
    "id": "codigo_imei",
    "nombre": "Codigo por IMEI (servidor)",
    "orden": 2,
    "descripcion": (
        "Se envia el IMEI al servidor del proveedor y este devuelve el codigo "
        "de desbloqueo (NCK). Se marca en el equipo con un SIM de otra compania."
    ),
}


def texto_solicitud(orden: dict) -> str:
    """Texto listo para copiar y enviar al proveedor del servidor."""
    lineas = [
        "SOLICITUD DE CODIGO DE DESBLOQUEO",
        f"Marca/Modelo: {orden.get('marca', '')} {orden.get('modelo', '')}".strip(),
        f"IMEI: {orden.get('imei', '')}",
        f"Compania de origen: {orden.get('compania', '')}",
        f"Orden interna #: {orden.get('id', '')}",
    ]
    return "\n".join(lineas)


def instrucciones_marcado(marca: str = "") -> str:
    """Pasos para introducir el codigo cuando el servidor lo entrega."""
    pasos = [
        "1. Apaga el telefono.",
        "2. Ponle un SIM de OTRA compania (distinta a la de origen).",
        "3. Enciendelo: pedira el codigo de desbloqueo de red (NCK/SIM PIN de red).",
        "4. Escribe el codigo EXACTO que dio el servidor y confirma.",
        "5. Debe decir 'desbloqueo aceptado' y tomar senal de la nueva compania.",
        "",
        "Ojo: los intentos son limitados (normalmente 10). Si fallan varios,",
        "NO sigas intentando: revisa el codigo con el proveedor antes de seguir.",
    ]
    return "\n".join(pasos)
