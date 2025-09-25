from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ....core.database import get_db
from ....models.payment import Payment
from ....models.user import User
from ....api.deps import get_current_active_user

router = APIRouter()


@router.get("/")
async def get_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    invoice_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all payments with optional filtering"""
    query = db.query(Payment)
    
    if invoice_id:
        query = query.filter(Payment.invoice_id == invoice_id)
    
    payments = query.offset(skip).limit(limit).all()
    return payments


@router.post("/webhook")
async def payment_webhook(
    payload: dict,
    db: Session = Depends(get_db)
):
    """Webhook endpoint for payment gateway notifications"""
    # This would handle webhooks from payment gateways like Stripe, PayPal, etc.
    # For now, it's a placeholder that logs the received payload
    
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"Received payment webhook: {payload}")
    
    return {"status": "received", "message": "Webhook processed"}