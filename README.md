# LiberaPro

**Open-source Windows desktop tool (Python + Tkinter) for phone repair shops
that manage carrier-unlock (SIM/network unlock) orders**: clients, devices,
IMEIs, unlock methods and order status — with an optional Firebase backend so
several PCs share the same data.

Built and maintained by Brailin Alvarez (Dominican Republic) for his own
unlock-service work, now public under the MIT license. The interface is in
Spanish.

> The tool manages the *paperwork* of an unlock business: orders, methods and
> their status. Actual unlocking is done through the official carrier portals
> and provider services listed inside the app.

## Features

- Orders/clients database (local SQLite) with device brand, model and IMEI.
- IMEI validation (Luhn check) and helpers.
- Unlock-method catalog: official carrier routes (free when the device
  qualifies) and provider/code methods, editable and seedable from
  `semilla_metodos.json`.
- Optional remote mode: the same data in Firestore, with Firebase
  Authentication sign-in, so multiple PCs work on the same orders. The remote
  catalog can be loaded from Firestore too.
- ADB helpers for reading device info from connected phones.
- Windows packaging: PyInstaller EXE + Inno Setup installer scripts included.

## Run from source

Requires Python 3.11+ on Windows:

```bat
INSTALAR_TODO.bat   :: installs dependencies
abrir_sin_exe.bat   :: runs the app without building the EXE
```

or directly: `python main.py`

For the optional remote mode, create your own Firebase project and place its
web config (`project_id`, `api_key`, account email) where the app asks for it —
no credentials are included in this repository.

## Layout

```
main.py                  entry point
libera/                  gui.py (Tkinter UI), db.py (SQLite), imei.py,
                         adb.py, servidor.py (Firestore backend),
                         metodos_remotos.py, metodos/ (unlock routes)
tests/test_logic.py      logic tests (IMEI/Luhn, etc.)
semilla_metodos.json     seed catalog of unlock methods
*.bat, instalador.iss    Windows build/installer scripts
LEEME.md, GUIA_INSTALACION.md, Diseno-v1.md   (Spanish docs)
```

## License

MIT — see [LICENSE](LICENSE). © Brailin Alvarez.

---

## En español

**Herramienta de escritorio para Windows (Python + Tkinter), de código
abierto, para negocios que gestionan órdenes de liberación de operadoras
(desbloqueo de red/SIM)**: clientes, equipos, IMEI, métodos de liberación y
estados de cada orden, con respaldo opcional en Firebase para compartir los
datos entre varias PC. La herramienta lleva la *gestión* del negocio; la
liberación en sí se hace por las vías oficiales de cada operadora y los
servicios proveedores que la propia app lista. Licencia MIT.
