"""Admin management module for role and permission handling."""

from database import get_db
from typing import Optional, List, Dict, Any
from functools import wraps
from flask import jsonify


class PermissionDB:
    """Database operations for permissions."""
    
    @staticmethod
    def create_permission(permission_name: str, description: str = "", 
                        category: str = "general") -> int:
        """Create a new permission."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO permissions (permission_name, description, category)
                VALUES (?, ?, ?)
            ''', (permission_name, description, category))
            return cursor.lastrowid
    
    @staticmethod
    def get_all_permissions() -> List[Dict[str, Any]]:
        """Get all permissions."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM permissions ORDER BY category, permission_name')
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_permission_by_name(permission_name: str) -> Optional[Dict[str, Any]]:
        """Get a permission by name."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM permissions WHERE permission_name = ?', 
                         (permission_name,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def delete_permission(permission_id: int) -> bool:
        """Delete a permission."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM permissions WHERE permission_id = ?', 
                         (permission_id,))
            return cursor.rowcount > 0


class RoleDB:
    """Database operations for roles."""
    
    @staticmethod
    def create_role(role_name: str, description: str = "", 
                   is_system: bool = False) -> int:
        """Create a new role."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO roles (role_name, description, is_system)
                VALUES (?, ?, ?)
            ''', (role_name, description, is_system))
            return cursor.lastrowid
    
    @staticmethod
    def get_all_roles() -> List[Dict[str, Any]]:
        """Get all roles."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM roles ORDER BY role_name')
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_role_by_name(role_name: str) -> Optional[Dict[str, Any]]:
        """Get a role by name."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM roles WHERE role_name = ?', (role_name,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    @staticmethod
    def get_role_permissions(role_id: int) -> List[Dict[str, Any]]:
        """Get all permissions for a role."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT p.* FROM permissions p
                JOIN role_permissions rp ON p.permission_id = rp.permission_id
                WHERE rp.role_id = ?
                ORDER BY p.category, p.permission_name
            ''', (role_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def assign_permission_to_role(role_id: int, permission_id: int) -> bool:
        """Assign a permission to a role."""
        with get_db() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO role_permissions (role_id, permission_id)
                    VALUES (?, ?)
                ''', (role_id, permission_id))
                return True
            except Exception:
                return False
    
    @staticmethod
    def remove_permission_from_role(role_id: int, permission_id: int) -> bool:
        """Remove a permission from a role."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM role_permissions
                WHERE role_id = ? AND permission_id = ?
            ''', (role_id, permission_id))
            return cursor.rowcount > 0
    
    @staticmethod
    def delete_role(role_id: int) -> bool:
        """Delete a role (only if not system role)."""
        with get_db() as conn:
            cursor = conn.cursor()
            # Check if it's a system role
            cursor.execute('SELECT is_system FROM roles WHERE role_id = ?', (role_id,))
            row = cursor.fetchone()
            if row and row['is_system']:
                return False
            
            # Delete role permissions first
            cursor.execute('DELETE FROM role_permissions WHERE role_id = ?', (role_id,))
            # Delete user roles
            cursor.execute('DELETE FROM user_roles WHERE role_id = ?', (role_id,))
            # Delete role
            cursor.execute('DELETE FROM roles WHERE role_id = ?', (role_id,))
            return cursor.rowcount > 0


class UserRoleDB:
    """Database operations for user roles."""
    
    @staticmethod
    def assign_role_to_user(user_id: int, role_id: int, assigned_by: int) -> bool:
        """Assign a role to a user."""
        with get_db() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO user_roles (user_id, role_id, assigned_by)
                    VALUES (?, ?, ?)
                ''', (user_id, role_id, assigned_by))
                return True
            except Exception:
                return False
    
    @staticmethod
    def get_user_roles(user_id: int) -> List[Dict[str, Any]]:
        """Get all roles for a user."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT r.* FROM roles r
                JOIN user_roles ur ON r.role_id = ur.role_id
                WHERE ur.user_id = ?
                ORDER BY r.role_name
            ''', (user_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_user_permissions(user_id: int) -> List[str]:
        """Get all permissions for a user (via their roles)."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DISTINCT p.permission_name FROM permissions p
                JOIN role_permissions rp ON p.permission_id = rp.permission_id
                JOIN user_roles ur ON rp.role_id = ur.role_id
                WHERE ur.user_id = ?
            ''', (user_id,))
            return [row['permission_name'] for row in cursor.fetchall()]
    
    @staticmethod
    def remove_role_from_user(user_id: int, role_id: int) -> bool:
        """Remove a role from a user."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM user_roles
                WHERE user_id = ? AND role_id = ?
            ''', (user_id, role_id))
            return cursor.rowcount > 0
    
    @staticmethod
    def has_permission(user_id: int, permission_name: str) -> bool:
        """Check if a user has a specific permission."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) as count FROM permissions p
                JOIN role_permissions rp ON p.permission_id = rp.permission_id
                JOIN user_roles ur ON rp.role_id = ur.role_id
                WHERE ur.user_id = ? AND p.permission_name = ?
            ''', (user_id, permission_name))
            row = cursor.fetchone()
            return row['count'] > 0 if row else False


def admin_required(permission_name: str = None):
    """Decorator to require admin role or specific permission."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from auth import get_current_user
            
            user = get_current_user()
            if not user:
                return jsonify({'success': False, 'message': 'Unauthorized'}), 401
            
            # Check if user is admin
            if user.get('role') != 'admin':
                return jsonify({'success': False, 'message': 'Admin access required'}), 403
            
            # If specific permission is required, check it
            if permission_name:
                if not UserRoleDB.has_permission(user['user_id'], permission_name):
                    return jsonify({'success': False, 'message': f'Permission "{permission_name}" required'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def init_default_permissions_and_roles():
    """Initialize default permissions and roles in the database."""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Define default permissions
        permissions = [
            ('view_customers', 'View customer information', 'customers'),
            ('create_customer', 'Create new customers', 'customers'),
            ('edit_customer', 'Edit customer information', 'customers'),
            ('delete_customer', 'Delete customers', 'customers'),
            ('view_transactions', 'View payment transactions', 'payments'),
            ('create_transaction', 'Create new transactions', 'payments'),
            ('process_payment', 'Process customer payments', 'payments'),
            ('view_reports', 'View business reports and analytics', 'reports'),
            ('manage_services', 'Create and modify service offerings', 'services'),
            ('manage_users', 'Create and manage user accounts', 'admin'),
            ('manage_roles', 'Create and manage roles', 'admin'),
            ('manage_permissions', 'Assign permissions to roles', 'admin'),
            ('view_audit_logs', 'View system audit logs', 'admin'),
            ('system_settings', 'Modify system settings', 'admin'),
        ]
        
        for perm_name, description, category in permissions:
            existing = cursor.execute(
                'SELECT * FROM permissions WHERE permission_name = ?', 
                (perm_name,)
            ).fetchone()
            if not existing:
                cursor.execute('''
                    INSERT INTO permissions (permission_name, description, category)
                    VALUES (?, ?, ?)
                ''', (perm_name, description, category))
        
        # Define default roles
        roles = [
            ('administrator', 'Full system access with all permissions', True),
            ('manager', 'Manage customers and payments', False),
            ('employee', 'Standard employee access', False),
            ('reader', 'Read-only access to reports and data', False),
        ]
        
        for role_name, description, is_system in roles:
            existing = cursor.execute(
                'SELECT * FROM roles WHERE role_name = ?', 
                (role_name,)
            ).fetchone()
            if not existing:
                cursor.execute('''
                    INSERT INTO roles (role_name, description, is_system)
                    VALUES (?, ?, ?)
                ''', (role_name, description, is_system))
        
        # Assign permissions to roles
        admin_role = cursor.execute('SELECT role_id FROM roles WHERE role_name = ?', 
                                    ('administrator',)).fetchone()
        manager_role = cursor.execute('SELECT role_id FROM roles WHERE role_name = ?', 
                                     ('manager',)).fetchone()
        employee_role = cursor.execute('SELECT role_id FROM roles WHERE role_name = ?', 
                                      ('employee',)).fetchone()
        reader_role = cursor.execute('SELECT role_id FROM roles WHERE role_name = ?', 
                                    ('reader',)).fetchone()
        
        if admin_role:
            # Admin gets all permissions
            all_perms = cursor.execute('SELECT permission_id FROM permissions').fetchall()
            for perm in all_perms:
                try:
                    cursor.execute('''
                        INSERT INTO role_permissions (role_id, permission_id)
                        VALUES (?, ?)
                    ''', (admin_role['role_id'], perm['permission_id']))
                except:
                    pass
        
        if manager_role:
            # Manager can manage customers and payments
            manager_perms = [
                'view_customers', 'create_customer', 'edit_customer',
                'view_transactions', 'create_transaction', 'process_payment',
                'view_reports', 'manage_services'
            ]
            for perm_name in manager_perms:
                perm = cursor.execute(
                    'SELECT permission_id FROM permissions WHERE permission_name = ?', 
                    (perm_name,)
                ).fetchone()
                if perm:
                    try:
                        cursor.execute('''
                            INSERT INTO role_permissions (role_id, permission_id)
                            VALUES (?, ?)
                        ''', (manager_role['role_id'], perm['permission_id']))
                    except:
                        pass
        
        if employee_role:
            # Employee can view and create customers/transactions
            employee_perms = [
                'view_customers', 'create_customer', 'edit_customer',
                'view_transactions', 'create_transaction'
            ]
            for perm_name in employee_perms:
                perm = cursor.execute(
                    'SELECT permission_id FROM permissions WHERE permission_name = ?', 
                    (perm_name,)
                ).fetchone()
                if perm:
                    try:
                        cursor.execute('''
                            INSERT INTO role_permissions (role_id, permission_id)
                            VALUES (?, ?)
                        ''', (employee_role['role_id'], perm['permission_id']))
                    except:
                        pass
        
        if reader_role:
            # Reader can only view reports
            reader_perms = ['view_reports', 'view_customers', 'view_transactions']
            for perm_name in reader_perms:
                perm = cursor.execute(
                    'SELECT permission_id FROM permissions WHERE permission_name = ?', 
                    (perm_name,)
                ).fetchone()
                if perm:
                    try:
                        cursor.execute('''
                            INSERT INTO role_permissions (role_id, permission_id)
                            VALUES (?, ?)
                        ''', (reader_role['role_id'], perm['permission_id']))
                    except:
                        pass

def create_default_admin():
    """Create a default admin account if it doesn't exist."""
    from auth import UserDB
    
    # Check if admin user already exists
    existing_admin = UserDB.get_user_by_username('admin')
    if existing_admin:
        return  # Already exists, don't create again
    
    # Create default admin account
    success, message, user_id = UserDB.create_user(
        username='admin',
        email='admin@landscaping-manager.local',
        password='admin12345',  # Minimum 8 characters
        first_name='Admin',
        last_name='User',
        role='admin'
    )
    
    if success:
        print(f"Default admin account created (user_id: {user_id})")
    else:
        print(f"Could not create default admin account: {message}")