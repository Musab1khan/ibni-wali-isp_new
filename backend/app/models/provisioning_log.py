from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base
import enum


class ProvisioningAction(str, enum.Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    SUSPEND = "suspend"
    ACTIVATE = "activate"
    CHANGE_PASSWORD = "change_password"
    SET_QUEUE = "set_queue"
    SET_FIREWALL = "set_firewall"


class ProvisioningStatus(str, enum.Enum):
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"


class ProvisioningLog(Base):
    __tablename__ = "provisioning_logs"

    id = Column(Integer, primary_key=True, index=True)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"), nullable=False)
    router_device_id = Column(Integer, ForeignKey("router_devices.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    
    # Provisioning details
    action = Column(Enum(ProvisioningAction), nullable=False)
    status = Column(Enum(ProvisioningStatus), default=ProvisioningStatus.PENDING)
    
    # Request/Response
    request_payload = Column(Text)  # JSON string of the request
    response_data = Column(Text)     # JSON string of the response
    error_message = Column(Text)
    
    # Execution details
    executed_at = Column(DateTime(timezone=True), server_default=func.now())
    execution_time_ms = Column(Integer)  # Execution time in milliseconds
    
    # Retry information
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    # Relationships
    subscription = relationship("Subscription", back_populates="provisioning_logs")
    router_device = relationship("RouterDevice", back_populates="provisioning_logs")
    customer = relationship("Customer", back_populates="provisioning_logs")