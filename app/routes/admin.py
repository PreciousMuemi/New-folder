from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Payment, User, PaymentNotification, Tenant
from app.services.payment import PaymentService
from datetime import datetime

bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@bp.route('/verify-payment/<int:payment_id>', methods=['POST'])
@jwt_required()
def verify_payment(payment_id):
    """Admin verifies a completed payment"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        # Check if user is admin
        if user.role != 'admin':
            return jsonify({'error': 'Only admins can verify payments'}), 403
        
        # Verify payment
        success = PaymentService.verify_payment(payment_id, user_id)
        
        if success:
            payment = Payment.query.get(payment_id)
            return jsonify({
                'message': 'Payment verified successfully',
                'payment': {
                    'id': payment.id,
                    'verified_by_admin': payment.verified_by_admin,
                    'verified_at': payment.verified_at.isoformat()
                }
            }), 200
        else:
            return jsonify({'error': 'Payment not found'}), 404
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/payment-summary', methods=['GET'])
@jwt_required()
def get_payment_summary():
    """Get payment summary statistics"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if user.role != 'admin':
            return jsonify({'error': 'Only admins can access this'}), 403
        
        # Get statistics
        total_completed = db.session.query(db.func.count(Payment.id)).filter_by(status='completed').scalar()
        total_pending = db.session.query(db.func.count(Payment.id)).filter_by(status='pending').scalar()
        total_failed = db.session.query(db.func.count(Payment.id)).filter_by(status='failed').scalar()
        
        total_revenue = db.session.query(db.func.sum(Payment.amount)).filter_by(status='completed').scalar() or 0
        pending_amount = db.session.query(db.func.sum(Payment.amount)).filter_by(status='pending').scalar() or 0
        
        return jsonify({
            'total_completed_payments': total_completed,
            'total_pending_payments': total_pending,
            'total_failed_payments': total_failed,
            'total_revenue': total_revenue,
            'pending_amount': pending_amount
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/unverified-payments', methods=['GET'])
@jwt_required()
def get_unverified_payments():
    """Get all unverified payments"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if user.role != 'admin':
            return jsonify({'error': 'Only admins can access this'}), 403
        
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        unverified = Payment.query.filter_by(
            status='completed',
            verified_by_admin=False
        ).paginate(page=page, per_page=limit)
        
        return jsonify({
            'data': [{
                'id': p.id,
                'tenant_id': p.tenant_id,
                'tenant_name': p.tenant.full_name,
                'amount': p.amount,
                'month': p.month,
                'mpesa_receipt': p.mpesa_receipt_number,
                'completed_at': p.completed_at.isoformat() if p.completed_at else None
            } for p in unverified.items],
            'total': unverified.total,
            'pages': unverified.pages,
            'current_page': page
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/notifications', methods=['GET'])
@jwt_required()
def get_notifications():
    """Get payment notifications"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        notification_type = request.args.get('type')
        
        query = PaymentNotification.query.order_by(PaymentNotification.created_at.desc())
        
        if notification_type:
            query = query.filter_by(notification_type=notification_type)
        
        notifications = query.paginate(page=page, per_page=limit)
        
        return jsonify({
            'data': [{
                'id': n.id,
                'payment_id': n.payment_id,
                'tenant_id': n.tenant_id,
                'type': n.notification_type,
                'message': n.message,
                'is_sent': n.is_sent,
                'created_at': n.created_at.isoformat()
            } for n in notifications.items],
            'total': notifications.total,
            'pages': notifications.pages,
            'current_page': page
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/bulk-verify-payments', methods=['POST'])
@jwt_required()
def bulk_verify_payments():
    """Bulk verify multiple payments"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if user.role != 'admin':
            return jsonify({'error': 'Only admins can verify payments'}), 403
        
        data = request.get_json()
        payment_ids = data.get('payment_ids', [])
        
        if not payment_ids:
            return jsonify({'error': 'No payment IDs provided'}), 400
        
        verified_count = 0
        for payment_id in payment_ids:
            success = PaymentService.verify_payment(payment_id, user_id)
            if success:
                verified_count += 1
        
        return jsonify({
            'message': f'{verified_count} payments verified successfully',
            'verified_count': verified_count,
            'total_requested': len(payment_ids)
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
