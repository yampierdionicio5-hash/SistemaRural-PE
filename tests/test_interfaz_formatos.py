import unittest

from sistema_rural.interfaz.ventana_principal import VentanaPrincipal
from sistema_rural.excepciones import ErrorRural


class TestFormatosInterfaz(unittest.TestCase):
    def test_hora_am_se_convierte_a_formato_interno(self):
        self.assertEqual(VentanaPrincipal._hora_a_24h("09:30 AM"), "09:30")

    def test_hora_pm_se_convierte_a_formato_interno(self):
        self.assertEqual(VentanaPrincipal._hora_a_24h("02:45 PM"), "14:45")

    def test_hora_interna_se_muestra_en_formato_am_pm(self):
        self.assertEqual(VentanaPrincipal._hora_a_12h("14:45"), "02:45 PM")

    def test_rechaza_hora_sin_indicador_am_pm(self):
        with self.assertRaises(ErrorRural):
            VentanaPrincipal._hora_a_24h("14:45")


if __name__ == "__main__":
    unittest.main()
