from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column("roleid", Integer, primary_key=True)
    name = Column("rolename", String(50), nullable=False, unique=True)

    users = relationship("User", back_populates="role", passive_deletes=True)

    def __repr__(self) -> str:
        return f"<Role(id={self.id}, name={self.name!r})>"
