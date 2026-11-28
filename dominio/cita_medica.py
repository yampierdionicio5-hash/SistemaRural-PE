from datetime import date, datetime

from sistema_rural.excepciones import DatoInvalidoError
from sistema_rural.utilidades.validaciones import parsear_fecha, texto_obligatorio


class CitaMedica:
    """Cita médica. Estados: PENDIENTE, PROGRAMADA, ATENDIDA y CANCELADA (RF-02)."""
    def __init__(self, id_cita, paciente, profesional, fecha, especialidad, estado="PENDIENTE", hora="08:00"):
        self._id_cita = id_cita
        self._paciente = paciente
        self._profesional = profesional
        self._fecha = parsear_fecha(fecha)
        self._hora = self._validar_hora(hora)
        self._especialidad = texto_obligatorio(especialidad, "especialidad")
        self._estado = estado

    @property
    def id_cita(self):
        return self._id_cita

    @property
    def paciente(self):
        return self._paciente

    @property
    def profesional(self):
        return self._profesional

    @property
    def fecha(self):
        return self._fecha

    @property
    def hora(self):
        return self._hora

    @staticmethod
    def _validar_hora(hora):
        try:
            return datetime.strptime(str(hora).strip(), "%H:%M").strftime("%H:%M")
        except (TypeError, ValueError):
            raise DatoInvalidoError("La hora debe tener el formato HH:MM (por ejemplo, 09:30).")

    @property
    def especialidad(self):
        return self._especialidad

    @property
    def estado(self):
        return self._estado

    def programar(self):
        if self._fecha < date.today():
            raise DatoInvalidoError("No se puede programar una cita en una fecha pasada.")
        self._estado = "PROGRAMADA"

    def reprogramar(self, nueva_fecha, nueva_hora=None):
        if self._estado != "PROGRAMADA":
            raise DatoInvalidoError("Solo se pueden reprogramar citas en estado PROGRAMADA.")
        nueva_fecha = parsear_fecha(nueva_fecha)
        if nueva_fecha < date.today():
            raise DatoInvalidoError("La nueva fecha no puede ser pasada.")
        self._fecha = nueva_fecha
        if nueva_hora not in (None, ""):
            self._hora = self._validar_hora(nueva_hora)

    def cancelar(self):
        if self._estado != "PROGRAMADA":
            raise DatoInvalidoError("Solo se pueden cancelar citas en estado PROGRAMADA.")
        self._estado = "CANCELADA"

    def marcar_atendida(self):
        if self._estado != "PROGRAMADA":
            raise DatoInvalidoError("La cita debe estar PROGRAMADA para registrar su atención.")
        self._estado = "ATENDIDA"

    def a_diccionario(self):
        return {
            "id_cita": self._id_cita,
            "dni_paciente": self._paciente.dni,
            "nro_colegiatura": self._profesional.nro_colegiatura,
            "fecha": self._fecha.isoformat(),
            "hora": self._hora,
            "especialidad": self._especialidad,
            "estado": self._estado,
        }
