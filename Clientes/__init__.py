"""Módulo de clientes para el sistema de préstamos."""

from .client_controller import ClientController
from .client_model import ClienteData
from .client_service import ClientService
from .client_validator import ClientValidator

__all__ = ["ClientController", "ClienteData", "ClientService", "ClientValidator"]
