# Project Structure Overview

## Complete Landscaping Business Manager

```
landscaping-manager/
│
├── README.md                          # Main documentation and setup guide
├── API_DOCUMENTATION.md               # Complete API reference
├── .gitignore                         # Git ignore rules
├── start.bat                          # Windows quick start script
├── start.sh                           # macOS/Linux quick start script
│
├── backend/                           # Python Flask backend
│   ├── __init__.py                   # Package initialization
│   ├── app.py                        # Main Flask application (API server)
│   ├── database.py                   # Database models and operations
│   ├── payment.py                    # Payment processing service
│   ├── requirements.txt               # Python dependencies
│   └── [landscaping.db]              # SQLite database (created on first run)
│
├── frontend/                          # Web UI (HTML/CSS/JavaScript)
│   ├── index.html                    # Main UI structure
│   ├── styles.css                    # Responsive styling
│   ├── script.js                     # Frontend logic and API calls
│   └── README.md                     # Frontend documentation
│
└── database/                          # Database files
    ├── schema.sql                    # Database schema definition
    └── [landscaping.db]              # SQLite database file
```

## File Descriptions

### Root Level Files

#### README.md
- Complete project documentation
- Installation and setup instructions
- Usage examples and API overview
- Troubleshooting guide
- Security notes for production

#### API_DOCUMENTATION.md
- Comprehensive API endpoint documentation
- Request/response examples
- cURL examples for all endpoints
- Error codes and status codes
- Testing examples

#### .gitignore
- Prevents committing Python cache files
- Excludes virtual environment
- Ignores database files
- Excludes IDE configuration

#### start.bat (Windows)
- Automated setup script for Windows
- Creates virtual environment
- Installs dependencies
- Initializes database
- Starts backend server

#### start.sh (macOS/Linux)
- Automated setup script for macOS/Linux
- Same functionality as start.bat
- Uses Python 3 by default

### Backend Directory (backend/)

#### __init__.py
- Package initialization file
- Version information
- Module exports

#### app.py (Main Application)
**Lines:** ~400+
**Functions:**
- Flask application setup
- CORS configuration
- Health check endpoint
- Customer registration, search, retrieval, update, delete
- Service listing
- Transaction creation and retrieval
- Payment processing
- Error handlers

**Key Endpoints:**
- POST /api/customers - Register customer
- GET /api/customers - List all customers
- POST /api/customers/search - Search customers
- GET/PUT/DELETE /api/customers/{id} - Customer operations
- GET /api/services - List services
- POST /api/transactions - Create transaction
- POST /api/payments/process - Process payment
- GET /api/payments/pending - Get pending payments
- GET /api/payments/completed - Get completed payments

#### database.py
**Lines:** ~250+
**Classes:**
- **CustomerDB**: Customer operations
  - create_customer()
  - get_customer()
  - search_customers()
  - get_all_customers()
  - update_customer()
  - delete_customer()

- **ServiceDB**: Service operations
  - get_all_services()
  - get_service()

- **TransactionDB**: Transaction operations
  - create_transaction()
  - get_transaction()
  - get_customer_transactions()
  - update_transaction_status()
  - get_pending_transactions()
  - get_completed_transactions()

**Functions:**
- get_db_connection() - Create database connection
- get_db() - Context manager for safe connections
- init_database() - Initialize with schema and sample data

#### payment.py
**Lines:** ~200+
**Classes:**
- **PaymentProcessor** (Abstract)
  - process_payment() - Abstract method
  - refund_payment() - Abstract method

- **MockPaymentProcessor**
  - process_payment() - Simulated payment (10% failure rate)
  - refund_payment() - Simulated refund

- **StripePaymentProcessor**
  - process_payment() - Stripe payment
  - refund_payment() - Stripe refund

- **PayPalPaymentProcessor**
  - process_payment() - PayPal payment
  - refund_payment() - PayPal refund

- **PaymentService**
  - process_payment() - Main payment interface
  - refund_payment() - Main refund interface

**Functions:**
- get_payment_service() - Get payment service instance

#### requirements.txt
**Dependencies:**
- Flask==3.0.0 - Web framework
- flask-cors==4.0.0 - CORS support
- python-dotenv==1.0.0 - Environment variables

### Frontend Directory (frontend/)

#### index.html
**Lines:** ~200+
**Sections:**
- Navigation bar with menu
- Dashboard with metrics cards
- Customer registration form
- Customer search interface
- Payment processing interface
- Modal for customer details
- Tab-based payment management

**Features:**
- Responsive design
- Form validation (HTML5)
- Modal dialog system
- Tab navigation

#### styles.css
**Lines:** ~600+
**Styling:**
- CSS variables for theming
- Flexbox and Grid layouts
- Responsive design (mobile, tablet, desktop)
- Form styling
- Table styling
- Card/modal styling
- Animation effects
- Print styles

**Color Scheme:**
- Primary: Green (#2ecc71)
- Secondary: Blue (#3498db)
- Danger: Red (#e74c3c)
- Light background: #ecf0f1

#### script.js
**Lines:** ~450+
**Functions:**
- **Navigation:**
  - showSection() - Show/hide sections
  - showPaymentTab() - Tab navigation

- **API:**
  - apiCall() - Generic API request handler

- **Dashboard:**
  - loadDashboard() - Load metrics
  - loadServices() - Load available services

- **Customers:**
  - handleRegisterSubmit() - Register new customer
  - searchCustomers() - Search customers
  - listAllCustomers() - Show all customers
  - displayCustomers() - Render customer table
  - viewCustomerDetails() - Show customer modal
  - closeModal() - Close modal dialog

- **Payments:**
  - handlePaymentSubmit() - Process payment
  - loadPendingPayments() - Load pending list
  - loadCompletedPayments() - Load completed list
  - displayPaymentTable() - Render payment table

- **Utilities:**
  - showMessage() - Show alert messages
  - exportToCSV() - Export table to CSV

**Event Listeners:**
- Form submissions
- Button clicks
- Keyboard input

### Database Directory (database/)

#### schema.sql
**Lines:** ~60+
**Tables:**
1. **customers**
   - customer_id (PK)
   - first_name, last_name
   - email (UNIQUE)
   - phone_number
   - service_address
   - billing_address
   - service_type
   - registration_date
   - created_at, updated_at

2. **services**
   - service_id (PK)
   - service_name (UNIQUE)
   - description
   - base_price
   - created_at

3. **transactions**
   - transaction_id (PK)
   - customer_id (FK)
   - service_id (FK)
   - amount
   - payment_status
   - payment_method
   - transaction_date
   - payment_date
   - payment_reference
   - notes
   - created_at, updated_at

4. **payment_methods**
   - payment_method_id (PK)
   - customer_id (FK)
   - method_name
   - last_four_digits
   - is_primary
   - created_at

**Indexes:**
- idx_customers_email
- idx_customers_phone
- idx_transactions_customer
- idx_transactions_status
- idx_payment_methods_customer

#### landscaping.db
- Auto-created SQLite database
- Initialized with schema
- Contains sample services
- Grows as data is added

## Data Flow

### Customer Registration
```
UI Form → API POST /api/customers → CustomerDB.create_customer() 
→ INSERT INTO customers → Return customer_id → Show success message
```

### Customer Search
```
Search Input → API POST /api/customers/search → CustomerDB.search_customers() 
→ SELECT * FROM customers WHERE ... → Return results → Display table
```

### Payment Processing
```
Payment Form → Create Transaction (API POST /api/transactions) 
→ Process Payment (API POST /api/payments/process) 
→ PaymentService.process_payment() → MockPaymentProcessor.process_payment() 
→ Update transaction status → Return reference ID → Show result
```

## Technology Stack Summary

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, JavaScript (Vanilla) |
| Backend | Flask (Python) |
| Database | SQLite3 |
| API | REST with JSON |
| Payment | Extensible processor pattern |
| Deployment | Python WSGI |

## Key Features

1. **Customer Management**
   - Full CRUD operations
   - Search and filter
   - Complete profile storage

2. **Service Management**
   - Pre-defined services
   - Pricing information
   - Extensible service catalog

3. **Transaction Tracking**
   - Create transactions
   - Track payment status
   - Complete history

4. **Payment Processing**
   - Multiple processor support
   - Transaction reference IDs
   - Payment status tracking
   - Mock/Stripe/PayPal ready

5. **Interactive UI**
   - Responsive design
   - Form validation
   - Real-time updates
   - Dashboard metrics
   - Modal dialogs
   - Tab navigation

6. **Database**
   - Relational schema
   - Indexed queries
   - Foreign key constraints
   - Timestamped records

## Scalability Considerations

- Database indexes for performance
- Pagination-ready API design
- Modular architecture for extension
- Environment-based configuration
- Error handling and logging

## Security Features

- Input validation (client and server)
- SQL parameterized queries (prevent SQL injection)
- CORS configuration
- Error message sanitization
- Ready for HTTPS deployment

## Testing

Each endpoint can be tested using:
- Postman (desktop application)
- cURL (command line)
- Browser (for GET requests)
- Frontend UI (integrated testing)

## Future Enhancements

1. Authentication & Authorization
2. Email notifications
3. PDF invoice generation
4. Recurring services
5. Advanced reporting
6. Mobile app
7. Multi-user support
8. Database replication
9. Caching layer
10. API versioning

---

**Total Lines of Code:** ~2000+
**Files:** 14
**Components:** 6 (Backend, Frontend, Database, Payment, Documentation, Scripts)
