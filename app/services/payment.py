from app import db
from app.models import Payment, PaymentNotification, Tenant
from datetime import datetime

class PaymentService:
    """Service for handling payment logic"""
    
    @staticmethod
    def create_payment(tenant_id, amount, month, phone_number):
        """Create a new payment record"""
        try:
            payment = Payment(
                tenant_id=tenant_id,
                amount=amount,
                phone_number=phone_number,
                month=month,
                status='pending'
            )
            db.session.add(payment)
            db.session.commit()
            
            # Create notification
            PaymentService.create_notification(
                payment_id=payment.id,
                tenant_id=tenant_id,
                notification_type='payment_initiated',
                message=f"Payment of {amount} initiated for {month}"
            )
            
            return payment
        except Exception as e:
            db.session.rollback()
            raise e
    
    @staticmethod
    def update_payment_status(payment_id, status, mpesa_receipt=None, mpesa_transaction_id=None):
        """Update payment status"""
        try:
            payment = Payment.query.get(payment_id)
            if not payment:
                return False
            
            payment.status = status
            if mpesa_receipt:
                payment.mpesa_receipt_number = mpesa_receipt
            if mpesa_transaction_id:
                payment.mpesa_transaction_id = mpesa_transaction_id
            
            if status == 'completed':
                payment.completed_at = datetime.utcnow()
                # Create completion notification
                PaymentService.create_notification(
                    payment_id=payment_id,
                    tenant_id=payment.tenant_id,
                    notification_type='payment_completed',
                    message=f"Payment of {payment.amount} completed successfully. Receipt: {mpesa_receipt}"
                )
            elif status == 'failed':
                PaymentService.create_notification(
                    payment_id=payment_id,
                    tenant_id=payment.tenant_id,
                    notification_type='payment_failed',
                    message=f"Payment of {payment.amount} failed. Please try again."
                )
            
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            raise e
    
    @staticmethod
    def create_notification(payment_id, tenant_id, notification_type, message):
        """Create a payment notification"""
        try:
            notification = PaymentNotification(
                payment_id=payment_id,
                tenant_id=tenant_id,
                notification_type=notification_type,
                message=message
            )
            db.session.add(notification)
            db.session.commit()
            return notification
        except Exception as e:
            db.session.rollback()
            raise e
    
    @staticmethod
    def get_tenant_payment_history(tenant_id, limit=50, offset=0):
        """Get payment history for a tenant"""
        return Payment.query.filter_by(tenant_id=tenant_id).order_by(
            Payment.created_at.desc()
        ).limit(limit).offset(offset).all()
    
    @staticmethod
    def get_tenant_pending_payments(tenant_id):
        """Get pending payments for a tenant"""
        return Payment.query.filter_by(
            tenant_id=tenant_id,
            status='pending'
        ).all()
    
    @staticmethod
    def get_payment_by_checkout_id(checkout_request_id):
        """Get payment by checkout request ID"""
        return Payment.query.filter_by(checkout_request_id=checkout_request_id).first()
    
    @staticmethod
    def verify_payment(payment_id, verified_by_user_id):
        """Admin verifies a payment"""
        try:
            payment = Payment.query.get(payment_id)
            if not payment:
                return False
            
            payment.verified_by_admin = True
            payment.verified_at = datetime.utcnow()
            payment.verified_by_user_id = verified_by_user_id
            
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            raise e
