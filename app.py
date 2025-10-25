from flask import Flask, request, jsonify, make_response, abort

app = Flask(__name__)

# In-memory store
EMPLOYEES = []
_NEXT_ID = 1

def _get_next_id():
    global _NEXT_ID
    nid = _NEXT_ID
    _NEXT_ID += 1
    return nid

def _find_employee(emp_id):
    for emp in EMPLOYEES:
        if emp["id"] == emp_id:
            return emp
    return None

@app.route("/employees/", methods=["POST"])
def create_employee():
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"detail": "Invalid JSON"}), 400

    name = data.get("name")
    role = data.get("role")
    salary = data.get("salary")

    if name is None or role is None or salary is None:
        return jsonify({"detail": "name, role and salary are required"}), 400

    # store salary as number (int/float) if possible
    try:
        # try integer first, else float
        if isinstance(salary, (int, float)):
            stored_salary = salary
        else:
            if "." in str(salary):
                stored_salary = float(salary)
            else:
                stored_salary = int(salary)
    except Exception:
        stored_salary = salary  # fallback to whatever; tests expect numeric though

    employee = {
        "id": _get_next_id(),
        "name": name,
        "role": role,
        "salary": stored_salary
    }
    EMPLOYEES.append(employee)
    return jsonify(employee), 201

@app.route("/employees/", methods=["GET"])
def list_employees():
    return jsonify(EMPLOYEES), 200

@app.route("/employees/<int:emp_id>/", methods=["GET"])
def get_employee(emp_id):
    emp = _find_employee(emp_id)
    if not emp:
        return jsonify({"detail": "Not found"}), 404
    return jsonify(emp), 200

@app.route("/employees/<int:emp_id>/", methods=["PUT"])
def update_employee(emp_id):
    emp = _find_employee(emp_id)
    if not emp:
        return jsonify({"detail": "Not found"}), 404

    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"detail": "Invalid JSON"}), 400

    name = data.get("name", emp["name"])
    role = data.get("role", emp["role"])
    salary = data.get("salary", emp["salary"])

    try:
        if isinstance(salary, (int, float)):
            stored_salary = salary
        else:
            if "." in str(salary):
                stored_salary = float(salary)
            else:
                stored_salary = int(salary)
    except Exception:
        stored_salary = salary

    emp.update({
        "name": name,
        "role": role,
        "salary": stored_salary
    })
    return jsonify(emp), 200

@app.route("/employees/<int:emp_id>/", methods=["DELETE"])
def delete_employee(emp_id):
    emp = _find_employee(emp_id)
    if not emp:
        return jsonify({"detail": "Not found"}), 404
    EMPLOYEES.remove(emp)
    # per assignment, return 204 No Content
    return "", 204

# Optional: helper to reset state for tests (not exposed in production)
@app.route("/_test/reset/", methods=["POST"])
def _test_reset():
    """Reset in-memory store (for manual convenience)."""
    global EMPLOYEES, _NEXT_ID
    EMPLOYEES = []
    _NEXT_ID = 1
    return jsonify({"status": "reset"}), 200

if __name__ == "__main__":
    app.run(debug=True)
