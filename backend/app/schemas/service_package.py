from pydantic import BaseModel, ConfigDict
from typing import Optional
from decimal import Decimal
from ..models.service_package import BillingPeriod


class ServicePackageBase(BaseModel):
    name: str
    description: Optional[str] = None
    download_kbps: int
    upload_kbps: int
    quota_gb: Optional[int] = None
    price: Decimal
    currency: str = "USD"
    setup_fee: Decimal = Decimal("0.00")
    billing_period: BillingPeriod = BillingPeriod.MONTHLY
    is_active: bool = True


class ServicePackageCreate(ServicePackageBase):
    pass


class ServicePackageUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    download_kbps: Optional[int] = None
    upload_kbps: Optional[int] = None
    quota_gb: Optional[int] = None
    price: Optional[Decimal] = None
    currency: Optional[str] = None
    setup_fee: Optional[Decimal] = None
    billing_period: Optional[BillingPeriod] = None
    is_active: Optional[bool] = None


class ServicePackage(ServicePackageBase):
    id: int

    model_config = ConfigDict(from_attributes=True)