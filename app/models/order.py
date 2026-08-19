from datetime import datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class Currency(StrEnum):
    """Поддерживаемые валюты заказа."""

    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"


class OrderStatus(StrEnum):
    """Статусы жизненного цикла заказа."""

    CREATED = "created"
    PAID = "paid"
    CANCELLED = "cancelled"


class OrderCreate(BaseModel):
    """Данные для создания заказа — то, что присылает клиент в POST /orders."""

    customer_email: EmailStr
    product: str = Field(min_length=1, max_length=100)
    quantity: int = Field(ge=1)
    unit_price: float = Field(gt=0)
    currency: Currency = Currency.USD
    note: str | None = Field(default=None, max_length=500)


class OrderOut(BaseModel):
    """Заказ в том виде, в котором его видит клиент в ответах API."""

    id: UUID
    customer_email: EmailStr
    product: str
    quantity: int
    unit_price: float
    currency: Currency
    note: str | None
    total: float
    status: OrderStatus
    created_at: datetime
    updated_at: datetime


class OrderListResponse(BaseModel):
    """Обертка над списком заказов - под пагинацию"""

    items: list[OrderOut]
    total: int
    limit: int
    offset: int


class OrderUpdate(BaseModel):
    """Частичное обновление заказа — все поля необязательны."""

    customer_email: EmailStr | None = None
    product: str | None = Field(default=None, min_length=1, max_length=100)
    quantity: int | None = Field(default=None, ge=1)
    unit_price: float | None = Field(default=None, ge=0)
    currency: Currency | None = None
    note: str | None = Field(default=None, min_length=1, max_length=500)
