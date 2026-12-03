"""Reserva que coordina cliente, servicio, duración y estado."""

from enum import Enum

from software_fj.exceptions import InvalidReservationStateError, ValidationError
from software_fj.logging_config import get_logger
from software_fj.models.client import Client
from software_fj.models.entity import Entity
from software_fj.models.service import Service


class ReservationStatus(Enum):
    PENDING = "Pendiente"
    CONFIRMED = "Confirmada"
    CANCELLED = "Cancelada"
    PROCESSED = "Procesada"


class Reservation(Entity):
    def __init__(self, client: Client, service: Service, duration: float):
        super().__init__()
        if not isinstance(client, Client):
            raise ValidationError("La reserva requiere un cliente válido.")
        if not isinstance(service, Service):
            raise ValidationError("La reserva requiere un servicio válido.")
        service.validate_parameters(duration)
        self._client = client
        self._service = service
        self._duration = float(duration)
        self._status = ReservationStatus.PENDING
        self._unit_reserved = False
        self._logger = get_logger()
        self._logger.info("Reserva %s creada en estado pendiente.", self.id)

    @property
    def client(self) -> Client:
        return self._client

    @property
    def service(self) -> Service:
        return self._service

    @property
    def duration(self) -> float:
        return self._duration

    @property
    def status(self) -> ReservationStatus:
        return self._status

    def confirm(self) -> None:
        if self._status is not ReservationStatus.PENDING:
            raise InvalidReservationStateError("Solo se puede confirmar una reserva pendiente.")
        self._service.reserve_unit()
        self._unit_reserved = True
        self._status = ReservationStatus.CONFIRMED
        self._logger.info("Reserva %s confirmada.", self.id)

    def cancel(self) -> None:
        if self._status not in (ReservationStatus.PENDING, ReservationStatus.CONFIRMED):
            raise InvalidReservationStateError("Solo se puede cancelar una reserva pendiente o confirmada.")
        if self._unit_reserved:
            self._service.release_unit()
            self._unit_reserved = False
        self._status = ReservationStatus.CANCELLED
        self._logger.info("Reserva %s cancelada.", self.id)

    def process(self) -> float:
        if self._status is not ReservationStatus.CONFIRMED:
            raise InvalidReservationStateError("Solo se puede procesar una reserva confirmada.")
        try:
            total = self._service.calculate_cost(self._duration)
        except Exception as exc:
            self._logger.exception("Error al procesar reserva %s.", self.id)
            raise RuntimeError(f"No se pudo procesar la reserva {self.id}.") from exc
        else:
            if self._unit_reserved:
                self._service.release_unit()
            self._status = ReservationStatus.PROCESSED
            self._unit_reserved = False
            self._logger.info("Reserva %s procesada. Total: %.2f", self.id, total)
            return total
        finally:
            self._logger.info("Finalizó el intento de procesamiento de %s.", self.id)

    def describe(self) -> str:
        return (
            f"Reserva {self.id}: {self._client.name} | {self._service.name} | "
            f"{self._duration:g} hora(s) | {self._status.value}"
        )
