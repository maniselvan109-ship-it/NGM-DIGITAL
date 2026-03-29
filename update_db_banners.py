import sqlite3

def add_banner_table():
    try:
        with sqlite3.connect('database.db') as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS ad_banners (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    image_url TEXT NOT NULL,
                    link_url TEXT,
                    is_active BOOLEAN DEFAULT 1
                )
            """)
            print("Successfully added ad_banners table.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    add_banner_table()
