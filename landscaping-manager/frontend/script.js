// ========== Configuration ==========

// Use http://127.0.0.1:5000/api for backend API calls
// This works whether frontend is served from http://localhost:8000 or opened as file://
const API_BASE_URL = 'http://127.0.0.1:5000/api';
let currentCustomerId = null;
let authToken = null;
let currentUser = null;

// ========== Initialization ==========

document.addEventListener('DOMContentLoaded', function() {
    // Check if user is already logged in
    const savedToken = localStorage.getItem('authToken');
    if (savedToken) {
        authToken = savedToken;
        validateTokenAndLoadApp();
    } else {
        setupAuthForms();
    }
});

function setupAuthForms() {
    document.getElementById('loginFormElement').addEventListener('submit', handleLogin);
    document.getElementById('signupFormElement').addEventListener('submit', handleSignup);
}

function toggleAuthForm() {
    document.getElementById('loginForm').classList.toggle('active');
    document.getElementById('signupForm').classList.toggle('active');
}

// ========== Authentication Functions ==========

async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const result = await apiCall('/auth/login', 'POST', {
            username: username,
            password: password
        });
        
        if (result.success) {
            authToken = result.token;
            currentUser = result.user;
            localStorage.setItem('authToken', authToken);
            
            showMessage('loginMessage', `Welcome, ${result.user.first_name}!`, 'success');
            setTimeout(() => {
                loadApp();
            }, 1000);
        } else {
            showMessage('loginMessage', `Error: ${result.message}`, 'error');
        }
    } catch (error) {
        showMessage('loginMessage', `Error: ${error.message}`, 'error');
    }
}

async function handleSignup(e) {
    e.preventDefault();
    
    const formData = {
        first_name: document.getElementById('signupFirstName').value,
        last_name: document.getElementById('signupLastName').value,
        email: document.getElementById('signupEmail').value,
        username: document.getElementById('signupUsername').value,
        password: document.getElementById('signupPassword').value
    };
    
    try {
        const result = await apiCall('/auth/signup', 'POST', formData);
        
        if (result.success) {
            showMessage('signupMessage', `Account created! You can now login.`, 'success');
            setTimeout(() => {
                toggleAuthForm();
                document.getElementById('signupFormElement').reset();
            }, 1000);
        } else {
            showMessage('signupMessage', `Error: ${result.message}`, 'error');
        }
    } catch (error) {
        showMessage('signupMessage', `Error: ${error.message}`, 'error');
    }
}

async function validateTokenAndLoadApp() {
    try {
        const result = await apiCall('/auth/me', 'GET');
        if (result.success) {
            currentUser = result.user;
            loadApp();
        } else {
            // Token is invalid
            localStorage.removeItem('authToken');
            authToken = null;
            location.reload();
        }
    } catch (error) {
        localStorage.removeItem('authToken');
        authToken = null;
        location.reload();
    }
}

function loadApp() {
    document.getElementById('authContainer').style.display = 'none';
    document.getElementById('appContainer').style.display = 'flex';
    
    // Update current user display
    if (currentUser) {
        document.getElementById('currentUser').textContent = 
            `${currentUser.first_name} ${currentUser.last_name}`;
    }
    
    // Check if user has admin access
    checkAdminAccess();
    
    // Initialize app
    showSection('dashboard');
    loadDashboard();
    loadServices();
    
    // Setup event listeners
    document.getElementById('registerForm').addEventListener('submit', handleRegisterSubmit);
    document.getElementById('paymentForm').addEventListener('submit', handlePaymentSubmit);
    document.getElementById('searchQuery').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') searchCustomers();
    });
}

async function logout() {
    try {
        await apiCall('/auth/logout', 'POST');
    } catch (error) {
        console.error('Logout error:', error);
    } finally {
        localStorage.removeItem('authToken');
        authToken = null;
        currentUser = null;
        location.reload();
    }
}

// ========== Navigation ==========

function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Show selected section
    document.getElementById(sectionId).classList.add('active');
    
    // Load data for specific sections
    if (sectionId === 'dashboard') {
        loadDashboard();
    } else if (sectionId === 'payments') {
        loadPendingPayments();
        loadCompletedPayments();
    }
}

// ========== API Calls ==========

async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            }
        };
        
        // Add auth token if available
        if (authToken) {
            options.headers['Authorization'] = `Bearer ${authToken}`;
        }
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
        const result = await response.json();
        
        // If unauthorized, redirect to login
        if (response.status === 401) {
            localStorage.removeItem('authToken');
            authToken = null;
            location.reload();
        }
        
        if (!response.ok) {
            throw new Error(result.message || `API error: ${response.status}`);
        }
        
        return result;
    } catch (error) {
        console.error('API call failed:', error);
        throw error;
    }
}

// ========== Dashboard ==========

async function loadDashboard() {
    try {
        // Load customers
        const customersResult = await apiCall('/customers');
        document.getElementById('totalCustomers').textContent = customersResult.count || 0;
        
        // Load payments
        const pendingResult = await apiCall('/payments/pending');
        document.getElementById('pendingPayments').textContent = pendingResult.count || 0;
        
        const completedResult = await apiCall('/payments/completed');
        document.getElementById('completedPayments').textContent = completedResult.count || 0;
        
        // Calculate total revenue
        let totalRevenue = 0;
        if (completedResult.transactions) {
            totalRevenue = completedResult.transactions.reduce((sum, t) => sum + (t.amount || 0), 0);
        }
        document.getElementById('totalRevenue').textContent = `$${totalRevenue.toFixed(2)}`;
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// ========== Services ==========

async function loadServices() {
    try {
        const result = await apiCall('/services');
        const serviceSelect = document.getElementById('paymentServiceId');
        
        if (result.services && result.services.length > 0) {
            serviceSelect.innerHTML = '<option value="">-- Select Service --</option>';
            result.services.forEach(service => {
                const option = document.createElement('option');
                option.value = service.service_id;
                option.textContent = `${service.service_name} ($${service.base_price.toFixed(2)})`;
                option.dataset.price = service.base_price;
                serviceSelect.appendChild(option);
            });
            
            // Update amount when service is selected
            serviceSelect.addEventListener('change', function() {
                const selectedOption = this.options[this.selectedIndex];
                if (selectedOption.dataset.price) {
                    document.getElementById('paymentAmount').value = selectedOption.dataset.price;
                }
            });
        }
    } catch (error) {
        console.error('Error loading services:', error);
    }
}

// ========== Customer Registration ==========

async function handleRegisterSubmit(e) {
    e.preventDefault();
    
    const formData = {
        first_name: document.getElementById('firstName').value,
        last_name: document.getElementById('lastName').value,
        email: document.getElementById('email').value,
        phone_number: document.getElementById('phone').value,
        service_address: document.getElementById('serviceAddress').value,
        billing_address: document.getElementById('billingAddress').value,
        service_type: document.getElementById('serviceType').value
    };
    
    try {
        const result = await apiCall('/customers', 'POST', formData);
        
        showMessage('registerMessage', `Customer registered successfully! Customer ID: ${result.customer_ref_id}`, 'success');
        document.getElementById('registerForm').reset();
        
        // Reload dashboard
        setTimeout(() => {
            loadDashboard();
        }, 1000);
    } catch (error) {
        showMessage('registerMessage', `Error: ${error.message}`, 'error');
    }
}

// ========== Customer Search ==========

async function searchCustomers() {
    const query = document.getElementById('searchQuery').value.trim();
    
    if (!query) {
        showMessage('searchResults', 'Please enter a search term', 'error');
        return;
    }
    
    try {
        const result = await apiCall('/customers/search', 'POST', { query: query });
        displayCustomers(result.customers || []);
    } catch (error) {
        showMessage('searchResults', `Error: ${error.message}`, 'error');
    }
}

async function listAllCustomers() {
    try {
        const result = await apiCall('/customers');
        displayCustomers(result.customers || []);
    } catch (error) {
        showMessage('searchResults', `Error: ${error.message}`, 'error');
    }
}

function displayCustomers(customers) {
    const container = document.getElementById('searchResults');
    
    if (!customers || customers.length === 0) {
        container.innerHTML = '<div class="empty-state">No customers found</div>';
        return;
    }
    
    let html = '<table><thead><tr><th>Customer ID</th><th>Name</th><th>Email</th><th>Phone</th><th>Service Type</th><th>Action</th></tr></thead><tbody>';
    
    customers.forEach(customer => {
        html += `
            <tr>
                <td><strong>${customer.customer_ref_id || 'N/A'}</strong></td>
                <td><span class="customer-link" onclick="viewCustomerDetails(${customer.customer_id})">${customer.first_name} ${customer.last_name}</span></td>
                <td>${customer.email}</td>
                <td>${customer.phone_number}</td>
                <td>${customer.service_type}</td>
                <td>
                    <button class="btn btn-small btn-primary" onclick="viewCustomerDetails(${customer.customer_id})">View</button>
                </td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

// ========== Customer Details Modal ==========

async function viewCustomerDetails(customerId) {
    try {
        const customerResult = await apiCall(`/customers/${customerId}`);
        const customer = customerResult.customer;
        
        let detailsHtml = `
            <div class="detail-group">
                <div class="detail-label">Customer ID:</div>
                <div class="detail-value"><strong>${customer.customer_ref_id || 'N/A'}</strong></div>
            </div>
            <div class="detail-group">
                <div class="detail-label">Full Name:</div>
                <div class="detail-value">${customer.first_name} ${customer.last_name}</div>
            </div>
            <div class="detail-group">
                <div class="detail-label">Email:</div>
                <div class="detail-value">${customer.email}</div>
            </div>
            <div class="detail-group">
                <div class="detail-label">Phone:</div>
                <div class="detail-value">${customer.phone_number}</div>
            </div>
            <div class="detail-group">
                <div class="detail-label">Service Address:</div>
                <div class="detail-value">${customer.service_address}</div>
            </div>
            <div class="detail-group">
                <div class="detail-label">Billing Address:</div>
                <div class="detail-value">${customer.billing_address}</div>
            </div>
            <div class="detail-group">
                <div class="detail-label">Service Type:</div>
                <div class="detail-value">${customer.service_type}</div>
            </div>
            <div class="detail-group">
                <div class="detail-label">Registration Date:</div>
                <div class="detail-value">${new Date(customer.registration_date).toLocaleDateString()}</div>
            </div>
        `;
        
        document.getElementById('customerDetails').innerHTML = detailsHtml;
        
        // Load transactions
        const transactionsResult = await apiCall(`/customers/${customerId}/transactions`);
        let transactionsHtml = '<div class="customer-transactions"><h3>Transaction History</h3>';
        
        if (transactionsResult.transactions && transactionsResult.transactions.length > 0) {
            transactionsHtml += '<table><thead><tr><th>Date</th><th>Service</th><th>Amount</th><th>Status</th></tr></thead><tbody>';
            transactionsResult.transactions.forEach(transaction => {
                const statusClass = transaction.payment_status === 'completed' ? 'status-completed' : 'status-pending';
                transactionsHtml += `
                    <tr>
                        <td>${new Date(transaction.transaction_date).toLocaleDateString()}</td>
                        <td>${transaction.service_name}</td>
                        <td>$${transaction.amount.toFixed(2)}</td>
                        <td><span class="status-badge ${statusClass}">${transaction.payment_status}</span></td>
                    </tr>
                `;
            });
            transactionsHtml += '</tbody></table>';
        } else {
            transactionsHtml += '<p>No transactions yet</p>';
        }
        
        transactionsHtml += '</div>';
        document.getElementById('customerTransactions').innerHTML = transactionsHtml;
        
        // Show modal
        document.getElementById('customerModal').classList.add('show');
        currentCustomerId = customerId;
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

function closeModal() {
    document.getElementById('customerModal').classList.remove('show');
    currentCustomerId = null;
}

// ========== Payments ==========

async function handlePaymentSubmit(e) {
    e.preventDefault();
    
    const customerRefId = document.getElementById('paymentCustomerId').value.trim().toUpperCase();
    const serviceId = parseInt(document.getElementById('paymentServiceId').value);
    const amount = parseFloat(document.getElementById('paymentAmount').value);
    const paymentMethod = document.getElementById('paymentMethod').value;
    
    try {
        // Look up customer by reference ID
        const customerSearchResult = await apiCall(`/customers/search?query=${encodeURIComponent(customerRefId)}`, 'GET');
        
        if (!customerSearchResult.customers || customerSearchResult.customers.length === 0) {
            alert('Customer not found. Please check the customer ID.');
            return;
        }
        
        const customer = customerSearchResult.customers[0];
        const customerId = customer.customer_id;
        
        // Create transaction first
        const transactionResult = await apiCall('/transactions', 'POST', {
            customer_id: customerId,
            service_id: serviceId,
            amount: amount,
            payment_method: paymentMethod
        });
        
        const transactionId = transactionResult.transaction_id;
        
        // Process payment
        const paymentResult = await apiCall('/payments/process', 'POST', {
            customer_id: customerId,
            transaction_id: transactionId,
            amount: amount,
            payment_method: paymentMethod
        });
        
        if (paymentResult.success) {
            showMessage('paymentMessage', `Payment processed successfully! Reference: ${paymentResult.payment.reference_id}`, 'success');
        } else {
            showMessage('paymentMessage', `Payment failed: ${paymentResult.message}`, 'error');
        }
        
        document.getElementById('paymentForm').reset();
        loadDashboard();
        loadPendingPayments();
        loadCompletedPayments();
    } catch (error) {
        showMessage('paymentMessage', `Error: ${error.message}`, 'error');
    }
}

async function loadPendingPayments() {
    try {
        const result = await apiCall('/payments/pending');
        displayPaymentTable('pendingTable', result.transactions || []);
    } catch (error) {
        console.error('Error loading pending payments:', error);
        document.getElementById('pendingTable').innerHTML = `<p class="error">Error: ${error.message}</p>`;
    }
}

async function loadCompletedPayments() {
    try {
        const result = await apiCall('/payments/completed');
        displayPaymentTable('completedTable', result.transactions || []);
    } catch (error) {
        console.error('Error loading completed payments:', error);
        document.getElementById('completedTable').innerHTML = `<p class="error">Error: ${error.message}</p>`;
    }
}

function displayPaymentTable(containerId, transactions) {
    const container = document.getElementById(containerId);
    
    if (!transactions || transactions.length === 0) {
        container.innerHTML = '<div class="empty-state">No transactions</div>';
        return;
    }
    
    let html = '<table><thead><tr><th>Date</th><th>Customer</th><th>Service</th><th>Amount</th><th>Status</th><th>Reference</th></tr></thead><tbody>';
    
    transactions.forEach(transaction => {
        const statusClass = transaction.payment_status === 'completed' ? 'status-completed' : (transaction.payment_status === 'failed' ? 'status-failed' : 'status-pending');
        html += `
            <tr>
                <td>${new Date(transaction.transaction_date).toLocaleDateString()}</td>
                <td>${transaction.first_name} ${transaction.last_name}</td>
                <td>${transaction.service_name}</td>
                <td>$${transaction.amount.toFixed(2)}</td>
                <td><span class="status-badge ${statusClass}">${transaction.payment_status}</span></td>
                <td>${transaction.payment_reference || '-'}</td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}

function showPaymentTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
}

// ========== Utility Functions ==========

function showMessage(elementId, message, type) {
    const element = document.getElementById(elementId);
    element.textContent = message;
    element.className = `message show ${type}`;
    
    if (type === 'success') {
        setTimeout(() => {
            element.classList.remove('show');
        }, 5000);
    }
}

// Close modal when clicking outside of it
window.onclick = function(event) {
    const modal = document.getElementById('customerModal');
    if (event.target === modal) {
        closeModal();
    }
}

// ========== Export Functions ==========

function exportToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    const csv = [];
    
    const rows = table.querySelectorAll('tr');
    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const csvRow = [];
        cols.forEach(col => {
            csvRow.push('"' + col.textContent.replace(/"/g, '""') + '"');
        });
        csv.push(csvRow.join(','));
    });
    
    const csvContent = csv.join('\n');
    const link = document.createElement('a');
    link.href = 'data:text/csv;charset=utf-8,' + encodeURIComponent(csvContent);
    link.download = filename;
    link.click();
}
// ========== Admin Functions ==========

let currentSelectedRole = null;

function showAdminTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.admin-tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.admin-tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    const tab = document.getElementById(tabName);
    if (tab) {
        tab.classList.add('active');
    }
    
    // Add active class to clicked button
    event.target.classList.add('active');
    
    // Load tab-specific data
    if (tabName === 'settings') {
        loadAdminSettings();
    } else if (tabName === 'roles') {
        loadRolesAndPermissions();
    } else if (tabName === 'users') {
        loadUsersForAdmin();
    }
}

async function loadAdminSettings() {
    try {
        const result = await apiCall('/admin/settings', 'GET');
        const settings = result.settings;
        
        let html = `
            <div class="settings-group">
                <h4>System Information</h4>
                <table>
                    <tr>
                        <td><strong>System Name:</strong></td>
                        <td>${settings.system_name}</td>
                    </tr>
                    <tr>
                        <td><strong>Version:</strong></td>
                        <td>${settings.version}</td>
                    </tr>
                    <tr>
                        <td><strong>Password Min Length:</strong></td>
                        <td>${settings.password_min_length} characters</td>
                    </tr>
                    <tr>
                        <td><strong>Token Expiry:</strong></td>
                        <td>${settings.token_expiry_hours} hours</td>
                    </tr>
                </table>
            </div>

            <div class="settings-group">
                <h4>Available Access Levels</h4>
        `;
        
        settings.access_levels.forEach(level => {
            html += `
                <div class="access-level">
                    <div class="access-level-title">
                        <span class="access-level-badge">${level.level.toUpperCase()}</span>
                        ${level.description}
                    </div>
                    <div class="access-level-permissions">
                        <strong>Permissions:</strong> ${level.permissions}
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
        
        document.getElementById('settingsContainer').innerHTML = html;
    } catch (error) {
        showMessage('adminMessage', `Error loading settings: ${error.message}`, 'error');
    }
}

async function loadRolesAndPermissions() {
    try {
        const rolesResult = await apiCall('/admin/roles', 'GET');
        const roles = rolesResult.roles || [];
        
        let html = '';
        roles.forEach(role => {
            html += `
                <div class="role-item" onclick="selectRole(${role.role_id}, '${role.role_name}')">
                    <div class="role-item-name">${role.role_name}</div>
                    <div class="role-item-desc">${role.description || 'No description'}</div>
                </div>
            `;
        });
        
        document.getElementById('rolesList').innerHTML = html;
    } catch (error) {
        showMessage('adminMessage', `Error loading roles: ${error.message}`, 'error');
    }
}

async function selectRole(roleId, roleName) {
    currentSelectedRole = roleId;
    
    // Update UI
    document.querySelectorAll('.role-item').forEach(item => {
        item.classList.remove('active');
    });
    event.currentTarget.classList.add('active');
    
    // Show role permissions info
    document.getElementById('selectedRoleInfo').style.display = 'block';
    document.getElementById('noRoleSelected').style.display = 'none';
    document.getElementById('selectedRoleName').textContent = roleName;
    
    // Load permissions for this role
    try {
        const result = await apiCall(`/admin/roles`, 'GET');
        const roles = result.roles || [];
        const selectedRole = roles.find(r => r.role_id === roleId);
        
        if (selectedRole) {
            let permissionsHtml = '';
            selectedRole.permissions.forEach(perm => {
                permissionsHtml += `
                    <div class="permission-item">
                        <span>${perm.permission_name}</span>
                        <button class="permission-remove-btn" onclick="removePermissionFromRole(${roleId}, ${perm.permission_id})">×</button>
                    </div>
                `;
            });
            
            document.getElementById('rolePermissionsList').innerHTML = permissionsHtml || '<p>No permissions assigned</p>';
        }
    } catch (error) {
        console.error('Error loading role permissions:', error);
    }
}

async function removePermissionFromRole(roleId, permissionId) {
    if (!confirm('Remove this permission from the role?')) return;
    
    try {
        await apiCall(`/admin/roles/${roleId}/permissions/${permissionId}`, 'DELETE');
        showMessage('adminMessage', 'Permission removed successfully', 'success');
        selectRole(currentSelectedRole, document.getElementById('selectedRoleName').textContent);
    } catch (error) {
        showMessage('adminMessage', `Error: ${error.message}`, 'error');
    }
}

function showAddPermissionForm() {
    // Placeholder for adding permissions
    alert('Add permission form - to be implemented');
}

async function loadUsersForAdmin() {
    try {
        const result = await apiCall('/admin/users', 'GET');
        const users = result.users || [];
        
        let html = '<div class="list-container">';
        users.forEach(user => {
            const rolesList = user.roles.map(r => r.role_name).join(', ') || 'No roles';
            html += `
                <div class="user-item">
                    <div class="user-info">
                        <div class="user-name">${user.first_name} ${user.last_name}</div>
                        <div class="user-role">${user.username} | ${rolesList}</div>
                    </div>
                    <div class="user-actions">
                        <button class="btn btn-small btn-primary" onclick="editUserRoles(${user.user_id})">Edit Roles</button>
                    </div>
                </div>
            `;
        });
        html += '</div>';
        
        document.getElementById('usersList').innerHTML = html;
    } catch (error) {
        showMessage('adminMessage', `Error loading users: ${error.message}`, 'error');
    }
}

function editUserRoles(userId) {
    alert(`Edit roles for user ${userId} - to be implemented`);
}

// Check if current user is admin and show admin menu
function checkAdminAccess() {
    if (currentUser && currentUser.role === 'admin') {
        document.getElementById('adminNavItem').style.display = 'block';
    } else {
        document.getElementById('adminNavItem').style.display = 'none';
    }
}