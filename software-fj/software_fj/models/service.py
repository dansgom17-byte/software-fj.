"""Servicios abstractos, servicios concretos y cálculo de costos."""

from abc import abstractmethod
from math import isfinite

from software_fj.exceptions import CalculationError, ServiceUnavailableError, ValidationError
from software_fj.models.entity import Entity


class CostCalculator:
    """Cálculo flexible: base, base+impuesto o base+impuesto+descuento."""

    @staticmethod
    def calculate(base: float, tax_rate: float = 0.0, discount: float = 0.0) -> float:
        """Calcula costo total; `discount` es un monto fijo sobre base+impuesto."""
        try:
            values = (float(base), float(tax_rate), float(discount))
        except (TypeError, ValueError) as exc:
            raise CalculationError("Los valores del cálculo deben ser numéricos.") from exc
        base_value, rate, discount_value = values
        if not all(isfinite(number) for number in values):
            raise CalculationError("El cálculo requiere valores finitos.")
        if base_value < 0 or not 0 <= rate <= 1 or discount_value < 0:
            raise CalculationError("Base/descuento no pueden ser negativos y el impuesto debe estar entre 0 y 1.")
        subtotal = base_value * (1 + rate)
        if discount_value > subtotal:
            raise CalculationError("El descuento no puede superar el subtotal.")
        return round(subtotal - discount_value, 2)


class Service(Entity):
    def __init__(
        self,
        name: str,
        base_rate: float,
        available_units: int = 1,
        service_id: str | None = None,
    ) -> None:
        super().__init__(service_id)
        self._name = self.require_text(name, "El nombre del servicio")
        try:
            rate = float(base_rate)
        except (TypeError, ValueError) as exc:
            raise ValidationError("La tarifa debe ser numérica.") from exc
        if not isfinite(rate) or rate <= 0:
            raise ValidationError("La tarifa debe ser un número positivo y finito.")
        if isinstance(available_units, bool) or not isinstance(available_units, int) or available_units < 1:
            raise ValidationError("La disponibilidad debe ser un entero positivo.")
        self._base_rate = rate
        self._available_units = available_units

    @property
    def name(self) -> str:
        return self._name

    @property
    def base_rate(self) -> float:
        return self._base_rate

    @property
    def available_units(self) -> int:
        return self._available_units

    def validate_parameters(self, duration: float) -> None:
        try:
            value = float(duration)
        except (TypeError, ValueError) as exc:
            raise ValidationError("La duración debe ser numérica.") from exc
        if not isfinite(value) or value <= 0:
            raise ValidationError("La duración debe ser positiva y finita.")

    def check_availability(self) -> None:
        if self._available_units <= 0:
            raise ServiceUnavailableError(f"El servicio '{self._name}' no tiene unidades disponibles.")

    def reserve_unit(self) -> None:
        self.check_availability()
        self._available_units -= 1

    def release_unit(self) -> None:
        self._available_units += 1

    @abstractmethod
    def calculate_cost(self, duration: float) -> float:
        """Calcula el costo según las reglas del servicio concreto."""

    @abstractmethod
    def describe(self) -> str:
        """Describe el servicio concreto."""


class RoomService(Service):
    def __init__(self, name: str, base_rate: float, capacity: int, available_units: int = 1):
        super().__init__(name, base_rate, available_units)
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValidationError("La capacidad de la sala debe ser un entero positivo.")
        self._capacity = capacity

    @property
    def capacity(self) -> int:
        return self._capacity

    def calculate_cost(self, duration: float) -> float:
        self.validate_parameters(duration)
        return CostCalculator.calculate(self._base_rate * float(duration))

    def describe(self) -> str:
        return f"Sala '{self._name}', capacidad {self._capacity}, tarifa {self._base_rate:.2f}/hora"


class EquipmentRentalService(Service):
    def __init__(self, name: str, base_rate: float, equipment_type: str, available_units: int = 1):
        super().__init__(name, base_rate, available_units)
        self._equipment_type = self.require_text(equipment_type, "El tipo de equipo")

    def calculate_cost(self, duration: float) -> float:
        self.validate_parameters(duration)
        # El alquiler de equipos incluye un recargo operativo del 5 %.
        return CostCalculator.calculate(self._base_rate * float(duration), tax_rate=0.05)

    def describe(self) -> str:
        return f"Alquiler de {self._equipment_type} '{self._name}', tarifa {self._base_rate:.2f}/hora"


class AdvisoryService(Service):
    def __init__(self, name: str, base_rate: float, specialty: str, available_units: int = 1):
        super().__init__(name, base_rate, available_units)
        self._specialty = self.require_text(specialty, "La especialidad")

    def calculate_cost(self, duration: float) -> float:
        self.validate_parameters(duration)
        # Las asesorías incluyen 19 % de impuesto y descuento fijo de 10 por reserva.
        return CostCalculator.calculate(self._base_rate * float(duration), tax_rate=0.19, discount=10.0)

    def describe(self) -> str:
        return f"Asesoría especializada en {self._specialty}, tarifa {self._base_rate:.2f}/hora"
