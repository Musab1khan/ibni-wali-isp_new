from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base
import enum


class AuditAction(str, enum.Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    FAILED_LOGIN = "failed_login"
    CONFIG_CHANGE = "config_change"


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Audit details
    action = Column(Enum(AuditAction), nullable=False)
    resource_type = Column(String)  # 'customer', 'subscription', etc.
    resource_id = Column(Integer)   # ID of the resource
    
    # Change tracking
    old_values = Column(Text)  # JSON string of old values
    new_values = Column(Text)  # JSON string of new values
    
    # Request info
    ip_address = Column(String)
    user_agent = Column(String)
    
    # Metadata
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")