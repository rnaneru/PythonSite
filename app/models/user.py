from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column("userid", Integer, primary_key=True, index=True)
    role_id = Column(
        "roleid",
        Integer,
        ForeignKey("roles.roleid", ondelete="RESTRICT"),
        nullable=False,
    )
    name = Column("name", String(100), nullable=False)
    email = Column("email", String(100), nullable=False, unique=True, index=True)
    password_hash = Column("passwordhash", String(255), nullable=False)
    phone = Column("phone", String(20))
    is_active = Column("isactive", Integer, default=1, nullable=False)
    created_at = Column("createdat", DateTime, default=datetime.utcnow)

    role = relationship("Role", back_populates="users")
    orders = relationship("Order", back_populates="user", passive_deletes=True)
    reviews = relationship("Review", back_populates="user", passive_deletes=True)

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email!r})>"
