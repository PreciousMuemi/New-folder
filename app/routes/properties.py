from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Property, Tenant

bp = Blueprint('properties', __name__, url_prefix='/api/properties')

@bp.route('/', methods=['GET'])
@jwt_required()
def get_properties():
    """Get all properties"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        properties = Property.query.paginate(page=page, per_page=limit)
        
        return jsonify({
            'data': [{
                'id': p.id,
                'name': p.name,
                'address': p.address,
                'manager_name': p.manager_name,
                'manager_phone': p.manager_phone,
                'manager_email': p.manager_email,
                'total_units': p.total_units,
                'active_tenants': len([t for t in p.tenants if t.is_active]),
                'created_at': p.created_at.isoformat()
            } for p in properties.items],
            'total': properties.total,
            'pages': properties.pages,
            'current_page': page
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/', methods=['POST'])
@jwt_required()
def create_property():
    """Create a new property"""
    try:
        data = request.get_json()
        
        if not data or not data.get('name') or not data.get('address'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        property = Property(
            name=data['name'],
            address=data['address'],
            manager_name=data.get('manager_name', ''),
            manager_phone=data.get('manager_phone', ''),
            manager_email=data.get('manager_email', ''),
            total_units=data.get('total_units', 0)
        )
        
        db.session.add(property)
        db.session.commit()
        
        return jsonify({
            'message': 'Property created successfully',
            'property_id': property.id
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:property_id>', methods=['GET'])
@jwt_required()
def get_property(property_id):
    """Get property details"""
    try:
        property = Property.query.get(property_id)
        
        if not property:
            return jsonify({'error': 'Property not found'}), 404
        
        active_tenants = [t for t in property.tenants if t.is_active]
        total_monthly_rent = sum(t.monthly_rent for t in active_tenants)
        
        return jsonify({
            'id': property.id,
            'name': property.name,
            'address': property.address,
            'manager_name': property.manager_name,
            'manager_phone': property.manager_phone,
            'manager_email': property.manager_email,
            'total_units': property.total_units,
            'active_tenants': len(active_tenants),
            'total_monthly_rent': total_monthly_rent,
            'created_at': property.created_at.isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:property_id>', methods=['PUT'])
@jwt_required()
def update_property(property_id):
    """Update property details"""
    try:
        property = Property.query.get(property_id)
        
        if not property:
            return jsonify({'error': 'Property not found'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            property.name = data['name']
        if 'address' in data:
            property.address = data['address']
        if 'manager_name' in data:
            property.manager_name = data['manager_name']
        if 'manager_phone' in data:
            property.manager_phone = data['manager_phone']
        if 'manager_email' in data:
            property.manager_email = data['manager_email']
        if 'total_units' in data:
            property.total_units = data['total_units']
        
        db.session.commit()
        
        return jsonify({'message': 'Property updated successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:property_id>/delete', methods=['DELETE'])
@jwt_required()
def delete_property(property_id):
    """Delete a property"""
    try:
        property = Property.query.get(property_id)
        
        if not property:
            return jsonify({'error': 'Property not found'}), 404
        
        db.session.delete(property)
        db.session.commit()
        
        return jsonify({'message': 'Property deleted successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
