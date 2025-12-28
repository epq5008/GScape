"""Flask backend API for Landscaping Manager."""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import traceback

from database import (
    init_database, CustomerDB, ServiceDB, TransactionDB
)
from payment import get_payment_service
from auth import (
    token_required, UserDB, generate_token, verify_token, revoke_token, get_current_user
)
from admin import (
    PermissionDB, RoleDB, UserRoleDB, admin_required, init_default_permissions_and_roles,
    create_default_admin
)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize database
init_database()

# Initialize default permissions and roles
init_default_permissions_and_roles()

# Create default admin account
create_default_admin()

# Initialize payment service
payment_service = get_payment_service()


# ==================== Authentication Routes ====================

@app.route('/api/auth/signup', methods=['POST'])
def signup():
    """Register a new employee account."""
    try:
        data = request.get_json()
        
        required_fields = ['username', 'email', 'password', 'first_name', 'last_name']
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'message': f'Missing required fields. Required: {", ".join(required_fields)}'
            }), 400
        
        success, message, user_id = UserDB.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            role=data.get('role', 'employee')
        )
        
        if not success:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        return jsonify({
            'success': True,
            'message': message,
            'user_id': user_id
        }), 201
    
    except Exception as e:
        print(f"Error during signup: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error creating account: {str(e)}'
        }), 500


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Authenticate an employee and return a session token."""
    try:
        data = request.get_json()
        
        if not data.get('username') or not data.get('password'):
            return jsonify({
                'success': False,
                'message': 'Username and password are required'
            }), 400
        
        success, message, user_id = UserDB.authenticate_user(
            username=data['username'],
            password=data['password']
        )
        
        if not success:
            return jsonify({
                'success': False,
                'message': message
            }), 401
        
        # Generate token
        token = generate_token(user_id)
        user = UserDB.get_user(user_id)
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': token,
            'user': {
                'user_id': user['user_id'],
                'username': user['username'],
                'email': user['email'],
                'first_name': user['first_name'],
                'last_name': user['last_name'],
                'role': user['role']
            }
        }), 200
    
    except Exception as e:
        print(f"Error during login: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error during login: {str(e)}'
        }), 500


@app.route('/api/auth/logout', methods=['POST'])
@token_required
def logout():
    """Log out the current user."""
    try:
        revoke_token(request.token)
        
        return jsonify({
            'success': True,
            'message': 'Logout successful'
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error during logout: {str(e)}'
        }), 500


@app.route('/api/auth/me', methods=['GET'])
@token_required
def get_current_user_profile():
    """Get the current user's profile."""
    try:
        user = request.user
        
        return jsonify({
            'success': True,
            'user': {
                'user_id': user['user_id'],
                'username': user['username'],
                'email': user['email'],
                'first_name': user['first_name'],
                'last_name': user['last_name'],
                'role': user['role'],
                'created_at': user['created_at'],
                'last_login': user['last_login']
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error retrieving user profile: {str(e)}'
        }), 500


# ==================== Customer Routes ====================

@app.route('/api/customers', methods=['POST'])
@token_required
def register_customer():
    """Register a new customer."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'service_address', 'billing_address', 'service_type'
        ]
        
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'message': f'Missing required fields. Required: {", ".join(required_fields)}'
            }), 400
        
        # Create customer
        result = CustomerDB.create_customer(
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            phone_number=data['phone_number'],
            service_address=data['service_address'],
            billing_address=data['billing_address'],
            service_type=data['service_type']
        )
        
        return jsonify({
            'success': True,
            'message': 'Customer registered successfully',
            'customer_id': result['customer_id'],
            'customer_ref_id': result['customer_ref_id']
        }), 201
    
    except Exception as e:
        print(f"Error registering customer: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'message': f'Error registering customer: {str(e)}'
        }), 500


@app.route('/api/customers/<int:customer_id>', methods=['GET'])
@token_required
def get_customer(customer_id):
    """Get customer details."""
    try:
        customer = CustomerDB.get_customer(customer_id)
        
        if not customer:
            return jsonify({
                'success': False,
                'message': 'Customer not found'
            }), 404
        
        return jsonify({
            'success': True,
            'customer': customer
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error retrieving customer: {str(e)}'
        }), 500


@app.route('/api/customers/search', methods=['POST'])
@token_required
def search_customers():
    """Search for customers."""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({
                'success': False,
                'message': 'Search query is required'
            }), 400
        
        customers = CustomerDB.search_customers(query)
        
        return jsonify({
            'success': True,
            'count': len(customers),
            'customers': customers
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error searching customers: {str(e)}'
        }), 500


@app.route('/api/customers', methods=['GET'])
@token_required
def list_customers():
    """List all customers."""
    try:
        customers = CustomerDB.get_all_customers()
        
        return jsonify({
            'success': True,
            'count': len(customers),
            'customers': customers
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error listing customers: {str(e)}'
        }), 500


@app.route('/api/customers/<int:customer_id>', methods=['PUT'])
@token_required
def update_customer(customer_id):
    """Update customer information."""
    try:
        customer = CustomerDB.get_customer(customer_id)
        if not customer:
            return jsonify({
                'success': False,
                'message': 'Customer not found'
            }), 404
        
        data = request.get_json()
        CustomerDB.update_customer(customer_id, **data)
        
        updated_customer = CustomerDB.get_customer(customer_id)
        
        return jsonify({
            'success': True,
            'message': 'Customer updated successfully',
            'customer': updated_customer
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error updating customer: {str(e)}'
        }), 500


@app.route('/api/customers/<int:customer_id>', methods=['DELETE'])
@token_required
def delete_customer(customer_id):
    """Delete a customer."""
    try:
        customer = CustomerDB.get_customer(customer_id)
        if not customer:
            return jsonify({
                'success': False,
                'message': 'Customer not found'
            }), 404
        
        CustomerDB.delete_customer(customer_id)
        
        return jsonify({
            'success': True,
            'message': 'Customer deleted successfully'
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error deleting customer: {str(e)}'
        }), 500


# ==================== Service Routes ====================

@app.route('/api/services', methods=['GET'])
@token_required
def list_services():
    """List all available services."""
    try:
        services = ServiceDB.get_all_services()
        
        return jsonify({
            'success': True,
            'count': len(services),
            'services': services
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error listing services: {str(e)}'
        }), 500


# ==================== Transaction Routes ====================

@app.route('/api/transactions', methods=['POST'])
@token_required
def create_transaction():
    """Create a new transaction."""
    try:
        data = request.get_json()
        
        required_fields = ['customer_id', 'service_id', 'amount']
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'message': f'Missing required fields. Required: {", ".join(required_fields)}'
            }), 400
        
        # Verify customer exists
        customer = CustomerDB.get_customer(data['customer_id'])
        if not customer:
            return jsonify({
                'success': False,
                'message': 'Customer not found'
            }), 404
        
        # Verify service exists
        service = ServiceDB.get_service(data['service_id'])
        if not service:
            return jsonify({
                'success': False,
                'message': 'Service not found'
            }), 404
        
        transaction_id = TransactionDB.create_transaction(
            customer_id=data['customer_id'],
            service_id=data['service_id'],
            amount=data['amount'],
            payment_method=data.get('payment_method'),
            notes=data.get('notes')
        )
        
        return jsonify({
            'success': True,
            'message': 'Transaction created successfully',
            'transaction_id': transaction_id
        }), 201
    
    except Exception as e:
        print(f"Error creating transaction: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'message': f'Error creating transaction: {str(e)}'
        }), 500


@app.route('/api/transactions/<int:transaction_id>', methods=['GET'])
@token_required
def get_transaction(transaction_id):
    """Get transaction details."""
    try:
        transaction = TransactionDB.get_transaction(transaction_id)
        
        if not transaction:
            return jsonify({
                'success': False,
                'message': 'Transaction not found'
            }), 404
        
        return jsonify({
            'success': True,
            'transaction': transaction
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error retrieving transaction: {str(e)}'
        }), 500


@app.route('/api/customers/<int:customer_id>/transactions', methods=['GET'])
@token_required
def get_customer_transactions(customer_id):
    """Get all transactions for a customer."""
    try:
        customer = CustomerDB.get_customer(customer_id)
        if not customer:
            return jsonify({
                'success': False,
                'message': 'Customer not found'
            }), 404
        
        transactions = TransactionDB.get_customer_transactions(customer_id)
        
        return jsonify({
            'success': True,
            'count': len(transactions),
            'transactions': transactions
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error retrieving transactions: {str(e)}'
        }), 500


# ==================== Payment Routes ====================

@app.route('/api/payments/process', methods=['POST'])
@token_required
def process_payment():
    """Process a payment for a transaction."""
    try:
        data = request.get_json()
        
        required_fields = ['customer_id', 'transaction_id', 'amount']
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'message': f'Missing required fields. Required: {", ".join(required_fields)}'
            }), 400
        
        # Verify customer exists
        customer = CustomerDB.get_customer(data['customer_id'])
        if not customer:
            return jsonify({
                'success': False,
                'message': 'Customer not found'
            }), 404
        
        # Verify transaction exists
        transaction = TransactionDB.get_transaction(data['transaction_id'])
        if not transaction:
            return jsonify({
                'success': False,
                'message': 'Transaction not found'
            }), 404
        
        # Process payment
        payment_method = data.get('payment_method', 'credit_card')
        payment_result = payment_service.process_payment(
            customer_id=data['customer_id'],
            transaction_id=data['transaction_id'],
            amount=data['amount'],
            payment_method=payment_method
        )
        
        # Update transaction status based on payment result
        if payment_result['success']:
            TransactionDB.update_transaction_status(
                data['transaction_id'],
                'completed',
                payment_result['reference_id']
            )
        else:
            TransactionDB.update_transaction_status(
                data['transaction_id'],
                'failed'
            )
        
        return jsonify({
            'success': payment_result['success'],
            'message': payment_result['message'],
            'payment': payment_result
        }), (200 if payment_result['success'] else 400)
    
    except Exception as e:
        print(f"Error processing payment: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'message': f'Error processing payment: {str(e)}'
        }), 500


@app.route('/api/payments/pending', methods=['GET'])
@token_required
def get_pending_payments():
    """Get all pending payments."""
    try:
        transactions = TransactionDB.get_pending_transactions()
        
        return jsonify({
            'success': True,
            'count': len(transactions),
            'transactions': transactions
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error retrieving pending payments: {str(e)}'
        }), 500


@app.route('/api/payments/completed', methods=['GET'])
@token_required
def get_completed_payments():
    """Get all completed payments."""
    try:
        transactions = TransactionDB.get_completed_transactions()
        
        return jsonify({
            'success': True,
            'count': len(transactions),
            'transactions': transactions
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error retrieving completed payments: {str(e)}'
        }), 500


# ==================== Health Check ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    }), 200


# ==================== Admin Routes ====================

@app.route('/api/admin/roles', methods=['GET'])
@token_required
@admin_required()
def get_roles():
    """Get all roles."""
    try:
        roles = RoleDB.get_all_roles()
        
        # Get permissions for each role
        for role in roles:
            role['permissions'] = RoleDB.get_role_permissions(role['role_id'])
        
        return jsonify({
            'success': True,
            'roles': roles
        }), 200
    except Exception as e:
        print(f"Error getting roles: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/roles', methods=['POST'])
@token_required
@admin_required()
def create_role():
    """Create a new role."""
    try:
        data = request.get_json()
        
        if 'role_name' not in data:
            return jsonify({
                'success': False,
                'message': 'role_name is required'
            }), 400
        
        role_id = RoleDB.create_role(
            role_name=data['role_name'],
            description=data.get('description', ''),
            is_system=False
        )
        
        return jsonify({
            'success': True,
            'message': 'Role created successfully',
            'role_id': role_id
        }), 201
    except Exception as e:
        print(f"Error creating role: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/roles/<int:role_id>/permissions', methods=['POST'])
@token_required
@admin_required()
def assign_permission_to_role(role_id):
    """Assign a permission to a role."""
    try:
        data = request.get_json()
        
        if 'permission_name' not in data:
            return jsonify({
                'success': False,
                'message': 'permission_name is required'
            }), 400
        
        permission = PermissionDB.get_permission_by_name(data['permission_name'])
        if not permission:
            return jsonify({
                'success': False,
                'message': 'Permission not found'
            }), 404
        
        success = RoleDB.assign_permission_to_role(role_id, permission['permission_id'])
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Permission assigned successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Permission already assigned or error occurred'
            }), 400
    except Exception as e:
        print(f"Error assigning permission: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/roles/<int:role_id>/permissions/<int:permission_id>', methods=['DELETE'])
@token_required
@admin_required()
def remove_permission_from_role(role_id, permission_id):
    """Remove a permission from a role."""
    try:
        success = RoleDB.remove_permission_from_role(role_id, permission_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Permission removed successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Permission not found or error occurred'
            }), 404
    except Exception as e:
        print(f"Error removing permission: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/permissions', methods=['GET'])
@token_required
@admin_required()
def get_permissions():
    """Get all permissions grouped by category."""
    try:
        permissions = PermissionDB.get_all_permissions()
        
        # Group by category
        grouped = {}
        for perm in permissions:
            category = perm['category']
            if category not in grouped:
                grouped[category] = []
            grouped[category].append(perm)
        
        return jsonify({
            'success': True,
            'permissions': grouped
        }), 200
    except Exception as e:
        print(f"Error getting permissions: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/users', methods=['GET'])
@token_required
@admin_required()
def get_all_users():
    """Get all users with their roles."""
    try:
        users = UserDB.get_all_users()
        
        # Get roles for each user
        for user in users:
            user['roles'] = UserRoleDB.get_user_roles(user['user_id'])
            # Remove sensitive data
            user.pop('password_hash', None)
        
        return jsonify({
            'success': True,
            'users': users
        }), 200
    except Exception as e:
        print(f"Error getting users: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/users/<int:user_id>', methods=['GET'])
@token_required
@admin_required()
def get_user_details(user_id):
    """Get a user's details and roles."""
    try:
        user = UserDB.get_user_by_id(user_id)
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        user['roles'] = UserRoleDB.get_user_roles(user_id)
        user['permissions'] = UserRoleDB.get_user_permissions(user_id)
        user.pop('password_hash', None)
        
        return jsonify({
            'success': True,
            'user': user
        }), 200
    except Exception as e:
        print(f"Error getting user details: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/users/<int:user_id>/roles', methods=['POST'])
@token_required
@admin_required()
def assign_role_to_user(user_id):
    """Assign a role to a user."""
    try:
        data = request.get_json()
        
        if 'role_id' not in data:
            return jsonify({
                'success': False,
                'message': 'role_id is required'
            }), 400
        
        current_user = get_current_user()
        success = UserRoleDB.assign_role_to_user(user_id, data['role_id'], current_user['user_id'])
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Role assigned successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Role already assigned or error occurred'
            }), 400
    except Exception as e:
        print(f"Error assigning role: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/users/<int:user_id>/roles/<int:role_id>', methods=['DELETE'])
@token_required
@admin_required()
def remove_role_from_user(user_id, role_id):
    """Remove a role from a user."""
    try:
        success = UserRoleDB.remove_role_from_user(user_id, role_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Role removed successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Role not found or error occurred'
            }), 404
    except Exception as e:
        print(f"Error removing role: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/users/<int:user_id>/status', methods=['PATCH'])
@token_required
@admin_required()
def toggle_user_status(user_id):
    """Toggle user active/inactive status."""
    try:
        data = request.get_json()
        
        if 'is_active' not in data:
            return jsonify({
                'success': False,
                'message': 'is_active is required'
            }), 400
        
        success = UserDB.update_user(user_id, is_active=data['is_active'])
        
        if success:
            return jsonify({
                'success': True,
                'message': 'User status updated successfully'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'User not found or error occurred'
            }), 404
    except Exception as e:
        print(f"Error updating user status: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


@app.route('/api/admin/settings', methods=['GET'])
@token_required
@admin_required()
def get_admin_settings():
    """Get system settings and configuration."""
    try:
        settings = {
            'system_name': 'Landscaping Manager',
            'version': '1.0.0',
            'max_users': None,
            'require_email_verification': False,
            'password_min_length': 8,
            'token_expiry_hours': 24,
            'roles': {
                'administrator': 'Full system access with all permissions',
                'manager': 'Manage customers and payments',
                'employee': 'Standard employee access',
                'reader': 'Read-only access to reports and data'
            },
            'access_levels': [
                {
                    'level': 'administrator',
                    'description': 'Full system access',
                    'permissions': 'All'
                },
                {
                    'level': 'manager',
                    'description': 'Can manage customers and payments',
                    'permissions': 'Customer management, Payment processing, Reports'
                },
                {
                    'level': 'employee',
                    'description': 'Standard employee with customer and transaction access',
                    'permissions': 'View/Create customers, View/Create transactions'
                },
                {
                    'level': 'reader',
                    'description': 'Read-only access to reports and data',
                    'permissions': 'View reports, View customer data'
                }
            ]
        }
        
        return jsonify({
            'success': True,
            'settings': settings
        }), 200
    except Exception as e:
        print(f"Error getting settings: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


# ==================== Error Handlers ====================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'success': False,
        'message': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
