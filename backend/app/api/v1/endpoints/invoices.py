from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from ....core.database import get_db
from ....models.invoice import Invoice, InvoiceStatus
from ....models.user import User
from ....services.billing import BillingService
from ....api.deps import get_current_active_user

router = APIRouter()


@router.get("/")
async def get_invoices(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    customer_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all invoices with optional filtering"""
    query = db.query(Invoice)
    
    if customer_id:
        query = query.filter(Invoice.customer_id == customer_id)
    
    if status:
        query = query.filter(Invoice.status == status)
    
    invoices = query.offset(skip).limit(limit).all()
    return invoices


@router.post("/generate")
async def generate_invoices(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Generate invoices for all active subscriptions"""
    billing_service = BillingService(db)
    result = billing_service.generate_all_invoices()
    
    return result


@router.post("/{invoice_id}/record-payment")
async def record_payment(
    invoice_id: int,
    amount: float,
    payment_method: str,
    transaction_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Record a payment for an invoice"""
    from decimal import Decimal
    
    billing_service = BillingService(db)
    try:
        payment = billing_service.record_payment(
            invoice_id=invoice_id,
            amount=Decimal(str(amount)),
            payment_method=payment_method,
            transaction_id=transaction_id
        )
        return payment
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )