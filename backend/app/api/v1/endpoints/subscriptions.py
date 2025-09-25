from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from ....core.database import get_db
from ....models.subscription import Subscription, SubscriptionStatus
from ....models.user import User
from ....schemas.subscription import Subscription as SubscriptionSchema, SubscriptionCreate, SubscriptionUpdate
from ....api.deps import get_current_active_user
from ....services.provisioning import ProvisioningService

router = APIRouter()


@router.get("/", response_model=List[SubscriptionSchema])
async def get_subscriptions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    customer_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all subscriptions with optional filtering"""
    query = db.query(Subscription)
    
    if customer_id:
        query = query.filter(Subscription.customer_id == customer_id)
    
    if status:
        query = query.filter(Subscription.status == status)
    
    subscriptions = query.offset(skip).limit(limit).all()
    return subscriptions


@router.get("/{subscription_id}", response_model=SubscriptionSchema)
async def get_subscription(
    subscription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific subscription by ID"""
    subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    return subscription


@router.post("/", response_model=SubscriptionSchema)
async def create_subscription(
    subscription: SubscriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new subscription"""
    db_subscription = Subscription(**subscription.model_dump())
    db.add(db_subscription)
    db.commit()
    db.refresh(db_subscription)
    
    return db_subscription


@router.put("/{subscription_id}", response_model=SubscriptionSchema)
async def update_subscription(
    subscription_id: int,
    subscription_update: SubscriptionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a subscription"""
    subscription = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    # Update fields
    update_data = subscription_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(subscription, field, value)
    
    db.commit()
    db.refresh(subscription)
    
    return subscription


@router.post("/{subscription_id}/activate")
async def activate_subscription(
    subscription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Activate a subscription (provision on router)"""
    provisioning_service = ProvisioningService(db)
    result = provisioning_service.activate_subscription(subscription_id)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
    
    return result


@router.post("/{subscription_id}/suspend")
async def suspend_subscription(
    subscription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Suspend a subscription"""
    provisioning_service = ProvisioningService(db)
    result = provisioning_service.suspend_subscription(subscription_id)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
    
    return result


@router.post("/{subscription_id}/reactivate")
async def reactivate_subscription(
    subscription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Reactivate a suspended subscription"""
    provisioning_service = ProvisioningService(db)
    result = provisioning_service.reactivate_subscription(subscription_id)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
    
    return result


@router.post("/{subscription_id}/change-password")
async def change_subscription_password(
    subscription_id: int,
    new_password: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Change PPP password for a subscription"""
    provisioning_service = ProvisioningService(db)
    result = provisioning_service.change_subscription_password(subscription_id, new_password)
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )
    
    return result


@router.get("/{subscription_id}/provisioning-status")
async def get_provisioning_status(
    subscription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get provisioning status for a subscription"""
    provisioning_service = ProvisioningService(db)
    return provisioning_service.get_provisioning_status(subscription_id)