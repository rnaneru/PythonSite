from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Order, OrderItem, Product, User


class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, *, page: int, per_page: int, user_id: int | None = None, status: str | None = None):
        filters = []
        if user_id is not None:
            filters.append(Order.user_id == user_id)
        if status:
            filters.append(Order.status == status)

        count_stmt = select(func.count()).select_from(Order)
        stmt = (
            select(Order)
            .options(joinedload(Order.items))
            .order_by(Order.created_at.desc(), Order.id.desc())
        )
        if filters:
            count_stmt = count_stmt.where(*filters)
            stmt = stmt.where(*filters)

        total = self.db.execute(count_stmt).scalar_one()
        offset = (page - 1) * per_page
        items = self.db.execute(stmt.offset(offset).limit(per_page)).unique().scalars().all()
        return items, total

    def get_by_id(self, order_id: int) -> Order | None:
        stmt = select(Order).options(joinedload(Order.items)).where(Order.id == order_id)
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def get_by_id_for_update(self, order_id: int) -> Order | None:
        """Блокирует строку заказа до конца транзакции (FOR UPDATE)."""
        # items грузятся отдельным запросом: FOR UPDATE нельзя применять
        # к NULL-содержащей стороне LEFT JOIN (ошибка PostgreSQL).
        stmt = (
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.id == order_id)
            .with_for_update()
        )
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def get_user(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    # Аннотации строками: метод list() выше затеняет builtins.list в теле класса
    # при энергичном вычислении аннотаций (Python < 3.14).
    def get_products_for_update(self, product_ids: "list[int]") -> "list[Product]":
        """Блокирует товары для обновления остатков. Сортировка ID снижает риск deadlock."""
        if not product_ids:
            return []
        stmt = (
            select(Product)
            .where(Product.id.in_(sorted(set(product_ids))))
            .order_by(Product.id.asc())
            .with_for_update()
        )
        return list(self.db.execute(stmt).scalars().all())

    def create_order(self, *, user_id: int, shipping_address: str, status: str) -> Order:
        order = Order(user_id=user_id, shipping_address=shipping_address, status=status)
        self.db.add(order)
        self.db.flush()  # получить order.id без commit
        return order

    def add_item(self, *, order_id: int, product_id: int, quantity: int, unit_price) -> OrderItem:
        item = OrderItem(
            order_id=order_id,
            product_id=product_id,
            quantity=quantity,
            unit_price=unit_price,
        )
        self.db.add(item)
        return item
