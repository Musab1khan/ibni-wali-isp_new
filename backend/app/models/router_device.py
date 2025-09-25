from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..core.database import Base
import enum


class RouterType(str, enum.Enum):
    MIKROTIK = "mikrotik"
    PFSENSE = "pfsense"
    CISCO = "cisco"
    OTHER = "other"


class RouterDevice(Base):
    __tablename__ = "router_devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    alias = Column(String)  # Display name
    
    # Connection details
    host = Column(String, nullable=False)
    port = Column(Integer, default=8728)  # Default MikroTik API port
    username = Column(String, nullable=False)
    password_encrypted = Column(String, nullable=False)  # Encrypted password
    
    # Router type
    device_type = Column(Enum(RouterType), default=RouterType.MIKROTIK)
    
    # Status
    is_active = Column(Boolean, default=True)
    last_seen = Column(DateTime(timezone=True))
    
    # Configuration
    api_enabled = Column(Boolean, default=True)
    ssh_enabled = Column(Boolean, default=False)
    ssh_port = Column(Integer, default=22)
    
    # Metadata
    description = Column(Text)
    location = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    provisioning_logs = relationship("ProvisioningLog", back_populates="router_device")