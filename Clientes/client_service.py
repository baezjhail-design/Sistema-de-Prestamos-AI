from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import List

from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database.models import Client, Loan
from Users.audit_service import AuditService
from .client_model import ClienteData
from .client_validator import ClientValidator


class ClientService:
    def __init__(self, session: Session):
        self.session = session
        self.audit_service = AuditService(session)

    def _to_decimal(self, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if isinstance(value, Decimal):
            return value.quantize(Decimal("0.01"))
        return Decimal(str(value)).quantize(Decimal("0.01"))

    def _safe_int(self, value, default=0) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return default

    def _calculate_credit_score(self, client: Client) -> int:
        loans = self.session.query(Loan).filter_by(client_id=client.id).all()
        if not loans:
            return 50
        scores = []
        for loan in loans:
            payments = loan.payments
            paid_count = sum(1 for p in payments if p.amount is not None)
            total_count = loan.term_months
            ratio = paid_count / max(total_count, 1)
            if loan.status == "En mora":
                scores.append(20)
            elif loan.status == "Pagado":
                scores.append(90)
            else:
                scores.append(60 + int(ratio * 20))
        average = sum(scores) / len(scores)
        return min(max(int(average), 0), 100)

    def create_client(self, actor_user, client_data: ClienteData) -> Client:
        if actor_user is None:
            raise PermissionError("Se requiere un usuario autenticado para crear clientes.")

        validated_data = ClientValidator.validate(client_data)
        filters = [Client.identity_document == validated_data.identity_document]
        if validated_data.email:
            filters.append(Client.email == validated_data.email)
        existing = self.session.query(Client).filter(or_(*filters)).first()
        if existing:
            raise ValueError("Ya existe un cliente con esa cédula/RNC o email.")

        client = Client(
            first_name=validated_data.first_name,
            last_name=validated_data.last_name,
            identity_document=validated_data.identity_document,
            birth_date=validated_data.birth_date,
            phone=validated_data.phone,
            email=validated_data.email,
            address=validated_data.address,
            company=validated_data.company,
            occupation=validated_data.occupation,
            monthly_income=validated_data.monthly_income,
            credit_score=validated_data.credit_score,
            status=validated_data.status,
            created_at=validated_data.created_at or datetime.utcnow(),
        )

        try:
            transaction = self.session.begin_nested() if self.session.in_transaction() else self.session.begin()
            with transaction:
                self.session.add(client)
                self.audit_service.log_action(
                    actor_username=actor_user.username,
                    action="crear_cliente",
                    entity="Cliente",
                    entity_id=validated_data.identity_document,
                    details=(
                        f"Cliente creado: {validated_data.first_name} {validated_data.last_name}."
                    ),
                    commit=False,
                )
            self.session.refresh(client)
            return client
        except SQLAlchemyError as error:
            self.session.rollback()
            raise ValueError("No se pudo crear el cliente. Intente de nuevo.") from error

    def update_client(self, actor_user, client_id: int, client_data: ClienteData) -> Client:
        if actor_user is None:
            raise PermissionError("Se requiere un usuario autenticado para actualizar clientes.")

        client = self.session.query(Client).filter_by(id=client_id).first()
        if not client:
            raise ValueError("Cliente no encontrado.")

        validated_data = ClientValidator.validate(client_data)
        filters = [Client.identity_document == validated_data.identity_document]
        if validated_data.email:
            filters.append(Client.email == validated_data.email)
        existing = (
            self.session.query(Client)
            .filter(Client.id != client_id)
            .filter(or_(*filters))
            .first()
        )
        if existing:
            raise ValueError("Otra cuenta ya utiliza esa cédula/RNC o email.")

        client.first_name = validated_data.first_name
        client.last_name = validated_data.last_name
        client.identity_document = validated_data.identity_document
        client.birth_date = validated_data.birth_date
        client.phone = validated_data.phone
        client.email = validated_data.email
        client.address = validated_data.address
        client.company = validated_data.company
        client.occupation = validated_data.occupation
        client.monthly_income = validated_data.monthly_income
        client.credit_score = validated_data.credit_score
        client.status = validated_data.status

        try:
            transaction = self.session.begin_nested() if self.session.in_transaction() else self.session.begin()
            with transaction:
                self.session.add(client)
                self.audit_service.log_action(
                    actor_username=actor_user.username,
                    action="actualizar_cliente",
                    entity="Cliente",
                    entity_id=str(client.id),
                    details=(
                        f"Cliente actualizado: {client.first_name} {client.last_name}."
                    ),
                    commit=False,
                )
            self.session.refresh(client)
            return client
        except SQLAlchemyError as error:
            self.session.rollback()
            raise ValueError("No se pudo actualizar el cliente. Intente de nuevo.") from error

    def delete_client(self, actor_user, client_id: int) -> None:
        if actor_user is None:
            raise PermissionError("Se requiere un usuario autenticado para eliminar clientes.")

        client = self.session.query(Client).filter_by(id=client_id).first()
        if not client:
            raise ValueError("Cliente no encontrado.")

        try:
            transaction = self.session.begin_nested() if self.session.in_transaction() else self.session.begin()
            with transaction:
                self.session.delete(client)
                self.audit_service.log_action(
                    actor_username=actor_user.username,
                    action="eliminar_cliente",
                    entity="Cliente",
                    entity_id=str(client.id),
                    details=(
                        f"Cliente eliminado: {client.first_name} {client.last_name}."
                    ),
                    commit=False,
                )
        except SQLAlchemyError as error:
            self.session.rollback()
            raise ValueError("No se pudo eliminar el cliente. Intente de nuevo.") from error

    def get_client(self, client_id: int) -> Client:
        client = self.session.query(Client).filter_by(id=client_id).first()
        if not client:
            raise ValueError("Cliente no encontrado.")
        client.credit_score = self._calculate_credit_score(client)
        return client

    def get_client_info(self, client_id: int) -> dict:
        client = self.get_client(client_id)
        return self._client_to_dict(client)

    def get_client_by_identifier(self, identifier: str) -> dict:
        identifier_value = identifier.strip()
        if not identifier_value:
            raise ValueError("Ingrese un ID, cédula/RNC o email para buscar el cliente.")

        if identifier_value.isdigit():
            client = self.session.query(Client).filter(Client.id == int(identifier_value)).first()
            if client:
                return self._client_to_dict(client)

        client = (
            self.session.query(Client)
            .filter(
                or_(
                    Client.identity_document == identifier_value,
                    Client.email == identifier_value,
                )
            )
            .first()
        )
        if client:
            return self._client_to_dict(client)

        results = self.search_clients(identifier_value)
        if not results:
            raise ValueError("Cliente no encontrado con ese identificador.")
        return results[0]

    def get_client_loans(self, client_id: int) -> List[dict]:
        loans = (
            self.session.query(Loan)
            .filter_by(client_id=client_id)
            .order_by(Loan.start_date.desc())
            .all()
        )
        return [
            {
                "id": loan.id,
                "loan_number": loan.loan_number,
                "amount": float(loan.amount),
                "status": loan.status,
                "start_date": loan.start_date.isoformat() if loan.start_date else None,
                "end_date": loan.end_date.isoformat() if loan.end_date else None,
            }
            for loan in loans
        ]

    def search_clients(self, query: str) -> List[dict]:
        query_text = query.strip()
        if not query_text:
            return self.list_clients()
        filters = [
            Client.first_name.ilike(f"%{query_text}%"),
            Client.last_name.ilike(f"%{query_text}%"),
            Client.identity_document == query_text,
        ]
        if query_text:
            filters.append(Client.email.ilike(f"%{query_text}%"))
            filters.append(Client.phone.ilike(f"%{query_text}%"))
        clients = self.session.query(Client).filter(or_(*filters)).all()
        return [self._client_to_dict(client) for client in clients]

    def list_clients(self, offset: int = 0, limit: int = 50) -> List[dict]:
        clients = self.session.query(Client).offset(offset).limit(limit).all()
        return [self._client_to_dict(client) for client in clients]

    def _client_to_dict(self, client: Client) -> dict:
        credit_score = self._calculate_credit_score(client)
        loan_count = self.session.query(Loan).filter_by(client_id=client.id).count()
        return {
            "id": client.id,
            "first_name": client.first_name,
            "last_name": client.last_name,
            "identity_document": client.identity_document,
            "birth_date": client.birth_date.strftime("%Y-%m-%d") if client.birth_date else None,
            "phone": client.phone,
            "email": client.email,
            "address": client.address,
            "company": client.company,
            "occupation": client.occupation,
            "monthly_income": float(client.monthly_income or 0.0),
            "credit_score": credit_score,
            "status": client.status,
            "loan_count": loan_count,
        }
