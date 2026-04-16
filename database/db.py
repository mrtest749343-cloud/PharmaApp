import sqlite3
import os
from flask import g

DATABASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'pharma.db')

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE, detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row

    db.executescript('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            image TEXT DEFAULT 'default.png',
            symptoms TEXT NOT NULL,
            dosage TEXT NOT NULL,
            side_effects TEXT,
            precautions TEXT,
            doctor_cases TEXT,
            category TEXT DEFAULT 'Général',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS pharmacies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            phone TEXT,
            latitude REAL,
            longitude REAL,
            is_guard INTEGER DEFAULT 0,
            is_open INTEGER DEFAULT 1,
            opening_hours TEXT DEFAULT '08:00-20:00',
            district TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS medical_services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            address TEXT NOT NULL,
            phone TEXT,
            services TEXT,
            pricing TEXT,
            latitude REAL,
            longitude REAL,
            district TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS ai_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symptoms_input TEXT NOT NULL,
            age INTEGER,
            sex TEXT,
            antecedents TEXT,
            ai_output TEXT,
            model_used TEXT DEFAULT 'pending',
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')

    # Seed sample data
    _seed_data(db)
    db.commit()
    db.close()
    print("✅ Base de données initialisée avec succès")

def _seed_data(db):
    # Check if data exists
    count = db.execute('SELECT COUNT(*) FROM products').fetchone()[0]
    if count > 0:
        return

    # Sample products
    products = [
        ('Paracétamol 500mg', 'paracetamol.png',
         'Fièvre, douleurs légères à modérées, maux de tête, douleurs dentaires',
         'Adultes: 500mg à 1g toutes les 4-6h. Max 4g/jour. Enfants: 15mg/kg toutes les 6h.',
         'Rares à doses normales: éruption cutanée, troubles digestifs',
         'Ne pas dépasser la dose recommandée. Éviter avec alcool. Insuffisance hépatique.',
         'Fièvre > 38.5°C persistante, douleurs sévères, prise > 5 jours',
         'Antalgique'),
        ('Amoxicilline 500mg', 'amoxicilline.png',
         'Infections bactériennes: sinusite, bronchite, angine, otite, infections urinaires',
         'Adultes: 500mg 3x/jour pendant 7-10 jours. Toujours terminer la cure.',
         'Diarrhée, nausées, éruptions cutanées, réactions allergiques possibles',
         'Allergie aux pénicillines contre-indiquée. Informer médecin des allergies.',
         'Prescription médicale obligatoire. Tout symptôme allergique (urticaire, dyspnée)',
         'Antibiotique'),
        ('Ibuprofène 400mg', 'ibuprofene.png',
         'Douleurs inflammatoires, arthrite, règles douloureuses, fièvre, migraine',
         'Adultes: 400mg 3x/jour avec repas. Max 1200mg/jour sans prescription.',
         'Troubles gastro-intestinaux, maux de tête, vertiges, hypertension',
         'Prendre avec nourriture. Éviter si ulcère gastrique, insuffisance rénale.',
         'Douleurs thoraciques, grossesse 3e trimestre, patients sous anticoagulants',
         'Anti-inflammatoire'),
        ('Oméprazole 20mg', 'omeprazole.png',
         'Brûlures d\'estomac, ulcère gastrique, reflux gastro-œsophagien, gastrite',
         'Un comprimé par jour avant le repas du matin pendant 4-8 semaines.',
         'Maux de tête, diarrhée, nausées, flatulences (généralement légers)',
         'Usage prolongé à surveiller. Peut masquer symptômes de cancer gastrique.',
         'Brûlures persistantes > 2 semaines, difficultés à avaler, perte de poids',
         'Gastro-entérologie'),
        ('Métronidazole 250mg', 'metronidazole.png',
         'Infections parasitaires, amibiase, trichomonase, infections anaérobies',
         '250-500mg 3x/jour pendant 5-10 jours selon l\'infection.',
         'Nausées, goût métallique, vertiges. Coloration des urines possible.',
         'Alcool strictement interdit pendant et 48h après traitement. Grossesse 1er trimestre.',
         'Prescription obligatoire. Symptômes neurologiques, récidives fréquentes',
         'Antiparasitaire'),
        ('Vitamine C 1000mg', 'vitamine_c.png',
         'Carence en vitamine C, fatigue, renforcement immunitaire, convalescence',
         'Un comprimé effervescent par jour dissous dans un verre d\'eau.',
         'Rares: troubles digestifs à fortes doses, calculs rénaux si excès prolongé',
         'Antécédents de calculs rénaux: ne pas dépasser 500mg/j. Diabétiques: prudence.',
         'Saignements inexpliqués, fatigue extrême persistante malgré supplémentation',
         'Vitamine'),
        ('Loratadine 10mg', 'loratadine.png',
         'Rhinite allergique, urticaire, conjonctivite allergique, allergie saisonnière',
         'Un comprimé de 10mg par jour, de préférence le matin.',
         'Somnolence rare (antihistaminique non sédatif), bouche sèche',
         'Insuffisance hépatique sévère: consulter médecin. Grossesse: avis médical.',
         'Difficultés respiratoires, réaction allergique sévère (anaphylaxie)',
         'Antihistaminique'),
        ('Zinc + Magnésium', 'zinc_magnesium.png',
         'Fatigue, stress, immunité affaiblie, crampes musculaires, carences',
         'Un à deux comprimés par jour au cours d\'un repas pendant 1 mois.',
         'Nausées si pris à jeun. Surdosage: vomissements, douleurs abdominales.',
         'Ne pas associer à des tétracyclines (antibiotiques). Insuffisance rénale: prudence.',
         'Fatigue persistante malgré supplémentation, crampes sévères et fréquentes',
         'Complément alimentaire'),
    ]

    db.executemany('''
        INSERT INTO products (name, image, symptoms, dosage, side_effects, precautions, doctor_cases, category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', products)

    # Sample pharmacies
    pharmacies = [
        ('Pharmacie Centrale du Plateau', 'Avenue de la Libération, Lomé', '+228 22 21 45 67',
         6.1375, 1.2123, 1, 1, '24h/24', 'Plateau'),
        ('Pharmacie de la Paix', 'Bd du 13 Janvier, Bè', '+228 22 22 33 44',
         6.1199, 1.2234, 1, 1, '08:00-22:00', 'Bè'),
        ('Pharmacie Agbadahonou', 'Rue d\'Atakpamé, Agoè', '+228 22 35 67 89',
         6.1789, 1.1987, 0, 1, '07:30-21:00', 'Agoè'),
        ('Pharmacie du Port', 'Zone Portuaire, Lomé', '+228 22 27 11 22',
         6.1234, 1.2456, 1, 0, '08:00-20:00', 'Port'),
        ('Pharmacie Tokoin', 'Avenue de Tokoin, Lomé', '+228 22 25 98 76',
         6.1456, 1.2345, 0, 1, '08:00-20:00', 'Tokoin'),
        ('Pharmacie Hédzranawoé', 'Quartier Hédzranawoé, Lomé', '+228 22 26 54 32',
         6.1678, 1.2189, 1, 1, '24h/24', 'Hédzranawoé'),
        ('Pharmacie Nyékonakpoè', 'Rue des Lauriers, Nyékonakpoè', '+228 22 24 77 88',
         6.1345, 1.2267, 0, 1, '07:00-21:30', 'Nyékonakpoè'),
        ('Pharmacie Djidjolé', 'Avenue de Djidjolé, Lomé', '+228 22 28 43 21',
         6.1567, 1.2098, 0, 0, '08:00-19:00', 'Djidjolé'),
    ]

    db.executemany('''
        INSERT INTO pharmacies (name, address, phone, latitude, longitude, is_guard, is_open, opening_hours, district)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', pharmacies)

    # Sample medical services
    services = [
        ('CHU Sylvanus Olympio', 'Hôpital public', 'Avenue du 24 Janvier, Lomé',
         '+228 22 21 25 01', 'Urgences, Chirurgie, IRM, Scanner, Maternité, Pédiatrie, Cardiologie',
         'Consultation: 2000 FCFA. Urgences: gratuit. IRM: 80000 FCFA', 6.1289, 1.2201, 'Plateau'),
        ('Clinique Biasa', 'Clinique privée', 'Bd de la République, Lomé',
         '+228 22 22 45 67', 'Médecine générale, Échographie, Analyses biologiques, Radiologie',
         'Consultation: 10000 FCFA. Échographie: 25000 FCFA', 6.1412, 1.2289, 'Tokoin'),
        ('Hôpital de Bè', 'Hôpital public', 'Quartier Bè, Lomé',
         '+228 22 22 11 22', 'Médecine générale, Maternité, Pédiatrie, Chirurgie simple',
         'Consultation: 1500 FCFA. Accouchement: 15000 FCFA', 6.1156, 1.2334, 'Bè'),
        ('Centre Médical ATBEF', 'Centre de santé', 'Rue d\'Amoutivé, Lomé',
         '+228 22 21 61 60', 'Santé reproductive, Planning familial, Dépistage IST/VIH, Consultation',
         'Consultation: 3000 FCFA. Dépistage: 2000 FCFA', 6.1367, 1.2178, 'Plateau'),
        ('Polyclinique Saint Joseph', 'Clinique privée', 'Avenue Nusquam, Lomé',
         '+228 22 22 55 66', 'Toutes spécialités, Scanner, IRM, Bloc opératoire, Réanimation',
         'Consultation: 15000 FCFA. Scanner: 50000 FCFA', 6.1523, 1.2312, 'Nyékonakpoè'),
        ('Centre de Diagnostic du Golfe', 'Centre d\'imagerie', 'Boulevard Gnassingbé Eyadéma, Lomé',
         '+228 22 23 44 55', 'IRM, Scanner, Radiographie, Échographie, Mammographie',
         'Radiographie: 8000 FCFA. IRM: 90000 FCFA. Scanner: 55000 FCFA', 6.1445, 1.2267, 'Tokoin'),
    ]

    db.executemany('''
        INSERT INTO medical_services (name, type, address, phone, services, pricing, latitude, longitude, district)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', services)
