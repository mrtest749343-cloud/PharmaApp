from flask import Blueprint, request, jsonify
from database.db import get_db
import math
from datetime import datetime

pharmacies_bp = Blueprint('pharmacies', __name__)

def haversine(lat1, lon1, lat2, lon2):
    """Calculate distance between two GPS coordinates in km"""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2 * R * math.asin(math.sqrt(a))

@pharmacies_bp.route('/pharmacies', methods=['GET'])
def get_pharmacies():
    db = get_db()
    district = request.args.get('district', '')
    guard_only = request.args.get('guard', '').lower() == 'true'

    query = 'SELECT * FROM pharmacies WHERE 1=1'
    params = []

    if district:
        query += ' AND district LIKE ?'
        params.append(f'%{district}%')

    if guard_only:
        query += ' AND is_guard = 1'

    query += ' ORDER BY is_guard DESC, name ASC'
    pharmacies = db.execute(query, params).fetchall()
    return jsonify([dict(p) for p in pharmacies])

@pharmacies_bp.route('/pharmacies/guard', methods=['GET'])
def get_guard_pharmacies():
    db = get_db()
    district = request.args.get('district', '')
    query = 'SELECT * FROM pharmacies WHERE is_guard = 1'
    params = []
    if district:
        query += ' AND district LIKE ?'
        params.append(f'%{district}%')
    query += ' ORDER BY name ASC'
    pharmacies = db.execute(query, params).fetchall()
    return jsonify([dict(p) for p in pharmacies])

@pharmacies_bp.route('/pharmacies/open', methods=['GET'])
def get_open_pharmacies():
    db = get_db()
    user_lat = request.args.get('lat', type=float)
    user_lon = request.args.get('lon', type=float)

    pharmacies = db.execute(
        'SELECT * FROM pharmacies WHERE is_open = 1 ORDER BY is_guard DESC'
    ).fetchall()

    result = []
    for p in pharmacies:
        p_dict = dict(p)
        if user_lat and user_lon and p_dict.get('latitude') and p_dict.get('longitude'):
            p_dict['distance_km'] = round(
                haversine(user_lat, user_lon, p_dict['latitude'], p_dict['longitude']), 2
            )
        else:
            # Simulated distance if no GPS
            import random
            p_dict['distance_km'] = round(random.uniform(0.3, 8.5), 2)
        result.append(p_dict)

    # Sort by distance
    result.sort(key=lambda x: x.get('distance_km', 999))
    return jsonify(result)

@pharmacies_bp.route('/pharmacies/districts', methods=['GET'])
def get_districts():
    db = get_db()
    districts = db.execute('SELECT DISTINCT district FROM pharmacies WHERE district IS NOT NULL ORDER BY district').fetchall()
    return jsonify([d['district'] for d in districts])
