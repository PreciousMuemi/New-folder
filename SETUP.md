# Quick Setup Guide for M-Pesa Payment Gateway

## 1. Environment Setup

### Windows (PowerShell)
```powershell
# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Copy environment file
Copy-Item .env.example .env
```

### Linux/Mac
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## 2. Configure Daraja Credentials

Edit `.env` file with your M-Pesa Daraja credentials:

```env
DARAJA_CONSUMER_KEY=paste_your_consumer_key
DARAJA_CONSUMER_SECRET=paste_your_consumer_secret
DARAJA_BUSINESS_SHORTCODE=your_paybill_number
DARAJA_PAYBILL_PASSKEY=your_passkey
```

Get these from: https://developer.safaricom.co.ke/

## 3. Database Setup

### For SQLite (Development - Default)
Database will auto-create at `mpesa_payments.db`

### For PostgreSQL (Production)

```bash
# Install PostgreSQL
# Then update .env:
DATABASE_URL=postgresql://user:password@localhost:5432/mpesa_payments
```

## 4. Run Application

```bash
python run.py
```

API will be available at `http://localhost:5000`

## 5. Test API

### Health Check
```bash
curl http://localhost:5000/api/health
```

### Register User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "tenant1",
    "email": "tenant1@example.com",
    "password": "password123",
    "phone_number": "254712345678",
    "full_name": "John Doe",
    "role": "tenant"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "tenant1",
    "password": "password123"
  }'
```

Response will include `access_token` - save this for authenticated requests.

### Create Property
```bash
curl -X POST http://localhost:5000/api/properties/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Westlands Apartments",
    "address": "123 Main Street, Nairobi",
    "manager_name": "Jane Smith",
    "manager_phone": "254712345678",
    "manager_email": "jane@example.com",
    "total_units": 15
  }'
```

### Create Tenant
First, update tenant profile in database or via tenant endpoint.

### Initiate Payment
```bash
curl -X POST http://localhost:5000/api/payments/initiate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "tenant_id": 1,
    "amount": 15000,
    "month": "2024-02",
    "phone_number": "254712345678"
  }'
```

## 6. Important Notes

### Webhook Configuration
Set your callback URL in Daraja dashboard:
- Production: `https://your-domain.com/api/payments/callback`
- Development: Use ngrok for tunneling: `https://your-ngrok-url.ngrok.io/api/payments/callback`

### Phone Number Format
- Ensure phone numbers start with `254` (Kenya country code)
- Examples: `254712345678`, `0712345678` (auto-converts)

### Payment Status Flow
1. `pending` - STK push initiated, waiting for customer response
2. `completed` - M-Pesa payment successful
3. `failed` - Payment failed or customer cancelled
4. Admin must `verify` completed payments

## 7. Troubleshooting

### "Connection refused" Error
- Ensure Flask is running: `python run.py`
- Check port 5000 is not in use

### M-Pesa Callback Not Received
- Verify callback URL in `.env`: `CALLBACK_URL`
- Use ngrok for local development
- Check Daraja sandbox vs production environment

### Database Error
- Delete `mpesa_payments.db` and restart
- Or run migration: `python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"`

## 8. Production Deployment

Before deploying to production:

1. Change `.env` values to production M-Pesa credentials
2. Use PostgreSQL instead of SQLite
3. Set `FLASK_ENV=production`
4. Use a WSGI server (gunicorn):
   ```bash
   pip install gunicorn
   gunicorn -w 4 run:app
   ```
5. Use HTTPS/SSL certificate
6. Set strong `SECRET_KEY` and `JWT_SECRET_KEY`
7. Configure proper CORS settings
8. Enable CSRF protection
9. Set up monitoring and logging

## Next Steps

1. ✅ Set up environment
2. ✅ Add M-Pesa credentials
3. ✅ Run application
4. ✅ Test endpoints
5. Test STK push with actual M-Pesa sandbox account
6. Add more features (email notifications, SMS, etc.)
7. Deploy to production

Enjoy building your payment gateway! 🚀
