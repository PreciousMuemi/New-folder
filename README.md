# M-Pesa Payment Gateway API

A complete backend API for handling tenant rent payments via M-Pesa Daraja paybill integration.

## Features

- **User Authentication**: Secure JWT-based authentication
- **Tenant Management**: Register and manage tenants
- **Property Management**: Manage rental properties
- **M-Pesa Integration**: Daraja STK push for paybill payments
- **Payment Tracking**: Track payment history and status
- **Admin Dashboard**: Verify payments, view statistics, manage notifications
- **Payment Notifications**: Real-time payment status updates
- **Webhook Support**: Handle M-Pesa payment callbacks

## Tech Stack

- **Framework**: Flask
- **Database**: SQLAlchemy ORM (supports PostgreSQL, SQLite, MySQL)
- **Authentication**: Flask-JWT-Extended
- **API**: RESTful endpoints with JSON
- **M-Pesa**: Daraja API integration

## Installation

### Prerequisites

- Python 3.8+
- Virtual environment (venv, conda, pipenv, or poetry)

### Setup

1. Clone or navigate to the project directory:

```bash
cd mpesa_payment
```

2. Create and activate virtual environment:

```bash
# Using venv
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Or using conda
conda create -n mpesa python=3.10
conda activate mpesa
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create environment file:

```bash
cp .env.example .env
```

5. Update `.env` with your M-Pesa Daraja credentials:

```env
DARAJA_CONSUMER_KEY=your_consumer_key
DARAJA_CONSUMER_SECRET=your_consumer_secret
DARAJA_BUSINESS_SHORTCODE=your_shortcode
DARAJA_PAYBILL_PASSKEY=your_passkey
DATABASE_URL=postgresql://user:password@localhost:5432/mpesa_payments
```

6. Initialize the database:

```bash
python
>>> from app import create_app, db
>>> app = create_app()
>>> with app.app_context():
>>>     db.create_all()
>>> exit()
```

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user
- `POST /api/auth/change-password` - Change password

### Tenants

- `GET /api/tenants/` - Get all tenants (paginated)
- `GET /api/tenants/<id>` - Get tenant details
- `PUT /api/tenants/<id>` - Update tenant
- `POST /api/tenants/<id>/deactivate` - Deactivate tenant
- `GET /api/tenants/property/<property_id>` - Get property tenants

### Properties

- `GET /api/properties/` - Get all properties
- `POST /api/properties/` - Create property
- `GET /api/properties/<id>` - Get property details
- `PUT /api/properties/<id>` - Update property
- `DELETE /api/properties/<id>` - Delete property

### Payments

- `POST /api/payments/initiate` - Initiate M-Pesa STK push
- `POST /api/payments/callback` - M-Pesa payment callback webhook
- `GET /api/payments/<id>` - Get payment details
- `GET /api/payments/tenant/<tenant_id>/history` - Get tenant payment history
- `GET /api/payments/pending` - Get pending payments
- `GET /api/payments/completed` - Get completed payments

### Admin

- `POST /api/admin/verify-payment/<payment_id>` - Verify payment
- `GET /api/admin/payment-summary` - Payment statistics
- `GET /api/admin/unverified-payments` - Get unverified payments
- `GET /api/admin/notifications` - Get payment notifications
- `POST /api/admin/bulk-verify-payments` - Bulk verify payments

## Running the Application

```bash
python run.py
```

The API will start on `http://localhost:5000`

## Health Check

```bash
curl http://localhost:5000/api/health
```

## Database

### Initial Setup for PostgreSQL

```bash
# Create database
createdb mpesa_payments

# Connect and create tables (automatically done by Flask)
```

### Using SQLite (Development)

SQLite database will be created automatically at `mpesa_payments.db`

## M-Pesa Daraja Setup

1. Register at [Daraja](https://developer.safaricom.co.ke/)
2. Create an app to get Consumer Key and Consumer Secret
3. Get your Paybill Business Number and Passkey
4. Update `.env` with these credentials

## Payment Flow

1. **Initiate Payment**: POST `/api/payments/initiate`
   - Creates payment record
   - Triggers STK push to customer's phone
2. **Customer Confirms**: Customer enters M-Pesa PIN on their phone

3. **M-Pesa Processes**: M-Pesa processes the payment

4. **Callback Webhook**: M-Pesa sends callback to `/api/payments/callback`
   - Updates payment status
   - Creates notifications

5. **Admin Verification**: Admin reviews and verifies completed payments

## Project Structure

```
app/
├── __init__.py          # Flask app factory
├── models/
│   └── __init__.py      # Database models
├── routes/
│   ├── auth.py          # Authentication endpoints
│   ├── tenants.py       # Tenant management
│   ├── properties.py    # Property management
│   ├── payments.py      # Payment endpoints
│   └── admin.py         # Admin endpoints
└── services/
    ├── daraja.py        # M-Pesa Daraja API service
    └── payment.py       # Payment logic service

run.py                  # Application entry point
requirements.txt        # Python dependencies
.env.example           # Environment variables template
```

## Error Handling

All endpoints return JSON responses with appropriate HTTP status codes:

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `409` - Conflict
- `500` - Server Error

## Security Notes

- All endpoints require JWT authentication (except `/auth/register` and `/auth/login`)
- Admin endpoints require `role='admin'`
- Passwords are hashed using Werkzeug security
- Use HTTPS in production
- Keep `.env` file secure and never commit it

## Development

### Run Tests

```bash
# Create a test file and run pytest
pytest
```

### Database Migrations

For production, consider using Flask-Migrate:

```bash
pip install Flask-Migrate
flask db init
flask db migrate
flask db upgrade
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit pull request

## Support

For issues or questions, create a GitHub issue or contact the development team.

## License

MIT License - feel free to use and modify as needed
