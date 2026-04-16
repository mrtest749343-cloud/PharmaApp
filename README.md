# 💊 PharmaGuide — Application Web Pharmaceutique

Application web complète de gestion pharmaceutique, construite avec Flask + SQLite.

---

## 🚀 Lancement rapide

### 1. Prérequis

- Python 3.9+
- pip

### 2. Installation

```bash
# Cloner / extraire le projet
cd pharma_app

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python app.py
```

### 3. Accéder à l'application

Ouvrir le navigateur sur : **http://localhost:5000**

---

## 🔐 Accès Administration

- URL : http://localhost:5000/admin/login
- **Identifiant** : `admin`
- **Mot de passe** : `pharma2024`

> ⚠️ Changez ces identifiants pour la production via les variables d'environnement.

---

## 📁 Structure du projet

```
pharma_app/
├── app.py                    # Point d'entrée Flask
├── requirements.txt
├── api/
│   ├── products.py           # GET/POST/DELETE /api/products
│   ├── pharmacies.py         # GET /api/pharmacies, /api/pharmacies/open
│   ├── services.py           # GET /api/services
│   └── ai_prescription.py    # POST /ai/prescription (placeholder)
├── database/
│   ├── db.py                 # Init + connexion SQLite
│   └── pharma.db             # Base de données (auto-générée)
├── models/                   # Modèles futurs
├── services/
│   └── ai_prescription.py    # Service IA (prêt pour intégration)
├── templates/
│   ├── base.html             # Template de base + navigation
│   ├── index.html            # Page d'accueil
│   ├── products.html         # Liste des médicaments
│   ├── product_detail.html   # Fiche médicament
│   ├── pharmacies.html       # Pharmacies de garde
│   ├── open_pharmacies.html  # Pharmacies ouvertes (GPS)
│   ├── medical_services.html # Services médicaux
│   ├── add_product.html      # Admin — ajout de produits
│   ├── admin_login.html      # Page de connexion admin
│   ├── ai_prescription.html  # Module IA (placeholder)
│   └── 404.html
└── static/
    ├── css/main.css
    ├── js/main.js
    └── images/products/      # Images médicaments uploadées
```

---

## 🌐 API REST

| Méthode | Route | Description |
|---------|-------|-------------|
| GET | `/api/products` | Liste tous les médicaments |
| GET | `/api/products?search=fièvre` | Recherche par nom/symptôme |
| GET | `/api/products/<id>` | Détail d'un médicament |
| POST | `/api/products` | Ajouter un médicament (admin) |
| DELETE | `/api/products/<id>` | Supprimer un médicament (admin) |
| GET | `/api/products/categories` | Toutes les catégories |
| GET | `/api/pharmacies` | Toutes les pharmacies |
| GET | `/api/pharmacies/guard` | Pharmacies de garde |
| GET | `/api/pharmacies/open` | Pharmacies ouvertes + distance |
| GET | `/api/pharmacies/open?lat=6.14&lon=1.22` | Avec distances GPS réelles |
| GET | `/api/services` | Services médicaux |
| POST | `/ai/prescription` | Analyse de symptômes par IA |

---

## 🧠 Intégration future de l'IA (Page 7)

Le projet est structuré pour accueillir l'IA sans refactoring :

### Option 1 — OpenAI GPT-4

```python
# Dans services/ai_prescription.py
# 1. pip install openai
# 2. Décommenter la méthode _call_openai()
# 3. Définir la variable d'environnement :
export AI_API_KEY="sk-..."
```

### Option 2 — Modèle local (Ollama)

```bash
# 1. Installer Ollama : https://ollama.ai
# 2. Télécharger un modèle : ollama pull llama3
# 3. Dans services/ai_prescription.py, décommenter _call_ollama()
```

### Modifier l'API pour utiliser le service :

```python
# Dans api/ai_prescription.py, remplacer le placeholder par :
from services.ai_prescription import AIPrescriptionService
service = AIPrescriptionService(provider='openai', api_key=os.environ.get('AI_API_KEY'))
result = service.analyze(symptoms, age, sex, antecedents)
return jsonify(result)
```

---

## 🗄️ Base de données SQLite

**Tables créées automatiquement :**

- `products` — Médicaments avec fiches complètes
- `pharmacies` — Pharmacies avec géolocalisation
- `medical_services` — Établissements médicaux
- `ai_requests` — Logs des requêtes IA (future)

**Données d'exemple :** 8 médicaments, 8 pharmacies, 6 services médicaux à Lomé.

---

## ⚙️ Variables d'environnement

```bash
SECRET_KEY=votre-clé-secrète-longue
AI_API_KEY=sk-...                    # OpenAI (optionnel)
```

---

## 🏭 Déploiement production

```bash
# Installer gunicorn
pip install gunicorn

# Lancer
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Avec nginx en proxy inverse recommandé
```

---

## 📞 Urgences médicales

Veuillez contacter les services d'urgence locaux appropriés dans votre région.
