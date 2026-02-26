import requests
import base64
from datetime import datetime
import os
from app import db

class DarajaService:
    """Service for interacting with M-Pesa Daraja API"""
    
    def __init__(self):
        self.base_url = os.getenv('DARAJA_BASE_URL')
        self.consumer_key = os.getenv('DARAJA_CONSUMER_KEY')
        self.consumer_secret = os.getenv('DARAJA_CONSUMER_SECRET')
        self.business_shortcode = os.getenv('DARAJA_BUSINESS_SHORTCODE')
        self.passkey = os.getenv('DARAJA_PAYBILL_PASSKEY')
    
    def get_access_token(self):
        """Get access token from M-Pesa Daraja API"""
        try:
            url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
            auth = (self.consumer_key, self.consumer_secret)
            response = requests.get(url, auth=auth, timeout=10)
            
            if response.status_code == 200:
                return response.json()['access_token']
            else:
                print(f"Error getting access token: {response.text}")
                return None
        except Exception as e:
            print(f"Exception in get_access_token: {str(e)}")
            return None
    
    def initiate_stk_push(self, phone_number, amount, account_reference, transaction_desc):
        """
        Initiate STK push for M-Pesa payment
        
        Args:
            phone_number: Customer's phone number (format: 254712345678)
            amount: Amount to charge
            account_reference: Account reference (e.g., tenant ID or unit number)
            transaction_desc: Transaction description
        
        Returns:
            Response with CheckoutRequestID or error
        """
        try:
            access_token = self.get_access_token()
            if not access_token:
                return {'success': False, 'message': 'Failed to get access token'}
            
            # Generate timestamp and password
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            password = base64.b64encode(
                f"{self.business_shortcode}{self.passkey}{timestamp}".encode()
            ).decode()
            
            url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {access_token}'
            }
            
            payload = {
                'BusinessShortCode': self.business_shortcode,
                'Password': password,
                'Timestamp': timestamp,
                'TransactionType': 'CustomerPayBillOnline',
                'Amount': int(amount),
                'PartyA': phone_number,
                'PartyB': self.business_shortcode,
                'PhoneNumber': phone_number,
                'CallBackURL': f"{os.getenv('CALLBACK_URL', 'http://localhost:5000')}/api/payments/callback",
                'AccountReference': account_reference,
                'TransactionDesc': transaction_desc
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('ResponseCode') == '0':
                    return {
                        'success': True,
                        'checkout_request_id': result.get('CheckoutRequestID'),
                        'response_code': result.get('ResponseCode'),
                        'response_description': result.get('ResponseDescription')
                    }
            
            return {
                'success': False,
                'message': response.json().get('errorMessage', 'STK push failed'),
                'response': response.json()
            }
        
        except Exception as e:
            return {'success': False, 'message': f'Exception: {str(e)}'}
    
    def query_transaction_status(self, checkout_request_id):
        """Query transaction status"""
        try:
            access_token = self.get_access_token()
            if not access_token:
                return {'success': False, 'message': 'Failed to get access token'}
            
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            password = base64.b64encode(
                f"{self.business_shortcode}{self.passkey}{timestamp}".encode()
            ).decode()
            
            url = f"{self.base_url}/mpesa/stkpushquery/v1/query"
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {access_token}'
            }
            
            payload = {
                'BusinessShortCode': self.business_shortcode,
                'Password': password,
                'Timestamp': timestamp,
                'CheckoutRequestID': checkout_request_id
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return {
                    'success': True,
                    'response': response.json()
                }
            
            return {'success': False, 'message': 'Query failed', 'response': response.json()}
        
        except Exception as e:
            return {'success': False, 'message': f'Exception: {str(e)}'}
