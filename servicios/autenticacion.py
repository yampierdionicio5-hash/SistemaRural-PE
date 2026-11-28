import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path

from sistema_rural.config import CARPETA_DATOS


ROLES = ("Recepción", "Médico", "Farmacia", "Administración")
ITERACIONES = 310_000


class ServicioAutenticacion:
    """Administra cuentas locales con contraseñas derivadas mediante PBKDF2."""

    def __init__(self, ruta=None):
        self.ruta = Path(ruta) if ruta else Path(CARPETA_DATOS) / "usuarios.json"
        self.ruta.parent.mkdir(parents=True, exist_ok=True)

    def existe_usuarios(self):
        return self.ruta.exists() and bool(self._leer())

    def _leer(self):
        if not self.ruta.exists():
            return {}
        try:
            datos = json.loads(self.ruta.read_text(encoding="utf-8"))
            return datos if isinstance(datos, dict) else {}
        except (OSError, json.JSONDecodeError):
            raise ValueError("No se pudo leer el archivo de usuarios.")

    @staticmethod
    def _derivar(contrasena, salt):
        return hashlib.pbkdf2_hmac(
            "sha256", contrasena.encode("utf-8"), salt, ITERACIONES
        ).hex()

    def crear_usuarios_iniciales(self, cuentas):
        if self.existe_usuarios():
            raise ValueError("Ya existen cuentas registradas.")
        if set(cuentas) != set(ROLES):
            raise ValueError("Debe crear una cuenta para cada uno de los cuatro perfiles.")
        usuarios = {}
        nombres = set()
        for rol, datos in cuentas.items():
            usuario = datos["usuario"].strip()
            contrasena = datos["contrasena"]
            if len(usuario) < 3 or usuario in nombres:
                raise ValueError("Los nombres de usuario deben tener al menos 3 caracteres y ser únicos.")
            if len(contrasena) < 8:
                raise ValueError("Cada contraseña debe tener al menos 8 caracteres.")
            nombres.add(usuario)
            salt = secrets.token_bytes(16)
            usuarios[usuario] = {
                "rol": rol,
                "salt": salt.hex(),
                "hash": self._derivar(contrasena, salt),
            }
        self._guardar(usuarios)

    def autenticar(self, usuario, contrasena):
        usuario = usuario.strip()
        registro = self._leer().get(usuario)
        if not registro:
            return None
        try:
            salt = bytes.fromhex(registro["salt"])
            esperado = registro["hash"]
            calculado = self._derivar(contrasena, salt)
        except (KeyError, ValueError, TypeError):
            return None
        return registro["rol"] if hmac.compare_digest(calculado, esperado) else None

    def _guardar(self, usuarios):
        temporal = self.ruta.with_suffix(".tmp")
        temporal.write_text(json.dumps(usuarios, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temporal, self.ruta)
