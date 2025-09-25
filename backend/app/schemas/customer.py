from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime
from ..models.customer import CustomerStatus, BillingCycle


class CustomerBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    mobile: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    country: str = "US"
    cpe_mac_address: Optional[str] = None
    router_port: Optional[str] = None
    ip_address: Optional[str] = None
    status: CustomerStatus = CustomerStatus.ACTIVE
    billing_cycle: BillingCycle = BillingCycle.MONTHLY
    billing_day: int = 1
    timezone: str = "UTC"
    notes: Optional[str] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    mobile: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    cpe_mac_address: Optional[str] = None
    router_port: Optional[str] = None
    ip_address: Optional[str] = None
    status: Optional[CustomerStatus] = None
    billing_cycle: Optional[BillingCycle] = None
    billing_day: Optional[int] = None
    timezone: Optional[str] = None
    notes: Optional[str] = None


class CustomerInDB(CustomerBase):
    id: int
    customer_code: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    created_by: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class Customer(CustomerBase):
    id: int
    customer_code: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    created_by: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class CustomerWithStats(Customer):
    subscription_count: int = 0
    total_monthly_revenue: float = 0.0
    last_invoice_date: Optional[datetime] = None
    total_usage_gb: float = 0.0
    is_online: bool = False