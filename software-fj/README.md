# Software FJ

Aplicación de consola para gestionar clientes, servicios y reservas de **Software FJ**. El proyecto está desarrollado en Python y aplica conceptos de programación orientada a objetos. No utiliza bases de datos: la información se maneja en memoria durante la ejecución y los eventos se registran en un archivo de log.

## Requisitos

- Python 3.10 o posterior


## Cómo ejecutar el proyecto

Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
python main.py
```

En Windows también puedes probar:

```powershell
py main.py
```

El programa ejecuta una demostración con operaciones correctas y errores esperados. Si una operación falla, muestra un mensaje y continúa con la siguiente. Al iniciar, crea `logs/software_fj.log` para guardar eventos y errores.

## Qué incluye

- Registro y validación de clientes.
- Servicios para reservar salas, alquilar equipos y solicitar asesorías especializadas.
- Creación, confirmación, procesamiento y cancelación de reservas.
- Validaciones de datos, duración, disponibilidad y costos.
- Excepciones personalizadas y registro de eventos y errores.
- Cálculo de costos con impuestos y descuentos opcionales.

