"""Пользовательские исключения приложения."""


class NotFoundError(Exception):
    """Запрашиваемый объект не найден."""

    def __init__(self, entity: str, entity_id: int):
        self.entity = entity
        self.entity_id = entity_id
        super().__init__(f"{entity} with id {entity_id} not found")


class ConflictError(Exception):
    """Конфликт данных (например, нарушение уникальности или бизнес-правило)."""

    def __init__(self, message: str, field: str | None = None):
        self.message = message
        self.field = field
        super().__init__(message)


class BadRequestError(Exception):
    """Некорректный запрос / ошибка валидации бизнес-логики."""

    def __init__(self, message: str, field: str | None = None, error_code: str = "BAD_REQUEST"):
        self.message = message
        self.field = field
        self.error_code = error_code
        super().__init__(message)


class UnauthorizedError(Exception):
    """Нет или невалиден токен аутентификации (401)."""

    def __init__(self, message: str = "Could not validate credentials", error_code: str = "UNAUTHORIZED"):
        self.message = message
        self.error_code = error_code
        super().__init__(message)


class ForbiddenError(Exception):
    """Аутентифицирован, но недостаточно прав (403)."""

    def __init__(self, message: str = "Not authorized", error_code: str = "FORBIDDEN"):
        self.message = message
        self.error_code = error_code
        super().__init__(message)


class BusinessError(Exception):
    """Бизнес-ошибка: операция нарушает доменные правила."""

    def __init__(self, message: str, error_code: str = "BUSINESS_ERROR", context: dict | None = None):
        self.message = message
        self.error_code = error_code
        self.context = context or {}
        super().__init__(message)


class InsufficientStockError(BusinessError):
    """Недостаточно товара на складе."""

    def __init__(self, product_id: int, requested: int, available: int):
        super().__init__(
            message=f"Insufficient stock for product {product_id}: requested {requested}, available {available}",
            error_code="INSUFFICIENT_STOCK",
            context={"product_id": product_id, "requested": requested, "available": available},
        )


class InvalidOrderStateError(BusinessError):
    """Недопустимый переход состояния заказа."""

    def __init__(self, order_id: int, current_status: str, target_status: str):
        super().__init__(
            message=f"Cannot change order {order_id} status from '{current_status}' to '{target_status}'",
            error_code="INVALID_ORDER_STATE",
            context={"order_id": order_id, "current_status": current_status, "target_status": target_status},
        )
