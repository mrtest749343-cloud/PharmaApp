from flask import Blueprint, request, jsonify, current_app, session
import os
import uuid
from werkzeug.utils import secure_filename
from database.db import get_db
import functools

products_bp = Blueprint('products', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def admin_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return jsonify({'error': 'Authentification requise'}), 401
        return f(*args, **kwargs)
    return decorated

@products_bp.route('/products', methods=['GET'])
def get_products():
    db = get_db()
    search = request.args.get('search', '')
    category = request.args.get('category', '')

    query = 'SELECT * FROM products WHERE 1=1'
    params = []

    if search:
        query += ' AND (name LIKE ? OR symptoms LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])

    if category:
        query += ' AND category = ?'
        params.append(category)

    query += ' ORDER BY created_at DESC'
    products = db.execute(query, params).fetchall()
    return jsonify([dict(p) for p in products])

@products_bp.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    if not product:
        return jsonify({'error': 'Produit non trouvé'}), 404
    return jsonify(dict(product))

@products_bp.route('/products', methods=['POST'])
@admin_required
def create_product():
    db = get_db()
    name = request.form.get('name', '').strip()
    symptoms = request.form.get('symptoms', '').strip()
    dosage = request.form.get('dosage', '').strip()
    side_effects = request.form.get('side_effects', '').strip()
    precautions = request.form.get('precautions', '').strip()
    doctor_cases = request.form.get('doctor_cases', '').strip()
    category = request.form.get('category', 'Général').strip()

    if not name or not symptoms or not dosage:
        return jsonify({'error': 'Nom, symptômes et posologie sont requis'}), 400

    image_filename = 'default.png'
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            image_filename = f"{uuid.uuid4().hex}.{ext}"
            upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], image_filename)
            os.makedirs(os.path.dirname(upload_path), exist_ok=True)
            file.save(upload_path)

    cursor = db.execute('''
        INSERT INTO products (name, image, symptoms, dosage, side_effects, precautions, doctor_cases, category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, image_filename, symptoms, dosage, side_effects, precautions, doctor_cases, category))
    db.commit()

    new_product = db.execute('SELECT * FROM products WHERE id = ?', (cursor.lastrowid,)).fetchone()
    return jsonify(dict(new_product)), 201

@products_bp.route('/products/<int:product_id>', methods=['DELETE'])
@admin_required
def delete_product(product_id):
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    if not product:
        return jsonify({'error': 'Produit non trouvé'}), 404

    # Delete image if not default
    if product['image'] != 'default.png':
        image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], product['image'])
        if os.path.exists(image_path):
            os.remove(image_path)

    db.execute('DELETE FROM products WHERE id = ?', (product_id,))
    db.commit()
    return jsonify({'message': 'Produit supprimé'}), 200

@products_bp.route('/products/categories', methods=['GET'])
def get_categories():
    db = get_db()
    cats = db.execute('SELECT DISTINCT category FROM products ORDER BY category').fetchall()
    return jsonify([c['category'] for c in cats])
