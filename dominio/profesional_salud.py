from sistema_rural.dominio.persona import Persona
from sistema_rural.utilidades.validaciones import texto_obligatorio


class ProfesionalSalud(Persona):
    """Profesional de salud; puede estar activo o inactivo para nuevas citas."""
    def __init__(self, dni, nombres, apellidos, fecha_nacimiento, sexo, nro_colegiatura, especialidad, activo=True):
        super().__init__(dni, nombres, apellidos, fecha_nacimiento, sexo)
        self._nro_colegiatura = texto_obligatorio(nro_colegiatura, "colegiatura")
        self._especialidad = texto_obligatorio(especialidad, "especialidad")
        self._activo = bool(activo)

    @property
    def nro_colegiatura(self):
        return self._nro_colegiatura

    @property
    def especialidad(self):
        return self._especialidad

    @property
    def activo(self):
        return self._activo

    def actualizar(self, nombres="", apellidos="", especialidad=""):
        if nombres:
            self.nombres = nombres
        if apellidos:
            self.apellidos = apellidos
        if especialidad:
            self._especialidad = texto_obligatorio(especialidad, "especialidad")

    def desactivar(self):
        self._activo = False

    def obtener_resumen(self):
        estado = "Activo" if self._activo else "Inactivo"
        return f"{self.nombre_completo()} ({self._especialidad}) - {self._nro_colegiatura} [{estado}]"
