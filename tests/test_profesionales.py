from sistema_rural.excepciones import DatoInvalidoError, DuplicadoError
from sistema_rural.servicios.sistema_rural import cargar_profesionales_demo
from tests.base import BaseTest, DATOS_PACIENTE, fecha_futura


class TestProfesionales(BaseTest):
    def test_se_pueden_registrar_varios_profesionales(self):
        self.assertEqual(len(self.sistema.profesionales), 5)
        nuevo = self.sistema.registrar_profesional(
            dni="45678901", nombres="Carla", apellidos="Ramírez Flores",
            fecha_nacimiento="1988-06-21", sexo="F",
            nro_colegiatura="CMP-10006", especialidad="Pediatría",
        )
        self.assertEqual(nuevo.especialidad, "Pediatría")
        self.assertEqual(len(self.sistema.profesionales), 6)

    def test_no_permite_colegiatura_duplicada(self):
        with self.assertRaises(DuplicadoError):
            self.sistema.registrar_profesional(
                dni="45678901", nombres="Carla", apellidos="Ramírez Flores",
                fecha_nacimiento="1988-06-21", sexo="F",
                nro_colegiatura="CMP-10001", especialidad="Pediatría",
            )

    def test_profesional_inactivo_no_recibe_nuevas_citas(self):
        self.sistema.registrar_paciente(**DATOS_PACIENTE)
        self.sistema.desactivar_profesional("CMP-10001")
        with self.assertRaises(DatoInvalidoError):
            self.sistema.programar_cita("12345678", "CMP-10001", fecha_futura())

    def test_profesionales_se_guardan_y_recuperan(self):
        cargar_profesionales_demo(self.sistema)
        self.sistema.desactivar_profesional("CMP-10001")
        self.sistema.guardar()
        otro = type(self.sistema)(self.gestor)
        otro.cargar()
        self.assertEqual(len(otro.profesionales), 5)
        self.assertFalse(otro.obtener_profesional("CMP-10001").activo)
        self.assertEqual(otro.obtener_profesional("CMP-10005").nombres, "María")

    def test_identificador_cita_acepta_formato_visible(self):
        self.sistema.registrar_paciente(**DATOS_PACIENTE)
        cita = self.sistema.programar_cita("12345678", "CMP-10001", fecha_futura())
        self.assertIs(self.sistema.obtener_cita(f"CIT-{cita.id_cita:03d}"), cita)
