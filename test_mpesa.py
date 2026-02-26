"""
Test M-Pesa Payment Gateway - Quick Tests
Run: python test_mpesa.py
"""
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_health():
    """Test health check"""
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"✓ Health Check: {response.json()}")
    return response.status_code == 200

def register_user(username, email, password, phone, full_name):
    """Register a new user"""
    data = {
        "username": username,
        "email": email,
        "password": password,
        "phone_number": phone,
        "full_name": full_name,
        "role": "tenant"
    }
    response = requests.post(f"{BASE_URL}/api/auth/register", json=data)
    if response.status_code == 201:
        print(f"✓ User registered: {response.json()}")
        return response.json()
    else:
        print(f"✗ Registration failed: {response.json()}")
        return None

def login_user(username, password):
    """Login user"""
    data = {"username": username, "password": password}
    response = requests.post(f"{BASE_URL}/api/auth/login", json=data)
    if response.status_code == 200:
        token = response.json()['access_token']
        print(f"✓ Login successful, token: {token[:20]}...")
        return token
    else:
        print(f"✗ Login failed: {response.json()}")
        return None

def create_property(token):
    """Create a property"""
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "name": "Westlands Apartments",
        "address": "123 Main Street, Nairobi",
        "manager_name": "Jane Smith",
        "manager_phone": "254712345678",
        "manager_email": "manager@example.com",
        "total_units": 15
    }
    response = requests.post(f"{BASE_URL}/api/properties/", json=data, headers=headers)
    if response.status_code == 201:
        property_id = response.json()['property_id']
        print(f"✓ Property created: ID {property_id}")
        return property_id
    else:
        print(f"✗ Property creation failed: {response.json()}")
        return None

def initiate_payment(token, tenant_id, amount, month, phone):
    """Initiate M-Pesa payment"""
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "tenant_id": tenant_id,
        "amount": amount,
        "month": month,
        "phone_number": phone
    }
    response = requests.post(f"{BASE_URL}/api/payments/initiate", json=data, headers=headers)
    print(f"\n{'='*50}")
    print(f"M-PESA STK PUSH TEST")
    print(f"{'='*50}")
    if response.status_code == 200:
        result = response.json()
        print(f"✓ STK Push initiated successfully!")
        print(f"  Payment ID: {result.get('payment_id')}")
        print(f"  Checkout Request ID: {result.get('checkout_request_id')}")
        print(f"\n  📱 CHECK YOUR PHONE: {phone}")
        print(f"  Enter M-Pesa PIN on your phone to complete payment")
        print(f"  Test Phone: 254708374149")
        print(f"  Test PIN: 1234")
        return result
    else:
        print(f"✗ Payment initiation failed:")
        print(f"  {response.json()}")
        return None

def get_payment_history(token, tenant_id):
    """Get payment history"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/payments/tenant/{tenant_id}/history", headers=headers)
    if response.status_code == 200:
        payments = response.json()['data']
        print(f"\n✓ Payment History ({len(payments)} payments):")
        for p in payments:
            print(f"  - {p['month']}: KES {p['amount']} [{p['status']}]")
        return payments
    else:
        print(f"✗ Failed to get payment history: {response.json()}")
        return None

def main():
    print("="*60)
    print("M-PESA PAYMENT GATEWAY - SANDBOX TEST")
    print("="*60)
    
    # Test health
    print("\n1. Testing health endpoint...")
    if not test_health():
        print("✗ Server not running!")
        return
    
    # Register user
    print("\n2. Registering tenant...")
    username = "tenant_test"
    email = "tenant@test.com"
    password = "test123"
    phone = "254708374149"  # Sandbox test phone
    
    user = register_user(username, email, password, phone, "Test Tenant")
    if not user:
        # Try login if already exists
        print("   User may already exist, trying login...")
    
    # Login
    print("\n3. Logging in...")
    token = login_user(username, password)
    if not token:
        print("✗ Cannot proceed without authentication")
        return
    
    # Create property
    print("\n4. Creating property...")
    property_id = create_property(token)
    
    # Initiate payment (tenant_id is same as user_id for first tenant)
    print("\n5. Initiating M-Pesa payment...")
    payment = initiate_payment(
        token=token,
        tenant_id=1,  # First tenant
        amount=15000,
        month="2026-02",
        phone=phone
    )
    
    if payment:
        print("\n6. Checking payment history...")
        get_payment_history(token, 1)
    
    print("\n" + "="*60)
    print("TEST COMPLETE!")
    print("="*60)
    print("\nNOTE: Callbacks won't work on localhost.")
    print("To receive payment confirmations, use ngrok:")
    print("  1. Install: https://ngrok.com/download")
    print("  2. Run: ngrok http 5000")
    print("  3. Update CALLBACK_URL in .env with ngrok URL")

if __name__ == "__main__":
    main()
