from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from decimal import Decimal
from ..models.subscription import SubscriptionStatus


class SubscriptionBase(BaseModel):
    customer_id: int
    package_id: int
    start_date: datetime
    end_date: Optional[datetime] = None
    status: SubscriptionStatus = SubscriptionStatus.PENDING
    next_billing_date: Optional[datetime] = None
    is_prorated: bool = False
    custom_price: Optional[Decimal] = None
    pppoe_username: Optional[str] = None
    pppoe_password: Optional[str] = None
    ip_address: Optional[str] = None
    notes: Optional[str] = None


class SubscriptionCreate(SubscriptionBase):
    pass


class SubscriptionUpdate(BaseModel):
    customer_id: Optional[int] = None
    package_id: Optional[int] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[SubscriptionStatus] = None
    next_billing_date: Optional[datetime] = None
    is_prorated: Optional[bool] = None
    custom_price: Optional[Decimal] = None
    pppoe_username: Optional[str] = None
    pppoe_password: Optional[str] = None
    ip_address: Optional[str] = None
    notes: Optional[str] = None


class Subscription(SubscriptionBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class SubscriptionWithDetails(Subscription):
    customer_name: Optional[str] = None
    package_name: Optional[str] = None
    monthly_revenue: Optional[Decimal] = None