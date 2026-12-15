from datetime import date

import pytest

from app.schemas import EmployeeCreate, EmployeeUpdate
from app.service import DuplicateEmailError, EmployeeNotFoundError, service


def data(email="a@b.com", **kw):
    d = dict(first_name="A", last_name="B", email=email, department="D",
             position="P", salary=10, hire_date=date(2020, 1, 1))
    d.update(kw)
    return EmployeeCreate(**d)


def test_create_increments_ids():
    assert service.create(data()).id == 1
    assert service.create(data("c@d.com")).id == 2


def test_duplicate_case_insensitive():
    service.create(data())
    with pytest.raises(DuplicateEmailError):
        service.create(data("A@B.COM"))


def test_get_missing():
    with pytest.raises(EmployeeNotFoundError):
        service.get(1)


def test_returns_copies():
    e = service.create(data())
    e.first_name = "Z"
    assert service.get(1).first_name == "A"


def test_list():
    service.create(data())
    assert len(service.list()) == 1


def test_update_partial_and_missing():
    service.create(data())
    assert service.update(1, EmployeeUpdate(salary=99)).salary == 99
    assert service.get(1).first_name == "A"
    with pytest.raises(EmployeeNotFoundError):
        service.update(5, EmployeeUpdate(salary=1))


def test_update_duplicate():
    service.create(data())
    service.create(data("c@d.com"))
    with pytest.raises(DuplicateEmailError):
        service.update(2, EmployeeUpdate(email="a@b.com"))


def test_delete_and_reset():
    service.create(data())
    service.delete(1)
    with pytest.raises(EmployeeNotFoundError):
        service.delete(1)
    service.create(data())
    service.reset()
    assert service.list() == []
    assert service.create(data()).id == 1
