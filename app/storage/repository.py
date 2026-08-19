from uuid import UUID

from app.models.order import OrderOut, OrderStatus


class OrderNotFoundError(Exception):
    """Заказ с данным id отсутствует в хранилище."""


class OrderRepository:
    """In-memory хранилище заказов. Заменится на БД в неделю 3."""

    def __init__(self) -> None:
        self._orders: dict[UUID, OrderOut] = {}

    def create(self, order: OrderOut) -> OrderOut:
        self._orders[order.id] = order
        return order

    def get(self, order_id: UUID) -> OrderOut:
        try:
            return self._orders[order_id]
        except KeyError:
            raise OrderNotFoundError(str(order_id)) from None

    def list(self, status_filter: OrderStatus | None = None) -> list[OrderOut]:
        orders = list(self._orders.values())
        if status_filter is not None:
            orders = [o for o in orders if o.status == status_filter]
        return orders

    def delete(self, order_id: UUID) -> None:
        try:
            del self._orders[order_id]
        except KeyError:
            raise OrderNotFoundError(str(order_id)) from None

    def update(self, order: OrderOut) -> OrderOut:
        if order.id not in self._orders:
            raise OrderNotFoundError(str(order.id))
        self._orders[order.id] = order
        return order


order_repository = OrderRepository()
