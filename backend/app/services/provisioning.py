from typing import Dict, List, Optional, Any
from datetime import datetime
from sqlalchemy.orm import Session
import logging

from ..models.subscription import Subscription, SubscriptionStatus
from ..models.router_device import RouterDevice
from ..models.provisioning_log import ProvisioningLog, ProvisioningAction, ProvisioningStatus
from ..models.customer import Customer
from .mikrotik import create_mikrotik_service

logger = logging.getLogger(__name__)


class ProvisioningService:
    """Service for handling customer provisioning on network devices"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_provisioning_action(
        self,
        subscription_id: int,
        router_device_id: int,
        customer_id: int,
        action: ProvisioningAction,
        request_payload: Dict[str, Any],
        response_data: Dict[str, Any],
        status: ProvisioningStatus,
        error_message: Optional[str] = None,
        execution_time_ms: Optional[int] = None
    ) -> ProvisioningLog:
        """Log provisioning action to database"""
        log = ProvisioningLog(
            subscription_id=subscription_id,
            router_device_id=router_device_id,
            customer_id=customer_id,
            action=action,
            request_payload=str(request_payload),
            response_data=str(response_data),
            status=status,
            error_message=error_message,
            execution_time_ms=execution_time_ms
        )
        
        self.db.add(log)
        self.db.commit()
        
        return log
    
    def activate_subscription(self, subscription_id: int, 
                            router_device_id: Optional[int] = None) -> Dict[str, Any]:
        """Activate a subscription by creating user on router"""
        subscription = self.db.query(Subscription).filter(
            Subscription.id == subscription_id
        ).first()
        
        if not subscription:
            return {"status": "error", "message": "Subscription not found"}
        
        if subscription.status != SubscriptionStatus.PENDING:
            return {"status": "error", "message": "Subscription is not in pending status"}
        
        # Get router device
        if not router_device_id:
            # Use first available router (in real implementation, could be based on location/package)
            router_device = self.db.query(RouterDevice).filter(
                RouterDevice.is_active == True,
                RouterDevice.device_type == 'mikrotik'
            ).first()
            
            if not router_device:
                return {"status": "error", "message": "No active router device found"}
        else:
            router_device = self.db.query(RouterDevice).filter(
                RouterDevice.id == router_device_id
            ).first()
            
            if not router_device:
                return {"status": "error", "message": "Router device not found"}
        
        # Create PPP credentials if they don't exist
        if not subscription.pppoe_username:
            subscription.pppoe_username = f"user{subscription.customer_id}_{subscription.id}"
            subscription.pppoe_password = self._generate_password()
            self.db.commit()
        
        # Connect to router and create user
        start_time = datetime.now()
        
        try:
            mikrotik_service = create_mikrotik_service(router_device, self.db)
            
            if not mikrotik_service.connect():
                error_msg = f"Failed to connect to router {router_device.host}"
                self.log_provisioning_action(
                    subscription_id=subscription_id,
                    router_device_id=router_device.id,
                    customer_id=subscription.customer_id,
                    action=ProvisioningAction.CREATE,
                    request_payload={
                        "username": subscription.pppoe_username,
                        "password": subscription.pppoe_password
                    },
                    response_data={},
                    status=ProvisioningStatus.FAILED,
                    error_message=error_msg
                )
                return {"status": "error", "message": error_msg}
            
            # Create PPP user
            result = mikrotik_service.create_ppp_user(
                subscription.pppoe_username,
                subscription.pppoe_password
            )
            
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            if result["status"] == "success":
                # Update subscription status
                subscription.status = SubscriptionStatus.ACTIVE
                
                # Create bandwidth queue if needed
                if subscription.package:
                    max_limit = f"{subscription.package.upload_kbps}k/{subscription.package.download_kbps}k"
                    queue_result = mikrotik_service.create_queue(
                        subscription.pppoe_username,
                        max_limit,
                        f"queue_{subscription.pppoe_username}"
                    )
                
                # Log successful provisioning
                self.log_provisioning_action(
                    subscription_id=subscription_id,
                    router_device_id=router_device.id,
                    customer_id=subscription.customer_id,
                    action=ProvisioningAction.CREATE,
                    request_payload={
                        "username": subscription.pppoe_username,
                        "password": subscription.pppoe_password
                    },
                    response_data=result,
                    status=ProvisioningStatus.SUCCESS,
                    execution_time_ms=execution_time
                )
                
                self.db.commit()
                
                return {
                    "status": "success",
                    "message": "Subscription activated successfully",
                    "pppoe_username": subscription.pppoe_username,
                    "pppoe_password": subscription.pppoe_password
                }
            else:
                # Log failed provisioning
                self.log_provisioning_action(
                    subscription_id=subscription_id,
                    router_device_id=router_device.id,
                    customer_id=subscription.customer_id,
                    action=ProvisioningAction.CREATE,
                    request_payload={
                        "username": subscription.pppoe_username,
                        "password": subscription.pppoe_password
                    },
                    response_data=result,
                    status=ProvisioningStatus.FAILED,
                    error_message=result.get("message", "Unknown error"),
                    execution_time_ms=execution_time
                )
                
                return {"status": "error", "message": result.get("message", "Failed to create user")}
                
        except Exception as e:
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            self.log_provisioning_action(
                subscription_id=subscription_id,
                router_device_id=router_device.id,
                customer_id=subscription.customer_id,
                action=ProvisioningAction.CREATE,
                request_payload={
                    "username": subscription.pppoe_username,
                    "password": subscription.pppoe_password
                },
                response_data={},
                status=ProvisioningStatus.FAILED,
                error_message=str(e),
                execution_time_ms=execution_time
            )
            
            return {"status": "error", "message": str(e)}
        
        finally:
            if 'mikrotik_service' in locals():
                mikrotik_service.disconnect()
    
    def suspend_subscription(self, subscription_id: int) -> Dict[str, Any]:
        """Suspend a subscription by disabling user on router"""
        subscription = self.db.query(Subscription).filter(
            Subscription.id == subscription_id
        ).first()
        
        if not subscription:
            return {"status": "error", "message": "Subscription not found"}
        
        if subscription.status != SubscriptionStatus.ACTIVE:
            return {"status": "error", "message": "Subscription is not active"}
        
        # Update subscription status
        subscription.status = SubscriptionStatus.SUSPENDED
        
        # In a real implementation, we would also disable the user on the router
        # For now, we'll just update the database status
        
        self.db.commit()
        
        return {
            "status": "success",
            "message": "Subscription suspended successfully"
        }
    
    def reactivate_subscription(self, subscription_id: int) -> Dict[str, Any]:
        """Reactivate a suspended subscription"""
        subscription = self.db.query(Subscription).filter(
            Subscription.id == subscription_id
        ).first()
        
        if not subscription:
            return {"status": "error", "message": "Subscription not found"}
        
        if subscription.status != SubscriptionStatus.SUSPENDED:
            return {"status": "error", "message": "Subscription is not suspended"}
        
        # Update subscription status
        subscription.status = SubscriptionStatus.ACTIVE
        
        self.db.commit()
        
        return {
            "status": "success",
            "message": "Subscription reactivated successfully"
        }
    
    def change_subscription_password(self, subscription_id: int, new_password: str) -> Dict[str, Any]:
        """Change PPP password for a subscription"""
        subscription = self.db.query(Subscription).filter(
            Subscription.id == subscription_id
        ).first()
        
        if not subscription:
            return {"status": "error", "message": "Subscription not found"}
        
        if not subscription.pppoe_username:
            return {"status": "error", "message": "Subscription has no PPP username"}
        
        # Get router device
        router_device = self.db.query(RouterDevice).filter(
            RouterDevice.is_active == True,
            RouterDevice.device_type == 'mikrotik'
        ).first()
        
        if not router_device:
            return {"status": "error", "message": "No active router device found"}
        
        start_time = datetime.now()
        
        try:
            mikrotik_service = create_mikrotik_service(router_device, self.db)
            
            if not mikrotik_service.connect():
                return {"status": "error", "message": "Failed to connect to router"}
            
            # Update password on router
            result = mikrotik_service.update_ppp_user(
                subscription.pppoe_username,
                password=new_password
            )
            
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            if result["status"] == "success":
                # Update subscription password
                old_password = subscription.pppoe_password
                subscription.pppoe_password = new_password
                
                # Log the action
                self.log_provisioning_action(
                    subscription_id=subscription_id,
                    router_device_id=router_device.id,
                    customer_id=subscription.customer_id,
                    action=ProvisioningAction.CHANGE_PASSWORD,
                    request_payload={
                        "username": subscription.pppoe_username,
                        "old_password": old_password,
                        "new_password": new_password
                    },
                    response_data=result,
                    status=ProvisioningStatus.SUCCESS,
                    execution_time_ms=execution_time
                )
                
                self.db.commit()
                
                return {
                    "status": "success",
                    "message": "Password changed successfully"
                }
            else:
                return {
                    "status": "error",
                    "message": result.get("message", "Failed to change password")
                }
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
        
        finally:
            if 'mikrotik_service' in locals():
                mikrotik_service.disconnect()
    
    def _generate_password(self, length: int = 12) -> str:
        """Generate a random password"""
        import random
        import string
        
        characters = string.ascii_letters + string.digits
        return ''.join(random.choice(characters) for _ in range(length))
    
    def get_provisioning_status(self, subscription_id: int) -> Dict[str, Any]:
        """Get provisioning status and logs for a subscription"""
        logs = self.db.query(ProvisioningLog).filter(
            ProvisioningLog.subscription_id == subscription_id
        ).order_by(ProvisioningLog.executed_at.desc()).all()
        
        subscription = self.db.query(Subscription).filter(
            Subscription.id == subscription_id
        ).first()
        
        if not subscription:
            return {"status": "error", "message": "Subscription not found"}
        
        return {
            "subscription_id": subscription_id,
            "status": subscription.status,
            "pppoe_username": subscription.pppoe_username,
            "provisioning_logs": [
                {
                    "id": log.id,
                    "action": log.action,
                    "status": log.status,
                    "executed_at": log.executed_at,
                    "execution_time_ms": log.execution_time_ms,
                    "error_message": log.error_message
                }
                for log in logs
            ]
        }