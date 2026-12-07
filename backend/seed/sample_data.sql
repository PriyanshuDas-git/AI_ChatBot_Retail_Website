
-- ==========================================
-- RetailAssist AI - Sample Data
-- Safe to re-run without duplicate records
-- ==========================================

BEGIN;

-- 1. CATEGORIES
INSERT INTO categories (name, description)
VALUES
('Electronics', 'Electronic devices and accessories'),
('Clothing', 'Clothing and apparel'),
('Home & Kitchen', 'Home and kitchen products'),
('Books', 'Books and educational material'),
('Accessories', 'Everyday accessories')
ON CONFLICT DO NOTHING;


-- 2. PRODUCTS
-- 2. PRODUCTS
INSERT INTO products (name, sku, description, price, category_id, is_active)
SELECT v.name, v.sku, v.description, v.price, c.id, v.is_active
FROM (VALUES
    ('Laptop', 'ELEC001', 'Business laptop', 65000.00, 'Electronics', TRUE),
    ('Wireless Mouse', 'ELEC002', 'Wireless optical mouse', 799.00, 'Electronics', TRUE),
    ('Headphones', 'ELEC003', 'Over-ear headphones', 2499.00, 'Electronics', TRUE),
    ('Smartphone', 'ELEC004', 'Android smartphone', 18000.00, 'Electronics', TRUE),
    ('T-Shirt', 'CLOTH001', 'Cotton casual T-shirt', 599.00, 'Clothing', TRUE),
    ('Jeans', 'CLOTH002', 'Regular fit jeans', 1499.00, 'Clothing', TRUE),
    ('Coffee Maker', 'HOME001', 'Automatic coffee maker', 3499.00, 'Home & Kitchen', TRUE),
    ('Water Bottle', 'HOME002', 'Stainless steel bottle', 499.00, 'Home & Kitchen', TRUE),
    ('Clean Code', 'BOOK001', 'Programming book', 650.00, 'Books', TRUE),
    ('Backpack', 'ACC001', 'Everyday backpack', 1299.00, 'Accessories', TRUE)
) AS v(name, sku, description, price, category_name, is_active)
JOIN categories c ON c.name = v.category_name
ON CONFLICT DO NOTHING;


-- 3. INVENTORY
INSERT INTO inventory (product_id, quantity, reserved_quantity)
SELECT p.id, v.quantity, 0
FROM (VALUES
    ('ELEC001', 20),
    ('ELEC002', 50),
    ('ELEC003', 15),
    ('ELEC004', 25),
    ('CLOTH001', 100),
    ('CLOTH002', 40),
    ('HOME001', 12),
    ('HOME002', 80),
    ('BOOK001', 30),
    ('ACC001', 18)
) AS v(sku, quantity)
JOIN products p ON p.sku = v.sku
ON CONFLICT DO NOTHING;


-- 4. CUSTOMERS
INSERT INTO users (full_name, email, password_hash)
VALUES
('Aarav Sharma', 'aarav@example.com', 'demo-only'),
('Priya Das', 'priya@example.com', 'demo-only'),
('Rahul Verma', 'rahul@example.com', 'demo-only'),
('Ananya Roy', 'ananya@example.com', 'demo-only'),
('Karan Mehta', 'karan@example.com', 'demo-only')
ON CONFLICT DO NOTHING;


-- 5. ORDERS
-- 5. ORDERS
INSERT INTO orders (
    user_id,
    order_number,
    status,
    total_amount,
    shipping_address
)
SELECT
    u.id,
    v.order_number,
    v.status::order_status,
    v.total_amount,
    v.shipping_address
FROM (VALUES
    ('aarav@example.com', 'ORD1001', 'DELIVERED', 65799.00, '12 Park Street, Kolkata, West Bengal'),
    ('priya@example.com', 'ORD1002', 'SHIPPED', 2499.00, '45 Salt Lake, Kolkata, West Bengal'),
    ('rahul@example.com', 'ORD1003', 'PROCESSING', 18000.00, '22 MG Road, Bengaluru, Karnataka'),
    ('ananya@example.com', 'ORD1004', 'PENDING', 2098.00, '18 Banjara Hills, Hyderabad, Telangana'),
    ('karan@example.com', 'ORD1005', 'CANCELLED', 3499.00, '9 Connaught Place, New Delhi'),
    ('aarav@example.com', 'ORD1006', 'DELIVERED', 1499.00, '12 Park Street, Kolkata, West Bengal'),
    ('priya@example.com', 'ORD1007', 'CONFIRMED', 1299.00, '45 Salt Lake, Kolkata, West Bengal'),
    ('rahul@example.com', 'ORD1008', 'SHIPPED', 1149.00, '22 MG Road, Bengaluru, Karnataka')
) AS v(email, order_number, status, total_amount, shipping_address)
JOIN users u ON u.email = v.email
ON CONFLICT DO NOTHING;


-- 6. ORDER ITEMS
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT o.id, p.id, v.quantity, v.unit_price
FROM (VALUES
    ('ORD1001', 'ELEC001', 1, 65000.00),
    ('ORD1001', 'ELEC002', 1, 799.00),
    ('ORD1002', 'ELEC003', 1, 2499.00),
    ('ORD1003', 'ELEC004', 1, 18000.00),
    ('ORD1004', 'CLOTH001', 1, 599.00),
    ('ORD1004', 'CLOTH002', 1, 1499.00),
    ('ORD1005', 'HOME001', 1, 3499.00),
    ('ORD1006', 'CLOTH002', 1, 1499.00),
    ('ORD1007', 'ACC001', 1, 1299.00),
    ('ORD1008', 'HOME002', 1, 499.00),
    ('ORD1008', 'BOOK001', 1, 650.00)
) AS v(order_number, sku, quantity, unit_price)
JOIN orders o ON o.order_number = v.order_number
JOIN products p ON p.sku = v.sku
WHERE NOT EXISTS (
    SELECT 1 FROM order_items oi
    WHERE oi.order_id = o.id AND oi.product_id = p.id
);


-- 7. PAYMENTS
-- 7. PAYMENTS
INSERT INTO payments (
    order_id,
    transaction_reference,
    method,
    status,
    amount
)
SELECT
    o.id,
    v.transaction_reference,
    v.method::payment_method,
    v.status::payment_status,
    v.amount
FROM (VALUES
    ('ORD1001', 'TXN1001', 'CARD', 'COMPLETED', 65799.00),
    ('ORD1002', 'TXN1002', 'UPI', 'COMPLETED', 2499.00),
    ('ORD1003', 'TXN1003', 'CARD', 'COMPLETED', 18000.00),
    ('ORD1004', 'TXN1004', 'UPI', 'PENDING', 2098.00),
    ('ORD1005', 'TXN1005', 'CARD', 'REFUNDED', 3499.00),
    ('ORD1006', 'TXN1006', 'COD', 'COMPLETED', 1499.00),
    ('ORD1007', 'TXN1007', 'UPI', 'COMPLETED', 1299.00),
    ('ORD1008', 'TXN1008', 'NET_BANKING', 'COMPLETED', 1149.00)
) AS v(order_number, transaction_reference, method, status, amount)
JOIN orders o ON o.order_number = v.order_number
ON CONFLICT DO NOTHING;

-- ==========================================
-- 8. RETURNS
-- ==========================================

INSERT INTO returns (order_id, user_id, reason, status)
SELECT o.id, u.id, v.reason, v.status::return_status
FROM (VALUES
    ('ORD1001', 'aarav@example.com', 'Received a defective wireless mouse', 'REQUESTED'),
    ('ORD1002', 'priya@example.com', 'Headphones sound quality issue', 'APPROVED')
) AS v(order_number, email, reason, status)
JOIN orders o ON o.order_number = v.order_number
JOIN users u ON u.email = v.email
WHERE NOT EXISTS (
    SELECT 1 FROM returns r
    WHERE r.order_id = o.id AND r.reason = v.reason
);


-- ==========================================
-- 9. CANCELLATIONS
-- ==========================================

INSERT INTO cancellations (order_id, user_id, reason, status)
SELECT o.id, u.id, v.reason, v.status::cancellation_status
FROM (VALUES
    ('ORD1005', 'karan@example.com', 'Customer changed their mind', 'COMPLETED'),
    ('ORD1004', 'ananya@example.com', 'Ordered the wrong size', 'REQUESTED')
) AS v(order_number, email, reason, status)
JOIN orders o ON o.order_number = v.order_number
JOIN users u ON u.email = v.email
WHERE NOT EXISTS (
    SELECT 1 FROM cancellations c
    WHERE c.order_id = o.id
);

COMMIT;
