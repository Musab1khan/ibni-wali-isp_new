from typing import List, Optional
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from ....core.database import get_db
from ....models.customer import Customer
from ....models.user import User
from ....schemas.customer import Customer as CustomerSchema, CustomerCreate, CustomerUpdate, CustomerWithStats
from ....api.deps import get_current_active_user

router = APIRouter()


def generate_customer_code(db: Session) -> str:
    """Generate unique customer code"""
    # Get the last customer ID and increment
    last_customer = db.query(Customer).order_by(Customer.id.desc()).first()
    if last_customer:
        next_id = last_customer.id + 1
    else:
        next_id = 1
    
    return f"CUST{next_id:06d}"


@router.get("/", response_model=List[CustomerWithStats])
async def get_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all customers with optional filtering and search"""
    query = db.query(Customer)
    
    # Apply search filter
    if search:
        query = query.filter(
            or_(
                Customer.name.ilike(f"%{search}%"),
                Customer.email.ilike(f"%{search}%"),
                Customer.customer_code.ilike(f"%{search}%"),
                Customer.phone.ilike(f"%{search}%")
            )
        )
    
    # Apply status filter
    if status:
        query = query.filter(Customer.status == status)
    
    customers = query.offset(skip).limit(limit).all()
    
    # Enhance with stats (simplified for now)
    result = []
    for customer in customers:
        customer_dict = customer.__dict__.copy()
        customer_dict.update({
            "subscription_count": len(customer.subscriptions),
            "total_monthly_revenue": sum(
                sub.package.price for sub in customer.subscriptions 
                if sub.status == 'active' and sub.package
            ),
            "last_invoice_date": None,  # Simplified
            "total_usage_gb": 0.0,      # Simplified
            "is_online": False          # Simplified
        })
        result.append(CustomerWithStats(**customer_dict))
    
    return result


@router.get("/{customer_id}", response_model=CustomerWithStats)
async def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific customer by ID"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # Enhance with stats
    customer_dict = customer.__dict__.copy()
    customer_dict.update({
        "subscription_count": len(customer.subscriptions),
        "total_monthly_revenue": sum(
            sub.package.price for sub in customer.subscriptions 
            if sub.status == 'active' and sub.package
        ),
        "last_invoice_date": None,
        "total_usage_gb": 0.0,
        "is_online": False
    })
    
    return CustomerWithStats(**customer_dict)


@router.post("/", response_model=CustomerSchema)
async def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new customer"""
    # Check if email already exists
    existing_customer = db.query(Customer).filter(
        Customer.email == customer.email
    ).first()
    if existing_customer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Customer with this email already exists"
        )
    
    # Generate customer code
    customer_code = generate_customer_code(db)
    
    # Create customer
    db_customer = Customer(
        **customer.model_dump(),
        customer_code=customer_code,
        created_by=current_user.id
    )
    
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    
    return db_customer


@router.put("/{customer_id}", response_model=CustomerSchema)
async def update_customer(
    customer_id: int,
    customer_update: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a customer"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # Check if email is being changed to an existing one
    if customer_update.email:
        existing_customer = db.query(Customer).filter(
            Customer.email == customer_update.email,
            Customer.id != customer_id
        ).first()
        if existing_customer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Customer with this email already exists"
            )
    
    # Update fields
    update_data = customer_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(customer, field, value)
    
    db.commit()
    db.refresh(customer)
    
    return customer


@router.delete("/{customer_id}")
async def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a customer"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # Check if customer has active subscriptions
    if any(sub.status == 'active' for sub in customer.subscriptions):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete customer with active subscriptions"
        )
    
    db.delete(customer)
    db.commit()
    
    return {"message": "Customer deleted successfully"}


@router.get("/{customer_id}/usage")
async def get_customer_usage(
    customer_id: int,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get customer usage statistics"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # Simplified usage data (in real implementation, query usage_samples table)
    return {
        "customer_id": customer_id,
        "period_days": days,
        "total_download_gb": 0.0,
        "total_upload_gb": 0.0,
        "total_usage_gb": 0.0,
        "average_daily_usage_gb": 0.0,
        "usage_trend": []
    }