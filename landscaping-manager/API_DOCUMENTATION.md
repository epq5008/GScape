# API Documentation

## Overview

The Landscaping Business Manager API is a RESTful service built with Flask that provides endpoints for managing customers, services, transactions, and payments.

### Base URL
```
http://localhost:5000/api
```

### Authentication
Currently, the API is open and doesn't require authentication. For production, implement token-based authentication (JWT).

### Response Format
All responses are in JSON format with the following structure:

#### Success Response
```json
{
    "success": true,
    "message": "Operation successful",
    "data": {}
}
```

#### Error Response
```json
{
    "success": false,
    "message": "Description of error"
}
```

---

## Endpoints

### Health Check

#### Check API Health
```
GET /api/health
```

**Response (200 OK)**
```json
{
    "status": "healthy",
    "timestamp": "2024-01-15T10:30:00.000000"
}
```

---

## Customer Endpoints

### Register New Customer

**Endpoint**
```
POST /api/customers
```

**Required Headers**
```
Content-Type: application/json
```

**Request Body**
```json
{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "phone_number": "(555) 123-4567",
    "service_address": "123 Main Street, Springfield, IL 62701",
    "billing_address": "123 Main Street, Springfield, IL 62701",
    "service_type": "Lawn Mowing"
}
```

**Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| first_name | string | Yes | Customer's first name |
| last_name | string | Yes | Customer's last name |
| email | string | Yes | Unique email address |
| phone_number | string | Yes | Contact phone number |
| service_address | string | Yes | Address where work will be performed |
| billing_address | string | Yes | Address for billing |
| service_type | string | Yes | Type of service requested |

**Response (201 Created)**
```json
{
    "success": true,
    "message": "Customer registered successfully",
    "customer_id": 1
}
```

**Response (400 Bad Request)**
```json
{
    "success": false,
    "message": "Missing required fields. Required: first_name, last_name, email, phone_number, service_address, billing_address, service_type"
}
```

**Example cURL**
```bash
curl -X POST http://localhost:5000/api/customers \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "phone_number": "(555) 123-4567",
    "service_address": "123 Main St, Springfield, IL 62701",
    "billing_address": "123 Main St, Springfield, IL 62701",
    "service_type": "Lawn Mowing"
  }'
```

---

### Get All Customers

**Endpoint**
```
GET /api/customers
```

**Response (200 OK)**
```json
{
    "success": true,
    "count": 5,
    "customers": [
        {
            "customer_id": 1,
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "phone_number": "(555) 123-4567",
            "service_address": "123 Main St, Springfield, IL 62701",
            "billing_address": "123 Main St, Springfield, IL 62701",
            "service_type": "Lawn Mowing",
            "registration_date": "2024-01-15T10:30:00",
            "created_at": "2024-01-15T10:30:00",
            "updated_at": "2024-01-15T10:30:00"
        }
    ]
}
```

**Example cURL**
```bash
curl http://localhost:5000/api/customers
```

---

### Get Customer by ID

**Endpoint**
```
GET /api/customers/{customer_id}
```

**Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| customer_id | integer | Yes | Customer ID |

**Response (200 OK)**
```json
{
    "success": true,
    "customer": {
        "customer_id": 1,
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "phone_number": "(555) 123-4567",
        "service_address": "123 Main St, Springfield, IL 62701",
        "billing_address": "123 Main St, Springfield, IL 62701",
        "service_type": "Lawn Mowing",
        "registration_date": "2024-01-15T10:30:00",
        "created_at": "2024-01-15T10:30:00",
        "updated_at": "2024-01-15T10:30:00"
    }
}
```

**Response (404 Not Found)**
```json
{
    "success": false,
    "message": "Customer not found"
}
```

**Example cURL**
```bash
curl http://localhost:5000/api/customers/1
```

---

### Search Customers

**Endpoint**
```
POST /api/customers/search
```

**Request Body**
```json
{
    "query": "john@example.com"
}
```

**Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| query | string | Yes | Search term (name, email, or phone) |

**Response (200 OK)**
```json
{
    "success": true,
    "count": 1,
    "customers": [
        {
            "customer_id": 1,
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "phone_number": "(555) 123-4567",
            "service_address": "123 Main St, Springfield, IL 62701",
            "billing_address": "123 Main St, Springfield, IL 62701",
            "service_type": "Lawn Mowing",
            "registration_date": "2024-01-15T10:30:00",
            "created_at": "2024-01-15T10:30:00",
            "updated_at": "2024-01-15T10:30:00"
        }
    ]
}
```

**Example cURL**
```bash
curl -X POST http://localhost:5000/api/customers/search \
  -H "Content-Type: application/json" \
  -d '{"query": "john"}'
```

---

### Update Customer

**Endpoint**
```
PUT /api/customers/{customer_id}
```

**Request Body** (all fields optional)
```json
{
    "phone_number": "(555) 987-6543",
    "service_type": "Landscape Design"
}
```

**Response (200 OK)**
```json
{
    "success": true,
    "message": "Customer updated successfully",
    "customer": {
        "customer_id": 1,
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "phone_number": "(555) 987-6543",
        "service_address": "123 Main St, Springfield, IL 62701",
        "billing_address": "123 Main St, Springfield, IL 62701",
        "service_type": "Landscape Design",
        "registration_date": "2024-01-15T10:30:00",
        "created_at": "2024-01-15T10:30:00",
        "updated_at": "2024-01-15T11:00:00"
    }
}
```

**Example cURL**
```bash
curl -X PUT http://localhost:5000/api/customers/1 \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "(555) 987-6543"}'
```

---

### Delete Customer

**Endpoint**
```
DELETE /api/customers/{customer_id}
```

**Response (200 OK)**
```json
{
    "success": true,
    "message": "Customer deleted successfully"
}
```

**Response (404 Not Found)**
```json
{
    "success": false,
    "message": "Customer not found"
}
```

**Example cURL**
```bash
curl -X DELETE http://localhost:5000/api/customers/1
```

---

## Service Endpoints

### Get All Services

**Endpoint**
```
GET /api/services
```

**Response (200 OK)**
```json
{
    "success": true,
    "count": 4,
    "services": [
        {
            "service_id": 1,
            "service_name": "Lawn Mowing",
            "description": "Regular lawn mowing and maintenance",
            "base_price": 50.0,
            "created_at": "2024-01-15T10:30:00"
        },
        {
            "service_id": 2,
            "service_name": "Landscape Design",
            "description": "Custom landscape design consultation",
            "base_price": 150.0,
            "created_at": "2024-01-15T10:30:00"
        }
    ]
}
```

**Example cURL**
```bash
curl http://localhost:5000/api/services
```

---

## Transaction Endpoints

### Create Transaction

**Endpoint**
```
POST /api/transactions
```

**Request Body**
```json
{
    "customer_id": 1,
    "service_id": 1,
    "amount": 50.00,
    "payment_method": "credit_card",
    "notes": "Regular lawn mowing"
}
```

**Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| customer_id | integer | Yes | Customer ID |
| service_id | integer | Yes | Service ID |
| amount | number | Yes | Transaction amount |
| payment_method | string | No | Payment method |
| notes | string | No | Additional notes |

**Response (201 Created)**
```json
{
    "success": true,
    "message": "Transaction created successfully",
    "transaction_id": 1
}
```

**Example cURL**
```bash
curl -X POST http://localhost:5000/api/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "service_id": 1,
    "amount": 50.00
  }'
```

---

### Get Transaction

**Endpoint**
```
GET /api/transactions/{transaction_id}
```

**Response (200 OK)**
```json
{
    "success": true,
    "transaction": {
        "transaction_id": 1,
        "customer_id": 1,
        "service_id": 1,
        "amount": 50.0,
        "payment_status": "pending",
        "payment_method": "credit_card",
        "transaction_date": "2024-01-15T10:30:00",
        "payment_date": null,
        "payment_reference": null,
        "notes": "Regular lawn mowing",
        "created_at": "2024-01-15T10:30:00",
        "updated_at": "2024-01-15T10:30:00"
    }
}
```

**Example cURL**
```bash
curl http://localhost:5000/api/transactions/1
```

---

### Get Customer Transactions

**Endpoint**
```
GET /api/customers/{customer_id}/transactions
```

**Response (200 OK)**
```json
{
    "success": true,
    "count": 2,
    "transactions": [
        {
            "transaction_id": 1,
            "customer_id": 1,
            "service_id": 1,
            "service_name": "Lawn Mowing",
            "amount": 50.0,
            "payment_status": "completed",
            "payment_method": "credit_card",
            "transaction_date": "2024-01-15T10:30:00",
            "payment_date": "2024-01-15T10:35:00",
            "payment_reference": "TXN-abc123",
            "notes": "Regular lawn mowing",
            "created_at": "2024-01-15T10:30:00",
            "updated_at": "2024-01-15T10:35:00"
        }
    ]
}
```

**Example cURL**
```bash
curl http://localhost:5000/api/customers/1/transactions
```

---

## Payment Endpoints

### Process Payment

**Endpoint**
```
POST /api/payments/process
```

**Request Body**
```json
{
    "customer_id": 1,
    "transaction_id": 1,
    "amount": 50.00,
    "payment_method": "credit_card"
}
```

**Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| customer_id | integer | Yes | Customer ID |
| transaction_id | integer | Yes | Transaction ID |
| amount | number | Yes | Payment amount |
| payment_method | string | No | Payment method (default: credit_card) |

**Response (200 OK - Success)**
```json
{
    "success": true,
    "message": "Payment of $50.00 processed successfully. Reference: TXN-abc123def456",
    "payment": {
        "success": true,
        "message": "Payment of $50.00 processed successfully. Reference: TXN-abc123def456",
        "reference_id": "TXN-abc123def456",
        "customer_id": 1,
        "transaction_id": 1,
        "amount": 50.0,
        "timestamp": "2024-01-15T10:35:00.000000"
    }
}
```

**Response (400 Bad Request - Failed)**
```json
{
    "success": false,
    "message": "Payment processing failed. Please try again or contact support.",
    "payment": {
        "success": false,
        "message": "Payment processing failed. Please try again or contact support.",
        "reference_id": null,
        "customer_id": 1,
        "transaction_id": 1,
        "amount": 50.0,
        "timestamp": "2024-01-15T10:35:00.000000"
    }
}
```

**Example cURL**
```bash
curl -X POST http://localhost:5000/api/payments/process \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "transaction_id": 1,
    "amount": 50.00,
    "payment_method": "credit_card"
  }'
```

---

### Get Pending Payments

**Endpoint**
```
GET /api/payments/pending
```

**Response (200 OK)**
```json
{
    "success": true,
    "count": 2,
    "transactions": [
        {
            "transaction_id": 1,
            "customer_id": 1,
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "service_id": 1,
            "service_name": "Lawn Mowing",
            "amount": 50.0,
            "payment_status": "pending",
            "payment_method": "credit_card",
            "transaction_date": "2024-01-15T10:30:00",
            "payment_date": null,
            "payment_reference": null
        }
    ]
}
```

**Example cURL**
```bash
curl http://localhost:5000/api/payments/pending
```

---

### Get Completed Payments

**Endpoint**
```
GET /api/payments/completed
```

**Response (200 OK)**
```json
{
    "success": true,
    "count": 3,
    "transactions": [
        {
            "transaction_id": 2,
            "customer_id": 2,
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane@example.com",
            "service_id": 2,
            "service_name": "Landscape Design",
            "amount": 150.0,
            "payment_status": "completed",
            "payment_method": "credit_card",
            "transaction_date": "2024-01-14T09:00:00",
            "payment_date": "2024-01-14T09:30:00",
            "payment_reference": "TXN-xyz789"
        }
    ]
}
```

**Example cURL**
```bash
curl http://localhost:5000/api/payments/completed
```

---

## Error Responses

### 400 Bad Request
```json
{
    "success": false,
    "message": "Missing required fields"
}
```

### 404 Not Found
```json
{
    "success": false,
    "message": "Customer not found"
}
```

### 500 Internal Server Error
```json
{
    "success": false,
    "message": "Internal server error"
}
```

---

## Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 201 | Created - Resource created successfully |
| 400 | Bad Request - Invalid request parameters |
| 404 | Not Found - Resource not found |
| 500 | Internal Server Error - Server error |

---

## Pagination (Future Enhancement)

Future versions will support pagination with the following parameters:

```
GET /api/customers?page=1&per_page=10
```

---

## Rate Limiting (Future Enhancement)

Future versions will implement rate limiting:
- 100 requests per minute per IP address
- 10 requests per second per endpoint

---

## API Testing

### Using Postman

1. Create a new request
2. Set method and URL
3. Add headers and body
4. Send request

### Using curl

See examples above for each endpoint

### Using Python Requests

```python
import requests

# Register customer
response = requests.post(
    'http://localhost:5000/api/customers',
    json={
        'first_name': 'John',
        'last_name': 'Doe',
        'email': 'john@example.com',
        'phone_number': '(555) 123-4567',
        'service_address': '123 Main St',
        'billing_address': '123 Main St',
        'service_type': 'Lawn Mowing'
    }
)

print(response.json())
```

---

## CORS Configuration

The API has CORS enabled for all origins in development mode. For production, restrict CORS to specific domains in `backend/app.py`:

```python
CORS(app, origins=['yourdomain.com'])
```
