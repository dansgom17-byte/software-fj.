"""Cliente con datos privados y propiedades validadas."""

import re

from software_fj.exceptions import ValidationError
from software_fj.models.entity import Entity


class Client(Entity):
    def __init__(self, name: str, email: str, phone: str, client_id: str | None = None):
        super().__init__(client_id)
        self._name = self._validate_name(name)
        self._email = self._validate_email(email)
        self._phone = self._validate_phone(phone)

    @staticmethod
    def _validate_name(value: str) -> str:
        name = Entity.require_text(value, "El nombre")
        if len(name) < 2:
            raise ValidationError("El nombre debe tener al menos 2 caracteres.")
        return name

    @staticmethod
    def _validate_email(value: str) -> str:
        email = Entity.require_text(value, "El correo electrónico").lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValidationError("El correo electrónico no tiene un formato válido.")
        return email

    @staticmethod
    def _validate_phone(value: str) -> str:
        phone = Entity.require_text(value, "El teléfono")
        digits = re.sub(r"\D", "", phone)
        if not 7 <= len(digits) <= 15:
            raise ValidationError("El teléfono debe contener entre 7 y 15 dígitos.")
        return phone

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    @property
    def phone(self) -> str:
        return self._phone

    def describe(self) -> str:
        return f"Cliente {self._name} <{self._email}>"
