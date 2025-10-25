import pytest
import json
from app import app

@pytest.fixture
def client():
    app.testing = True
    client = app.test_client()
    # reset store each test session / use per test if desired
    client.post("/_test/reset/")
    return client

@pytest.fixture
def employee(client):
    employee_data = {
        "name": "John",
        "role": "Lead",
        "salary": 80000
    }
    response = client.post(
        "/employees/",
        data=json.dumps(employee_data),
        content_type="application/json"
    )
    assert response.status_code == 201
    return json.loads(response.data)

def test_create_employee(client):
    new_employee = {
        "name": "Alice",
        "role": "Developer",
        "salary": 75000
    }
    response = client.post(
        "/employees/",
        data=json.dumps(new_employee),
        content_type="application/json"
    )
    data = json.loads(response.data)
    assert response.status_code == 201
    assert data["name"] == "Alice"

def test_get_employee_list(client, employee):
    response = client.get("/employees/")
    data = json.loads(response.data)
    assert response.status_code == 200
    assert any(emp["id"] == employee["id"] for emp in data)

def test_get_employee_by_id(client, employee):
    response = client.get(f"/employees/{employee['id']}/")
    data = json.loads(response.data)
    assert response.status_code == 200
    assert data["name"] == "John"
    assert data["role"] == "Lead"

def test_update_employee(client, employee):
    updated_data = {
        "name": "John",
        "role": "Senior Lead",
        "salary": 90000
    }
    response = client.put(
        f"/employees/{employee['id']}/",
        data=json.dumps(updated_data),
        content_type="application/json"
    )
    data = json.loads(response.data)
    assert response.status_code == 200
    assert data["role"] == "Senior Lead"
    assert data["salary"] == 90000

def test_delete_employee(client, employee):
    response = client.delete(f"/employees/{employee['id']}/")
    assert response.status_code == 204
    get_response = client.get(f"/employees/{employee['id']}/")
    assert get_response.status_code == 404
