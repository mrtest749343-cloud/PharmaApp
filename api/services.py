from flask import Blueprint, request, jsonify
from database.db import get_db

services_bp = Blueprint('services', __name__)

@services_bp.route('/services', methods=['GET'])
def get_services():
    db = get_db()
    service_type = request.args.get('type', '')
    district = request.args.get('district', '')
    search = request.args.get('search', '')

    query = 'SELECT * FROM medical_services WHERE 1=1'
    params = []

    if service_type:
        query += ' AND type LIKE ?'
        params.append(f'%{service_type}%')
    if district:
        query += ' AND district LIKE ?'
        params.append(f'%{district}%')
    if search:
        query += ' AND (name LIKE ? OR services LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])

    query += ' ORDER BY type, name'
    services = db.execute(query, params).fetchall()
    return jsonify([dict(s) for s in services])

@services_bp.route('/services/types', methods=['GET'])
def get_service_types():
    db = get_db()
    types = db.execute('SELECT DISTINCT type FROM medical_services ORDER BY type').fetchall()
    return jsonify([t['type'] for t in types])
