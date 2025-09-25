from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from ....core.database import get_db
from ....models.service_package import ServicePackage
from ....models.user import User
from ....schemas.service_package import ServicePackage as ServicePackageSchema, ServicePackageCreate, ServicePackageUpdate
from ....api.deps import get_current_active_user

router = APIRouter()


@router.get("/", response_model=List[ServicePackageSchema])
async def get_service_packages(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all service packages with optional filtering"""
    query = db.query(ServicePackage)
    
    if is_active is not None:
        query = query.filter(ServicePackage.is_active == is_active)
    
    packages = query.offset(skip).limit(limit).all()
    return packages


@router.get("/{package_id}", response_model=ServicePackageSchema)
async def get_service_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific service package by ID"""
    package = db.query(ServicePackage).filter(ServicePackage.id == package_id).first()
    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service package not found"
        )
    
    return package


@router.post("/", response_model=ServicePackageSchema)
async def create_service_package(
    package: ServicePackageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new service package"""
    # Check if package name already exists
    existing = db.query(ServicePackage).filter(
        ServicePackage.name == package.name
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Service package with this name already exists"
        )
    
    db_package = ServicePackage(**package.model_dump())
    db.add(db_package)
    db.commit()
    db.refresh(db_package)
    
    return db_package


@router.put("/{package_id}", response_model=ServicePackageSchema)
async def update_service_package(
    package_id: int,
    package_update: ServicePackageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a service package"""
    package = db.query(ServicePackage).filter(ServicePackage.id == package_id).first()
    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service package not found"
        )
    
    # Check if name is being changed to an existing one
    if package_update.name:
        existing = db.query(ServicePackage).filter(
            ServicePackage.name == package_update.name,
            ServicePackage.id != package_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Service package with this name already exists"
            )
    
    # Update fields
    update_data = package_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(package, field, value)
    
    db.commit()
    db.refresh(package)
    
    return package


@router.delete("/{package_id}")
async def delete_service_package(
    package_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a service package"""
    package = db.query(ServicePackage).filter(ServicePackage.id == package_id).first()
    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service package not found"
        )
    
    # Check if package is being used by active subscriptions
    active_subscriptions = db.query(func.count('*')).filter(
        package.subscriptions.any(status='active')
    ).scalar()
    
    if active_subscriptions > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete service package with active subscriptions"
        )
    
    db.delete(package)
    db.commit()
    
    return {"message": "Service package deleted successfully"}