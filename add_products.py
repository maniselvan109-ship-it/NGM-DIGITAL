import sqlite3

products = [
    # Laptops
    ('MacBook Air M2', 'Ultra-light, powerful M2 chip, 8GB RAM, 256GB SSD.', 114900, 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800&q=80', 'Laptops'),
    ('Dell XPS 13', '13.4 inch FHD+ display, Intel Core i7, 16GB RAM, 512GB SSD.', 125000, 'https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=800&q=80', 'Laptops'),
    # Mobiles
    ('iPhone 15 Pro', 'Titanium design, A17 Pro chip, 48MP camera system.', 134900, 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800&q=80', 'Mobiles'),
    ('Samsung Galaxy S23 Ultra', '200MP camera, Snapdragon 8 Gen 2, S Pen included.', 124999, 'https://images.unsplash.com/photo-1678911820864-e2c567c655d7?w=800&q=80', 'Mobiles'),
    # Mobile Accessories
    ('Fast Charging Adapter 20W', 'Compact 20W USB-C power adapter.', 1900, 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=800&q=80', 'Mobile Accessories'),
    ('Magnetic Wireless Charger', '15W fast magnetic wireless charging pad.', 2500, 'https://images.unsplash.com/photo-1615526675159-e248c3021d3f?w=800&q=80', 'Mobile Accessories'),
    # Laptop Accessories
    ('Ergonomic Laptop Stand', 'Adjustable aluminum laptop riser.', 1500, 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=800&q=80', 'Laptop Accessories'),
    ('USB-C Hub Multiport Adapter', '7-in-1 Type-C Hub with 4K HDMI, USB 3.0, SD Card Reader.', 3200, 'https://images.unsplash.com/photo-1620050854441-2a6c8e3cc5cd?w=800&q=80', 'Laptop Accessories'),
    # Headphones
    ('Sony WH-1000XM5', 'Industry-leading noise canceling wireless headphones.', 29990, 'https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?w=800&q=80', 'Headphones'),
    ('Bose QuietComfort 45', 'Premium active noise-cancelling headphones.', 29900, 'https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=800&q=80', 'Headphones'),
    # Neckbands
    ('OnePlus Bullets Wireless Z2', 'Fast charge, 30 hours battery life, energetic bass vocal.', 1999, 'https://images.unsplash.com/photo-1628203565509-f65e2361accd?w=800&q=80', 'Neckbands'),
    ('Realme Buds Wireless 3', 'ANC neckband with 360-degree spatial audio.', 1799, 'https://images.unsplash.com/photo-1613040809024-b4ef7ba99bc3?w=800&q=80', 'Neckbands')
]

try:
    with sqlite3.connect('database.db') as conn:
        cur = conn.cursor()
        cur.executemany("INSERT INTO products (name, description, price, image_url, category) VALUES (?, ?, ?, ?, ?)", products)
        print(f"Added {len(products)} products to the database.")
except Exception as e:
    print(f"Error: {e}")
