from sqlalchemy import Column, Integer, String, Boolean, Numeric, Text, Enum
from sqlalchemy.orm import relationship
from ..core.database import Base
import enum


class BillingPeriod(str, enum.Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMIANNUAL = "semiannual"
    ANNUAL = "annual"
    ONE_TIME = "one_time"


class ServicePackage(Base):
    __tablename__ = "service_packages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(Text)
    
    # Speed specifications
    download_kbps = Column(Integer, nullable=False)  # Download speed in Kbps
    upload_kbps = Column(Integer, nullable=False)    # Upload speed in Kbps
    
    # Data limits
    quota_gb = Column(Integer)  # Monthly data quota in GB (None for unlimited)
    
    # Pricing
    price = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="USD")
    setup_fee = Column(Numeric(10, 2), default=0.00)
    
    # Billing
    billing_period = Column(Enum(BillingPeriod), default=BillingPeriod.MONTHLY)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(Integer, default=0)  # Using integer for timestamp
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="package")