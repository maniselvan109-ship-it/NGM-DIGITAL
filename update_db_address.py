import sqlite3

def add_columns():
    try:
        with sqlite3.connect('database.db') as conn:
            cur = conn.cursor()
            cur.execute("ALTER TABLE orders ADD COLUMN full_name TEXT")
            cur.execute("ALTER TABLE orders ADD COLUMN address TEXT")
            print("Successfully added name and address columns to orders table.")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("Columns already exist.")
        else:
            print(f"Error: {e}")

if __name__ == '__main__':
    add_columns()
