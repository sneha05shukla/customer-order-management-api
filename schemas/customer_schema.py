
from pydantic import BaseModel, Field, ConfigDict

from schemas.order_schema import OrderResponse


class CustomerBase(BaseModel):
    customer_name: str = Field(
        min_length=2,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        max_length=255
    )

    status: str = "Active"


class CustomerCreate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    customer_id: int

    orders: list[OrderResponse] = Field(
        default_factory=list
    )

    model_config = ConfigDict(
        from_attributes=True
    )
