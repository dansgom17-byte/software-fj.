"""Entidad abstracta que comparte identidad y validaciones básicas."""

from abc import ABC, abstractmethod
from uuid import uuid4

from software_fj.exceptions import ValidationError


class Entity(ABC):
    def __init__(self, entity_id: str | None = None) -> None:
        normalized_id = entity_id.strip() if isinstance(entity_id, str) else ""
        self._id = normalized_id or str(uuid4())

    @property
    def id(self) -> str:
        return self._id

    @abstractmethod
    def describe(self) -> str:
        """Devuelve una descripción legible de la entidad."""

    @staticmethod
    def require_text(value: str, field_name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(f"{field_name} debe ser texto no vacío.")
        return value.strip()
