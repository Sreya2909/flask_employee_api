import unittest
import json
from app import app

class EmployeeAPITest(unittest.TestCase):
    def setUp(self):
        # test client
        self.app = app.test_client()
        app.testing = True

        # reset the in-memory store to have a clean slate
        self.app.post("/_test/reset/")

        # sample employee to use in tests
        self.employee_data = {
            "name": "John",
            "role": "Lead",
            "salary": 80000
        }

        response = self.app.post(
            "/employees/",
            data=json.dumps(self.employee_data),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 201)
        self.employee_id = json.loads(response.data)["id"]

    def test_create_employee(self):
        new_employee = {
            "name": "Alice",
            "role": "Developer",
            "salary": 75000
        }
        response = self.app.post(
            "/employees/",
            data=json.dumps(new_employee),
            content_type="application/json"
        )
        data = json.loads(response.data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(data["name"], "Alice")

    def test_get_employee_list(self):
        response = self.app.get("/employees/")
        data = json.loads(response.data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(data) >= 1)  # at least the one from setUp

    def test_get_employee_by_id(self):
        response = self.app.get(f"/employees/{self.employee_id}/")
        data = json.loads(response.data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["name"], "John")
        self.assertEqual(data["role"], "Lead")

    def test_update_employee(self):
        updated_data = {
            "name": "John",
            "role": "Senior Lead",
            "salary": 90000
        }
        response = self.app.put(
            f"/employees/{self.employee_id}/",
            data=json.dumps(updated_data),
            content_type="application/json"
        )
        data = json.loads(response.data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["role"], "Senior Lead")
        self.assertEqual(data["salary"], 90000)

    def test_delete_employee(self):
        response = self.app.delete(f"/employees/{self.employee_id}/")
        self.assertEqual(response.status_code, 204)

        # Verify it's gone
        get_response = self.app.get(f"/employees/{self.employee_id}/")
        self.assertEqual(get_response.status_code, 404)

if __name__ == "__main__":
    unittest.main()
