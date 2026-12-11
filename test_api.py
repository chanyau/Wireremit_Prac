from decimal import Decimal

from fastapi.testclient import TestClient
import app as api

client = TestClient(api.app)


def test_create_transfer_success(monkeypatch):
    def fake_create(customer_id, recipient_id, amount):
        return {
            "id": 99,
            "customer_id": customer_id,
            "recipient_id": recipient_id,
            "amount": Decimal("100.00"),
            "fee": Decimal("3.00"),
            "total": Decimal("103.00"),
            "status": "PENDING",
            "created_at": "2026-12-11T07:17:22+02:00"
        }

    monkeypatch.setattr(api.svc, "create_transfer", fake_create)

    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": "100.00"
        }
    )

    assert response.status_code == 201
    assert response.json()["fee"] == "3.00"
    assert response.json()["total"] == "103.00"
    assert response.json()["status"] == "PENDING"


def test_create_transfer_invalid_amount():
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": "5.00"
        }
    )

    assert response.status_code == 400
    assert "10" in response.json()["error"]


def test_get_transfer_success(monkeypatch):
    def fake_get(transfer_id):
        return {
            "id": transfer_id,
            "customer_id": 1,
            "recipient_id": 1,
            "amount": Decimal("100.00"),
            "fee": Decimal("3.00"),
            "total": Decimal("103.00"),
            "status": "PENDING",
            "created_at": "2026-12-11T07:17:22+02:00"
        }

    monkeypatch.setattr(api.svc, "get_transfer", fake_get)

    response = client.get("/transfers/99")

    assert response.status_code == 200
    assert response.json()["id"] == 99
    assert response.json()["amount"] == "100.00"
    assert response.json()["status"] == "PENDING"
