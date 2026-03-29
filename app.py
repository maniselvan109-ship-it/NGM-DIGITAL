from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'happii_infotech_secret_key'
DATABASE = 'database.db'
UPLOAD_FOLDER = os.path.join('static', 'uploads')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.context_processor
def inject_cart_count():
    count = 0
    settings_dict = {}
    if 'user_id' in session:
        cur = get_db().cursor()
        cur.execute("SELECT SUM(quantity) as count FROM cart WHERE user_id = ?", (session['user_id'],))
        res = cur.fetchone()
        count = res['count'] if res and res['count'] else 0
        
    try:
        cur = get_db().cursor()
        rows = cur.execute("SELECT * FROM settings").fetchall()
        for row in rows:
            settings_dict[row['key']] = row['value']
    except sqlite3.OperationalError:
        pass
        
    return dict(cart_count=count, site_settings=settings_dict)

@app.route('/')
def portal():
    # If already logged in, redirect them immediately to their proper dashboard
    if 'role' in session:
        if session['role'] == 'admin':
            return redirect(url_for('admin'))
        return redirect(url_for('index'))
    return render_template('portal.html')

@app.route('/home')
def index():
    db = get_db()
    featured_products = db.execute("SELECT * FROM products LIMIT 6").fetchall()
    banners = db.execute("SELECT * FROM ad_banners WHERE is_active = 1 ORDER BY id DESC").fetchall()
    return render_template('index.html', products=featured_products, banners=banners)

@app.route('/shop')
def shop():
    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()
    return render_template('shop.html', products=products)

@app.route('/product/<int:id>')
def product(id):
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id = ?", (id,)).fetchone()
    if not product:
        return "Product not found", 404
    return render_template('product.html', product=product)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash("Logged in successfully!", "success")
            
            if user['role'] == 'admin':
                return redirect(url_for('admin'))
            return redirect(url_for('index'))
        else:
            flash("Invalid credentials.", "error")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        
        try:
            db.execute("INSERT INTO users (username, password) VALUES (?, ?)", 
                       (username, generate_password_hash(password)))
            db.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Username already exists.", "error")
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for('portal'))

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    if 'user_id' not in session:
        flash("Please log in to add items to cart.", "error")
        return redirect(url_for('login'))
        
    db = get_db()
    cart_item = db.execute("SELECT * FROM cart WHERE user_id = ? AND product_id = ?", 
                           (session['user_id'], product_id)).fetchone()
                           
    if cart_item:
        db.execute("UPDATE cart SET quantity = quantity + 1 WHERE id = ?", (cart_item['id'],))
    else:
        db.execute("INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, 1)", 
                   (session['user_id'], product_id))
    db.commit()
    flash("Item added to cart!", "success")
    return redirect(url_for('cart'))

@app.route('/cart')
def cart():
    if 'user_id' not in session:
        flash("Please log in to view cart.", "error")
        return redirect(url_for('login'))
        
    db = get_db()
    items = db.execute("""
        SELECT c.id as cart_id, p.id as product_id, p.name, p.price, p.image_url, c.quantity 
        FROM cart c 
        JOIN products p ON c.product_id = p.id 
        WHERE c.user_id = ?
    """, (session['user_id'],)).fetchall()
    
    total = sum(item['price'] * item['quantity'] for item in items)
    return render_template('cart.html', items=items, total=total)

@app.route('/remove_cart/<int:cart_id>', methods=['POST'])
def remove_cart(cart_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    db.execute("DELETE FROM cart WHERE id = ? AND user_id = ?", (cart_id, session['user_id']))
    db.commit()
    flash("Item removed from cart.", "info")
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    items = db.execute("""
        SELECT c.id as cart_id, p.id as product_id, p.price, c.quantity 
        FROM cart c 
        JOIN products p ON c.product_id = p.id 
        WHERE c.user_id = ?
    """, (session['user_id'],)).fetchall()
    
    if not items:
        flash("Your cart is empty.", "error")
        return redirect(url_for('cart'))
        
    total = sum(item['price'] * item['quantity'] for item in items)
    
    if request.method == 'POST':
        full_name = request.form.get('full_name', '')
        address = request.form.get('address', '')
        delivery_type = request.form.get('delivery_type', 'normal')
        gift_wrap = 1 if request.form.get('gift_wrap') == '1' else 0
        payment_method = request.form.get('payment_method', 'credit_card')
        
        final_total = total
        if delivery_type == 'premium':
            final_total += 200
        if gift_wrap:
            final_total += 50
            
        cursor = db.cursor()
        cursor.execute("""
            INSERT INTO orders (user_id, full_name, address, total_price, delivery_type, gift_wrap, payment_method) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (session['user_id'], full_name, address, final_total, delivery_type, gift_wrap, payment_method))
        order_id = cursor.lastrowid
        
        for item in items:
            cursor.execute("INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
                           (order_id, item['product_id'], item['quantity'], item['price']))
                           
        cursor.execute("DELETE FROM cart WHERE user_id = ?", (session['user_id'],))
        db.commit()
        
        flash("Order placed successfully! Thank you for your purchase.", "success")
        return redirect(url_for('index'))
        
    return render_template('checkout.html', total=total)

@app.route('/admin')
def admin():
    if session.get('role') != 'admin':
        flash("Unauthorized access.", "error")
        return redirect(url_for('index'))
        
    db = get_db()
    orders = db.execute("""
        SELECT o.id, u.username, o.total_price, o.status, o.created_at, o.delivery_type, o.gift_wrap, o.payment_method
        FROM orders o 
        JOIN users u ON o.user_id = u.id 
        ORDER BY o.created_at DESC
    """).fetchall()
    
    products = db.execute("SELECT * FROM products").fetchall()
    banners = db.execute("SELECT * FROM ad_banners ORDER BY id DESC").fetchall()
    
    return render_template('admin.html', orders=orders, products=products, banners=banners)

@app.route('/admin/order/<int:order_id>')
def admin_order_details(order_id):
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    db = get_db()
    order = db.execute("""
        SELECT o.*, u.username 
        FROM orders o 
        JOIN users u ON o.user_id = u.id 
        WHERE o.id = ?
    """, (order_id,)).fetchone()
    
    if not order:
        return "Order not found", 404
        
    items = db.execute("""
        SELECT oi.*, p.name, p.image_url 
        FROM order_items oi 
        JOIN products p ON oi.product_id = p.id 
        WHERE oi.order_id = ?
    """, (order_id,)).fetchall()
    
    return render_template('order_details.html', order=order, items=items)

@app.route('/admin/order/<int:order_id>/update_status', methods=['POST'])
def admin_update_order_status(order_id):
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    status = request.form.get('status', 'pending')
    db = get_db()
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
    db.commit()
    flash("Order status updated successfully.", "success")
    return redirect(url_for('admin_order_details', order_id=order_id))

@app.route('/admin/settings', methods=['POST'])
def admin_update_settings():
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    db = get_db()
    scrolling_text = request.form.get('scrolling_ad_text', '')
    db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('scrolling_ad_text', ?)", (scrolling_text,))
    
    from werkzeug.utils import secure_filename
    import os
    
    current_logo = db.execute("SELECT value FROM settings WHERE key='site_logo'").fetchone()
    logo_url = current_logo['value'] if current_logo else ''
    
    form_image_url = request.form.get('image_url', '').strip()
    if form_image_url:
        logo_url = form_image_url
        
    if 'image_file' in request.files:
        file = request.files['image_file']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            upload_dir = os.path.join(app.root_path, 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            file_path = os.path.join(upload_dir, filename)
            file.save(file_path)
            logo_url = url_for('static', filename='uploads/' + filename)
            
    db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('site_logo', ?)", (logo_url,))
    db.commit()
    flash("Site settings updated.", "success")
    return redirect(url_for('admin'))

@app.route('/admin/add_banner', methods=['POST'])
def admin_add_banner():
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    db = get_db()
    link_url = request.form.get('link_url', '').strip()
    image_url = handle_image_upload(request, fallback_url='')
    
    if image_url and image_url != 'https://via.placeholder.com/300?text=No+Image':
        db.execute("INSERT INTO ad_banners (image_url, link_url) VALUES (?, ?)", (image_url, link_url))
        db.commit()
        flash("Advertisement Banner successfully added.", "success")
    else:
        flash("You must upload an actual image file or provide an active URL.", "error")
        
    return redirect(url_for('admin'))

@app.route('/admin/delete_banner/<int:id>', methods=['POST'])
def admin_delete_banner(id):
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
    db = get_db()
    db.execute("DELETE FROM ad_banners WHERE id = ?", (id,))
    db.commit()
    flash("Banner successfully deleted.", "info")
    return redirect(url_for('admin'))

def handle_image_upload(request, fallback_url=''):
    image_url = request.form.get('image_url', '').strip()
    if not image_url:
        image_url = fallback_url
        
    if 'image_file' in request.files:
        file = request.files['image_file']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            upload_dir = os.path.join(app.root_path, 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            file_path = os.path.join(upload_dir, filename)
            file.save(file_path)
            # Use forward slashes for URLs
            image_url = url_for('static', filename='uploads/' + filename)
            
    if not image_url:
        image_url = 'https://via.placeholder.com/300?text=No+Image'
        
    return image_url

@app.route('/admin/add_product', methods=['POST'])
def admin_add_product():
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    name = request.form['name']
    description = request.form['description']
    price = request.form['price']
    category = request.form['category']
    image_url = handle_image_upload(request, fallback_url='')
    
    db = get_db()
    db.execute("INSERT INTO products (name, description, price, category, image_url) VALUES (?, ?, ?, ?, ?)",
               (name, description, price, category, image_url))
    db.commit()
    flash("Product added successfully.", "success")
    return redirect(url_for('admin'))

@app.route('/admin/edit_product/<int:id>', methods=['GET', 'POST'])
def admin_edit_product(id):
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
    
    db = get_db()
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = request.form['price']
        category = request.form['category']
        
        product = db.execute("SELECT image_url FROM products WHERE id = ?", (id,)).fetchone()
        image_url = handle_image_upload(request, fallback_url=product['image_url'])
        
        db.execute("""
            UPDATE products 
            SET name = ?, description = ?, price = ?, category = ?, image_url = ?
            WHERE id = ?
        """, (name, description, price, category, image_url, id))
        db.commit()
        flash("Product updated successfully.", "success")
        return redirect(url_for('admin'))
        
    product = db.execute("SELECT * FROM products WHERE id = ?", (id,)).fetchone()
    if not product:
        return "Product not found.", 404
    return render_template('edit_product.html', product=product)

@app.route('/admin/delete_product/<int:id>', methods=['POST'])
def admin_delete_product(id):
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
    db = get_db()
    db.execute("DELETE FROM products WHERE id = ?", (id,))
    db.commit()
    flash("Product deleted successfully.", "info")
    return redirect(url_for('admin'))

if __name__ == '__main__':
    # Ensure upload directory exists before running
    os.makedirs(os.path.join(app.root_path, 'static', 'uploads'), exist_ok=True)
    app.run(debug=True, port=5000)