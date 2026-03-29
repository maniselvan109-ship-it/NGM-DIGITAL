import sqlite3

def init_settings():
    try:
        with sqlite3.connect('database.db') as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)
            
            defaults = [
                ('scrolling_ad_text', '🎉 Mega Sale: 50% Off Top Electronics! Free Shipping on orders over ₹499! 🎉 📱 New Mobiles & Laptops just arrived! Upgrade your tech today! 💻 🎧 Grab the latest and greatest Headphones and Neckbands with exclusive discounts! 🎶'),
                ('site_logo', '')
            ]
            
            for k, v in defaults:
                cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
                
            print("Settings table initialized successfully.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    init_settings()
