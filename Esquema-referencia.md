# Esquema de la referencia: Global Unlocker (Setup Wizard 5.1.9.13)

Archivo recibido de Brailin el 2026-11-03: `Global_Unlocker_Setup_Wizard__5.1.9.13__0_9igd.exe`
(19,879,176 bytes; PE32 para Windows; SHA-256 parcial fa84114a7d98d8f2b784a6ec1c81d2c8…).
**No se ejecutó ni se descompiló** (sus propios términos prohíben ingeniería inversa y
ejecutar instaladores ajenos en esta máquina no es seguro): el esquema se extrajo de sus
metadatos y de su documentación pública (gsmserver.com, sitio oficial y revendedores).

## Cómo está construida (su esquema)
1. **Instalador de Windows firmado** (Setup Wizard): la herramienta se instala, no son
   archivos sueltos. Sin caja ni dongle: solo el programa.
2. **Cuenta + servidor:** el usuario se registra y todo trabaja contra sus servidores
   "online 24/7". Las operaciones sensibles viven del lado del servidor.
3. **Sistema de créditos:** cada operación cuesta créditos (desde ~US$0.85/crédito,
   mínimo 10); sin licencia anual obligatoria. La herramienta es el cliente; el
   servidor autoriza y cobra.
4. **Módulos por marca:** Samsung, Xiaomi, Huawei, Motorola, ZTE, LG, Alcatel, Nokia,
   Google Pixel, Tinno… con buscador de modelo compatible ("fast checker").
5. **Operaciones por USB:** detección del equipo por cable y operaciones remotas
   ("fast remote decoding technology"); el teléfono solo necesita el cable.
6. **Modo en lote** para talleres (varios equipos a la vez).

## Qué toma LiberaPro de ese esquema (y qué no)
| De Global Unlocker | En LiberaPro |
|---|---|
| Instalador de Windows | ✅ InstaladorLiberaPro.exe (Inno Setup) |
| Cuenta con login al servidor | ✅ Firebase Authentication |
| Métodos servidos por el servidor, no guardados en la herramienta | ✅ Catálogo en Firestore `liberapro_metodos`; la herramienta lo descarga al abrir |
| Módulos/organización por marca | ✅ Cada método del catálogo lleva su marca y modelos compatibles |
| Buscador de modelo compatible | ✅ Campo "modelos" por método, filtrable en la pestaña Métodos |
| Créditos por operación | 🔜 El catálogo ya trae `costo_creditos` por si Brailin vende así; la contabilidad de créditos llega cuando él lo pida |
| Consola de registro (log) de operaciones | ✅ Parte baja de la ventana |
| Detección del equipo por USB | ✅ Panel ADB (marca, modelo, Android, serie) |
| Decode de red / carrier unlock | ✅ Es el corazón: vía oficial gratis y código por IMEI |
| FRP bypass, reparación de IMEI, Write Cert, cambio de CSC | ❌ Fuera de alcance acordado con Brailin: no se construyen |
| Modo en lote | 🔜 Posible versión futura |

## Regla de arquitectura que fijó Brailin (2026-11-03)
**Todos los métodos se usan vía servidor: la herramienta no guarda ningún método.**
La herramienta instalada es solo el cliente (ventana, detector USB, órdenes); el
catálogo de métodos y los datos viven en el servidor (Firebase). Los métodos que
Brailin compre después se dan de alta EN EL SERVIDOR y aparecen solos en la
herramienta, sin reinstalar nada. Nota honesta: un método que actúe físicamente
sobre el hardware del teléfono (cargadores USB especiales de cada vendedor) puede
exigir un componente local del vendedor; eso se evalúa compra por compra. Los
métodos de catálogo/guía/órdenes y los códigos por servidor sí son 100% servidor.
