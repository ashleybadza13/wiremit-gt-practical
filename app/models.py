from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    recipients: Mapped[list["Recipient"]] = relationship(back_populates="customer")


class Recipient(Base):
    __tablename__ = "recipients"
    __table_args__ = (UniqueConstraint("id", "customer_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    customer: Mapped[Customer] = relationship(back_populates="recipients")


class Transfer(Base):
    __tablename__ = "transfers"
    __table_args__ = (
        ForeignKeyConstraint(["recipient_id", "customer_id"], ["recipients.id", "recipients.customer_id"]),
        CheckConstraint("amount >= 10 AND amount <= 1000", name="ck_transfer_amount_range"),
        CheckConstraint("fee >= 2", name="ck_transfer_fee_minimum"),
        CheckConstraint("total = amount + fee", name="ck_transfer_total"),
        CheckConstraint("status IN ('PENDING','PAID','FAILED','CANCELLED')", name="ck_transfer_status"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    recipient_id: Mapped[int] = mapped_column(nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    fee: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(10), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
