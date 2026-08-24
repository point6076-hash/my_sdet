from datetime import UTC, datetime
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.auth import verify_token
from app.models.order import (
    OrderCreate,
    OrderListResponse,
    OrderOut,
    OrderStatus,
    OrderUpdate,
)
from app.storage.repository import OrderNotFoundError, order_repository

router = APIRouter(
    prefix="/orders", tags=["orders"], dependencies=[Depends(verify_token)]
)


@router.post(path="", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate) -> OrderOut:
    """Создать заказ. total и status вычисляются сервером."""
    now = datetime.now(UTC)
    order = OrderOut(
        id=uuid4(),
        customer_email=payload.customer_email,
        product=payload.product,
        quantity=payload.quantity,
        unit_price=payload.unit_price,
        currency=payload.currency,
        note=payload.note,
        total=round(payload.quantity * payload.unit_price, 2),
        status=OrderStatus.CREATED,
        created_at=now,
        updated_at=now,
    )
    return order_repository.create(order)


@router.get(path="/{order_id}", response_model=OrderOut)
def get_order(order_id: UUID) -> OrderOut:
    try:
        return order_repository.get(order_id)
    except OrderNotFoundError:
        raise HTTPException(status_code=404, detail="Order not found") from None


@router.get(path="", response_model=OrderListResponse)
def list_orders(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    order_status: OrderStatus | None = None,
) -> OrderListResponse:
    """Список заказов с пагинацией и опциональным фильтром по статусу."""
    matching = order_repository.list(status_filter=order_status)
    page = matching[offset : offset + limit]
    return OrderListResponse(
        items=page, total=len(matching), limit=limit, offset=offset
    )


@router.patch(path="/{order_id}", response_model=OrderOut)
def update_order(order_id: UUID, payload: OrderUpdate) -> OrderOut:
    """Частично обновить заказ. Есть только поля, переданные клиентом."""
    try:
        existing = order_repository.get(order_id)
    except OrderNotFoundError:
        raise HTTPException(status_code=404, detail="Order not found") from None

    changes = payload.model_dump(exclude_unset=True)
    updated = existing.model_copy(update=changes)

    if "quantity" in changes or "unit_price" in changes:
        updated.total = round(updated.quantity * updated.unit_price, 2)

    updated.updated_at = datetime.now(UTC)
    return order_repository.update(updated)


@router.delete(path="/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(order_id: UUID) -> None:
    """Удалить заказ. Повторный вызов -> 404."""
    try:
        order_repository.delete(order_id)
    except OrderNotFoundError:
        raise HTTPException(status_code=404, detail="Order not found") from None
