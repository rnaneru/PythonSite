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
