from typing import Any, Dict, Generic, List, Optional, Type, TypeVar

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class CRUDRepository(Generic[ModelT]):
    """Базовый репозиторий с операциями CRUD."""

    def __init__(self, model: Type[ModelT]):
        self.model = model

    def get(self, db: Session, id: int) -> Optional[ModelT]:
        return db.get(self.model, id)

    def list(self, db: Session, skip: int = 0, limit: int = 10) -> List[ModelT]:
        return db.query(self.model).offset(skip).limit(limit).all()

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
