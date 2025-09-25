from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Numeric, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base
import enum


class SubscriptionStatus(str, enum.Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CANCELLED = "cancelled"
    PENDING = "pending"


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    package_id = Column(Integer, ForeignKey("service_packages.id"), nullable=False)
    
    # Subscription details
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True))  # None for ongoing
    status = Column(Enum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE)
    
    # Billing
    next_billing_date = Column(DateTime(timezone=True))
    is_prorated = Column(Boolean, default=False)
    custom_price = Column(Numeric(10, 2))  # Override package price
    
    # Technical
    pppoe_username = Column(String, unique=True)
    pppoe_password = Column(String)
    ip_address = Column(String)
    
    # Metadata
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    customer = relationship("Customer", back_populates="subscriptions")
    package = relationship("ServicePackage", back_populates="subscriptions")
    invoices = relationship("Invoice", back_populates="subscription")
    provisioning_logs = relationship("ProvisioningLog", back_populates="subscription")