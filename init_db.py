import sqlite3
from werkzeug.security import generate_password_hash

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

with get_db_connection() as conn:
    print("Initializing database...")
    with open('schema.sql', 'w') as f:
        f.write('''
            DROP TABLE IF EXISTS users;
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'user'
            );
            
            DROP TABLE IF EXISTS products;
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                image_url TEXT,
                category TEXT
            );
            
            DROP TABLE IF EXISTS orders;
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                total_price REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            
            DROP TABLE IF EXISTS order_items;
            CREATE TABLE order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                price REAL,
                FOREIGN KEY(order_id) REFERENCES orders(id),
                FOREIGN KEY(product_id) REFERENCES products(id)
            );
            
            DROP TABLE IF EXISTS cart;
            CREATE TABLE cart (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                product_id INTEGER,
                quantity INTEGER DEFAULT 1,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(product_id) REFERENCES products(id)
            );
        ''')
    
    with open('schema.sql', 'r') as f:
        conn.executescript(f.read())
        
    print("Adding initial products & admin user...")
    cur = conn.cursor()
    # Admin User
    cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                ('admin', generate_password_hash('admin'), 'admin'))
    
    # Fake Products
    products = [
        ('Premium Wireless Headphones', 'High quality noise-cancelling wireless headphones. Dive deep into the silence.', 14900, 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800&q=80', 'Electronics'),
        ('Mechanical Keyboard', 'RGB Mechanical Gaming Keyboard with tactile Blue Switches.', 8500, 'https://images.unsplash.com/photo-1595225476474-87563907a212?w=800&q=80', 'Accessories'),
        ('Smart Watch Pro', 'Fitness tracking, heart rate monitor, and seamless notifications integration.', 19999, 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800&q=80', 'Wearables'),
        ('Ultra-wide Monitor', '34 inch curved ultra-wide gaming monitor for an immersive experience.', 45000, 'https://images.unsplash.com/photo-1527443224765-f5f488669cbb?w=800&q=80', 'Electronics'),
        ('Gaming Mouse', 'Wireless optical gaming mouse with adjustable DPI and RGB.', 4200, 'https://images.unsplash.com/photo-1527814050087-3793815479bd?w=800&q=80', 'Accessories'),
        ('Luminous Desktop Setup', 'A complete LED layout for your pro gaming or productivity desk.', 55000, 'https://images.unsplash.com/photo-1615840287214-7ff58936c4cf?w=800&q=80', 'Electronics')
    ]
    cur.executemany("INSERT INTO products (name, description, price, image_url, category) VALUES (?, ?, ?, ?, ?)", products)

print("Database initialization complete.")
