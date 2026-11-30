from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db

# ВАЖНО: все модели должны быть импортированы до Base.metadata.create_all(),
# иначе SQLAlchemy не узнает о таблицах и не создаст их.
from app.models import (  # noqa: F401
    Category,
    Order,
    OrderItem,
    Product,
    Review,
    Role,
    User,
)

app = FastAPI(title="Shop API", version="0.1.0")

# Только для разработки. В продакшене использовать миграции Alembic.
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "API is running"}


@app.get("/health")
def health(db: Session = Depends(get_db)):
    """Проверка, что приложение видит базу данных."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}
