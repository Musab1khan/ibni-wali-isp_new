from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ....core.database import get_db
from ....models.router_device import RouterDevice
from ....models.user import User
from ....services.mikrotik import create_mikrotik_service
from ....api.deps import get_current_active_user

router = APIRouter()


@router.get("/")
async def get_router_devices(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all router devices with optional filtering"""
    query = db.query(RouterDevice)
    
    if is_active is not None:
        query = query.filter(RouterDevice.is_active == is_active)
    
    devices = query.offset(skip).limit(limit).all()
    return devices


@router.get("/{device_id}")
async def get_router_device(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific router device by ID"""
    device = db.query(RouterDevice).filter(RouterDevice.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Router device not found"
        )
    
    return device


@router.post("/")
async def create_router_device(
    device: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new router device"""
    db_device = RouterDevice(**device)
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    
    return db_device


@router.get("/{device_id}/status")
async def get_router_status(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get router status and system info"""
    device = db.query(RouterDevice).filter(RouterDevice.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Router device not found"
        )
    
    try:
        mikrotik_service = create_mikrotik_service(device, db)
        
        if not mikrotik_service.connect():
            return {"status": "error", "message": "Failed to connect to router"}
        
        system_info = mikrotik_service.get_system_info()
        active_connections = mikrotik_service.get_active_connections()
        
        mikrotik_service.disconnect()
        
        return {
            "device_id": device_id,
            "connection_status": "connected",
            "system_info": system_info.get("data", {}),
            "active_connections": active_connections.get("data", [])
        }
        
    except Exception as e:
        return {
            "device_id": device_id,
            "connection_status": "error",
            "error": str(e)
        }


@router.post("/{device_id}/run-command")
async def run_router_command(
    device_id: int,
    command: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Run a command on the router (admin only)"""
    # This would be restricted to admin users only
    return {"status": "placeholder", "message": "Command execution not yet implemented"}