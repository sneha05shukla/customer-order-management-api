
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class OrderBase(BaseModel):
    order_reference: str = Field(
        min_length=2,
        max_length=150
    )

    order_amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    payment_method: Literal["Card", "UPI"]

    status: Literal["Active", "Inactive"] = "Active"


class OrderCreate(OrderBase):
    customer_id: int = Field(gt=0)


class OrderResponse(OrderCreate):
    order_id: int

    model_config = ConfigDict(
        from_attributes=True
    )
