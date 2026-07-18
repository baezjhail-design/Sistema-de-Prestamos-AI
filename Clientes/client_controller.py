from __future__ import annotations

from database.database import SessionLocal
from .client_service import ClientService
from .client_model import ClienteData


class ClientController:
    def __init__(self, session=None):
        self.session = session or SessionLocal()
        self.service = ClientService(self.session)

    def create_client(self, actor_user, client_data: ClienteData):
        return self.service.create_client(actor_user, client_data)

    def update_client(self, actor_user, client_id: int, client_data: ClienteData):
        return self.service.update_client(actor_user, client_id, client_data)

    def delete_client(self, actor_user, client_id: int):
        return self.service.delete_client(actor_user, client_id)

    def get_client(self, client_id: int):
        return self.service.get_client(client_id)

    def get_client_info(self, client_id: int):
        return self.service.get_client_info(client_id)

    def get_client_by_identifier(self, identifier: str):
        return self.service.get_client_by_identifier(identifier)

    def get_client_loans(self, client_id: int):
        return self.service.get_client_loans(client_id)

    def search_clients(self, query: str):
        return self.service.search_clients(query)

    def list_clients(self, offset: int = 0, limit: int = 50):
        return self.service.list_clients(offset, limit)
