import routeros_api
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
from sqlalchemy.orm import Session

from ..models.router_device import RouterDevice
from ..models.provisioning_log import ProvisioningLog, ProvisioningAction, ProvisioningStatus
from ..core.config import settings

logger = logging.getLogger(__name__)


class MikroTikService:
    """Service for interacting with MikroTik routers"""
    
    def __init__(self, router_device: RouterDevice, db: Session):
        self.router_device = router_device
        self.db = db
        self.connection = None
        self.simulation_mode = False  # Can be enabled for testing
    
    def connect(self) -> bool:
        """Connect to MikroTik router"""
        if self.simulation_mode:
            logger.info(f"Simulation mode: Would connect to {self.router_device.host}")
            return True
        
        try:
            self.connection = routeros_api.RouterOsApiPool(
                host=self.router_device.host,
                username=self.router_device.username,
                password=self.router_device.password_encrypted,  # Should be decrypted in real implementation
                port=self.router_device.port,
                plaintext_login=True,
                use_ssl=False,
                timeout=settings.MIKROTIK_DEFAULT_TIMEOUT
            )
            
            # Test connection
            api = self.connection.get_api()
            resource = api.get_resource('/system/identity')
            identity = resource.get()
            
            logger.info(f"Connected to MikroTik {self.router_device.host}: {identity}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to MikroTik {self.router_device.host}: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MikroTik router"""
        if self.connection:
            self.connection.disconnect()
            self.connection = None
    
    def create_ppp_user(self, username: str, password: str, service: str = "pppoe") -> Dict[str, Any]:
        """Create PPP user on MikroTik"""
        if self.simulation_mode:
            logger.info(f"Simulation: Would create PPP user {username}")
            return {"status": "success", "message": "Simulation mode"}
        
        try:
            api = self.connection.get_api()
            secrets_resource = api.get_resource('/ppp/secret')
            
            # Check if user already exists
            existing = secrets_resource.get(name=username)
            if existing:
                return {"status": "error", "message": f"User {username} already exists"}
            
            # Create new user
            secrets_resource.add(
                name=username,
                password=password,
                service=service,
                profile="default"  # Could be made configurable
            )
            
            logger.info(f"Created PPP user {username} on {self.router_device.host}")
            return {"status": "success", "message": f"User {username} created successfully"}
            
        except Exception as e:
            logger.error(f"Failed to create PPP user {username}: {e}")
            return {"status": "error", "message": str(e)}
    
    def update_ppp_user(self, username: str, password: Optional[str] = None, 
                       profile: Optional[str] = None) -> Dict[str, Any]:
        """Update PPP user on MikroTik"""
        if self.simulation_mode:
            logger.info(f"Simulation: Would update PPP user {username}")
            return {"status": "success", "message": "Simulation mode"}
        
        try:
            api = self.connection.get_api()
            secrets_resource = api.get_resource('/ppp/secret')
            
            # Find user
            users = secrets_resource.get(name=username)
            if not users:
                return {"status": "error", "message": f"User {username} not found"}
            
            # Update user
            update_data = {}
            if password:
                update_data["password"] = password
            if profile:
                update_data["profile"] = profile
            
            if update_data:
                user_id = users[0]['id']
                secrets_resource.set(id=user_id, **update_data)
                
                logger.info(f"Updated PPP user {username} on {self.router_device.host}")
                return {"status": "success", "message": f"User {username} updated successfully"}
            else:
                return {"status": "success", "message": "No changes to apply"}
                
        except Exception as e:
            logger.error(f"Failed to update PPP user {username}: {e}")
            return {"status": "error", "message": str(e)}
    
    def delete_ppp_user(self, username: str) -> Dict[str, Any]:
        """Delete PPP user from MikroTik"""
        if self.simulation_mode:
            logger.info(f"Simulation: Would delete PPP user {username}")
            return {"status": "success", "message": "Simulation mode"}
        
        try:
            api = self.connection.get_api()
            secrets_resource = api.get_resource('/ppp/secret')
            
            # Find user
            users = secrets_resource.get(name=username)
            if not users:
                return {"status": "error", "message": f"User {username} not found"}
            
            # Remove user
            user_id = users[0]['id']
            secrets_resource.remove(id=user_id)
            
            logger.info(f"Deleted PPP user {username} from {self.router_device.host}")
            return {"status": "success", "message": f"User {username} deleted successfully"}
            
        except Exception as e:
            logger.error(f"Failed to delete PPP user {username}: {e}")
            return {"status": "error", "message": str(e)}
    
    def create_queue(self, target: str, max_limit: str, name: str = None) -> Dict[str, Any]:
        """Create queue for bandwidth limiting"""
        if self.simulation_mode:
            logger.info(f"Simulation: Would create queue for {target}")
            return {"status": "success", "message": "Simulation mode"}
        
        try:
            api = self.connection.get_api()
            queue_resource = api.get_resource('/queue/simple')
            
            # Check if queue already exists
            existing = queue_resource.get(target=target)
            if existing:
                return {"status": "error", "message": f"Queue for {target} already exists"}
            
            # Create queue
            queue_name = name or f"queue_{target}"
            queue_resource.add(
                name=queue_name,
                target=target,
                max_limit=max_limit  # Format: "upload/download" e.g., "1M/5M"
            )
            
            logger.info(f"Created queue for {target} on {self.router_device.host}")
            return {"status": "success", "message": f"Queue for {target} created successfully"}
            
        except Exception as e:
            logger.error(f"Failed to create queue for {target}: {e}")
            return {"status": "error", "message": str(e)}
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information from MikroTik"""
        if self.simulation_mode:
            return {
                "status": "success",
                "data": {
                    "board_name": "MikroTik (Simulation)",
                    "version": "7.0 (Simulation)",
                    "uptime": "1d 2h 30m",
                    "cpu_load": 25,
                    "memory_usage": 60,
                    "free_memory": "512.0MiB",
                    "total_memory": "1.0GiB"
                }
            }
        
        try:
            api = self.connection.get_api()
            
            # Get system info
            identity_resource = api.get_resource('/system/identity')
            resource_resource = api.get_resource('/system/resource')
            
            identity = identity_resource.get()
            resource = resource_resource.get()
            
            system_info = {
                "board_name": resource[0].get('board-name', ''),
                "version": resource[0].get('version', ''),
                "uptime": resource[0].get('uptime', ''),
                "cpu_load": resource[0].get('cpu-load', 0),
                "memory_usage": resource[0].get('memory-usage', 0),
                "free_memory": resource[0].get('free-memory', ''),
                "total_memory": resource[0].get('total-memory', ''),
                "identity": identity[0].get('name', '') if identity else ''
            }
            
            return {"status": "success", "data": system_info}
            
        except Exception as e:
            logger.error(f"Failed to get system info: {e}")
            return {"status": "error", "message": str(e)}
    
    def get_active_connections(self) -> Dict[str, Any]:
        """Get active PPP connections"""
        if self.simulation_mode:
            return {
                "status": "success",
                "data": [
                    {
                        "name": "user1",
                        "service": "pppoe",
                        "caller_id": "00:11:22:33:44:55",
                        "address": "192.168.1.100",
                        "uptime": "2h 30m",
                        "encoding": "MPPE128 stateless",
                        "session_id": "0011223344556677"
                    }
                ]
            }
        
        try:
            api = self.connection.get_api()
            active_resource = api.get_resource('/ppp/active')
            connections = active_resource.get()
            
            active_connections = []
            for conn in connections:
                active_connections.append({
                    "name": conn.get('name', ''),
                    "service": conn.get('service', ''),
                    "caller_id": conn.get('caller-id', ''),
                    "address": conn.get('address', ''),
                    "uptime": conn.get('uptime', ''),
                    "encoding": conn.get('encoding', ''),
                    "session_id": conn.get('session-id', '')
                })
            
            return {"status": "success", "data": active_connections}
            
        except Exception as e:
            logger.error(f"Failed to get active connections: {e}")
            return {"status": "error", "message": str(e)}


def create_mikrotik_service(router_device: RouterDevice, db: Session) -> MikroTikService:
    """Factory function to create MikroTik service"""
    return MikroTikService(router_device, db)