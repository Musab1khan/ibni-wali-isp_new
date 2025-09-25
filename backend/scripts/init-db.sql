-- Initialize database with default data

-- Create default admin user (password: admin123)
INSERT INTO users (email, username, full_name, hashed_password, role, is_active, is_superuser)
VALUES (
    'admin@ibniwali.com',
    'admin',
    'System Administrator',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewqNNgL3gJ9J8J9K',
    'admin',
    true,
    true
);

-- Create default service packages
INSERT INTO service_packages (name, description, download_kbps, upload_kbps, quota_gb, price, currency, billing_period, is_active)
VALUES 
    ('Basic Plan', 'Basic internet package for home users', 10240, 5120, 100, 29.99, 'USD', 'monthly', true),
    ('Standard Plan', 'Standard internet package for small businesses', 25600, 10240, 500, 49.99, 'USD', 'monthly', true),
    ('Premium Plan', 'Premium internet package for heavy users', 51200, 25600, null, 79.99, 'USD', 'monthly', true);

-- Create default router device (simulation mode)
INSERT INTO router_devices (name, alias, host, port, username, password_encrypted, device_type, is_active, description)
VALUES 
    ('MikroTik Router 1', 'Main Router', '192.168.1.1', 8728, 'admin', 'encrypted_password_here', 'mikrotik', true, 'Primary router for customer connections');

-- Create sample customers
INSERT INTO customers (customer_code, name, email, phone, address, city, status, billing_cycle, billing_day, created_by)
VALUES 
    ('CUST000001', 'John Doe', 'john.doe@email.com', '+1-555-0101', '123 Main St', 'New York', 'active', 'monthly', 1, 1),
    ('CUST000002', 'Jane Smith', 'jane.smith@email.com', '+1-555-0102', '456 Oak Ave', 'Los Angeles', 'active', 'monthly', 15, 1),
    ('CUST000003', 'Bob Johnson', 'bob.johnson@email.com', '+1-555-0103', '789 Pine Rd', 'Chicago', 'trial', 'monthly', 1, 1);

-- Create sample subscriptions
INSERT INTO subscriptions (customer_id, package_id, start_date, status, pppoe_username, pppoe_password, next_billing_date)
VALUES 
    (1, 1, '2024-01-01', 'active', 'john.doe', 'password123', '2024-02-01'),
    (2, 3, '2024-01-15', 'active', 'jane.smith', 'password456', '2024-02-15'),
    (3, 2, '2024-01-20', 'pending', 'bob.johnson', 'password789', '2024-02-20');