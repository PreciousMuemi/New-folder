from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Payment, Tenant, PaymentNotification
from app.services.daraja import DarajaService
from app.services.payment import PaymentService
from datetime import datetime

bp = Blueprint('payments', __name__, url_prefix='/api/payments')

daraja = DarajaService()

@bp.route('/initiate', methods=['POST'])
@jwt_required()
def initiate_payment():
    """Initiate M-Pesa STK push payment"""
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        if not data or not data.get('tenant_id') or not data.get('amount') or not data.get('month'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        tenant = Tenant.query.get(data['tenant_id'])
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        # Format phone number (ensure it starts with 254)
        phone_number = data.get('phone_number') or tenant.phone_number
        if not phone_number.startswith('254'):
            if phone_number.startswith('0'):
                phone_number = '254' + phone_number[1:]
            else:
                phone_number = '254' + phone_number
        
        # Create payment record
        payment = PaymentService.create_payment(
            tenant_id=data['tenant_id'],
            amount=data['amount'],
            month=data['month'],
            phone_number=phone_number
        )
        
        # Initiate STK push
        stk_response = daraja.initiate_stk_push(
            phone_number=phone_number,
            amount=data['amount'],
            account_reference=f"TENANT-{data['tenant_id']}",
            transaction_desc=f"Rent Payment - {data['month']}"
        )
        
        if stk_response['success']:
            # Update payment with checkout request ID
            payment.checkout_request_id = stk_response['checkout_request_id']
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'STK push initiated',
                'payment_id': payment.id,
                'checkout_request_id': stk_response['checkout_request_id']
            }), 200
        else:
            payment.status = 'failed'
            payment.error_message = stk_response.get('message', 'STK push failed')
            db.session.commit()
            
            return jsonify({
                'success': False,
                'error': stk_response.get('message', 'Failed to initiate payment')
            }), 400
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/callback', methods=['POST'])
def payment_callback():
    """Handle M-Pesa payment callback"""
    try:
        data = request.get_json()
        
        # Log callback for debugging
        print(f"Payment callback received: {data}")
        
        body = data.get('Body', {})
        stk_callback = body.get('stkCallback', {})
        
        checkout_request_id = stk_callback.get('CheckoutRequestID')
        result_code = stk_callback.get('ResultCode')
        callback_metadata = stk_callback.get('CallbackMetadata', {})
        
        # Find payment by checkout request ID
        payment = PaymentService.get_payment_by_checkout_id(checkout_request_id)
        
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        # Process callback
        if result_code == 0:  # Success
            # Extract M-Pesa receipt from callback metadata
            metadata_items = callback_metadata.get('Item', [])
            mpesa_receipt = None
            amount = None
            
            for item in metadata_items:
                if item.get('Name') == 'MpesaReceiptNumber':
                    mpesa_receipt = item.get('Value')
                elif item.get('Name') == 'Amount':
                    amount = item.get('Value')
            
            # Update payment status
            PaymentService.update_payment_status(
                payment_id=payment.id,
                status='completed',
                mpesa_receipt=mpesa_receipt,
                mpesa_transaction_id=mpesa_receipt
            )
        else:
            # Payment failed
            error_message = stk_callback.get('ResultDesc', 'Payment failed')
            payment.status = 'failed'
            payment.error_message = error_message
            db.session.commit()
        
        return jsonify({'ResultCode': 0}), 200
    
    except Exception as e:
        print(f"Error processing callback: {str(e)}")
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:payment_id>', methods=['GET'])
@jwt_required()
def get_payment(payment_id):
    """Get payment details"""
    try:
        payment = Payment.query.get(payment_id)
        
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        return jsonify({
            'id': payment.id,
            'tenant_id': payment.tenant_id,
            'amount': payment.amount,
            'month': payment.month,
            'status': payment.status,
            'mpesa_receipt': payment.mpesa_receipt_number,
            'verified_by_admin': payment.verified_by_admin,
            'created_at': payment.created_at.isoformat(),
            'completed_at': payment.completed_at.isoformat() if payment.completed_at else None
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/tenant/<int:tenant_id>/history', methods=['GET'])
@jwt_required()
def get_tenant_payment_history(tenant_id):
    """Get payment history for a tenant"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        payments = Payment.query.filter_by(tenant_id=tenant_id).order_by(
            Payment.created_at.desc()
        ).paginate(page=page, per_page=limit)
        
        return jsonify({
            'data': [{
                'id': p.id,
                'amount': p.amount,
                'month': p.month,
                'status': p.status,
                'mpesa_receipt': p.mpesa_receipt_number,
                'verified_by_admin': p.verified_by_admin,
                'created_at': p.created_at.isoformat()
            } for p in payments.items],
            'total': payments.total,
            'pages': payments.pages,
            'current_page': page
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/pending', methods=['GET'])
@jwt_required()
def get_all_pending_payments():
    """Get all pending payments (admin)"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        pending_payments = Payment.query.filter_by(status='pending').paginate(
            page=page, per_page=limit
        )
        
        return jsonify({
            'data': [{
                'id': p.id,
                'tenant_id': p.tenant_id,
                'tenant_name': p.tenant.full_name,
                'amount': p.amount,
                'month': p.month,
                'created_at': p.created_at.isoformat()
            } for p in pending_payments.items],
            'total': pending_payments.total,
            'pages': pending_payments.pages,
            'current_page': page
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/completed', methods=['GET'])
@jwt_required()
def get_all_completed_payments():
    """Get all completed payments (admin)"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        completed_payments = Payment.query.filter_by(status='completed').paginate(
            page=page, per_page=limit
        )
        
        return jsonify({
            'data': [{
                'id': p.id,
                'tenant_id': p.tenant_id,
                'tenant_name': p.tenant.full_name,
                'amount': p.amount,
                'month': p.month,
                'mpesa_receipt': p.mpesa_receipt_number,
                'completed_at': p.completed_at.isoformat() if p.completed_at else None
            } for p in completed_payments.items],
            'total': completed_payments.total,
            'pages': completed_payments.pages,
            'current_page': page
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
