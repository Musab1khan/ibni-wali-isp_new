from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, BigInteger
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base


class UsageSample(Base):
    __tablename__ = "usage_samples"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    
    # Usage data
    timestamp = Column(DateTime(timezone=True), nullable=False)
    rx_bytes = Column(BigInteger, default=0)  # Received bytes
    tx_bytes = Column(BigInteger, default=0)  # Transmitted bytes
    
    # Calculated fields
    total_bytes = Column(BigInteger, default=0)
    
    # Connection status
    is_online = Column(Boolean, default=False)
    session_duration = Column(Integer, default=0)  # Seconds
    
    # Relationships
    customer = relationship("Customer", back_populates="usage_samples")