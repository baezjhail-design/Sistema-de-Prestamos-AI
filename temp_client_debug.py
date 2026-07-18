from database.database import SessionLocal
from Clientes.client_service import ClientService
from Clientes.client_model import ClienteData
from datetime import datetime

session = SessionLocal()
service = ClientService(session)

class DummyUser:
    username = 'tester'

try:
    client_data = ClienteData(
        first_name='Pepe',
        last_name='Dadas',
        identity_document='031-0515704-8',
        birth_date=datetime(1981, 10, 19),
        phone='8099578921',
        email='hola@gmail.com',
        address='1sdfsafsa',
        company='pepe',
        occupation='empleado',
        monthly_income=None,
    )
    client = service.create_client(DummyUser(), client_data)
    print('created', client.id)
except Exception as e:
    import traceback
    traceback.print_exc()
