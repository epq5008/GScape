"""Database connection and management module for Landscaping Manager."""

import sqlite3
import os
import string
import random
from contextlib import contextmanager
from datetime import datetime
from typing import Optional, List, Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'landscaping.db')


def get_db_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = get_db_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def generate_customer_id() -> str:
    """Generate a unique 10-character customer ID."""
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=10))


def init_database():
    """Initialize the database with schema."""
    schema_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'schema.sql')
    
    with open(schema_path, 'r') as f:
        schema = f.read()
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.executescript(schema)
        
        # Insert default services
        services = [
            ('Lawn Mowing', 'Regular lawn mowing and maintenance', 50.0),
            ('Landscape Design', 'Custom landscape design consultation', 150.0),
            ('Tree Trimming', 'Professional tree and shrub trimming', 75.0),
            ('Garden Installation', 'New garden bed installation', 200.0),
        ]
        
        for service_name, description, base_price in services:
            cursor.execute('''
                INSERT OR IGNORE INTO services (service_name, description, base_price)
                VALUES (?, ?, ?)
            ''', (service_name, description, base_price))


class CustomerDB:
    """Database operations for customers."""
    
    @staticmethod
    def create_customer(first_name: str, last_name: str, email: str, 
                       phone_number: str, service_address: str, 
                       billing_address: str, service_type: str) -> Dict[str, Any]:
        """Create a new customer and return the customer ID and reference ID."""
        customer_ref_id = generate_customer_id()
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO customers 
                (customer_ref_id, first_name, last_name, email, phone_number, service_address, 
                 billing_address, service_type)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (customer_ref_id, first_name, last_name, email, phone_number, service_address,
                  billing_address, service_type))
            return {
                'customer_id': cursor.lastrowid,
                'customer_ref_id': customer_ref_id
            }
    
    @staticmethod
    def get_customer(customer_id: int) -> Optional[Dict[str, Any]]:
        """Get a customer by ID."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM customers WHERE customer_id = ?', (customer_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def get_customer_by_ref_id(customer_ref_id: str) -> Optional[Dict[str, Any]]:
        """Get a customer by reference ID (alphanumeric)."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM customers WHERE customer_ref_id = ?', (customer_ref_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def search_customers(query: str) -> List[Dict[str, Any]]:
        """Search customers by email, phone, or name."""
        search_term = f'%{query}%'
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM customers
                WHERE email LIKE ? 
                   OR phone_number LIKE ?
                   OR first_name LIKE ?
                   OR last_name LIKE ?
                ORDER BY first_name, last_name
            ''', (search_term, search_term, search_term, search_term))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_all_customers() -> List[Dict[str, Any]]:
        """Get all customers."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM customers ORDER BY first_name, last_name')
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def update_customer(customer_id: int, **kwargs) -> bool:
        """Update a customer's information."""
        allowed_fields = {
            'first_name', 'last_name', 'email', 'phone_number',
            'service_address', 'billing_address', 'service_type'
        }
        
        fields_to_update = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not fields_to_update:
            return False
        
        set_clause = ', '.join([f'{k} = ?' for k in fields_to_update.keys()])
        values = list(fields_to_update.values()) + [customer_id]
        
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                f'UPDATE customers SET {set_clause} WHERE customer_id = ?',
                values
            )
            return cursor.rowcount > 0
    
    @staticmethod
    def delete_customer(customer_id: int) -> bool:
        """Delete a customer and their associated data."""
        with get_db() as conn:
            cursor = conn.cursor()
            # Delete transactions first
            cursor.execute('DELETE FROM transactions WHERE customer_id = ?', (customer_id,))
            # Delete payment methods
            cursor.execute('DELETE FROM payment_methods WHERE customer_id = ?', (customer_id,))
            # Delete customer
            cursor.execute('DELETE FROM customers WHERE customer_id = ?', (customer_id,))
            return cursor.rowcount > 0


class ServiceDB:
    """Database operations for services."""
    
    @staticmethod
    def get_all_services() -> List[Dict[str, Any]]:
        """Get all available services."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM services ORDER BY service_name')
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_service(service_id: int) -> Optional[Dict[str, Any]]:
        """Get a service by ID."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM services WHERE service_id = ?', (service_id,))
            row = cursor.fetchone()
            return dict(row) if row else None


class TransactionDB:
    """Database operations for transactions and payments."""
    
    @staticmethod
    def create_transaction(customer_id: int, service_id: int, amount: float,
                         payment_method: Optional[str] = None,
                         notes: Optional[str] = None) -> int:
        """Create a new transaction."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO transactions
                (customer_id, service_id, amount, payment_method, notes, payment_status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (customer_id, service_id, amount, payment_method, notes, 'pending'))
            return cursor.lastrowid
    
    @staticmethod
    def get_transaction(transaction_id: int) -> Optional[Dict[str, Any]]:
        """Get a transaction by ID."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM transactions WHERE transaction_id = ?', 
                         (transaction_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def get_customer_transactions(customer_id: int) -> List[Dict[str, Any]]:
        """Get all transactions for a customer."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT t.*, s.service_name
                FROM transactions t
                JOIN services s ON t.service_id = s.service_id
                WHERE t.customer_id = ?
                ORDER BY t.transaction_date DESC
            ''', (customer_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def update_transaction_status(transaction_id: int, payment_status: str,
                                payment_reference: Optional[str] = None) -> bool:
        """Update transaction payment status."""
        with get_db() as conn:
            cursor = conn.cursor()
            if payment_reference:
                cursor.execute('''
                    UPDATE transactions 
                    SET payment_status = ?, payment_reference = ?, payment_date = ?
                    WHERE transaction_id = ?
                ''', (payment_status, payment_reference, datetime.now(), transaction_id))
            else:
                cursor.execute('''
                    UPDATE transactions 
                    SET payment_status = ?, payment_date = ?
                    WHERE transaction_id = ?
                ''', (payment_status, datetime.now(), transaction_id))
            return cursor.rowcount > 0
    
    @staticmethod
    def get_pending_transactions() -> List[Dict[str, Any]]:
        """Get all pending transactions."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT t.*, c.first_name, c.last_name, c.email, s.service_name
                FROM transactions t
                JOIN customers c ON t.customer_id = c.customer_id
                JOIN services s ON t.service_id = s.service_id
                WHERE t.payment_status = 'pending'
                ORDER BY t.transaction_date
            ''')
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_completed_transactions() -> List[Dict[str, Any]]:
        """Get all completed transactions."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT t.*, c.first_name, c.last_name, c.email, s.service_name
                FROM transactions t
                JOIN customers c ON t.customer_id = c.customer_id
                JOIN services s ON t.service_id = s.service_id
                WHERE t.payment_status = 'completed'
                ORDER BY t.payment_date DESC
            ''')
            return [dict(row) for row in cursor.fetchall()]
