from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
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
from app.routers import categories, products, reviews

app = FastAPI(title="Shop API", version="0.2.0")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """По требованиям занятия ошибки валидации — 400, а не 422."""
    return JSONResponse(status_code=400, content={"detail": exc.errors()})


# Только для разработки. В продакшене использовать миграции Alembic.
Base.metadata.create_all(bind=engine)

app.include_router(categories.router)
app.include_router(products.router)
app.include_router(reviews.router)


@app.get("/")
def root():
    return {"message": "API is running"}


@app.get("/health")
def health(db: Session = Depends(get_db)):
    """Проверка, что приложение видит базу данных."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}
