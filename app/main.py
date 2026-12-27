from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import CORS_ORIGINS
from app.database import Base, engine, get_db
from app.exceptions import (
    BadRequestError,
    BusinessError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)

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
from app.reports.router import router as reports_router
from app.routers import analytics, auth, categories, orders, products, reviews, users

app = FastAPI(title="Shop API", version="0.6.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


def _error_payload(detail, error_code: str, **extra):
    payload = {"detail": detail, "error_code": error_code}
    payload.update({k: v for k, v in extra.items() if v is not None})
    return payload


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Единый формат ошибок валидации (400 вместо 422)."""
    return JSONResponse(
        status_code=400,
        content=_error_payload(
            detail=exc.errors(),
            error_code="VALIDATION_ERROR",
        ),
    )


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(
        status_code=404,
        content=_error_payload(
            detail=str(exc),
            error_code="NOT_FOUND",
            entity=exc.entity,
            id=exc.entity_id,
        ),
    )


@app.exception_handler(ConflictError)
async def conflict_handler(request: Request, exc: ConflictError):
    return JSONResponse(
        status_code=409,
        content=_error_payload(
            detail=exc.message,
            error_code="CONFLICT",
            field=exc.field,
        ),
    )


@app.exception_handler(BadRequestError)
async def bad_request_handler(request: Request, exc: BadRequestError):
    return JSONResponse(
        status_code=400,
        content=_error_payload(
            detail=exc.message,
            error_code=exc.error_code,
            field=exc.field,
        ),
    )


@app.exception_handler(UnauthorizedError)
async def unauthorized_handler(request: Request, exc: UnauthorizedError):
    return JSONResponse(
        status_code=401,
        content=_error_payload(detail=exc.message, error_code=exc.error_code),
        headers={"WWW-Authenticate": "Bearer"},
    )


@app.exception_handler(ForbiddenError)
async def forbidden_handler(request: Request, exc: ForbiddenError):
    return JSONResponse(
        status_code=403,
        content=_error_payload(detail=exc.message, error_code=exc.error_code),
    )


@app.exception_handler(BusinessError)
async def business_error_handler(request: Request, exc: BusinessError):
    return JSONResponse(
        status_code=400,
        content=_error_payload(
            detail=exc.message,
            error_code=exc.error_code,
            context=exc.context or None,
        ),
    )


# Только для разработки. В продакшене использовать миграции Alembic.
Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(reviews.router)
app.include_router(orders.router)
app.include_router(analytics.router)
app.include_router(reports_router)


@app.get("/")
def root():
    return {"message": "API is running"}


@app.get("/health")
def health(db: Session = Depends(get_db)):
    """Проверка, что приложение видит базу данных."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "ok"}

