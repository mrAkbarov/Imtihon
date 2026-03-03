from sqlalchemy import String, BigInteger
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Model


class User(Model):
    __tablename__ = "users"

    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    name: Mapped[str] = mapped_column(String(255))
    birth_date: Mapped[str] = mapped_column(String(50))
    phone_number: Mapped[str] = mapped_column(String(20))