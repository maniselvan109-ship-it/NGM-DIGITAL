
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
                delivery_type TEXT DEFAULT 'normal',
                gift_wrap BOOLEAN DEFAULT 0,
                payment_method TEXT DEFAULT 'credit_card',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            
            DROP TABLE IF EXISTS settings;
            CREATE TABLE settings (
                key TEXT PRIMARY KEY,
                value TEXT
            );

            DROP TABLE IF EXISTS ad_banners;
            CREATE TABLE ad_banners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image_url TEXT NOT NULL,
                link_url TEXT,
                is_active BOOLEAN DEFAULT 1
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
        