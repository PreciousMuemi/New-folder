# M-Pesa Payment Gateway - Testing Guide

## Your Flask app is running on: http://127.0.0.1:5000

## Quick Test Steps

### 1. Health Check

```powershell
curl http://127.0.0.1:5000/api/health
```

Expected: `{"message":"M-Pesa Payment Gateway is running","status":"ok"}`

---

### 2. Register a Tenant

```powershell
curl -X POST http://127.0.0.1:5000/api/auth/register `
  -H "Content-Type: application/json" `
  -d '{
    "username": "tenant1",
    "email": "tenant1@test.com",
    "password": "test123",
    "phone_number": "254708374149",
    "full_name": "Test Tenant",
    "role": "tenant"
  }'
```

Expected: `{"message":"User registered successfully","user_id":1,"username":"tenant1"}`

---

### 3. Login

```powershell
curl -X POST http://127.0.0.1:5000/api/auth/login `
  -H "Content-Type: application/json" `
  -d '{
    "username": "tenant1",
    "password": "test123"
  }'
```

Expected: You'll get an `access_token`. **SAVE THIS TOKEN!**

Example response:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "tenant1",
    "email": "tenant1@test.com",
    "role": "tenant"
  }
}
```

---

### 4. Create a Property (Optional)

```powershell
$token = "YOUR_ACCESS_TOKEN_HERE"

curl -X POST http://127.0.0.1:5000/api/properties/ `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer $token" `
  -d '{
    "name": "Westlands Apartments",
    "address": "123 Main Street, Nairobi",
    "manager_name": "Jane Smith",
    "manager_phone": "254712345678",
    "manager_email": "manager@example.com",
    "total_units": 15
  }'
```

---

### 5. Initiate M-Pesa Payment (STK Push) 🚀

```powershell
$token = "YOUR_ACCESS_TOKEN_HERE"

curl -X POST http://127.0.0.1:5000/api/payments/initiate `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer $token" `
  -d '{
    "tenant_id": 1,
    "amount": 15000,
    "month": "2026-02",
    "phone_number": "254708374149"
  }'
```

**Sandbox Test Phone:** 254708374149  
**Test PIN:** 1234

**Expected Response:**

```json
{
  "success": true,
  "message": "STK push initiated",
  "payment_id": 1,
  "checkout_request_id": "ws_CO_26022026..."
}
```

📱 **You should receive an STK push prompt on the test phone!**

---

### 6. Check Payment History

```powershell
$token = "YOUR_ACCESS_TOKEN_HERE"

curl -X GET "http://127.0.0.1:5000/api/payments/tenant/1/history" `
  -H "Authorization: Bearer $token"
```

---

### 7. View Payment Details

```powershell
$token = "YOUR_ACCESS_TOKEN_HERE"

curl -X GET http://127.0.0.1:5000/api/payments/1 `
  -H "Authorization: Bearer $token"
```

---

## Testing with Postman

Import these as a Postman collection:

1. **Health Check**: GET `http://127.0.0.1:5000/api/health`
2. **Register**: POST `http://127.0.0.1:5000/api/auth/register`
3. **Login**: POST `http://127.0.0.1:5000/api/auth/login`
4. **Initiate Payment**: POST `http://127.0.0.1:5000/api/payments/initiate`

---

## Important Notes

### ⚠️ Callback URL Issue

Your current callback URL is `http://localhost:5000` which **M-Pesa cannot reach**.

**For full testing (receiving payment confirmations):**

1. Install ngrok: https://ngrok.com/download
2. Run: `ngrok http 5000`
3. Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
4. Update `.env`:
   ```env
   CALLBACK_URL=https://abc123.ngrok.io
   ```
5. Restart Flask: `python run.py`

Now M-Pesa can send callbacks to: `https://abc123.ngrok.io/api/payments/callback`

---

## Troubleshooting

### Error: "Failed to get access token"

- Check your Daraja credentials in `.env`
- Verify you're using sandbox URL: `https://sandbox.safaricom.co.ke`

### Error: "Tenant not found"

- Make sure you registered a user first
- The first registered tenant has `tenant_id = 1`

### STK push not received

- Verify phone number format: `254708374149` (sandbox test)
- Check Daraja API is responding (not down)
- For sandbox, use test credentials only

### "Invalid token" errors

- Token expires after 24 hours
- Login again to get a new token

---

## Admin Endpoints

### Verify Payment (Admin only)

First, register an admin user with `"role": "admin"`, then:

```powershell
$token = "ADMIN_ACCESS_TOKEN"

curl -X POST http://127.0.0.1:5000/api/admin/verify-payment/1 `
  -H "Authorization: Bearer $token"
```

### Get Payment Summary

```powershell
curl -X GET http://127.0.0.1:5000/api/admin/payment-summary `
  -H "Authorization: Bearer $token"
```

### Get Unverified Payments

```powershell
curl -X GET http://127.0.0.1:5000/api/admin/unverified-payments `
  -H "Authorization: Bearer $token"
```

---

## Next Steps

1. ✅ Test basic endpoints (health, register, login)
2. ✅ Test STK push initiation
3. 🔲 Set up ngrok for callback testing
4. 🔲 Test full payment flow with callbacks
5. 🔲 Build a frontend dashboard
6. 🔲 Deploy to production

---

**Happy Testing! 🚀**
