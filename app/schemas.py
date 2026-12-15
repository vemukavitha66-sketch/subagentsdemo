from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

MAX_SALARY = 10_000_000


class _EmployeeFields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    @field_validator("first_name", "last_name", "department", "position", check_fields=False, mode="after")
    @classmethod
    def _non_blank(cls, v):
        if v is not None and not v.strip():
            raise ValueError("must not be blank")
        return v

    @field_validator("hire_date", check_fields=False)
    @classmethod
    def _not_future(cls, v):
        if v is not None and v > date.today():
            raise ValueError("hire_date must not be in the future")
        return v

    @field_validator("phone", check_fields=False)
    @classmethod
    def _phone(cls, v):
        if v is None:
            return v
        digits = [c for c in v if c in "0123456789"]
        if not (7 <= len(digits) <= 15) or any(c not in "0123456789+-() ." for c in v):
            raise ValueError("invalid phone number")
        return v


class EmployeeCreate(_EmployeeFields):
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: EmailStr
    department: str = Field(min_length=1, max_length=100)
    position: str = Field(min_length=1, max_length=100)
    salary: float = Field(gt=0, le=MAX_SALARY, allow_inf_nan=False)
    hire_date: date
    phone: Optional[str] = Field(default=None, max_length=30)


class EmployeeUpdate(_EmployeeFields):
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(default=None, min_length=1, max_length=100)
    position: Optional[str] = Field(default=None, min_length=1, max_length=100)
    salary: Optional[float] = Field(default=None, gt=0, le=MAX_SALARY, allow_inf_nan=False)
    hire_date: Optional[date] = None
    phone: Optional[str] = Field(default=None, max_length=30)

    @model_validator(mode="after")
    def _at_least_one(self):
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        nulls = [k for k in self.model_fields_set if k != "phone" and getattr(self, k) is None]
        if nulls:
            raise ValueError(f"fields cannot be null: {', '.join(sorted(nulls))}")
        return self


class EmployeeOut(EmployeeCreate):
    id: int
