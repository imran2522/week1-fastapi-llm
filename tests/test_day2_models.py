import pytest
from pydantic import ValidationError

from exercises.day2_pydantic import Order, User

ORDER = {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "customer": {"id": 7, "email": "Ada@Example.com", "displayName": "Ada"},
    "items": [{"sku": "A1", "qty": 2, "unitPrice": 10}, {"sku": "B2", "qty": 1, "unitPrice": 5.5}],
}


def test_user_defaults_and_coercion():
    u = User(id="7", email="a@b.co")  # lax mode: "7" becomes 7
    assert u.id == 7 and u.roles == []


def test_mutable_default_is_not_shared():
    a, b = User(id=1, email="a@b.co"), User(id=2, email="c@d.co")
    a.roles.append("admin")
    assert b.roles == []


def test_user_rejects_bad_data():
    with pytest.raises(ValidationError) as exc:
        User(id=0, email="nope", roles=["root"])
    assert {err["loc"][0] for err in exc.value.errors()} == {"id", "email", "roles"}


def test_order_nested_total_and_camel_case_in_out():
    o = Order.model_validate(ORDER)  # camelCase in
    assert o.customer.email == "ada@example.com"
    assert o.total == 25.5
    dumped = o.model_dump(by_alias=True)  # camelCase out
    assert dumped["total"] == 25.5 and dumped["items"][0]["unitPrice"] == 10


def test_order_needs_at_least_one_item():
    with pytest.raises(ValidationError):
        Order.model_validate({**ORDER, "items": []})