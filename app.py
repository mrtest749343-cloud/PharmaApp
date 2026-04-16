from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_cors import CORS
import os
from database.db import init_db, get_db
from api.products import products_bp
from api.pharmacies import pharmacies_bp
from api.services import services_bp
from api.ai_prescription import ai_bp
import functools

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'pharma-secret-key-2024')
CORS(app)

# Configuration upload
UPLOAD_FOLDER = os.path.join('static', 'images', 'products')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Register blueprints
app.register_blueprint(products_bp, url_prefix='/api')
app.register_blueprint(pharmacies_bp, url_prefix='/api')
app.register_blueprint(services_bp, url_prefix='/api')
app.register_blueprint(ai_bp, url_prefix='/ai')

# Admin credentials (simple auth)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'pharma2024'

def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ─── PAGE ROUTES ──────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/products')
def products_page():
    return render_template('products.html')

@app.route('/products/<int:product_id>')
def product_detail(product_id):
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    if not product:
        return render_template('404.html'), 404
    return render_template('product_detail.html', product=dict(product))

@app.route('/pharmacies')
def pharmacies_page():
    return render_template('pharmacies.html')

@app.route('/open-pharmacies')
def open_pharmacies_page():
    return render_template('open_pharmacies.html')

@app.route('/medical-services')
def medical_services_page():
    return render_template('medical_services.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('add_product_page'))
        else:
            error = 'Identifiants incorrects'
    return render_template('admin_login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('index'))

@app.route('/admin/add-product')
@login_required
def add_product_page():
    return render_template('add_product.html')

@app.route('/ai-prescription')
def ai_prescription_page():
    return render_template('ai_prescription.html')

# ─── ERROR HANDLERS ───────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'Fichier trop volumineux (max 16MB)'}), 413

# ─── INIT ─────────────────────────────────────────────────────
if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
