#!/usr/bin/env python
import os
from app import create_app, db
from app.models import User, Tenant, Property, Payment, PaymentNotification

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Tenant': Tenant,
        'Property': Property,
        'Payment': Payment,
        'PaymentNotification': PaymentNotification
    }

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return {'status': 'ok', 'message': 'M-Pesa Payment Gateway is running'}, 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
