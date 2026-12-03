"""Demostración reproducible con operaciones correctas e incorrectas."""

from software_fj.exceptions import DuplicateEntityError, SoftwareFJError
from software_fj.logging_config import get_logger
from software_fj.models.client import Client
from software_fj.models.reservation import Reservation
from software_fj.models.service import (
    AdvisoryService,
    CostCalculator,
    EquipmentRentalService,
    RoomService,
)


def run_demo() -> None:
    logger = get_logger()
    clients: list[Client] = []
    services = []
    reservations: list[Reservation] = []
    operation = 0

    def execute(title, action):
        nonlocal operation
        operation += 1
        print(f"\n[{operation}] {title}")
        try:
            result = action()
        except Exception as exc:
            logger.exception("Operación %s fallida: %s", operation, title)
            print(f"Error controlado: {exc}")
        else:
            print(result if result is not None else "Operación completada.")
        finally:
            print("La aplicación continúa.")

    def add_client(name, email, phone):
        client = Client(name, email, phone)
        if any(existing.email == client.email for existing in clients):
            raise DuplicateEntityError(f"Ya existe un cliente con correo {client.email}.")
        clients.append(client)
        logger.info("Cliente registrado: %s", client.id)
        return client

    def add_service(service):
        services.append(service)
        logger.info("Servicio creado: %s", service.id)
        return service.describe()

    execute("Registrar cliente válido", lambda: add_client("Ana Pérez", "ana@example.com", "+57 300 1234567").describe())
    execute("Registrar segundo cliente válido", lambda: add_client("Luis Gómez", "luis@example.com", "3105556677").describe())
    execute("Rechazar correo de cliente duplicado", lambda: add_client("Ana Duplicada", "ana@example.com", "3001234567"))
    execute("Rechazar cliente con correo inválido", lambda: add_client("Eva", "correo-invalido", "3001234567"))
    execute("Rechazar teléfono incompleto", lambda: add_client("Noé", "noe@example.com", "123"))
    execute("Crear servicio de sala", lambda: add_service(RoomService("Sala Norte", 80, capacity=12, available_units=2)))
    execute("Crear servicio de alquiler de equipos", lambda: add_service(EquipmentRentalService("Proyector HD", 25, "proyector", available_units=1)))
    execute("Crear servicio de asesoría especializada", lambda: add_service(AdvisoryService("Consultoría", 100, "ciberseguridad", available_units=2)))
    execute("Rechazar servicio con tarifa negativa", lambda: add_service(RoomService("Sala inválida", -5, capacity=4)))
    execute("Cálculo con impuesto y descuento opcionales", lambda: f"Total: {CostCalculator.calculate(100, tax_rate=0.19, discount=10):.2f}")
    execute("Rechazar descuento superior al subtotal", lambda: CostCalculator.calculate(20, discount=30))

    def create_reservation(client_index, service_index, duration):
        reservation = Reservation(clients[client_index], services[service_index], duration)
        reservations.append(reservation)
        return reservation

    def reserve_and_process(client_index, service_index, duration):
        reservation = create_reservation(client_index, service_index, duration)
        reservation.confirm()
        total = reservation.process()
        return f"{reservation.describe()} | Total: {total:.2f}"

    execute("Reserva de sala exitosa", lambda: reserve_and_process(0, 0, 3))
    execute("Reserva de equipo exitosa", lambda: reserve_and_process(1, 1, 2))
    execute("Rechazar duración cero", lambda: Reservation(clients[0], services[0], 0))
    execute("Rechazar reserva con cliente inexistente", lambda: Reservation(None, services[0], 1))
    execute("Cancelar reserva pendiente", lambda: (lambda r: (reservations.append(r), r.cancel(), r.describe())[2])(Reservation(clients[0], services[2], 1)))

    def exhaust_room():
        room = RoomService("Sala ocupada", 80, capacity=8, available_units=1)
        room.reserve_unit()  # Otra reserva ya ocupa la única unidad disponible.
        pending = Reservation(clients[0], room, 1)
        pending.confirm()
        return pending.describe()

    execute("Controlar intento de reserva sin disponibilidad", exhaust_room)
    execute("Reserva de asesoría exitosa", lambda: reserve_and_process(0, 2, 1))

    logger.info("Demostración finalizada. Operaciones ejecutadas: %s", operation)
    print(f"\nDemostración finalizada: {operation} operaciones. Log: logs/software_fj.log")
