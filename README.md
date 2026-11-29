# SistemaRural-PE

Módulo de gestión para el Puesto de Salud del Barrio 1 – Alto Trujillo.
Curso: Lenguajes de Programación (UAIN1288P).

## Cómo ejecutarlo
No requiere instalar nada: solo Python 3.x (Tkinter viene incluido en Windows).
```
python main.py
```
En Linux puede hacer falta `sudo apt install python3-tk`.

## Pruebas automatizadas
```
python -m unittest discover -s tests -v
```
(también corren con `pytest` si está instalado)

## Estructura
```
main.py                         punto de entrada
sistema_rural/
  config.py                     constantes y rutas
  excepciones.py                errores propios
  dominio/                      POO: una clase por archivo (igual al diagrama UML)
    persona.py  paciente.py  profesional_salud.py  persona_factory.py
    cita_medica.py  atencion_clinica.py  medicamento.py  inventario.py
  servicios/
    reportes.py                 MotorReportes (programación funcional)
    seguridad.py                ServicioSeguridad (cifrado de datos personales)
    persistencia.py             GestorPersistencia (Singleton, JSON)
    sistema_rural.py            SistemaRural (coordina dominio + persistencia)
  interfaz/
    ventana_principal.py        VentanaPrincipal (Tkinter, eventos)
  utilidades/
    validaciones.py
tests/                          pruebas automatizadas
```

## ¿Dónde y cómo se guardan los datos?
- Carpeta `datos/` junto al proyecto (se crea sola; la ruta se calcula desde `config.py`,
  así que no depende de desde dónde se ejecute).
- `datos/datos_rural.json`: un solo archivo con las colecciones `pacientes`, `citas`,
  `atenciones`, `medicamentos` y `salidas`.
- `datos/clave.key`: clave de cifrado, generada la primera vez.
- Los datos personales y clínicos (DNI, nombres, apellidos, fecha de nacimiento, dirección,
  motivo, diagnóstico, tratamiento) se cifran antes de escribirse. En el JSON solo hay texto
  ilegible. Los medicamentos no son datos personales y quedan en claro.
- Cada operación exitosa en la interfaz llama a `SistemaRural.guardar()`; al abrir el
  programa, `SistemaRural.cargar()` lee el JSON y descifra los campos.
- Se escribe en un archivo temporal y luego se reemplaza el original (`os.replace`) para no
  dejar el JSON a medias si se corta la luz.
- Si se pierde `clave.key`, los datos cifrados no se pueden recuperar: se respaldan juntos.
  Ninguno de los dos va a Git (ver `.gitignore`).
- En pantalla y en los reportes se muestran los datos completos al personal autorizado; la
  protección se aplica en el almacenamiento (cifrado) y en los registros internos (logs), donde
  no se escriben datos personales. `ServicioSeguridad.enmascarar_dni` se usa solo para logs.

## Cumplimiento de la rúbrica EF (implementación del módulo)
| Exigencia | Dónde está |
|---|---|
| 2 o más paradigmas | POO en `dominio/`, funcional en `servicios/reportes.py`, eventos en `interfaz/` |
| Encapsulamiento completo | Atributos privados (`_dni`, `_stock`...) con propiedades y setters validados en `dominio/` |
| 2 o más funciones de orden superior | `filter`, `map`, `reduce`, `sorted(key=lambda)` en `reportes.py`, `inventario.py` y la interfaz |
| Manejo de errores y excepciones | `excepciones.py`; la interfaz captura `ErrorRural` y muestra el mensaje |
| Datos personales sin texto plano | `servicios/seguridad.py` + `persistencia.py` (JSON cifrado); `__repr__` y logs sin datos; prueba que verifica el JSON |
| Git con 10 o más commits en español | Ver `GUIA_GIT.md` |
| Pruebas automatizadas | `tests/` (66 pruebas) |

## Ver todo
- Pacientes: tabla con todos los datos; doble clic o «Ver ficha completa» muestra datos, citas e historial.
- Atenciones: selecciona un doctor y una fecha en el calendario; «Mostrar todas las fechas» quita el filtro diario del doctor seleccionado.
- Reportes: semanal y mensual con atenciones (paciente, profesional, diagnóstico, tratamiento), morbilidad, consumo y pacientes.

## Inicio limpio de la aplicación

La versión se entrega sin registros ficticios precargados. La aplicación no inserta
pacientes, citas, atenciones ni medicamentos automáticamente al iniciar. Los datos
se guardarán localmente cuando se registren desde la interfaz.

La carpeta `datos/` y los archivos de persistencia se crearán al guardar los primeros
registros. Los datos de demostración que aparecen en algunos módulos de pruebas son
fixtures de pruebas y no se cargan al ejecutar `python main.py`.

## Eliminaciones desde la interfaz
- **Pacientes:** selecciona una fila y pulsa «Eliminar paciente». Solo se permite si no
  tiene citas ni atenciones asociadas; esto evita perder referencias de su historial.
- **Citas:** utiliza «Cancelar» y el ID de la cita. Se conserva el registro con estado
  CANCELADA en vez de borrarlo.
- **Atenciones:** no se ofrece eliminación desde la interfaz para proteger el historial clínico.
- **Inventario:** selecciona un medicamento y pulsa «Dar de baja medicamento». Solo se
  permite cuando el stock es cero; los movimientos históricos se conservan.

Cada operación confirmada se guarda en el mismo archivo JSON.

## Pruebas y cobertura

Ejecutar las pruebas:

```bash
python -m unittest discover -s tests -v
```

Medir cobertura (instalar primero `pip install -r requirements-dev.txt`):

```bash
coverage run --branch -m unittest discover -s tests -v
coverage report -m
```

La ejecución actualizada obtuvo 66 pruebas aprobadas. La cobertura combinada con ramas de los módulos de dominio, servicios y utilidades es 91%; la interfaz Tkinter se excluye de esa medición porque requiere pruebas manuales de interacción. La cobertura mide ejecución de código durante las pruebas; no representa garantía de ausencia de errores.

El diagrama UML actualizado se encuentra en `docs/`. El informe revisado se entrega junto al ZIP.

Repositorio público del equipo: https://github.com/yampierdionicio5-hash/SistemaRural-PE

## Inicio limpio de la aplicación

La versión se entrega sin pacientes, citas, atenciones ni medicamentos ficticios.
Al ejecutar `python main.py`, se registran cinco profesionales ficticios para probar
la selección de doctores por especialidad. Los demás módulos inician sin registros
de demostración. Los archivos de persistencia y la clave local se generan al guardar
los primeros registros desde la aplicación.

## Acceso por perfiles

En el primer inicio se solicita crear cuatro cuentas independientes: Recepción,
Médico, Farmacia y Administración. Cada cuenta tiene un nombre de usuario y una
contraseña de al menos ocho caracteres. Las contraseñas se almacenan como hashes
PBKDF2-HMAC-SHA256 con salt aleatorio; no se guardan en texto plano.

Después de crear las cuentas, el sistema solicita iniciar sesión. Cada perfil
visualiza únicamente los módulos asignados: Recepción (Pacientes y Citas), Médico
(Atenciones), Farmacia (Inventario) y Administración (Reportes). Las cuentas se
guardan localmente en `datos/usuarios.json`; no se incluyen credenciales por defecto.

### Profesionales y citas

En la primera ejecución se registran automáticamente cinco profesionales ficticios para poder probar la selección por especialidad. Son datos de demostración, no corresponden a personal real. Administración puede agregar, actualizar o desactivar profesionales desde la pestaña **Profesionales**. Los profesionales inactivos se conservan en el historial, pero no aparecen al programar nuevas citas.

En el perfil Recepción, para programar una cita se ingresa el DNI del paciente, se selecciona la fecha desde un calendario y se escribe la hora en formato de 12 horas con AM/PM (por ejemplo, `09:30 AM` o `02:45 PM`). El sistema convierte la hora al formato interno de 24 horas para guardarla. Se selecciona primero la especialidad y después uno de los profesionales disponibles. Al reprogramar se puede cambiar también la hora. El sistema genera un identificador consecutivo con formato `CIT-001`, `CIT-002`, etc. Ese ID se utiliza para reprogramar o cancelar la cita; también se acepta el número sin el prefijo `CIT-`.

En el perfil Médico, la pestaña **Atenciones** permite seleccionar un profesional y muestra únicamente las citas y atenciones asignadas a ese doctor. También incluye un calendario para filtrar las citas del profesional por un día concreto; al cambiar de fecha, la lista se actualiza. Al seleccionar una cita de la tabla, su ID se coloca en el formulario de atención para facilitar el registro. El botón «Mostrar todas las fechas» quita el filtro diario y vuelve a mostrar las citas de ese profesional.

En **Farmacia**, la salida rápida permite escribir el nombre de un medicamento y filtra las coincidencias mientras se escribe. Se debe seleccionar el medicamento correcto y luego indicar la cantidad que sale; el ingreso de medicamentos conserva su formulario anterior.
