"""
AI Prescription API - Placeholder pour intégration future
Compatible avec OpenAI API ou modèle local
"""
from flask import Blueprint, request, jsonify
from database.db import get_db
from datetime import datetime

ai_bp = Blueprint('ai', __name__)

# ─── FUTURE: Importer votre service IA ici ────────────────────
# from services.ai_prescription import analyze_symptoms

@ai_bp.route('/prescription', methods=['POST'])
def ai_prescription():
    """
    POST /ai/prescription
    Body: { symptoms, age, sex (optionnel), antecedents (optionnel) }
    """
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Données manquantes'}), 400

    symptoms = data.get('symptoms', '').strip()
    age = data.get('age')
    sex = data.get('sex', '')
    antecedents = data.get('antecedents', '')

    if not symptoms:
        return jsonify({'error': 'Les symptômes sont requis'}), 400

    # ─── LOG DE LA REQUÊTE ────────────────────────────────────
    db = get_db()
    db.execute('''
        INSERT INTO ai_requests (symptoms_input, age, sex, antecedents, model_used)
        VALUES (?, ?, ?, ?, ?)
    ''', (symptoms, age, sex, antecedents, 'placeholder'))
    db.commit()

    # ─── PLACEHOLDER RESPONSE ─────────────────────────────────
    # TODO: Remplacer par appel réel à OpenAI / modèle local
    # Exemple d'intégration OpenAI:
    # response = openai.ChatCompletion.create(
    #     model="gpt-4",
    #     messages=[{"role": "user", "content": f"Symptômes: {symptoms}..."}]
    # )

    return jsonify({
        'status': 'placeholder',
        'message': 'Le module IA est en cours de développement.',
        'disclaimer': '⚠️ Cette suggestion ne remplace pas un avis médical professionnel.',
        'suggestions': [],
        'advice': [
            'Consultez un médecin pour un diagnostic précis.',
            'En cas d\'urgence, rendez-vous aux urgences du CHU Sylvanus Olympio.',
            'Appelez le 15 (SAMU) ou le 8888 pour une urgence médicale.'
        ],
        'input_received': {
            'symptoms': symptoms,
            'age': age,
            'sex': sex
        }
    }), 200

@ai_bp.route('/prescription/history', methods=['GET'])
def get_ai_history():
    """Récupérer l'historique des requêtes IA (admin)"""
    db = get_db()
    history = db.execute(
        'SELECT id, symptoms_input, age, sex, model_used, timestamp FROM ai_requests ORDER BY timestamp DESC LIMIT 50'
    ).fetchall()
    return jsonify([dict(h) for h in history])
