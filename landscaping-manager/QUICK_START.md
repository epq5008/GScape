# Quick Reference Guide

## Getting Started (30 seconds)

### Windows
1. Navigate to project: `cd c:\dev\GScape\landscaping-manager`
2. Run: `start.bat`
3. Open browser to: `file:///c:/dev/GScape/landscaping-manager/frontend/index.html`

### macOS/Linux
1. Navigate to project: `cd landscaping-manager`
2. Run: `bash start.sh`
3. Open browser to: `file:///path/to/frontend/index.html`

## System Requirements

- Python 3.8+
- Modern web browser
- 50MB free disk space
- Port 5000 available (for backend)

## Folder Locations

```
Windows: c:\dev\GScape\landscaping-manager\
```

- Backend: `backend/app.py`
- Frontend: `frontend/index.html`
- Database: `database/landscaping.db`

## Common Tasks

### Register a Customer

**Via UI:**
1. Click "Register Customer"
2. Fill form with customer details
3. Click "Register Customer"

**Via API:**
```bash
curl -X POST http://localhost:5000/api/customers \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone_number": "(555) 123-4567",
    "service_address": "123 Main St",
    "billing_address": "123 Main St",
    "service_type": "Lawn Mowing"
  }'
```

### Search for Customer

**Via UI:**
1. Click "Search Customers"
2. Enter search term (name, email, or phone)
3. Click "Search"

**Via API:**
```bash
curl -X POST http://localhost:5000/api/customers/search \
  -H "Content-Type: application/json" \
  -d '{"query": "john"}'
```

### Create and Process Payment

**Via UI:**
1. Click "Payments"
2. Go to "Create Payment" tab
3. Enter Customer ID
4. Select Service
5. Enter Amount
6. Select Payment Method
7. Click "Process Payment"

**Via API:**
```bash
# Create transaction
curl -X POST http://localhost:5000/api/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "service_id": 1,
    "amount": 50.00
  }'

# Process payment
curl -X POST http://localhost:5000/api/payments/process \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "transaction_id": 1,
    "amount": 50.00
  }'
```

### View Customer Details

1. Click "Search Customers"
2. Click "View" button on customer row
3. Modal shows all details and transaction history

## File Descriptions

| File | Purpose |
|------|---------|
| app.py | Flask backend API server |
| database.py | Database operations and models |
| payment.py | Payment processing service |
| index.html | Main UI interface |
| styles.css | UI styling and layout |
| script.js | Frontend JavaScript logic |
| schema.sql | Database table definitions |

## Default Services

1. **Lawn Mowing** - $50.00
2. **Landscape Design** - $150.00
3. **Tree Trimming** - $75.00
4. **Garden Installation** - $200.00

## API Base URL

```
http://localhost:5000/api
```

## Available Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | /customers | Register customer |
| GET | /customers | List all customers |
| POST | /customers/search | Search customers |
| GET | /customers/{id} | Get customer details |
| PUT | /customers/{id} | Update customer |
| DELETE | /customers/{id} | Delete customer |
| GET | /services | List services |
| POST | /transactions | Create transaction |
| GET | /transactions/{id} | Get transaction |
| GET | /customers/{id}/transactions | Get customer transactions |
| POST | /payments/process | Process payment |
| GET | /payments/pending | Get pending payments |
| GET | /payments/completed | Get completed payments |
| GET | /health | API health check |

## Dashboard Metrics

- **Total Customers:** Number of registered customers
- **Pending Payments:** Transactions awaiting payment
- **Completed Payments:** Successfully processed transactions
- **Revenue:** Sum of all completed payments

## Payment Status

| Status | Meaning |
|--------|---------|
| pending | Payment created, awaiting processing |
| completed | Payment successfully processed |
| failed | Payment processing failed |

## Database Tables

| Table | Contains |
|-------|----------|
| customers | Customer information |
| services | Available services |
| transactions | Payment transactions |
| payment_methods | Customer payment methods |

## Troubleshooting

### Backend won't start
- Check Python is installed: `python --version`
- Check port 5000 is free
- Try different port: `python app.py --port 5001`

### Frontend won't load
- Verify file path is correct
- Check browser console (F12) for errors
- Try opening from http server instead of file

### Database errors
- Delete `database/landscaping.db`
- Restart backend (it will recreate)
- Check database file permissions

### Payment processing fails
- Check all required fields are filled
- Verify customer and service IDs exist
- Check mock processor 10% failure rate

## Development Commands

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Initialize database
python -c "from backend.database import init_database; init_database()"

# Start backend
cd backend && python app.py

# Start frontend server (Python 3.7+)
cd frontend && python -m http.server 8000

# Test API endpoint
curl http://localhost:5000/api/health
```

## Important Notes

1. The mock payment processor simulates a 10% failure rate
2. All payments are processed immediately (demo mode)
3. Database is SQLite (single file)
4. No authentication in demo mode
5. CORS is enabled for development

## Backup Your Data

```bash
# Backup database
copy database\landscaping.db database\landscaping.backup.db

# On macOS/Linux
cp database/landscaping.db database/landscaping.backup.db
```

## Performance Tips

1. Use search instead of viewing all customers
2. Indexes automatically speed up searches
3. Database queries are optimized
4. Frontend caches data in memory

## Security Notes

- Never expose API keys in code
- Use environment variables for secrets
- Enable HTTPS in production
- Add authentication before production use
- Validate all user inputs

## Support Resources

- `README.md` - Full documentation
- `API_DOCUMENTATION.md` - API reference
- `PROJECT_STRUCTURE.md` - Project overview
- Browser console (F12) - Debug frontend errors
- Terminal output - Backend error messages

## Next Steps

1. Register test customers
2. Create sample transactions
3. Process test payments
4. View dashboard metrics
5. Search and update customers
6. Export data as needed

## Contact

For issues:
1. Check troubleshooting section
2. Review documentation
3. Check browser/console errors
4. Review API response messages
