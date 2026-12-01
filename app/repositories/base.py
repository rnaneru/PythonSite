import math
from typing import Any, Dict, Generic, Optional, Type, TypeVar

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base
from app.exceptions import BadRequestError

ModelT = TypeVar("ModelT", bound=Base)


class CRUDRepository(Generic[ModelT]):
    """Базовый репозиторий с операциями CRUD и пагинацией."""

    def __init__(self, model: Type[ModelT]):
        self.model = model

    def get(self, db: Session, id: int) -> Optional[ModelT]:
        return db.get(self.model, id)

    def build_query(
        self,
        db: Session,
        *,
        filters: Optional[Dict[str, Any]] = None,
        conditions: Optional[list] = None,
        joins: Optional[list] = None,
        distinct: bool = False,
    ):
        """Собрать WHERE/JOIN на сервере БД (никогда не фильтруем в Python)."""
        query = db.query(self.model)

        for target in joins or []:
            query = query.join(target)

        for field, value in (filters or {}).items():
            if value is not None:
                query = query.filter(getattr(self.model, field) == value)

        for condition in conditions or []:
            if condition is not None:
                query = query.filter(condition)

        if distinct:
            query = query.distinct()

        return query

    def paginate_query(
        self,
        query,
        *,
        page: int,
        per_page: int,
        sort_by: str,
        sort_order: str,
        allowed_sort_fields: set[str],
    ) -> dict:
        """Порядок важен: filter → search → count → sort → paginate."""
        if sort_by not in allowed_sort_fields:
            allowed = ", ".join(sorted(allowed_sort_fields))
            raise BadRequestError(
                message=f"Invalid sort field: {sort_by}. Allowed: {allowed}",
                field="sort_by",
                error_code="VALIDATION_ERROR",
            )

        # Метаданные считаем после всех фильтров, но до LIMIT/OFFSET.
        total = query.count()
        total_pages = math.ceil(total / per_page) if total else 0

        sort_column = getattr(self.model, sort_by)
        if sort_order == "desc":
            sort_column = sort_column.desc()

        items = (
            query.order_by(sort_column)
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
        }

    def paginate(
        self,
        db: Session,
        *,
        page: int,
        per_page: int,
        sort_by: str,
        sort_order: str,
        allowed_sort_fields: set[str],
        filters: Optional[Dict[str, Any]] = None,
    ) -> dict:
        """Обратная совместимость: простая пагинация с точными фильтрами."""
        query = self.build_query(db, filters=filters)
        return self.paginate_query(
            query,
            page=page,
            per_page=per_page,
            sort_by=sort_by,
            sort_order=sort_order,
            allowed_sort_fields=allowed_sort_fields,
        )

    def create(self, db: Session, obj_in: Dict[str, Any]) -> ModelT:
        db_obj = self.model(**obj_in)
        db.add(db_obj)
        self._save(db, db_obj)
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, db_obj: ModelT, changes: Dict[str, Any]) -> ModelT:
        for field, value in changes.items():
            setattr(db_obj, field, value)
        self._save(db, db_obj)
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, db_obj: ModelT) -> None:
        db.delete(db_obj)
        self._save(db)

    @staticmethod
    def _save(db: Session, db_obj: Optional[ModelT] = None) -> None:
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise
