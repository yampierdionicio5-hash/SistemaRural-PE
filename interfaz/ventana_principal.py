import calendar as calendario
import logging
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date, datetime

from sistema_rural.dominio.medicamento import Medicamento
from sistema_rural.excepciones import ErrorRural

logger = logging.getLogger(__name__)


class VentanaPrincipal(tk.Tk):
    """Interfaz gráfica: cada botón está enlazado a un handler on_*."""

    def __init__(self, sistema, usuario, rol):
        super().__init__()
        self.title("SistemaRural-PE - Puesto de Salud Barrio 1, Alto Trujillo")
        self.geometry("1080x700")
        self._sistema = sistema
        self._usuario = usuario
        self._rol = rol
        self.title(f"SistemaRural-PE - {rol} ({usuario})")
        self._profesionales = {p.nro_colegiatura: p for p in sistema.profesionales}
        self._construir_pestanas()
        self._refrescar_todo()

    # ---------- utilidades de la interfaz ----------

    @staticmethod
    def _formulario(marco, campos):
        entradas = {}
        for fila, (clave, etiqueta) in enumerate(campos):
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w", padx=4, pady=2)
            entrada = ttk.Entry(marco, width=34)
            entrada.grid(row=fila, column=1, padx=4, pady=2)
            entradas[clave] = entrada
        return entradas

    @staticmethod
    def _valores(entradas):
        return {clave: entrada.get().strip() for clave, entrada in entradas.items()}

    @staticmethod
    def _limpiar(entradas):
        for entrada in entradas.values():
            entrada.delete(0, tk.END)

    @staticmethod
    def _tabla(marco, columnas, alto=8):
        tabla = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings", height=alto)
        for clave, titulo, ancho in columnas:
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=ancho, anchor="w")
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y", pady=4)
        tabla.pack(fill="both", expand=True, padx=(4, 0), pady=4)
        return tabla

    @staticmethod
    def _llenar(tabla, filas, iids=None):
        tabla.delete(*tabla.get_children())
        for posicion, fila in enumerate(filas):
            # El iid guarda el valor original (por ejemplo el DNI) sin que Tk lo convierta a número.
            tabla.insert("", tk.END, iid=iids[posicion] if iids else None, values=fila)

    @staticmethod
    def _botones(marco, acciones):
        barra = ttk.Frame(marco)
        barra.pack(anchor="w", pady=4)
        for texto, comando in acciones:
            ttk.Button(barra, text=texto, command=comando).pack(side="left", padx=4)

    def _mostrar_texto(self, titulo, texto):
        ventana = tk.Toplevel(self)
        ventana.title(titulo)
        ventana.geometry("720x520")
        caja = tk.Text(ventana, wrap="word")
        caja.insert(tk.END, texto)
        caja.config(state="disabled")
        caja.pack(fill="both", expand=True, padx=6, pady=6)

    def _ejecutar(self, accion, exito=None):
        """Ejecuta una acción, guarda los datos y muestra el resultado al usuario."""
        try:
            accion()
            self._sistema.guardar()
        except ErrorRural as error:
            messagebox.showerror("No se pudo completar la operación", str(error))
            return False
        except Exception:
            logger.exception("Error inesperado")
            messagebox.showerror("Error", "Ocurrió un error inesperado. Revise el registro del sistema.")
            return False
        self._refrescar_todo()
        if exito:
            messagebox.showinfo("Listo", exito)
        return True

    @staticmethod
    def _hora_a_24h(hora):
        """Convierte la hora visible AM/PM al formato de 24 horas del dominio."""
        try:
            return datetime.strptime(hora.strip().upper(), "%I:%M %p").strftime("%H:%M")
        except ValueError:
            raise ErrorRural("Ingrese la hora en formato AM/PM, por ejemplo 09:30 AM o 02:45 PM.")

    @staticmethod
    def _hora_a_12h(hora):
        try:
            return datetime.strptime(hora, "%H:%M").strftime("%I:%M %p")
        except (TypeError, ValueError):
            return hora

    def _abrir_calendario(self, entrada):
        """Muestra un calendario emergente y coloca la fecha elegida en el campo."""
        try:
            actual = datetime.strptime(entrada.get(), "%Y-%m-%d").date()
        except ValueError:
            actual = date.today()
        ventana = tk.Toplevel(self)
        ventana.title("Seleccionar fecha")
        ventana.transient(self)
        ventana.grab_set()
        estado = {"anio": actual.year, "mes": actual.month}
        encabezado = ttk.Frame(ventana)
        encabezado.pack(fill="x", padx=8, pady=8)
        titulo = ttk.Label(encabezado, width=20, anchor="center")
        titulo.pack(side="left", expand=True)
        cuerpo = ttk.Frame(ventana)
        cuerpo.pack(padx=8, pady=(0, 8))

        def dibujar():
            for widget in cuerpo.winfo_children():
                widget.destroy()
            meses = ("", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre")
            titulo.config(text=f"{meses[estado['mes']]} {estado['anio']}")
            for col, dia in enumerate(("Lu", "Ma", "Mi", "Ju", "Vi", "Sa", "Do")):
                ttk.Label(cuerpo, text=dia, width=4, anchor="center").grid(row=0, column=col, padx=1, pady=2)
            for fila, semana in enumerate(calendario.monthcalendar(estado["anio"], estado["mes"]), start=1):
                for col, numero in enumerate(semana):
                    if numero:
                        ttk.Button(cuerpo, text=str(numero), width=3,
                                   command=lambda n=numero: elegir(n)).grid(row=fila, column=col, padx=1, pady=1)

        def elegir(numero):
            entrada.delete(0, tk.END)
            entrada.insert(0, date(estado["anio"], estado["mes"], numero).isoformat())
            ventana.destroy()

        def mover(delta):
            mes = estado["mes"] + delta
            if mes < 1:
                estado["mes"], estado["anio"] = 12, estado["anio"] - 1
            elif mes > 12:
                estado["mes"], estado["anio"] = 1, estado["anio"] + 1
            else:
                estado["mes"] = mes
            dibujar()

        ttk.Button(encabezado, text="‹", width=3, command=lambda: mover(-1)).pack(side="left")
        ttk.Button(encabezado, text="›", width=3, command=lambda: mover(1)).pack(side="right")
        dibujar()

    # ---------- construcción de pestañas ----------

    def _construir_pestanas(self):
        pestanas = ttk.Notebook(self)
        pestanas.pack(fill="both", expand=True, padx=6, pady=6)
        permisos = {
            "Recepción": (self._pestana_pacientes, self._pestana_citas),
            "Médico": (self._pestana_atenciones,),
            "Farmacia": (self._pestana_inventario,),
            "Administración": (self._pestana_reportes, self._pestana_profesionales),
        }
        for construir in permisos.get(self._rol, ()):
            construir(pestanas)

    def _pestana_pacientes(self, pestanas):
        marco = ttk.Frame(pestanas)
        pestanas.add(marco, text="Pacientes")
        formulario = ttk.Frame(marco)
        formulario.pack(anchor="w")
        self._f_paciente = self._formulario(formulario, [
            ("dni", "DNI"), ("nombres", "Nombres"), ("apellidos", "Apellidos"),
            ("fecha_nacimiento", "Nacimiento (AAAA-MM-DD)"), ("sexo", "Sexo (M/F)"),
            ("direccion", "Dirección"),
        ])
        self._botones(marco, [
            ("Registrar", self.on_registrar_paciente),
            ("Actualizar", self.on_actualizar_paciente),
            ("Buscar (DNI / apellidos)", self.on_buscar),
            ("Mostrar todos", self._refrescar_pacientes),
            ("Ver ficha completa", self.on_ver_ficha),
            ("Eliminar paciente", self.on_eliminar_paciente),
        ])
        contenedor = ttk.Frame(marco)
        contenedor.pack(fill="both", expand=True)
        self._tabla_pacientes = self._tabla(contenedor, [
            ("dni", "DNI", 90), ("nombres", "Nombres", 140), ("apellidos", "Apellidos", 160),
            ("nacimiento", "Nacimiento", 95), ("sexo", "Sexo", 45), ("edad", "Edad", 45),
            ("direccion", "Dirección", 300),
        ])
        self._tabla_pacientes.bind("<Double-1>", lambda evento: self.on_ver_ficha())

    def _pestana_citas(self, pestanas):
        marco = ttk.Frame(pestanas)
        pestanas.add(marco, text="Citas")
        formulario = ttk.Frame(marco)
        formulario.pack(anchor="w")
        self._f_cita = self._formulario(formulario, [
            ("dni", "DNI del paciente"), ("fecha", "Fecha de la cita"),
            ("hora", "Hora (ej. 09:30 AM)"),
            ("id_cita", "ID de cita (para reprogramar/cancelar)"),
        ])
        ttk.Button(formulario, text="Calendario", width=4,
                   command=lambda: self._abrir_calendario(self._f_cita["fecha"])).grid(row=1, column=2, padx=3)
        ttk.Label(formulario, text="Use hora peruana AM/PM").grid(row=2, column=2, sticky="w", padx=4)
        ttk.Label(formulario, text="Especialidad").grid(row=4, column=0, sticky="w", padx=4, pady=2)
        especialidades = sorted({p.especialidad for p in self._sistema.profesionales if p.activo})
        self._combo_especialidad = ttk.Combobox(formulario, width=45, state="readonly", values=especialidades)
        self._combo_especialidad.grid(row=4, column=1, padx=4, pady=2)
        self._combo_especialidad.bind("<<ComboboxSelected>>", lambda evento: self._actualizar_doctores_disponibles())
        ttk.Label(formulario, text="Doctor(a)").grid(row=5, column=0, sticky="w", padx=4, pady=2)
        self._combo_profesional = ttk.Combobox(formulario, width=45, state="readonly", values=[])
        self._combo_profesional.grid(row=5, column=1, padx=4, pady=2)
        self._botones(marco, [
            ("Programar", self.on_programar_cita),
            ("Reprogramar", self.on_reprogramar_cita),
            ("Cancelar", self.on_cancelar_cita),
        ])
        contenedor = ttk.Frame(marco)
        contenedor.pack(fill="both", expand=True)
        self._tabla_citas = self._tabla(contenedor, [
            ("id", "ID", 85), ("fecha", "Fecha", 90), ("hora", "Hora", 70), ("dni", "DNI", 90), ("paciente", "Paciente", 200),
            ("profesional", "Profesional", 200), ("especialidad", "Especialidad", 140), ("estado", "Estado", 100),
        ])

    def _pestana_atenciones(self, pestanas):
        marco = ttk.Frame(pestanas)
        pestanas.add(marco, text="Atenciones")
        formulario = ttk.Frame(marco)
        formulario.pack(anchor="w")
        self._f_atencion = self._formulario(formulario, [
            ("id_cita", "ID de cita (ej. CIT-001)"), ("motivo", "Motivo de consulta"),
            ("diagnostico", "Diagnóstico"), ("tratamiento", "Tratamiento"),
        ])
        filtro_doctor = ttk.Frame(marco)
        filtro_doctor.pack(anchor="w", pady=(6, 0))
        ttk.Label(filtro_doctor, text="Ver citas y atenciones del doctor:").pack(side="left", padx=4)
        doctores = [f"{p.nombre_completo()} - {p.nro_colegiatura}" for p in self._sistema.profesionales]
        self._doctores_atenciones = {f"{p.nombre_completo()} - {p.nro_colegiatura}": p for p in self._sistema.profesionales}
        self._combo_doctor_atenciones = ttk.Combobox(filtro_doctor, width=42, state="readonly", values=doctores)
        self._combo_doctor_atenciones.pack(side="left", padx=4)
        self._combo_doctor_atenciones.bind("<<ComboboxSelected>>", lambda evento: self._filtrar_citas_doctor())
        self._botones(marco, [("Registrar atención", self.on_registrar_atencion),
                              ("Mostrar todas las citas", self._mostrar_todas_citas_medico)])
        self._tabla_citas_medico = self._tabla(marco, [
            ("id", "ID cita", 85), ("fecha", "Fecha", 90), ("hora", "Hora", 70),
            ("paciente", "Paciente", 190), ("dni", "DNI", 90), ("estado", "Estado", 100),
        ], alto=5)
        self._tabla_citas_medico.bind("<<TreeviewSelect>>", self._seleccionar_cita_para_atencion)
        filtro = ttk.Frame(marco)
        filtro.pack(anchor="w", pady=(8, 0))
        ttk.Label(filtro, text="Ver las citas del día:").pack(side="left", padx=4)
        self._fecha_atenciones = ttk.Entry(filtro, width=14)
        self._fecha_atenciones.pack(side="left", padx=4)
        ttk.Button(filtro, text="Calendario",
                   command=lambda: self._abrir_calendario(self._fecha_atenciones)).pack(side="left", padx=3)
        self._botones(marco, [
            ("Filtrar por día", self._filtrar_citas_doctor),
            ("Mostrar todas las fechas", self._limpiar_filtro_fecha_doctor),
        ])
        contenedor = ttk.Frame(marco)
        contenedor.pack(fill="both", expand=True)
        self._tabla_atenciones = self._tabla(contenedor, [
            ("fecha", "Fecha", 85), ("dni", "DNI", 85), ("paciente", "Paciente", 150),
            ("profesional", "Profesional", 130), ("motivo", "Motivo", 150),
            ("diagnostico", "Diagnóstico", 140), ("tratamiento", "Tratamiento", 160),
        ], alto=6)

    def _pestana_inventario(self, pestanas):
        marco = ttk.Frame(pestanas)
        pestanas.add(marco, text="Inventario")
        formulario = ttk.Frame(marco)
        formulario.pack(anchor="w")
        self._f_med = self._formulario(formulario, [
            ("codigo", "Código"), ("nombre", "Nombre"), ("cantidad", "Cantidad"),
            ("vence", "Vence (AAAA-MM-DD)"),
        ])
        self._botones(marco, [
            ("Nuevo medicamento", self.on_nuevo_medicamento),
            ("Registrar ingreso", self.on_ingreso),
            ("Dar de baja medicamento", self.on_baja_medicamento),
        ])
        salida = ttk.LabelFrame(marco, text="Salida rápida de medicamentos")
        salida.pack(fill="x", padx=4, pady=4)
        ttk.Label(salida, text="Buscar medicamento:").grid(row=0, column=0, padx=4, pady=5, sticky="w")
        self._combo_salida = ttk.Combobox(salida, width=48, state="normal")
        self._combo_salida.grid(row=0, column=1, padx=4, pady=5, sticky="w")
        self._combo_salida.bind("<KeyRelease>", self._filtrar_medicamentos_salida)
        self._combo_salida.bind("<<ComboboxSelected>>", self._seleccionar_medicamento_salida)
        ttk.Label(salida, text="Cantidad:").grid(row=0, column=2, padx=4, pady=5)
        self._cantidad_salida = ttk.Entry(salida, width=10)
        self._cantidad_salida.grid(row=0, column=3, padx=4, pady=5)
        ttk.Button(salida, text="Registrar salida", command=self.on_salida).grid(row=0, column=4, padx=6, pady=5)
        contenedor = ttk.Frame(marco)
        contenedor.pack(fill="both", expand=True)
        self._tabla_inventario = self._tabla(contenedor, [
            ("codigo", "Código", 90), ("nombre", "Nombre", 250), ("stock", "Stock", 80), ("vence", "Vencimiento", 120),
        ], alto=7)
        self._alertas = ttk.Label(marco, text="", foreground="red", justify="left")
        self._alertas.pack(anchor="w", padx=4)

    def _pestana_reportes(self, pestanas):
        marco = ttk.Frame(pestanas)
        pestanas.add(marco, text="Reportes")
        self._botones(marco, [
            ("Reporte semanal", lambda: self.on_generar_reporte(7)),
            ("Reporte mensual", lambda: self.on_generar_reporte(30)),
        ])
        self._texto_reporte = tk.Text(marco, height=22, state="disabled")
        self._texto_reporte.pack(fill="both", expand=True, padx=4, pady=4)

    def _pestana_profesionales(self, pestanas):
        marco = ttk.Frame(pestanas)
        pestanas.add(marco, text="Profesionales")
        formulario = ttk.Frame(marco)
        formulario.pack(anchor="w", padx=4, pady=4)
        self._f_profesional = self._formulario(formulario, [
            ("dni", "DNI (8 dígitos)"), ("nombres", "Nombres"),
            ("apellidos", "Apellidos"), ("fecha_nacimiento", "Nacimiento (AAAA-MM-DD)"),
            ("sexo", "Sexo (M/F)"), ("colegiatura", "N.º de colegiatura"),
            ("especialidad", "Especialidad"),
        ])
        self._botones(marco, [
            ("Agregar profesional", self.on_agregar_profesional),
            ("Actualizar seleccionado", self.on_actualizar_profesional),
            ("Desactivar seleccionado", self.on_desactivar_profesional),
            ("Limpiar", lambda: self._limpiar(self._f_profesional)),
        ])
        self._tabla_profesionales = self._tabla(marco, [
            ("colegiatura", "Colegiatura", 120), ("nombre", "Nombre", 220),
            ("especialidad", "Especialidad", 180), ("estado", "Estado", 90),
        ])
        self._tabla_profesionales.bind("<<TreeviewSelect>>", self._seleccionar_profesional)

    # ---------- refresco de tablas ----------

    def _actualizar_doctores_disponibles(self):
        especialidad = self._combo_especialidad.get()
        profesionales = [p for p in self._sistema.profesionales if p.activo and p.especialidad == especialidad]
        self._profesionales = {p.nro_colegiatura: p for p in self._sistema.profesionales}
        valores = [f"{p.nombre_completo()} - {p.nro_colegiatura}" for p in profesionales]
        self._doctores_por_etiqueta = {etiqueta: p for etiqueta, p in zip(valores, profesionales)}
        self._combo_profesional.configure(values=valores)
        self._combo_profesional.set("")

    def _refrescar_combo_citas(self):
        if not hasattr(self, "_combo_especialidad"):
            return
        especialidades = sorted({p.especialidad for p in self._sistema.profesionales if p.activo})
        self._combo_especialidad.configure(values=especialidades)
        if self._combo_especialidad.get() not in especialidades:
            self._combo_especialidad.set("")
        self._combo_profesional.configure(values=[])
        self._combo_profesional.set("")

    def _lista_medicamentos_salida(self):
        return [f"{m.nombre} - {m.codigo}" for m in self._sistema.inventario.medicamentos]

    def _filtrar_medicamentos_salida(self, evento=None):
        texto = self._combo_salida.get().strip().casefold()
        coincidencias = [opcion for opcion in self._lista_medicamentos_salida()
                         if texto in opcion.casefold()]
        self._combo_salida.configure(values=coincidencias)
        if coincidencias:
            self._combo_salida.event_generate("<Down>")

    def _seleccionar_medicamento_salida(self, evento=None):
        """La selección conserva nombre y código para evitar salidas equivocadas."""
        return self._combo_salida.get()

    def _limpiar_filtro_fecha_doctor(self):
        self._fecha_atenciones.delete(0, tk.END)
        self._filtrar_citas_doctor()

    def _refrescar_profesionales(self):
        if not hasattr(self, "_tabla_profesionales"):
            return
        profesionales = self._sistema.profesionales
        self._llenar(self._tabla_profesionales, [
            (p.nro_colegiatura, p.nombre_completo(), p.especialidad, "Activo" if p.activo else "Inactivo")
            for p in profesionales
        ], iids=[p.nro_colegiatura for p in profesionales])

    def _seleccionar_profesional(self, evento=None):
        seleccion = self._tabla_profesionales.selection()
        if not seleccion:
            return
        profesional = self._sistema.obtener_profesional(seleccion[0])
        valores = {"dni": profesional.dni, "nombres": profesional.nombres,
                   "apellidos": profesional.apellidos, "fecha_nacimiento": profesional.fecha_nacimiento.isoformat(),
                   "sexo": profesional.sexo, "colegiatura": profesional.nro_colegiatura,
                   "especialidad": profesional.especialidad}
        for clave, valor in valores.items():
            campo = self._f_profesional[clave]
            campo.delete(0, tk.END)
            campo.insert(0, valor)

    def _refrescar_pacientes(self, pacientes=None):
        pacientes = self._sistema.pacientes if pacientes is None else pacientes
        self._llenar(
            self._tabla_pacientes,
            [(p.dni, p.nombres, p.apellidos, p.fecha_nacimiento.isoformat(), p.sexo, p.edad(), p.direccion)
             for p in pacientes],
            iids=[p.dni for p in pacientes],
        )

    def _filtrar_citas_doctor(self):
        profesional = self._doctores_atenciones.get(self._combo_doctor_atenciones.get())
        if profesional is None:
            self._llenar(self._tabla_citas_medico, [])
            self._refrescar_atenciones([])
            return
        citas = list(self._sistema.citas_de_profesional(profesional.nro_colegiatura))
        fecha_texto = self._fecha_atenciones.get().strip() if hasattr(self, "_fecha_atenciones") else ""
        if fecha_texto:
            try:
                fecha_filtro = datetime.strptime(fecha_texto, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Fecha no válida", "Seleccione una fecha válida desde el calendario.")
                return
            citas = [c for c in citas if c.fecha == fecha_filtro]
            atenciones = [a for a in self._sistema.atenciones_de_profesional(profesional.nro_colegiatura)
                          if a.fecha == fecha_filtro]
        else:
            atenciones = self._sistema.atenciones_de_profesional(profesional.nro_colegiatura)
        self._llenar(self._tabla_citas_medico, [
            (f"CIT-{c.id_cita:03d}", c.fecha.isoformat(), self._hora_a_12h(c.hora),
             c.paciente.nombre_completo(), c.paciente.dni, c.estado)
            for c in citas
        ], iids=[str(c.id_cita) for c in citas])
        self._refrescar_atenciones(atenciones)

    def _mostrar_todas_citas_medico(self):
        self._llenar(self._tabla_citas_medico, [
            (f"CIT-{c.id_cita:03d}", c.fecha.isoformat(), self._hora_a_12h(c.hora),
             c.paciente.nombre_completo(), c.paciente.dni, c.estado)
            for c in sorted(self._sistema.citas, key=lambda c: (c.fecha, c.hora))
        ], iids=[str(c.id_cita) for c in sorted(self._sistema.citas, key=lambda c: (c.fecha, c.hora))])
        self._refrescar_atenciones()

    def _seleccionar_cita_para_atencion(self, evento=None):
        seleccion = self._tabla_citas_medico.selection()
        if seleccion:
            self._f_atencion["id_cita"].delete(0, tk.END)
            self._f_atencion["id_cita"].insert(0, f"CIT-{int(seleccion[0]):03d}")

    def _refrescar_atenciones(self, atenciones=None):
        atenciones = self._sistema.atenciones if atenciones is None else atenciones
        self._llenar(self._tabla_atenciones, [
            (a.fecha.isoformat(), a.paciente.dni, a.paciente.nombre_completo(),
             a.profesional.nombre_completo(), a.motivo_consulta, a.diagnostico, a.tratamiento)
            for a in atenciones
        ])

    def _refrescar_todo(self):
        """Actualiza únicamente los módulos disponibles para el perfil conectado."""
        if self._rol == "Recepción":
            self._refrescar_pacientes()
            self._refrescar_combo_citas()
            self._llenar(self._tabla_citas, [
                (f"CIT-{c.id_cita:03d}", c.fecha.isoformat(), self._hora_a_12h(c.hora), c.paciente.dni, c.paciente.nombre_completo(),
                 c.profesional.nombre_completo(), c.especialidad, c.estado)
                for c in self._sistema.citas
            ])
        elif self._rol == "Médico":
            if self._combo_doctor_atenciones.get():
                self._filtrar_citas_doctor()
            else:
                self._mostrar_todas_citas_medico()
        elif self._rol == "Farmacia":
            medicamentos = self._sistema.inventario.medicamentos
            self._llenar(
                self._tabla_inventario,
                [(m.codigo, m.nombre, m.stock, m.fecha_vencimiento.isoformat())
                 for m in medicamentos],
                iids=[m.codigo for m in medicamentos],
            )
            self._alertas.config(text="\\n".join(self._sistema.inventario.generar_alertas()))
        elif self._rol == "Administración":
            self._refrescar_profesionales()
        # Administración genera reportes bajo demanda y actualiza la lista de profesionales.

    # ---------- handlers de eventos ----------

    def on_eliminar_paciente(self):
        seleccion = self._tabla_pacientes.selection()
        if not seleccion:
            messagebox.showinfo("Eliminar paciente", "Seleccione un paciente de la tabla.")
            return
        dni = seleccion[0]
        try:
            paciente = self._sistema.obtener_paciente(dni)
        except ErrorRural as error:
            messagebox.showerror("No se pudo completar la operación", str(error))
            return
        confirmado = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Desea eliminar al paciente {paciente.nombre_completo()} (DNI {dni})?\n\n"
            "Solo se puede eliminar si no tiene citas ni atenciones registradas.",
        )
        if confirmado:
            self._ejecutar(lambda: self._sistema.eliminar_paciente(dni),
                           "Paciente eliminado correctamente.")

    def on_registrar_paciente(self):
        """Evento: registra al paciente con los datos del formulario (RF-01)."""
        def accion():
            self._sistema.registrar_paciente(**self._valores(self._f_paciente))
            self._limpiar(self._f_paciente)
        self._ejecutar(accion, "Paciente registrado correctamente.")

    def on_actualizar_paciente(self):
        def accion():
            v = self._valores(self._f_paciente)
            self._sistema.actualizar_paciente(v["dni"], v["nombres"], v["apellidos"], v["direccion"])
            self._limpiar(self._f_paciente)
        self._ejecutar(accion, "Datos del paciente actualizados.")

    def on_buscar(self):
        v = self._valores(self._f_paciente)
        self._refrescar_pacientes(self._sistema.buscar_pacientes(v["dni"], v["apellidos"]))

    def on_ver_ficha(self):
        seleccion = self._tabla_pacientes.selection()
        if not seleccion:
            messagebox.showinfo("Ficha del paciente", "Seleccione un paciente de la tabla.")
            return
        try:
            texto = self._sistema.ficha_paciente(seleccion[0])
        except ErrorRural as error:
            messagebox.showerror("No se pudo completar la operación", str(error))
            return
        self._mostrar_texto("Ficha completa del paciente", texto)

    def on_programar_cita(self):
        resultado = {}

        def accion():
            profesional = getattr(self, "_doctores_por_etiqueta", {}).get(self._combo_profesional.get())
            if profesional is None:
                raise ErrorRural("Seleccione primero una especialidad y luego un doctor.")
            v = self._valores(self._f_cita)
            cita = self._sistema.programar_cita(
                v["dni"], profesional.nro_colegiatura, v["fecha"], hora=self._hora_a_24h(v["hora"])
            )
            self._limpiar(self._f_cita)
            resultado["id"] = cita.id_cita
        if self._ejecutar(accion):
            messagebox.showinfo("Listo", f"Cita programada. ID de la cita: CIT-{resultado['id']:03d}")

    def on_reprogramar_cita(self):
        def accion():
            v = self._valores(self._f_cita)
            self._sistema.obtener_cita(v["id_cita"]).reprogramar(v["fecha"], self._hora_a_24h(v["hora"]))
        self._ejecutar(accion, "Cita reprogramada.")

    def on_cancelar_cita(self):
        def accion():
            self._sistema.obtener_cita(self._valores(self._f_cita)["id_cita"]).cancelar()
        self._ejecutar(accion, "Cita cancelada.")

    def on_registrar_atencion(self):
        def accion():
            v = self._valores(self._f_atencion)
            self._sistema.registrar_atencion(v["id_cita"], v["motivo"], v["diagnostico"], v["tratamiento"])
            self._limpiar(self._f_atencion)
        self._ejecutar(accion, "Atención clínica registrada.")

    def on_buscar_atenciones(self):
        """Compatibilidad: aplica el filtro de día y profesional de la vista actual."""
        self._filtrar_citas_doctor()

    def on_nuevo_medicamento(self):
        def accion():
            v = self._valores(self._f_med)
            self._sistema.inventario.agregar_medicamento(
                Medicamento(v["codigo"], v["nombre"], v["cantidad"], v["vence"])
            )
            self._limpiar(self._f_med)
        self._ejecutar(accion, "Medicamento registrado.")

    def on_ingreso(self):
        def accion():
            v = self._valores(self._f_med)
            self._sistema.inventario.registrar_ingreso(v["codigo"], v["cantidad"])
        self._ejecutar(accion, "Ingreso registrado.")

    def on_salida(self):
        def accion():
            seleccion = self._combo_salida.get().strip()
            medicamento = next((m for m in self._sistema.inventario.medicamentos
                                if seleccion == f"{m.nombre} - {m.codigo}"), None)
            if medicamento is None:
                raise ErrorRural("Busque y seleccione un medicamento de la lista de coincidencias.")
            cantidad = self._cantidad_salida.get().strip()
            self._sistema.inventario.registrar_salida(medicamento.codigo, cantidad)
            self._combo_salida.set("")
            self._cantidad_salida.delete(0, tk.END)
        self._ejecutar(accion, "Salida registrada correctamente.")

    def on_baja_medicamento(self):
        seleccion = self._tabla_inventario.selection()
        if not seleccion:
            messagebox.showinfo("Dar de baja medicamento", "Seleccione un medicamento de la tabla.")
            return
        codigo = seleccion[0]
        medicamento = next((m for m in self._sistema.inventario.medicamentos
                            if m.codigo == codigo), None)
        if medicamento is None:
            messagebox.showerror("No encontrado", "No se encontró el medicamento seleccionado.")
            return
        confirmado = messagebox.askyesno(
            "Confirmar baja",
            f"¿Desea dar de baja {medicamento.nombre} ({codigo})?\n\n"
            "Solo se permite cuando el stock es cero. El historial de movimientos se conservará.",
        )
        if confirmado:
            self._ejecutar(lambda: self._sistema.inventario.dar_de_baja(codigo),
                           "Medicamento dado de baja. El historial se conservó.")

    def on_agregar_profesional(self):
        def accion():
            v = self._valores(self._f_profesional)
            datos = {"dni": v["dni"], "nombres": v["nombres"], "apellidos": v["apellidos"],
                     "fecha_nacimiento": v["fecha_nacimiento"], "sexo": v["sexo"],
                     "nro_colegiatura": v["colegiatura"], "especialidad": v["especialidad"]}
            self._sistema.registrar_profesional(**datos)
            self._limpiar(self._f_profesional)
        self._ejecutar(accion, "Profesional registrado correctamente.")

    def on_actualizar_profesional(self):
        seleccion = self._tabla_profesionales.selection()
        if not seleccion:
            messagebox.showinfo("Profesionales", "Seleccione un profesional de la tabla.")
            return
        def accion():
            v = self._valores(self._f_profesional)
            self._sistema.actualizar_profesional(seleccion[0], v["nombres"], v["apellidos"], v["especialidad"])
        self._ejecutar(accion, "Datos del profesional actualizados.")

    def on_desactivar_profesional(self):
        seleccion = self._tabla_profesionales.selection()
        if not seleccion:
            messagebox.showinfo("Profesionales", "Seleccione un profesional de la tabla.")
            return
        profesional = self._sistema.obtener_profesional(seleccion[0])
        if not profesional.activo:
            messagebox.showinfo("Profesionales", "Este profesional ya está inactivo.")
            return
        if messagebox.askyesno("Confirmar", f"¿Desea desactivar a {profesional.nombre_completo()}?\nNo aparecerá para nuevas citas; sus citas anteriores se conservarán."):
            self._ejecutar(lambda: self._sistema.desactivar_profesional(seleccion[0]), "Profesional desactivado.")

    def on_generar_reporte(self, dias):
        texto = self._sistema.generar_reporte(dias)
        self._texto_reporte.config(state="normal")
        self._texto_reporte.delete("1.0", tk.END)
        self._texto_reporte.insert(tk.END, texto)
        self._texto_reporte.config(state="disabled")
