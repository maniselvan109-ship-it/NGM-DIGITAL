import sqlite3

def add_columns():
    try:
        with sqlite3.connect('database.db') as conn:
            cur = conn.cursor()
            cur.execute("ALTER TABLE orders ADD COLUMN delivery_type TEXT DEFAULT 'normal'")
            cur.execute("ALTER TABLE orders ADD COLUMN gift_wrap BOOLEAN DEFAULT 0")
            cur.execute("ALTER TABLE orders ADD COLUMN payment_method TEXT DEFAULT 'credit_card'")
            print("Successfully added columns to orders table.")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("Columns already exist.")
        else:
            print(f"Error: {e}")

if __name__ == '__main__':
    add_columns()
