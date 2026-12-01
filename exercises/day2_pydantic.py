"""Day 2: Pydantic. Recreate two TypeScript interfaces / zod schemas you know well."""
# from pydantic import BaseModel, ConfigDict, Field

# TODO: model a User (id: int, email: str, roles: list[str] = []) with validation
# TODO: model an Order with a nested list of items and a computed total
# Then: try to build them from bad data and read the ValidationError.

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator
from pydantic.alias_generators import to_camel

Role = Literal["admin", "editor", "viewer"]


class CamelModel(BaseModel):
    """Accept and emit camelCase JSON (what your frontend sends), snake_case in Python."""
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class User(CamelModel):
    id: int = Field(gt=0)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    roles: list[Role] = []
    display_name: str | None = Field(default=None, min_length=1)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, v: str) -> str:
        return v.lower()  # like zod's .transform()


class OrderItem(CamelModel):
    sku: str = Field(min_length=1)
    qty: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class Order(CamelModel):
    id: UUID
    customer: User
    items: list[OrderItem] = Field(min_length=1)

    @computed_field  # included in model_dump()
    @property
    def total(self) -> float:
        return round(sum(i.qty * i.unit_price for i in self.items), 2)