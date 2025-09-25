from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base
import enum


class CustomerStatus(str, enum.Enum):
    TRIAL = "trial"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    INACTIVE = "inactive"
    DELINQUENT = "delinquent"


class BillingCycle(str, enum.Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMIANNUAL = "semiannual"
    ANNUAL = "annual"


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    customer_code = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String)
    mobile = Column(String)
    address = Column(Text)
    city = Column(String)
    postal_code = Column(String)
    country = Column(String, default="US")
    
    # Technical details
    cpe_mac_address = Column(String)
    router_port = Column(String)
    ip_address = Column(String)
    
    # Billing
    status = Column(Enum(CustomerStatus), default=CustomerStatus.ACTIVE)
    billing_cycle = Column(Enum(BillingCycle), default=BillingCycle.MONTHLY)
    billing_day = Column(Integer, default=1)  # Day of month for billing
    timezone = Column(String, default="UTC")
    
    # Metadata
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(Integer, ForeignKey("users.id"))
    
    # Relationships
    created_by_user = relationship("User", back_populates="created_customers")
    subscriptions = relationship("Subscription", back_populates="customer")
    invoices = relationship("Invoice", back_populates="customer")
    tickets = relationship("Ticket", back_populates="customer")
    usage_samples = relationship("UsageSample", back_populates="customer")
    provisioning_logs = relationship("ProvisioningLog", back_populates="customer")