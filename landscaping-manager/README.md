# Landscaping Business Manager

A complete web-based application for managing landscaping business operations, including customer registration, search functionality, and payment processing.

## Features

### Customer Management
- **Register Customers**: Collect and store customer information including:
  - First and last name
  - Email address
  - Phone number
  - Service address (where work will be performed)
  - Billing address
  - Service type requested

- **Search Customers**: Quickly find customers by:
  - Name (first or last)
  - Email address
  - Phone number

- **View Customer Details**: Access all customer information and transaction history

### Payment Processing
- **Create Transactions**: Set up new service transactions
- **Process Payments**: Send payments to the payment processing system
- **Track Payment Status**: Monitor pending and completed payments
- **Payment History**: View complete transaction history with reference IDs

### Dashboard
- Real-time metrics:
  - Total registered customers
  - Pending payments
  - Completed payments
  - Total revenue

## Project Structure

```
landscaping-manager/
├── backend/
│   ├── app.py                 # Flask API server
│   ├── database.py            # Database operations and models
│   ├── payment.py             # Payment processing service
│   ├── requirements.txt        # Python dependencies
│   └── __init__.py
├── frontend/
│   ├── index.html             # Main UI
│   ├── styles.css             # Styling
│   ├── script.js              # Frontend logic
│   └── README.md              # Frontend documentation
├── database/
│   ├── schema.sql             # Database schema
│   └── landscaping.db         # SQLite database (created on first run)
└── README.md                  # This file
```

## Technology Stack

### Backend
- **Framework**: Flask (Python web framework)
- **Database**: SQLite3 (included with Python)
- **CORS**: flask-cors (for cross-origin requests)
- **Language**: Python 3.8+

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Responsive design with flexbox/grid
- **JavaScript**: Vanilla JS (no external dependencies)
- **Architecture**: REST API consumer

### Payment Processing
- **Mock Processor**: For demo/testing (default)
- **Extensible Design**: Support for Stripe, PayPal, or custom processors

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Edge, Safari)

### Step 1: Clone/Download the Project

Navigate to the project directory:
```bash
cd c:\dev\GScape\landscaping-manager
```

### Step 2: Create Virtual Environment (Optional but Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 4: Initialize Database

The database will be created automatically on first run, but you can manually initialize it:

```bash
python -c "from database import init_database; init_database(); print('Database initialized!')"
```

## Running the Application

### Step 1: Start the Backend Server

```bash
# From the backend directory
cd backend
python app.py
```

You should see:
```
WARNING in app.py (from werkzeug import __version__) by inspect
 * Running on http://127.0.0.1:5000
```

### Step 2: Open the Frontend

Open your web browser and navigate to:
```
file:///c:/dev/GScape/landscaping-manager/frontend/index.html
```

Or, if you want to serve it via HTTP (recommended for better functionality):

```bash
# From the frontend directory (in a new terminal)
# Python 3.7+
python -m http.server 8000
```

Then navigate to:
```
http://localhost:8000
```

## API Endpoints

### Customers

#### Register New Customer
```
POST /api/customers
Content-Type: application/json

{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone_number": "555-0123",
    "service_address": "123 Main St, City, State 12345",
    "billing_address": "123 Main St, City, State 12345",
    "service_type": "Lawn Mowing"
}
```

#### Search Customers
```
POST /api/customers/search
Content-Type: application/json

{
    "query": "john@example.com"
}
```

#### Get All Customers
```
GET /api/customers
```

#### Get Customer by ID
```
GET /api/customers/{customer_id}
```

#### Update Customer
```
PUT /api/customers/{customer_id}
Content-Type: application/json

{
    "phone_number": "555-0456"
}
```

#### Delete Customer
```
DELETE /api/customers/{customer_id}
```

### Services

#### Get All Services
```
GET /api/services
```

### Transactions

#### Create Transaction
```
POST /api/transactions
Content-Type: application/json

{
    "customer_id": 1,
    "service_id": 1,
    "amount": 50.00,
    "payment_method": "credit_card",
    "notes": "Lawn mowing - front and back"
}
```

#### Get Transaction
```
GET /api/transactions/{transaction_id}
```

#### Get Customer Transactions
```
GET /api/customers/{customer_id}/transactions
```

### Payments

#### Process Payment
```
POST /api/payments/process
Content-Type: application/json

{
    "customer_id": 1,
    "transaction_id": 1,
    "amount": 50.00,
    "payment_method": "credit_card"
}
```

#### Get Pending Payments
```
GET /api/payments/pending
```

#### Get Completed Payments
```
GET /api/payments/completed
```

## Database Schema

### customers
- `customer_id` (INTEGER, PRIMARY KEY)
- `first_name` (TEXT)
- `last_name` (TEXT)
- `email` (TEXT, UNIQUE)
- `phone_number` (TEXT)
- `service_address` (TEXT)
- `billing_address` (TEXT)
- `service_type` (TEXT)
- `registration_date` (TIMESTAMP)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

### services
- `service_id` (INTEGER, PRIMARY KEY)
- `service_name` (TEXT, UNIQUE)
- `description` (TEXT)
- `base_price` (REAL)
- `created_at` (TIMESTAMP)

### transactions
- `transaction_id` (INTEGER, PRIMARY KEY)
- `customer_id` (INTEGER, FOREIGN KEY)
- `service_id` (INTEGER, FOREIGN KEY)
- `amount` (REAL)
- `payment_status` (TEXT)
- `payment_method` (TEXT)
- `transaction_date` (TIMESTAMP)
- `payment_date` (TIMESTAMP)
- `payment_reference` (TEXT)
- `notes` (TEXT)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

### payment_methods
- `payment_method_id` (INTEGER, PRIMARY KEY)
- `customer_id` (INTEGER, FOREIGN KEY)
- `method_name` (TEXT)
- `last_four_digits` (TEXT)
- `is_primary` (BOOLEAN)
- `created_at` (TIMESTAMP)

## Usage Examples

### Register a New Customer

1. Click "Register Customer" in the navigation
2. Fill in all required fields:
   - First Name: John
   - Last Name: Doe
   - Email: john@example.com
   - Phone: (555) 123-4567
   - Service Address: 123 Main St, Anytown, ST 12345
   - Billing Address: 123 Main St, Anytown, ST 12345
   - Service Type: Lawn Mowing
3. Click "Register Customer" button
4. Success message will display with the new Customer ID

### Search for a Customer

1. Click "Search Customers" in the navigation
2. Enter a search term (name, email, or phone)
3. Click "Search" button
4. Click on a customer to view full details and transaction history
5. Or click "View All" to see all registered customers

### Process a Payment

1. Click "Payments" in the navigation
2. Go to "Create Payment" tab
3. Enter the Customer ID (from search results)
4. Select Service type
5. Enter amount (auto-populated based on service)
6. Select Payment Method
7. Click "Process Payment"
8. View transaction status in "Pending Payments" and "Completed Payments" tabs

## Configuration

### Payment Processor

Currently, the application uses a **Mock Payment Processor** for demonstration purposes. To use a real payment processor:

#### Stripe Integration
In `backend/app.py`, modify the payment service initialization:

```python
from payment import PaymentService, StripePaymentProcessor

processor = StripePaymentProcessor(api_key='your_stripe_api_key')
payment_service = PaymentService(processor)
```

#### PayPal Integration
```python
from payment import PaymentService, PayPalPaymentProcessor

processor = PayPalPaymentProcessor(
    client_id='your_paypal_client_id',
    client_secret='your_paypal_client_secret'
)
payment_service = PaymentService(processor)
```

### Database Configuration

To use a different database (PostgreSQL, MySQL), modify `backend/database.py`:

```python
# For PostgreSQL
import psycopg2
# Configure your connection

# For MySQL
import mysql.connector
# Configure your connection
```

## Troubleshooting

### Port Already in Use

If port 5000 is already in use:

```bash
# Change Flask port
python -c "from app import app; app.run(port=5001)"
```

Update API_BASE_URL in frontend/script.js:
```javascript
const API_BASE_URL = 'http://localhost:5001/api';
```

### CORS Errors

The application has CORS enabled. If you still see CORS errors:

1. Make sure both backend and frontend are accessible
2. Check browser console for detailed error messages
3. Verify the API_BASE_URL in script.js matches your backend URL

### Database Lock

If you see "database is locked" errors:

1. Stop all running instances of the application
2. Delete `database/landscaping.db`
3. Restart the backend (it will recreate the database)

### Payment Processing Failures

The mock payment processor has a 10% simulated failure rate for testing. In production, check:

1. Payment method validity
2. Amount correctness
3. Payment processor API credentials
4. Network connectivity

## Development Tips

### Add New Service Types

Edit `backend/database.py` in the `init_database()` function:

```python
cursor.execute('''
    INSERT OR IGNORE INTO services (service_name, description, base_price)
    VALUES (?, ?, ?)
''', ('New Service', 'Description', 100.0))
```

### Customize Payment Processing

Extend the `PaymentProcessor` class in `backend/payment.py`:

```python
class CustomPaymentProcessor(PaymentProcessor):
    def process_payment(self, customer_id, amount, payment_method):
        # Your implementation
        return success, message, reference_id
    
    def refund_payment(self, reference_id):
        # Your implementation
        return success, message
```

### Add New API Endpoints

Add routes to `backend/app.py`:

```python
@app.route('/api/your-endpoint', methods=['POST'])
def your_endpoint():
    # Your logic
    return jsonify({'success': True}), 200
```

## Security Notes

### Production Deployment

Before deploying to production:

1. **Disable Debug Mode**: Set `debug=False` in app.py
2. **Use HTTPS**: Deploy with SSL/TLS certificates
3. **Database Security**: Use environment variables for credentials
4. **Input Validation**: All inputs are validated server-side
5. **CORS Policy**: Restrict CORS to specific origins
6. **Rate Limiting**: Implement rate limiting for API endpoints
7. **Authentication**: Add user authentication and authorization
8. **Encryption**: Encrypt sensitive data like payment information

### Database Backup

Regularly backup your SQLite database:

```bash
# Create backup
cp database/landscaping.db database/landscaping.backup.db

# Schedule daily backups (on Windows)
# Use Task Scheduler
# Schedule automated backups (on macOS/Linux)
# Use cron jobs
```

## Performance Optimization

- Indexes are created on frequently queried columns (email, phone, customer_id)
- Connection pooling is used for database connections
- Frontend uses lazy loading for large datasets

## Future Enhancements

- [ ] User authentication and role-based access control
- [ ] Email notifications for payment confirmations
- [ ] Invoice generation and PDF export
- [ ] Recurring service scheduling
- [ ] Mobile app
- [ ] Advanced reporting and analytics
- [ ] Integration with accounting software
- [ ] Automated reminders and follow-ups
- [ ] Customer portal
- [ ] Multi-user support with admin controls

## Support & Contact

For issues or questions:

1. Check the Troubleshooting section above
2. Review API endpoint documentation
3. Check browser console for error messages
4. Review backend logs for detailed error information

## License

This project is provided as-is for personal and business use.

## Version

Version 1.0.0 - Initial Release
