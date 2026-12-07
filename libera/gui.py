"""Interfaz de LiberaPro (Tkinter, Windows).

Esquema tomado de las herramientas profesionales del sector (cuenta con
login al servidor, catalogo de metodos servido desde el servidor, detector
del equipo por USB y consola de registro), con el alcance acordado:
liberacion de compania por via oficial gratis y por codigo IMEI.

La herramienta es solo el CLIENTE: los datos y el catalogo de metodos
viven en el servidor (Firebase) cuando hay servidor_config.json; sin ese
archivo trabaja en modo local de respaldo.
"""

from __future__ import annotations

import json
import tkinter as tk
from tkinter import messagebox, ttk

from . import APP_NAME, __version__, adb, imei as imei_mod
from .db import ESTADOS, VIAS
from .metodos.oficial import OPERADORAS
from .metodos.codigo_imei import instrucciones_marcado, texto_solicitud
from .servidor import ErrorServidor, crear_almacen, hay_config_servidor, ruta_config


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} {__version__}")
        self.geometry("1020x680")
        self.almacen = None
        self.modo_servidor = hay_config_servidor()
        self.metodos: list[dict] = []
        self.orden_seleccionada = None
        self._construir()
        self._conectar()
        self._cargar_metodos()
        self._refrescar_ordenes()
        self._refrescar_cuentas()

    # ---------- construccion ------------------------------------------
    def _construir(self):
        barra = ttk.Frame(self, padding=8)
        barra.pack(fill="x")
        ttk.Label(barra, text=APP_NAME, font=("Segoe UI", 16, "bold")).pack(side="left")
        self.lbl_modo = ttk.Label(barra, text="")
        self.lbl_modo.pack(side="left", padx=12)
        ttk.Button(barra, text="🔌 Detectar equipo USB", command=self._detectar).pack(side="right")
        self.lbl_equipo = ttk.Label(barra, text="Sin equipo detectado")
        self.lbl_equipo.pack(side="right", padx=10)

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=8, pady=4)
        self.tab_metodos = ttk.Frame(self.tabs, padding=8)
        self.tab_ordenes = ttk.Frame(self.tabs, padding=8)
        self.tab_operadoras = ttk.Frame(self.tabs, padding=8)
        self.tab_cuentas = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(self.tab_metodos, text="Métodos (servidor)")
        self.tabs.add(self.tab_ordenes, text="Órdenes")
        self.tabs.add(self.tab_operadoras, text="Operadoras")
        self.tabs.add(self.tab_cuentas, text="Cuentas")
        self._tab_metodos()
        self._tab_ordenes()
        self._tab_operadoras()
        self._tab_cuentas()

        ttk.Label(self, text="Registro de operaciones").pack(anchor="w", padx=8)
        self.log = tk.Text(self, height=6, state="disabled", font=("Consolas", 9))
        self.log.pack(fill="x", padx=8, pady=(0, 8))

    def registrar(self, texto: str):
        self.log.configure(state="normal")
        self.log.insert("end", texto + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    # ---------- conexion / metodos ------------------------------------
    def _conectar(self):
        try:
            if self.modo_servidor:
                cfg = json.loads(ruta_config().read_text(encoding="utf-8"))
                pwd = self._pedir_contrasena(cfg.get("correo", ""))
                if pwd is None:
                    raise ErrorServidor("Inicio de sesion cancelado.")
                self.almacen = crear_almacen(pwd)
                self.lbl_modo.configure(text="☁️ Modo SERVIDOR (datos en la nube)")
                self.registrar(f"Sesion iniciada en el servidor como {cfg.get('correo', '')}.")
            else:
                self.almacen = crear_almacen()
                self.lbl_modo.configure(text="💾 Modo local de respaldo (sin servidor configurado)")
                self.registrar("Modo local: crea servidor_config.json para pasar al servidor.")
        except ErrorServidor as e:
            messagebox.showerror(APP_NAME, str(e))
            self.registrar(f"Error de conexion: {e}")

    def _pedir_contrasena(self, correo: str) -> str | None:
        ventana = tk.Toplevel(self)
        ventana.title("Iniciar sesion - LiberaPro")
        ventana.geometry("360x170")
        ventana.grab_set()
        ttk.Label(ventana, text="Correo").pack(anchor="w", padx=12, pady=(12, 0))
        ttk.Label(ventana, text=correo, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12)
        ttk.Label(ventana, text="Contrasena").pack(anchor="w", padx=12, pady=(8, 0))
        entrada = ttk.Entry(ventana, show="*")
        entrada.pack(fill="x", padx=12)
        entrada.focus_set()
        resultado: dict = {}
        def aceptar():
            resultado["pwd"] = entrada.get()
            ventana.destroy()
        ttk.Button(ventana, text="Entrar", command=aceptar).pack(pady=10)
        ventana.bind("<Return>", lambda _e: aceptar())
        self.wait_window(ventana)
        return resultado.get("pwd")

    def _cargar_metodos(self):
        self.lst_metodos.delete(0, "end")
        self.metodos = []
        try:
            if self.modo_servidor and self.almacen is not None:
                from .metodos_remotos import cargar_catalogo
                self.metodos = cargar_catalogo(self.almacen.project_id, self.almacen.token)
                self.registrar(f"Catalogo descargado del servidor: {len(self.metodos)} metodo(s).")
            else:
                from .metodos import descubrir_metodos
                for m in descubrir_metodos():
                    self.metodos.append({"nombre": m["nombre"], "descripcion": m["descripcion"],
                                          "marca": "Todas", "modelos": "Todos",
                                          "via": m["nombre"], "costo_creditos": 0})
                self.registrar("Catalogo local de respaldo (el bueno vive en el servidor).")
        except Exception as e:  # el catalogo no debe tumbar la ventana
            self.registrar(f"No se pudo cargar el catalogo: {e}")
        for m in self.metodos:
            self.lst_metodos.insert("end", m.get("nombre", "(sin nombre)"))

    # ---------- pestanas ------------------------------------------------
    def _tab_metodos(self):
        f = self.tab_metodos
        fila = ttk.Frame(f)
        fila.pack(fill="x")
        ttk.Label(fila, text="Buscar por modelo o marca:").pack(side="left")
        self.buscar_var = tk.StringVar()
        entrada = ttk.Entry(fila, textvariable=self.buscar_var, width=32)
        entrada.pack(side="left", padx=6)
        ttk.Button(fila, text="Buscar", command=self._filtrar_metodos).pack(side="left")
        cuerpo = ttk.Frame(f)
        cuerpo.pack(fill="both", expand=True, pady=8)
        self.lst_metodos = tk.Listbox(cuerpo, width=42)
        self.lst_metodos.pack(side="left", fill="y")
        self.lst_metodos.bind("<<ListboxSelect>>", self._metodo_elegido)
        self.txt_metodo = tk.Text(cuerpo, wrap="word", state="disabled")
        self.txt_metodo.pack(side="left", fill="both", expand=True, padx=(8, 0))
        ttk.Button(f, text="Crear orden con este método",
                   command=self._orden_desde_metodo).pack(anchor="e")

    def _filtrar_metodos(self):
        from .metodos_remotos import buscar_por_modelo
        filtrados = buscar_por_modelo(self.metodos, self.buscar_var.get())
        self.lst_metodos.delete(0, "end")
        for m in filtrados:
            self.lst_metodos.insert("end", m.get("nombre", "(sin nombre)"))
        self.registrar(f"Busqueda '{self.buscar_var.get()}': {len(filtrados)} metodo(s).")

    def _metodo_actual(self) -> dict | None:
        sel = self.lst_metodos.curselection()
        if not sel:
            return None
        nombre = self.lst_metodos.get(sel[0])
        for m in self.metodos:
            if m.get("nombre") == nombre:
                return m
        return None

    def _metodo_elegido(self, _e=None):
        m = self._metodo_actual()
        self.txt_metodo.configure(state="normal")
        self.txt_metodo.delete("1.0", "end")
        if m:
            texto = (f"{m.get('nombre', '')}\n\nMarca: {m.get('marca', '')}\n"
                     f"Modelos: {m.get('modelos', '')}\nVia: {m.get('via', '')}\n"
                     f"Costo en creditos: {m.get('costo_creditos', 0)}\n\n"
                     f"{m.get('descripcion', '')}")
            self.txt_metodo.insert("1.0", texto)
        self.txt_metodo.configure(state="disabled")

    def _orden_desde_metodo(self):
        m = self._metodo_actual()
        if not m:
            messagebox.showinfo(APP_NAME, "Elige primero un metodo de la lista.")
            return
        via = m.get("via", "")
        if via in VIAS:
            self.var_via.set(via)
        self.tabs.select(self.tab_ordenes)
        self.registrar(f"Metodo elegido para la nueva orden: {m.get('nombre', '')}")

    def _tab_ordenes(self):
        f = self.tab_ordenes
        form = ttk.LabelFrame(f, text="Nueva orden / editar", padding=8)
        form.pack(fill="x")
        self.vars: dict[str, tk.StringVar] = {}
        campos = [
            ("cliente", "Cliente", 24), ("telefono", "WhatsApp", 16),
            ("marca", "Marca", 14), ("modelo", "Modelo", 14),
            ("imei", "IMEI", 20), ("codigo", "Codigo NCK", 14),
            ("costo", "Costo RD$", 8), ("precio", "Precio RD$", 8),
            ("anticipo", "Anticipo RD$", 8), ("notas", "Notas", 24),
        ]
        for i, (clave, etiqueta, ancho) in enumerate(campos):
            r, c = divmod(i, 4)
            ttk.Label(form, text=etiqueta).grid(row=r * 2, column=c, sticky="w", padx=4)
            var = tk.StringVar()
            self.vars[clave] = var
            ttk.Entry(form, textvariable=var, width=ancho).grid(
                row=r * 2 + 1, column=c, sticky="w", padx=4, pady=(0, 4))
        r = 6
        ttk.Label(form, text="Compania de origen").grid(row=r, column=0, sticky="w", padx=4)
        self.var_compania = tk.StringVar()
        ttk.Combobox(form, textvariable=self.var_compania, width=20,
                     values=[op["nombre"] for op in OPERADORAS] + ["Otra"]).grid(
                         row=r + 1, column=0, sticky="w", padx=4)
        ttk.Label(form, text="Via").grid(row=r, column=1, sticky="w", padx=4)
        self.var_via = tk.StringVar(value=VIAS[1])
        ttk.Combobox(form, textvariable=self.var_via, values=VIAS, width=26).grid(
            row=r + 1, column=1, sticky="w", padx=4)
        ttk.Label(form, text="Estado").grid(row=r, column=2, sticky="w", padx=4)
        self.var_estado = tk.StringVar(value=ESTADOS[0])
        ttk.Combobox(form, textvariable=self.var_estado, values=ESTADOS, width=14).grid(
            row=r + 1, column=2, sticky="w", padx=4)
        acciones = ttk.Frame(form)
        acciones.grid(row=r + 1, column=3, sticky="e")
        ttk.Button(acciones, text="Validar IMEI", command=self._validar_imei).pack(side="left", padx=2)
        ttk.Button(acciones, text="Guardar orden", command=self._guardar_orden).pack(side="left", padx=2)
        ttk.Button(acciones, text="Limpiar", command=self._limpiar_form).pack(side="left", padx=2)

        self.tree = ttk.Treeview(f, columns=("id", "cliente", "equipo", "imei", "via",
                                             "precio", "saldo", "estado"),
                                 show="headings", height=10)
        for col, titulo, ancho in [("id", "#", 36), ("cliente", "Cliente", 130),
                                   ("equipo", "Equipo", 130), ("imei", "IMEI", 130),
                                   ("via", "Via", 150), ("precio", "Precio", 70),
                                   ("saldo", "Saldo", 70), ("estado", "Estado", 100)]:
            self.tree.heading(col, text=titulo)
            self.tree.column(col, width=ancho)
        self.tree.pack(fill="both", expand=True, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self._orden_elegida)
        fila = ttk.Frame(f)
        fila.pack(fill="x")
        ttk.Button(fila, text="Copiar solicitud al servidor", command=self._copiar_solicitud).pack(side="left", padx=2)
        ttk.Button(fila, text="Pasos para marcar el codigo", command=self._ver_marcado).pack(side="left", padx=2)
        ttk.Button(fila, text="Eliminar orden", command=self._eliminar_orden).pack(side="right", padx=2)

    def _tab_operadoras(self):
        f = self.tab_operadoras
        cuerpo = ttk.Frame(f)
        cuerpo.pack(fill="both", expand=True)
        self.lst_ops = tk.Listbox(cuerpo, width=24)
        self.lst_ops.pack(side="left", fill="y")
        for op in OPERADORAS:
            self.lst_ops.insert("end", op["nombre"])
        self.lst_ops.bind("<<ListboxSelect>>", self._operadora_elegida)
        self.txt_op = tk.Text(cuerpo, wrap="word", state="disabled")
        self.txt_op.pack(side="left", fill="both", expand=True, padx=(8, 0))

    def _operadora_elegida(self, _e=None):
        sel = self.lst_ops.curselection()
        if not sel:
            return
        op = OPERADORAS[sel[0]]
        self.txt_op.configure(state="normal")
        self.txt_op.delete("1.0", "end")
        self.txt_op.insert("1.0", f"{op['nombre']}\n\nPortal oficial:\n{op['portal']}\n\n"
                                  f"Requisitos:\n{op['requisitos']}")
        self.txt_op.configure(state="disabled")

    def _tab_cuentas(self):
        f = self.tab_cuentas
        self.lbl_cuentas = ttk.Label(f, font=("Segoe UI", 12), justify="left")
        self.lbl_cuentas.pack(anchor="w", pady=8)
        ttk.Button(f, text="Actualizar", command=self._refrescar_cuentas).pack(anchor="w")

    # ---------- acciones --------------------------------------------------
    def _detectar(self):
        try:
            if not adb.disponible():
                self.lbl_equipo.configure(text="ADB no instalado (ver LEEME)")
                self.registrar("ADB no encontrado: instala platform-tools junto al programa.")
                return
            equipos = adb.detectar()
            if not equipos:
                self.lbl_equipo.configure(text="Ningun equipo listo (revisa USB y depuracion)")
                self.registrar("Deteccion USB: sin equipos en estado 'device'.")
                return
            eq = equipos[0]
            texto = f"{eq.get('marca', '')} {eq.get('modelo', '')} · Android {eq.get('android', '')}"
            self.lbl_equipo.configure(text=texto)
            self.vars["marca"].set(eq.get("marca", ""))
            self.vars["modelo"].set(eq.get("modelo", ""))
            self.registrar(f"Equipo detectado: {texto} (serie {eq.get('serial', '')}).")
        except Exception as e:
            self.registrar(f"Error al detectar: {e}")

    def _validar_imei(self):
        ok, msg = imei_mod.validar(self.vars["imei"].get())
        (messagebox.showinfo if ok else messagebox.showwarning)(APP_NAME, msg)
        self.registrar(f"Validacion IMEI: {msg}")

    def _numero(self, var: tk.StringVar) -> float:
        try:
            return float(var.get().replace(",", ".") or 0)
        except ValueError:
            return 0.0

    def _guardar_orden(self):
        if self.almacen is None:
            messagebox.showerror(APP_NAME, "Sin conexion al almacen de datos.")
            return
        ok, msg = imei_mod.validar(self.vars["imei"].get())
        if not ok:
            messagebox.showwarning(APP_NAME, f"No guardo la orden: {msg}")
            return
        if not self.vars["cliente"].get().strip():
            messagebox.showwarning(APP_NAME, "Falta el nombre del cliente.")
            return
        datos = {
            "cliente": self.vars["cliente"].get().strip(),
            "telefono": self.vars["telefono"].get().strip(),
            "marca": self.vars["marca"].get().strip(),
            "modelo": self.vars["modelo"].get().strip(),
            "imei": imei_mod.limpiar(self.vars["imei"].get()),
            "compania": self.var_compania.get(),
            "via": self.var_via.get(),
            "costo": self._numero(self.vars["costo"]),
            "precio": self._numero(self.vars["precio"]),
            "anticipo": self._numero(self.vars["anticipo"]),
            "estado": self.var_estado.get(),
            "codigo": self.vars["codigo"].get().strip(),
            "notas": self.vars["notas"].get().strip(),
        }
        try:
            if self.orden_seleccionada is not None:
                self.almacen.actualizar_orden(self.orden_seleccionada, datos)
                self.registrar(f"Orden #{self.orden_seleccionada} actualizada.")
            else:
                nuevo = self.almacen.crear_orden(datos)
                self.registrar(f"Orden creada: {datos['cliente']} · {datos['marca']} "
                               f"{datos['modelo']} · IMEI {datos['imei']}")
                _ = nuevo
        except Exception as e:
            messagebox.showerror(APP_NAME, f"No se pudo guardar: {e}")
            return
        self._limpiar_form()
        self._refrescar_ordenes()
        self._refrescar_cuentas()

    def _limpiar_form(self):
        for var in self.vars.values():
            var.set("")
        self.var_estado.set(ESTADOS[0])
        self.orden_seleccionada = None

    def _refrescar_ordenes(self):
        if self.almacen is None:
            return
        for fila in self.tree.get_children():
            self.tree.delete(fila)
        try:
            for o in self.almacen.listar_ordenes():
                saldo = float(o.get("precio", 0) or 0) - float(o.get("anticipo", 0) or 0)
                self.tree.insert("", "end", iid=str(o["id"]), values=(
                    o["id"], o.get("cliente", ""), f"{o.get('marca', '')} {o.get('modelo', '')}",
                    o.get("imei", ""), o.get("via", ""), o.get("precio", 0),
                    saldo, o.get("estado", "")))
        except Exception as e:
            self.registrar(f"No se pudieron listar las ordenes: {e}")

    def _orden_elegida(self, _e=None):
        sel = self.tree.selection()
        if not sel or self.almacen is None:
            return
        try:
            orden = self.almacen.obtener_orden(sel[0])
        except Exception:
            orden = None
        if not orden:
            return
        self.orden_seleccionada = orden["id"]
        for clave in self.vars:
            valor = orden.get(clave, "")
            self.vars[clave].set("" if valor is None else str(valor))
        self.var_compania.set(orden.get("compania", ""))
        self.var_via.set(orden.get("via", VIAS[1]))
        self.var_estado.set(orden.get("estado", ESTADOS[0]))
        self.registrar(f"Orden #{orden['id']} cargada en el formulario.")

    def _orden_actual(self) -> dict | None:
        sel = self.tree.selection()
        if not sel or self.almacen is None:
            messagebox.showinfo(APP_NAME, "Elige una orden de la lista.")
            return None
        return self.almacen.obtener_orden(sel[0])

    def _copiar_solicitud(self):
        orden = self._orden_actual()
        if not orden:
            return
        texto = texto_solicitud(orden)
        self.clipboard_clear()
        self.clipboard_append(texto)
        self.registrar("Solicitud copiada: pegala en la pagina/app de tu proveedor de codigos.")

    def _ver_marcado(self):
        orden = self._orden_actual()
        marca = orden.get("marca", "") if orden else ""
        messagebox.showinfo("Pasos para marcar el codigo", instrucciones_marcado(marca))

    def _eliminar_orden(self):
        sel = self.tree.selection()
        if not sel or self.almacen is None:
            return
        if messagebox.askyesno(APP_NAME, "Eliminar esta orden? No se puede deshacer."):
            self.almacen.eliminar_orden(sel[0])
            self.registrar(f"Orden eliminada: {sel[0]}")
            self._limpiar_form()
            self._refrescar_ordenes()
            self._refrescar_cuentas()

    def _refrescar_cuentas(self):
        if self.almacen is None:
            return
        try:
            r = self.almacen.resumen()
        except Exception as e:
            self.registrar(f"No se pudieron cargar las cuentas: {e}")
            return
        self.lbl_cuentas.configure(text=(
            f"Ordenes activas: {r['total_ordenes']}   ·   Entregadas: {r['entregadas']}\n"
            f"Vendido: RD$ {r['vendido']:,.2f}\n"
            f"Costos: RD$ {r['costos']:,.2f}\n"
            f"Ganancia: RD$ {r['ganancia']:,.2f}\n"
            f"Por cobrar: RD$ {r['por_cobrar']:,.2f}"))


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
