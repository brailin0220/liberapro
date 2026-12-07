# Herramienta de Liberaciones — Diseño v1 (borrador para aprobación de Brailin)

**Propósito (decidido por Brailin el 2026-11-03):** herramienta de escritorio para **Windows** para dar el servicio de **liberación de compañía (red/SIM)** a clientes, como negocio. No es una caja de exploits: es el panel de trabajo del taller — detecta el teléfono, valida el IMEI, orienta la vía correcta (gratis oficial o código por servidor) y lleva las órdenes y las cuentas del negocio.

## Cómo libera esta herramienta (las vías reales)
1. **Vía oficial gratis:** la propia operadora libera si el equipo está pago y cumple requisitos (portales de AT&T y T-Mobile, Verizon a los 60 días, Claro/Altice/Viva en RD con equipo propio y pago). La herramienta trae la guía y el enlace exacto por operadora.
2. **Código por IMEI (servidor de pago):** se compra el código (NCK) en un servidor especializado con créditos; la herramienta registra la orden, guarda el código cuando llega y ayuda a marcarlo en el teléfono y verificar.
3. **Fuera de alcance (acordado):** FRP/cuentas Google/iCloud, patrón/PIN, MDM, y métodos por exploit/USB de caja profesional. Sin excepciones en ninguna versión.

## Funciones v1
- **Detector USB (ADB):** al conectar el teléfono muestra marca, modelo, versión de Android y número de serie cuando el teléfono lo permite. (El IMEI ya no lo entrega Android moderno por USB: se escribe a mano y la herramienta lo valida.)
- **Validador de IMEI:** dígito verificador (Luhn), 15 dígitos, y aviso si el formato no cuadra antes de gastar en un código.
- **Órdenes de liberación:** cliente, WhatsApp, marca/modelo, IMEI, compañía de origen, vía (oficial gratis / código servidor), costo del código, precio al cliente, anticipo, saldo, estado (Recibido → En proceso → Código listo → Entregado / Cancelado), fecha de entrega, notas.
- **Guía por operadora:** requisitos y enlace oficial de liberación de AT&T, T-Mobile, Verizon, Claro, Altice, Viva (ampliable), para revisar primero si sale gratis.
- **Cuentas del negocio:** total vendido, costos, ganancia, saldos por cobrar; filtro por estado y por fecha.
- **Datos locales:** todo se guarda en el PC (base local), sin cuentas ni nube obligatoria.

## Tecnología
- Python + interfaz de escritorio, empaquetado para Windows (.exe) con script de construcción de un clic en el PC de Brailin.
- ADB incluido para la detección USB.

## Pendiente de Brailin antes de construir
- Aprobar este alcance v1 o dictar cambios (él dicta, Goku estructura, se construye al dar el «vamos»).
- Nombre de la herramienta (sugerencia: **LiberaPro** o con su marca).
- Precios base que piensa cobrar por liberación (para dejar la calculadora de precio lista).
