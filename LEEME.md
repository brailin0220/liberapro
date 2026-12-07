# LiberaPro — Herramienta de liberaciones de compañía (red/SIM)

Panel de Windows para dar el servicio de liberación a clientes: detecta el
teléfono por USB, valida el IMEI, orienta la vía correcta (oficial gratis o
código por servidor) y lleva las órdenes y las cuentas del negocio.

## Cómo instalarla en tu PC (Windows)

**La forma oficial: el INSTALADOR.**
1. Instala Python desde https://www.python.org/downloads/ marcando
   **"Add Python to PATH"**, e Inno Setup desde https://jrsoftware.org/isdl.php
   (ambos gratis, solo la primera vez).
2. Doble clic en **`crear_instalador.bat`**: crea `instalador\InstaladorLiberaPro.exe`.
3. Abre ese instalador: instala LiberaPro como un programa normal, con su
   acceso directo en el escritorio y su desinstalador.

**Sin instalador:** `crear_exe.bat` deja solo el `dist\LiberaPro.exe`, y
`abrir_sin_exe.bat` abre la herramienta con Python directamente.

## Dónde se guardan los datos: SERVIDOR (o local)

Por decisión de Brailin los datos van **en servidor**, no en archivos
sueltos: en Firebase Firestore, igual que la app de lavandería.

- **Modo servidor (el bueno):** crea el archivo `servidor_config.json`
  junto al programa con el `project_id`, la `api_key` web de Firebase y tu
  `correo`. Al abrir, la herramienta pide tu contraseña, inicia sesión y
  guarda todo en la nube. Las reglas de Firestore deben exigir usuario
  autenticado.
- **Modo local (respaldo):** si ese archivo no existe, guarda en SQLite
  (`liberapro.db`) junto al programa. Sirve para probar; el negocio va en
  modo servidor.

## Detector USB (opcional)
Para que lea el teléfono conectado necesitas **platform-tools** de Google:
descarga "SDK Platform-Tools for Windows" desde
https://developer.android.com/tools/releases/platform-tools, descomprime la
carpeta `platform-tools` **junto a LiberaPro.exe** (o junto a `main.py`),
y en el teléfono activa *Depuración USB* (Ajustes → Opciones de desarrollador).
En Android moderno el IMEI ya no sale por USB: se escribe en la orden y la
herramienta lo valida (Luhn) antes de que pidas el código.

## Los métodos (por módulos)
Cada método de liberación es un archivo en `libera/metodos/`. La herramienta
los descubre sola al abrir: para agregar un método nuevo se crea un archivo
nuevo ahí, sin tocar lo demás. Hoy trae dos:
- **Oficial gratis** — guía y portales de AT&T, T-Mobile, Verizon, Claro,
  Altice y Viva.
- **Código por IMEI (servidor)** — prepara la solicitud para el proveedor,
  guarda el código en la orden y muestra los pasos para marcarlo.

## Estructura
- `main.py` — arranque
- `libera/gui.py` — la ventana (Detector · Órdenes · Operadoras · Cuentas)
- `libera/imei.py` — validador de IMEI · `libera/db.py` — órdenes (SQLite)
- `libera/adb.py` — detección USB · `libera/metodos/` — los métodos
- `tests/test_logic.py` — pruebas de la lógica
