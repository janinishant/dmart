-- Seed data for testing

INSERT INTO products (sku, name, price, stock_qty) VALUES
('LAPTOP001', 'Gaming Laptop Pro', 1299.99, 25),
('PHONE001', 'Smartphone X1', 799.99, 50),
('TABLET001', 'Tablet Air', 399.99, 30),
('MONITOR001', '4K Monitor 32"', 449.99, 15),
('KEYBOARD001', 'Mechanical Keyboard RGB', 129.99, 100),
('MOUSE001', 'Wireless Gaming Mouse', 79.99, 75),
('HEADSET001', 'Noise Cancelling Headset', 199.99, 40),
('SPEAKER001', 'Bluetooth Speaker Pro', 149.99, 60),
('CAMERA001', 'Digital Camera 4K', 899.99, 20),
('WATCH001', 'Smart Watch Series 5', 349.99, 35),
('CHARGER001', 'Fast Charging Cable', 29.99, 200),
('CASE001', 'Protective Phone Case', 19.99, 150),
('STAND001', 'Adjustable Laptop Stand', 89.99, 45),
('DOCK001', 'USB-C Docking Station', 179.99, 25),
('DRIVE001', 'External SSD 1TB', 129.99, 55)
ON CONFLICT (sku) DO NOTHING;