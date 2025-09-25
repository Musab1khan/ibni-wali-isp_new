from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
import logging

from ..models.customer import Customer
from ..models.subscription import Subscription
from ..models.invoice import Invoice, InvoiceStatus, InvoiceLine
from ..models.service_package import ServicePackage
from ..models.payment import Payment
from ..core.config import settings

logger = logging.getLogger(__name__)


class BillingService:
    """Service for handling billing operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def generate_invoice_number(self) -> str:
        """Generate unique invoice number"""
        today = datetime.now()
        year_month = today.strftime("%Y%m")
        
        # Get count of invoices for this month
        count = self.db.query(Invoice).filter(
            Invoice.invoice_number.like(f"INV{year_month}%")
        ).count()
        
        return f"INV{year_month}{(count + 1):04d}"
    
    def calculate_prorated_amount(self, amount: Decimal, days_used: int, billing_days: int) -> Decimal:
        """Calculate prorated amount for partial billing period"""
        if billing_days <= 0:
            return Decimal('0.00')
        
        prorated = (amount * days_used) / billing_days
        return Decimal(str(round(prorated, 2)))
    
    def get_billing_cycle_days(self, billing_cycle: str) -> int:
        """Get number of days in billing cycle"""
        cycle_days = {
            'monthly': 30,
            'quarterly': 90,
            'semiannual': 180,
            'annual': 365
        }
        return cycle_days.get(billing_cycle, 30)
    
    def generate_subscription_invoice(self, subscription: Subscription, 
                                    invoice_date: Optional[datetime] = None) -> Optional[Invoice]:
        """Generate invoice for a single subscription"""
        if not invoice_date:
            invoice_date = datetime.now()
        
        # Skip if subscription is not active
        if subscription.status != 'active':
            return None
        
        # Skip if no package or price
        if not subscription.package or subscription.package.price <= 0:
            return None
        
        # Calculate billing period
        package = subscription.package
        billing_days = self.get_billing_cycle_days(package.billing_period)
        
        # Determine billing period dates
        if subscription.next_billing_date:
            period_start = subscription.next_billing_date
        else:
            period_start = invoice_date.replace(day=subscription.customer.billing_day)
            if period_start <= invoice_date:
                # Move to next month
                if period_start.month == 12:
                    period_start = period_start.replace(year=period_start.year + 1, month=1)
                else:
                    period_start = period_start.replace(month=period_start.month + 1)
        
        period_end = period_start + timedelta(days=billing_days)
        
        # Calculate amounts
        base_price = subscription.custom_price or package.price
        subtotal = base_price
        
        # Apply proration if needed
        if subscription.is_prorated:
            days_in_month = 30  # Simplified
            days_remaining = (period_end - invoice_date).days
            if days_remaining < days_in_month:
                subtotal = self.calculate_prorated_amount(
                    base_price, days_remaining, days_in_month
                )
        
        # Calculate taxes and fees (simplified)
        tax_amount = Decimal('0.00')
        discount_amount = Decimal('0.00')
        total_amount = subtotal + tax_amount - discount_amount
        
        # Generate invoice
        invoice = Invoice(
            invoice_number=self.generate_invoice_number(),
            customer_id=subscription.customer_id,
            subscription_id=subscription.id,
            issue_date=invoice_date,
            due_date=period_start + timedelta(days=settings.GRACE_PERIOD_DAYS),
            status=InvoiceStatus.DRAFT,
            subtotal=subtotal,
            tax_amount=tax_amount,
            discount_amount=discount_amount,
            total_amount=total_amount
        )
        
        self.db.add(invoice)
        self.db.flush()  # To get the invoice ID
        
        # Add invoice line
        invoice_line = InvoiceLine(
            invoice_id=invoice.id,
            description=f"{package.name} - {period_start.strftime('%b %Y')}",
            quantity=Decimal('1.00'),
            unit_price=base_price,
            line_total=subtotal,
            service_type='subscription',
            service_id=package.id
        )
        
        self.db.add(invoice_line)
        
        # Update subscription's next billing date
        subscription.next_billing_date = period_end
        
        logger.info(f"Generated invoice {invoice.invoice_number} for subscription {subscription.id}")
        return invoice
    
    def generate_customer_invoices(self, customer: Customer, 
                                 invoice_date: Optional[datetime] = None) -> List[Invoice]:
        """Generate invoices for all active subscriptions of a customer"""
        if not invoice_date:
            invoice_date = datetime.now()
        
        invoices = []
        
        for subscription in customer.subscriptions:
            if subscription.status == 'active':
                invoice = self.generate_subscription_invoice(subscription, invoice_date)
                if invoice:
                    invoices.append(invoice)
        
        return invoices
    
    def generate_all_invoices(self, invoice_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Generate invoices for all active customers"""
        if not invoice_date:
            invoice_date = datetime.now()
        
        # Get all active customers with active subscriptions
        customers = self.db.query(Customer).filter(
            Customer.status == 'active'
        ).all()
        
        total_invoices = 0
        failed_customers = []
        
        for customer in customers:
            try:
                customer_invoices = self.generate_customer_invoices(customer, invoice_date)
                total_invoices += len(customer_invoices)
                
                # Commit for each customer to avoid large transactions
                self.db.commit()
                
            except Exception as e:
                logger.error(f"Failed to generate invoices for customer {customer.id}: {e}")
                failed_customers.append(customer.id)
                self.db.rollback()
        
        result = {
            "total_invoices_generated": total_invoices,
            "failed_customers": failed_customers,
            "success_rate": (total_invoices / (total_invoices + len(failed_customers)) * 100) if (total_invoices + len(failed_customers)) > 0 else 0
        }
        
        logger.info(f"Invoice generation completed: {result}")
        return result
    
    def apply_late_fees(self, check_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Apply late fees to overdue invoices"""
        if not check_date:
            check_date = datetime.now()
        
        # Get overdue invoices without late fees
        overdue_invoices = self.db.query(Invoice).filter(
            and_(
                Invoice.status == InvoiceStatus.SENT,
                Invoice.due_date < check_date,
                check_date <= Invoice.due_date + timedelta(days=settings.GRACE_PERIOD_DAYS)
            )
        ).all()
        
        applied_count = 0
        total_fees = Decimal('0.00')
        
        for invoice in overdue_invoices:
            # Calculate late fee
            late_fee = (invoice.total_amount * Decimal(str(settings.LATE_FEE_PERCENTAGE))) / 100
            
            # Update invoice
            invoice.late_fee = late_fee
            invoice.total_amount += late_fee
            
            # Add invoice line for late fee
            late_fee_line = InvoiceLine(
                invoice_id=invoice.id,
                description=f"Late Fee ({settings.LATE_FEE_PERCENTAGE}%)",
                quantity=Decimal('1.00'),
                unit_price=late_fee,
                line_total=late_fee,
                service_type='late_fee'
            )
            
            self.db.add(late_fee_line)
            applied_count += 1
            total_fees += late_fee
        
        self.db.commit()
        
        result = {
            "invoices_affected": applied_count,
            "total_late_fees": float(total_fees),
            "late_fee_percentage": settings.LATE_FEE_PERCENTAGE
        }
        
        logger.info(f"Late fee application completed: {result}")
        return result
    
    def suspend_overdue_customers(self, check_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Suspend customers with overdue invoices"""
        if not check_date:
            check_date = datetime.now()
        
        # Get customers with invoices overdue beyond grace period
        overdue_customers = self.db.query(Customer).join(Invoice).filter(
            and_(
                Invoice.status == InvoiceStatus.SENT,
                Invoice.due_date < check_date - timedelta(days=settings.GRACE_PERIOD_DAYS),
                Customer.status == 'active'
            )
        ).distinct().all()
        
        suspended_count = 0
        
        for customer in overdue_customers:
            # Change customer status
            customer.status = 'suspended'
            
            # Suspend all active subscriptions
            for subscription in customer.subscriptions:
                if subscription.status == 'active':
                    subscription.status = 'suspended'
            
            suspended_count += 1
        
        self.db.commit()
        
        result = {
            "customers_suspended": suspended_count,
            "grace_period_days": settings.GRACE_PERIOD_DAYS
        }
        
        logger.info(f"Customer suspension completed: {result}")
        return result
    
    def record_payment(self, invoice_id: int, amount: Decimal, 
                      payment_method: str, transaction_id: Optional[str] = None,
                      notes: Optional[str] = None) -> Payment:
        """Record a payment for an invoice"""
        invoice = self.db.query(Invoice).filter(Invoice.id == invoice_id).first()
        if not invoice:
            raise ValueError("Invoice not found")
        
        # Create payment record
        payment = Payment(
            invoice_id=invoice_id,
            amount=amount,
            payment_method=payment_method,
            status='completed',
            transaction_id=transaction_id,
            payment_date=datetime.now(),
            notes=notes
        )
        
        self.db.add(payment)
        
        # Update invoice status if fully paid
        total_payments = sum(p.amount for p in invoice.payments)
        if total_payments + amount >= invoice.total_amount:
            invoice.status = InvoiceStatus.PAID
        
        self.db.commit()
        
        logger.info(f"Recorded payment of {amount} for invoice {invoice.invoice_number}")
        return payment