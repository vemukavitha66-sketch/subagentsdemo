from typing import List

from fastapi import APIRouter, HTTPException, Path, Query, Response, status
from pydantic import EmailStr

from .schemas import EmployeeCreate, EmployeeOut, EmployeeUpdate
from .service import DuplicateEmailError, EmployeeNotFoundError, service

router = APIRouter(prefix="/employees", tags=["employees"])

NOT_FOUND = {404: {"description": "Employee not found"}}
CONFLICT = {409: {"description": "Email already in use"}}


def _404(e):
    return HTTPException(status.HTTP_404_NOT_FOUND, f"Employee {e.args[0]} not found")


def _409(e):
    return HTTPException(status.HTTP_409_CONFLICT, "Email already in use")


@router.post("", response_model=EmployeeOut, status_code=201, responses=CONFLICT)
def create_employee(data: EmployeeCreate):
    """Create an employee. Email must be unique (case-insensitive)."""
    try:
        return service.create(data)
    except DuplicateEmailError as e:
        raise _409(e)


@router.get("", response_model=List[EmployeeOut])
def list_employees(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    """List employees (paginated)."""
    return service.list(limit, offset)


@router.get("/by-email/{email}", response_model=EmployeeOut, responses=NOT_FOUND)
def get_employee_by_email(email: EmailStr):
    """Get one employee by email (case-insensitive)."""
    try:
        return service.get_by_email(email)
    except EmployeeNotFoundError as e:
        raise _404(e)


@router.get("/{employee_id}", response_model=EmployeeOut, responses=NOT_FOUND)
def get_employee(employee_id: int = Path(ge=1, le=2**31)):
    """Get one employee by id."""
    try:
        return service.get(employee_id)
    except EmployeeNotFoundError as e:
        raise _404(e)


@router.patch("/{employee_id}", response_model=EmployeeOut, responses={**NOT_FOUND, **CONFLICT})
def update_employee(data: EmployeeUpdate, employee_id: int = Path(ge=1, le=2**31)):
    """Partially update an employee; only provided fields change. Null is rejected except for phone."""
    try:
        return service.update(employee_id, data)
    except EmployeeNotFoundError as e:
        raise _404(e)
    except DuplicateEmailError as e:
        raise _409(e)


@router.put("/{employee_id}", response_model=EmployeeOut, responses={**NOT_FOUND, **CONFLICT})
def replace_employee(data: EmployeeCreate, employee_id: int = Path(ge=1, le=2**31)):
    """Replace an employee's full record (all required fields must be provided)."""
    try:
        return service.update(employee_id, EmployeeUpdate(**data.model_dump()))
    except EmployeeNotFoundError as e:
        raise _404(e)
    except DuplicateEmailError as e:
        raise _409(e)


@router.delete("/{employee_id}", status_code=204, responses=NOT_FOUND)
def delete_employee(employee_id: int = Path(ge=1, le=2**31)):
    """Delete an employee."""
    try:
        service.delete(employee_id)
    except EmployeeNotFoundError as e:
        raise _404(e)
    return Response(status_code=204)
