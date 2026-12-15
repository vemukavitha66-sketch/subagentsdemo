import threading
from typing import Dict, List, Optional

from .schemas import EmployeeCreate, EmployeeOut, EmployeeUpdate


class DuplicateEmailError(Exception):
    pass


class EmployeeNotFoundError(Exception):
    pass


class EmployeeService:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._store: Dict[int, EmployeeOut] = {}
            self._next_id = 1

    def _email_taken(self, email: str, exclude_id=None) -> bool:
        e = email.lower()
        return any(i != exclude_id and r.email.lower() == e for i, r in self._store.items())

    def create(self, data: EmployeeCreate) -> EmployeeOut:
        with self._lock:
            if self._email_taken(data.email):
                raise DuplicateEmailError(data.email)
            emp = EmployeeOut(id=self._next_id, **data.model_dump())
            self._store[emp.id] = emp
            self._next_id += 1
            return emp.model_copy()

    def get(self, employee_id: int) -> EmployeeOut:
        with self._lock:
            try:
                return self._store[employee_id].model_copy()
            except KeyError:
                raise EmployeeNotFoundError(employee_id) from None

    def get_by_email(self, email: str) -> EmployeeOut:
        e = email.lower()
        with self._lock:
            for r in self._store.values():
                if r.email.lower() == e:
                    return r.model_copy()
            raise EmployeeNotFoundError(email)

    def list(self, limit: Optional[int] = None, offset: int = 0) -> List[EmployeeOut]:
        with self._lock:
            items = list(self._store.values())[offset:]
            return [e.model_copy() for e in (items if limit is None else items[:limit])]

    def update(self, employee_id: int, data: EmployeeUpdate) -> EmployeeOut:
        with self._lock:
            cur = self.get(employee_id)
            changes = data.model_dump(exclude_unset=True)
            if changes.get("email") and self._email_taken(changes["email"], employee_id):
                raise DuplicateEmailError(changes["email"])
            merged = {**cur.model_dump(), **changes}
            emp = EmployeeOut(**merged)
            self._store[employee_id] = emp
            return emp.model_copy()

    def delete(self, employee_id: int) -> None:
        with self._lock:
            if employee_id not in self._store:
                raise EmployeeNotFoundError(employee_id)
            del self._store[employee_id]


service = EmployeeService()
