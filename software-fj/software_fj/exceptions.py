"""Excepciones de dominio para comunicar errores de forma específica."""


class SoftwareFJError(Exception):
    """Error base de la aplicación."""


class ValidationError(SoftwareFJError):
    """Un dato o parámetro no cumple las reglas del sistema."""


class DuplicateEntityError(SoftwareFJError):
    """Se intentó registrar una entidad ya existente."""


class ServiceUnavailableError(SoftwareFJError):
    """El servicio no tiene disponibilidad para la operación."""


class InvalidReservationStateError(SoftwareFJError):
    """La acción solicitada no es válida para el estado de la reserva."""


class CalculationError(SoftwareFJError):
    """No fue posible calcular un costo consistente."""
