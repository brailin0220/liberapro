# Guía de instalación de LiberaPro — Windows 11 (paso a paso)

Tu PC tiene Windows 11: el instalador se fabrica **en tu propia PC** con un
archivo que lo hace todo. No necesitas saber programación.

## Lo único que haces tú

1. **Descomprime** el paquete `LiberaPro-v1.zip` (clic derecho → *Extraer todo*).
2. Abre la carpeta y dale **doble clic a `INSTALAR_TODO.bat`**.
3. Si Windows pregunta si permites cambios, dale **Sí**.
4. **Espera** sin cerrar la ventana negra (la primera vez tarda unos minutos:
   descarga Python e Inno Setup, que son gratis y oficiales).
5. Al final se abre solo tu **`InstaladorLiberaPro.exe`**: clic en
   *Siguiente → Instalar → Finalizar*.
6. LiberaPro queda instalada con su acceso directo en el **escritorio**. Ábrela.

## Qué hace ese archivo por dentro (para que sepas)

- Instala **Python 3.12** con `winget` (el instalador oficial de Windows 11)
  si tu PC no lo tiene.
- Instala **Inno Setup** (el programa que fabrica instaladores) si falta.
- Fabrica `LiberaPro.exe` con PyInstaller y lo envuelve en el instalador,
  igual que la herramienta de referencia que enviaste (un asistente de
  instalación normal, con su desinstalador en *Configuración → Aplicaciones*).

El instalador queda guardado en la carpeta `instalador\` del paquete: ese
archivo es el definitivo — sirve para instalar LiberaPro en cualquier PC
con Windows, sin repetir todo esto.

## Si algo falla

La ventana negra dice en qué paso se detuvo. Hazle una **foto o captura** y
envíasela a Goku en el chat: con eso se corrige.

## Después de instalar

- LiberaPro abre en **modo local de respaldo** (los datos se guardan en la
  carpeta del programa). El **modo servidor** (datos y métodos en la nube,
  como acordaste) se activa cuando se cree el proyecto Firebase de
  LiberaPro y se ponga el archivo `servidor_config.json` junto al programa;
  eso lo hacemos juntos en el chat.
- Para el **detector USB**: descarga *SDK Platform-Tools for Windows* de
  https://developer.android.com/tools/releases/platform-tools y deja la
  carpeta `platform-tools` junto a LiberaPro.exe (o en la carpeta del
  programa instalado). En el teléfono activa *Depuración USB*.
