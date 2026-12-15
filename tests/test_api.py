from datetime import date, timedelta


def mk(client, payload, **kw):
    return client.post("/employees", json={**payload, **kw})


def test_create(client, payload):
    r = mk(client, payload)
    assert r.status_code == 201
    assert r.json()["id"] == 1 and r.json()["email"] == "ada@example.com"


def test_create_without_phone(client, payload):
    del payload["phone"]
    r = mk(client, payload)
    assert r.status_code == 201 and r.json()["phone"] is None


def test_bad_email(client, payload):
    assert mk(client, payload, email="nope").status_code == 422


def test_negative_salary(client, payload):
    assert mk(client, payload, salary=-1).status_code == 422


def test_zero_salary(client, payload):
    assert mk(client, payload, salary=0).status_code == 422


def test_future_hire_date(client, payload):
    assert mk(client, payload, hire_date=(date.today() + timedelta(days=1)).isoformat()).status_code == 422


def test_missing_field(client, payload):
    del payload["first_name"]
    assert client.post("/employees", json=payload).status_code == 422


def test_extra_field(client, payload):
    assert mk(client, payload, bogus=1).status_code == 422


def test_blank_name(client, payload):
    assert mk(client, payload, first_name="   ").status_code == 422


def test_bad_phone(client, payload):
    assert mk(client, payload, phone="abc").status_code == 422


def test_duplicate_email_409(client, payload):
    mk(client, payload)
    assert mk(client, payload, email="ADA@example.com").status_code == 409


def test_get_and_list(client, payload):
    assert client.get("/employees").json() == []
    mk(client, payload)
    mk(client, payload, email="b@example.com")
    assert len(client.get("/employees").json()) == 2
    assert client.get("/employees/2").json()["email"] == "b@example.com"


def test_404s(client, payload):
    assert client.get("/employees/99").status_code == 404
    assert client.patch("/employees/99", json={"salary": 1}).status_code == 404
    assert client.put("/employees/99", json=payload).status_code == 404
    assert client.delete("/employees/99").status_code == 404


def test_invalid_id_type(client):
    assert client.get("/employees/abc").status_code == 422


def test_partial_update_patch_and_put(client, payload):
    mk(client, payload)
    r = client.patch("/employees/1", json={"salary": 6000})
    assert r.status_code == 200
    assert r.json()["salary"] == 6000 and r.json()["first_name"] == "Ada"

def test_put_replaces_full_record(client, payload):
    mk(client, payload)
    r = client.put("/employees/1", json={**payload, "position": "Lead"})
    assert r.status_code == 200 and r.json()["position"] == "Lead"
    assert client.put("/employees/1", json={"position": "Lead"}).status_code == 422
    r = client.put("/employees/1", json={k: v for k, v in payload.items() if k != "phone"})
    assert r.json()["phone"] is None


def test_pagination_and_id_bounds(client, payload):
    for i in range(3):
        mk(client, payload, email=f"p{i}@example.com")
    assert len(client.get("/employees?limit=2").json()) == 2
    assert [e["id"] for e in client.get("/employees?limit=2&offset=2").json()] == [3]
    assert client.get("/employees?limit=0").status_code == 422
    assert client.get("/employees?limit=101").status_code == 422
    assert client.get("/employees/0").status_code == 422
    assert client.get("/employees/-1").status_code == 422


def test_nan_salary_rejected(client, payload):
    r = client.post("/employees", content=str(payload).replace("'", '"').replace("5000.0", "NaN"),
                    headers={"content-type": "application/json"})
    assert r.status_code == 422


def test_empty_update_rejected(client, payload):
    mk(client, payload)
    assert client.patch("/employees/1", json={}).status_code == 422


def test_update_duplicate_email(client, payload):
    mk(client, payload)
    mk(client, payload, email="b@example.com")
    assert client.patch("/employees/2", json={"email": "ada@example.com"}).status_code == 409


def test_update_own_email_ok(client, payload):
    mk(client, payload)
    assert client.patch("/employees/1", json={"email": "ada@example.com"}).status_code == 200


def test_update_validation(client, payload):
    mk(client, payload)
    assert client.patch("/employees/1", json={"salary": -5}).status_code == 422
    assert client.patch("/employees/1", json={"x": 1}).status_code == 422


def test_clear_phone(client, payload):
    mk(client, payload)
    r = client.patch("/employees/1", json={"phone": None})
    assert r.status_code == 200 and r.json()["phone"] is None


def test_null_required_field_update(client, payload):
    mk(client, payload)
    r = client.patch("/employees/1", json={"salary": None})
    assert r.status_code == 422
    assert client.get("/employees/1").json()["salary"] == 5000.0


def test_delete_then_get(client, payload):
    mk(client, payload)
    assert client.delete("/employees/1").status_code == 204
    assert client.get("/employees/1").status_code == 404
    assert client.delete("/employees/1").status_code == 404


def test_get_by_email(client, payload):
    mk(client, payload)
    r = client.get("/employees/by-email/ADA@example.com")
    assert r.status_code == 200 and r.json()["id"] == 1
    assert client.get("/employees/by-email/none@example.com").status_code == 404
    assert client.get("/employees/by-email/bad").status_code == 422
