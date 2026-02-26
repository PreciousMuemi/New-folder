from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Tenant, Property
from sqlalchemy import func

bp = Blueprint('tenants', __name__, url_prefix='/api/tenants')

@bp.route('/', methods=['GET'])
@jwt_required()
def get_tenants():
    """Get all tenants (admin only)"""
    try:
        user_id = int(get_jwt_identity())
        # Should verify user is admin
        
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        tenants = Tenant.query.paginate(page=page, per_page=limit)
        
        return jsonify({
            'data': [{
                'id': t.id,
                'full_name': t.full_name,
                'phone_number': t.phone_number,
                'unit_number': t.unit_number,
                'monthly_rent': t.monthly_rent,
                'property': t.property.name if t.property else None,
                'is_active': t.is_active,
                'move_in_date': t.move_in_date.isoformat() if t.move_in_date else None
            } for t in tenants.items],
            'total': tenants.total,
            'pages': tenants.pages,
            'current_page': page
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:tenant_id>', methods=['GET'])
@jwt_required()
def get_tenant(tenant_id):
    """Get tenant details"""
    try:
        tenant = Tenant.query.get(tenant_id)
        
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        return jsonify({
            'id': tenant.id,
            'full_name': tenant.full_name,
            'phone_number': tenant.phone_number,
            'id_number': tenant.id_number,
            'unit_number': tenant.unit_number,
            'monthly_rent': tenant.monthly_rent,
            'property': tenant.property.name if tenant.property else None,
            'is_active': tenant.is_active,
            'move_in_date': tenant.move_in_date.isoformat() if tenant.move_in_date else None,
            'created_at': tenant.created_at.isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:tenant_id>', methods=['PUT'])
@jwt_required()
def update_tenant(tenant_id):
    """Update tenant details"""
    try:
        tenant = Tenant.query.get(tenant_id)
        
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'full_name' in data:
            tenant.full_name = data['full_name']
        if 'phone_number' in data:
            tenant.phone_number = data['phone_number']
        if 'id_number' in data:
            tenant.id_number = data['id_number']
        if 'unit_number' in data:
            tenant.unit_number = data['unit_number']
        if 'monthly_rent' in data:
            tenant.monthly_rent = data['monthly_rent']
        if 'property_id' in data:
            tenant.property_id = data['property_id']
        
        db.session.commit()
        
        return jsonify({'message': 'Tenant updated successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:tenant_id>/deactivate', methods=['POST'])
@jwt_required()
def deactivate_tenant(tenant_id):
    """Deactivate a tenant"""
    try:
        tenant = Tenant.query.get(tenant_id)
        
        if not tenant:
            return jsonify({'error': 'Tenant not found'}), 404
        
        tenant.is_active = False
        db.session.commit()
        
        return jsonify({'message': 'Tenant deactivated successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/property/<int:property_id>', methods=['GET'])
@jwt_required()
def get_property_tenants(property_id):
    """Get all tenants in a property"""
    try:
        property = Property.query.get(property_id)
        
        if not property:
            return jsonify({'error': 'Property not found'}), 404
        
        tenants = Tenant.query.filter_by(property_id=property_id).all()
        
        return jsonify({
            'property': property.name,
            'total_tenants': len(tenants),
            'data': [{
                'id': t.id,
                'full_name': t.full_name,
                'phone_number': t.phone_number,
                'unit_number': t.unit_number,
                'monthly_rent': t.monthly_rent,
                'is_active': t.is_active
            } for t in tenants]
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
