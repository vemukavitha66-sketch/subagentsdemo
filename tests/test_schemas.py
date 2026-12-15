from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from app.schemas import EmployeeCreate, EmployeeUpdate

VALID = dict(first_name="A", last_name="B", email="a@b.com", department="D",
             position="P", salary=1, hire_date=date(2020, 1, 1))


def test_valid():
    assert EmployeeCreate(**VALID).phone is None


def test_strips_whitespace():
    assert EmployeeCreate(**{**VALID, "first_name": "  Bob "}).first_name == "Bob"


@pytest.mark.parametrize("k,v", [
    ("email", "bad"), ("salary", -1), ("salary", 0), ("salary", 10_000_001),
    ("hire_date", date.today() + timedelta(days=1)), ("first_name", ""),
    ("first_name", "  "), ("first_name", "x" * 51), ("phone", "12"), ("phone", "abcdefgh"),
    ("extra", 1),
])
def test_create_invalid(k, v):
    with pytest.raises(ValidationError):
        EmployeeCreate(**{**VALID, k: v})


def test_create_missing():
    with pytest.raises(ValidationError):
        EmployeeCreate(**{k: v for k, v in VALID.items() if k != "email"})


def test_update_empty_rejected():
    with pytest.raises(ValidationError):
        EmployeeUpdate()


def test_update_partial():
    u = EmployeeUpdate(salary=5)
    assert u.model_dump(exclude_unset=True) == {"salary": 5}


def test_update_future_date():
    with pytest.raises(ValidationError):
        EmployeeUpdate(hire_date=date.today() + timedelta(days=1))
