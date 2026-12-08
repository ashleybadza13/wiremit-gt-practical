from decimal import Decimal, InvalidOperation
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .fees import calculate_fee
from .models import Customer, Recipient, Transfer

app = FastAPI(title="Wiremit Transfers API", version="1.0.0")
Base.metadata.create_all(bind=engine)


class TransferCreate(BaseModel):
    customerId: int = Field(gt=0)
    recipientId: int = Field(gt=0)
    amount: Decimal


class TransferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_id: int
    recipient_id: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: str
    created_at: object


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc


@app.post("/transfers", response_model=TransferOut, status_code=201)
def create_transfer(payload: TransferCreate, db: Session = Depends(get_db)):
    if not payload.amount.is_finite() or payload.amount < Decimal("10") or payload.amount > Decimal("1000"):
        raise HTTPException(status_code=400, detail="amount must be between 10 and 1000 USD")
    customer = db.get(Customer, payload.customerId)
    if customer is None:
        raise HTTPException(status_code=400, detail="customer does not exist")
    recipient = db.get(Recipient, payload.recipientId)
    if recipient is None or recipient.customer_id != customer.id:
        raise HTTPException(status_code=400, detail="recipient does not belong to customer")
    fee = calculate_fee(payload.amount)
    transfer = Transfer(customer_id=customer.id, recipient_id=recipient.id, amount=payload.amount,
                        fee=fee, total=payload.amount + fee, status="PENDING")
    db.add(transfer)
    try:
        db.commit()
        db.refresh(transfer)
    except (IntegrityError, SQLAlchemyError) as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="transfer could not be saved") from exc
    return transfer


@app.get("/transfers/{transfer_id}", response_model=TransferOut)
def get_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="transfer not found")
    return transfer


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferOut)
def cancel_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="transfer not found")
    if transfer.status != "PENDING":
        raise HTTPException(status_code=409, detail="only PENDING transfers can be cancelled")
    transfer.status = "CANCELLED"
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferOut])
def list_transfers(customer_id: int, status: Literal["PENDING", "PAID", "FAILED", "CANCELLED"] | None = Query(default=None),
                   db: Session = Depends(get_db)):
    if db.get(Customer, customer_id) is None:
        raise HTTPException(status_code=404, detail="customer not found")
    query = db.query(Transfer).filter(Transfer.customer_id == customer_id)
    if status:
        query = query.filter(Transfer.status == status)
    return query.order_by(Transfer.created_at.desc(), Transfer.id.desc()).all()
