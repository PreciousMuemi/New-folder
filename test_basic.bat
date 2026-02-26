@echo off
echo ======================================
echo Testing M-Pesa Payment Gateway
echo ======================================
echo.

echo 1. Testing Health Check...
curl -s http://127.0.0.1:5000/api/health
echo.
echo.

echo 2. Registering Test Tenant...
curl -X POST http://127.0.0.1:5000/api/auth/register ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"tenant1\",\"email\":\"tenant1@test.com\",\"password\":\"test123\",\"phone_number\":\"254708374149\",\"full_name\":\"Test Tenant\"}"
echo.
echo.

echo 3. Logging in...
curl -X POST http://127.0.0.1:5000/api/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"tenant1\",\"password\":\"test123\"}" > token.txt
type token.txt
echo.
echo.

echo ======================================
echo Test complete!
echo ======================================
echo.
echo Next: Copy the access_token from above and use it for payments
echo Example: See TESTING.md for payment request
pause
