from fastapi.testclient import TestClient

from app.db import Base, SessionLocal, engine
from app.main import app
from app.models import Customer, Recipient

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    customer = Customer(name="Test Customer", email="test@example.test")
    customer.recipients.append(Recipient(name="Test Recipient"))
    db.add(customer)
    db.commit()
    CUSTOMER_ID = customer.id
    RECIPIENT_ID = customer.recipients[0].id

client = TestClient(app)


def test_health_returns_ok():
    assert client.get("/health").json() == {"status": "ok"}


def test_create_transfer_calculates_fee():
    response = client.post("/transfers", json={"customerId": CUSTOMER_ID, "recipientId": RECIPIENT_ID, "amount": "100.00"})
    assert response.status_code == 201
    assert response.json()["fee"] == "3.00"
    assert response.json()["total"] == "103.00"
    assert response.json()["status"] == "PENDING"


def test_create_transfer_rejects_amount_below_minimum():
    response = client.post("/transfers", json={"customerId": CUSTOMER_ID, "recipientId": RECIPIENT_ID, "amount": "9.99"})
    assert response.status_code == 400
    assert "between 10 and 1000" in response.json()["detail"]


def test_cancel_pending_transfer():
    created = client.post("/transfers", json={"customerId": CUSTOMER_ID, "recipientId": RECIPIENT_ID, "amount": "10.00"})
    response = client.patch(f"/transfers/{created.json()['id']}/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"
