import logging
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from sistema_rural.excepciones import ErrorRural
from sistema_rural.interfaz.ventana_principal import VentanaPrincipal
from sistema_rural.servicios.autenticacion import ROLES, ServicioAutenticacion
from sistema_rural.servicios.persistencia import GestorPersistencia
from sistema_rural.servicios.sistema_rural import SistemaRural, cargar_profesionales_demo


class VentanaConfiguracionCuentas(tk.Tk):
    """Configuración inicial: crea una cuenta por cada perfil."""

    def __init__(self, autenticacion):
        super().__init__()
        self.title("Configuración inicial de usuarios")
        self.geometry("560x440")
        self.resizable(False, False)
        self.autenticacion = autenticacion
        self.resultado = False
        ttk.Label(
            self,
            text="Cree las cuentas iniciales. Cada trabajador tendrá su propio acceso.",
            wraplength=520,
        ).pack(padx=16, pady=12)
        contenedor = ttk.Frame(self)
        contenedor.pack(fill="both", expand=True, padx=16)
        self.campos = {}
        for fila, rol in enumerate(ROLES):
            ttk.Label(contenedor, text=rol, font=("TkDefaultFont", 10, "bold")).grid(
                row=fila * 2, column=0, sticky="w", pady=(8, 0)
            )
            usuario = ttk.Entry(contenedor, width=22)
            clave = ttk.Entry(contenedor, width=22, show="*")
            usuario.grid(row=fila * 2 + 1, column=0, padx=(0, 8), sticky="w")
            clave.grid(row=fila * 2 + 1, column=1, sticky="w")
            usuario.insert(0, rol.lower().replace("ó", "o").replace("é", "e").replace(" ", "_"))
            self.campos[rol] = (usuario, clave)
        ttk.Label(self, text="Las contraseñas deben tener al menos 8 caracteres.").pack(pady=8)
        ttk.Button(self, text="Crear cuentas", command=self._guardar).pack(pady=8)

    def _guardar(self):
        cuentas = {
            rol: {"usuario": campos[0].get(), "contrasena": campos[1].get()}
            for rol, campos in self.campos.items()
        }
        try:
            self.autenticacion.crear_usuarios_iniciales(cuentas)
        except ValueError as error:
            messagebox.showerror("No se pudieron crear las cuentas", str(error), parent=self)
            return
        self.resultado = True
        messagebox.showinfo("Cuentas creadas", "Las cuatro cuentas se crearon correctamente.", parent=self)
        self.destroy()


class VentanaLogin(tk.Tk):
    def __init__(self, autenticacion):
        super().__init__()
        self.title("Acceso - SistemaRural-PE")
        self.geometry("360x220")
        self.resizable(False, False)
        self.autenticacion = autenticacion
        self.resultado = None
        marco = ttk.Frame(self, padding=20)
        marco.pack(fill="both", expand=True)
        ttk.Label(marco, text="Inicio de sesión", font=("TkDefaultFont", 14, "bold")).pack(pady=(0, 14))
        ttk.Label(marco, text="Usuario").pack(anchor="w")
        self.usuario = ttk.Entry(marco, width=36)
        self.usuario.pack(fill="x", pady=(0, 8))
        ttk.Label(marco, text="Contraseña").pack(anchor="w")
        self.clave = ttk.Entry(marco, width=36, show="*")
        self.clave.pack(fill="x", pady=(0, 12))
        ttk.Button(marco, text="Ingresar", command=self._ingresar).pack()
        self.bind("<Return>", lambda evento: self._ingresar())
        self.usuario.focus_set()

    def _ingresar(self):
        usuario = self.usuario.get().strip()
        rol = self.autenticacion.autenticar(usuario, self.clave.get())
        if rol is None:
            messagebox.showerror("Acceso denegado", "Usuario o contraseña incorrectos.", parent=self)
            self.clave.delete(0, tk.END)
            return
        self.resultado = (usuario, rol)
        self.destroy()


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        gestor = GestorPersistencia.obtener_instancia()
        sistema = SistemaRural(gestor)
        sistema.cargar()
        if not sistema.profesionales:
            cargar_profesionales_demo(sistema)
            sistema.guardar()
        autenticacion = ServicioAutenticacion()
        if not autenticacion.existe_usuarios():
            configuracion = VentanaConfiguracionCuentas(autenticacion)
            configuracion.mainloop()
            if not configuracion.resultado:
                return
        login = VentanaLogin(autenticacion)
        login.mainloop()
        if login.resultado is None:
            return
        usuario, rol = login.resultado
    except (ErrorRural, ValueError) as error:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror("No se pudo iniciar el sistema", str(error))
        sys.exit(1)
    VentanaPrincipal(sistema, usuario, rol).mainloop()


if __name__ == "__main__":
    main()
