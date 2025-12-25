# COBA Logistics Management System

## Vue d'ensemble

Système de gestion logistique complet pour COBA Automotive basé sur Flask.

### Fonctionnalités principales

- **Articles (PN)**: CRUD, import/export Excel
- **Fournisseurs**: Gestion des fournisseurs et délais
- **Commandes (PO)**: Création, suivi, import depuis Excel
- **Stock**: Mouvements IN/OUT, historique, alertes
- **Propositions**: Calcul automatique des commandes basé sur MOQ et consommation
- **Coverage/Projection**: Analyse de couverture et projections stock
- **Dashboard**: KPI et visualisations
- **Authentification**: Sessions Flask-Login avec rôles

## Installation

### Prérequis
- Python 3.8+
- pip

### Étapes

1. **Cloner/Créer le projet**
   ```bash
   cd coba_logistics
   ```

2. **Créer un environnement virtuel**
   ```bash
   python -m venv venv
   # Activer l'environnement
   # Windows: venv\Scripts\activate
   # Linux/Mac: source venv/bin/activate
   ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurer l'application**
   ```bash
   cp .env.example .env
   # Éditer .env si nécessaire
   ```

5. **Initialiser la base de données**
   ```bash
   python run.py
   # Ou via Flask CLI:
   flask init-db
   ```

6. **Démarrer l'application**
   ```bash
   python run.py
   ```

   L'application sera accessible à `http://localhost:5000`

## Connexion initiale

- **Identifiant**: admin
- **Mot de passe**: admin123

⚠️ **Important**: Changez ce mot de passe immédiatement en production!

## Structure du projet

```
coba_logistics/
├── app/
│   ├── models/              # Modèles SQLAlchemy
│   ├── routes/              # Blueprints (modules)
│   ├── templates/           # Templates Jinja2
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── img/
│   ├── utils/               # Utilitaires (import/export Excel)
│   └── __init__.py
├── uploads/                 # Dossier uploads Excel
├── config.py               # Configuration
├── run.py                  # Point d'entrée
├── requirements.txt        # Dépendances
└── README.md
```

## Modules

### Articles
- Création/modification/suppression
- Import/export Excel
- Gestion MOQ, délais, seuils

### Fournisseurs
- Liste avec filtrage
- Gestion des délais et coordonnées
- Statut actif/inactif

### Commandes (PO)
- Création avec lignes
- Import depuis Excel
- Suivi du statut
- Alertes retard automatiques

### Stock
- Mouvements IN/OUT
- Historique avec filtres
- Calcul stock en temps réel
- Interdiction sortie si stock insuffisant

### Propositions
- Calcul basé sur MOQ + consommation + couverture
- Export Excel
- Messages si données manquantes

### Coverage
- Projection N jours
- Import fichier coverage
- Alertes rupture

## Import Excel

### Format Articles
```
pn, moq, type_box, qpb, qpp, lead_time, transit_time, seuil_alerte, conso_jour
PN-001, 10, BOX, 100, 1000, 5, 3, 20, 2.5
```

### Format PO
```
po_number, supplier_name, article_pn, quantity, unit_price
PO-2025-001, Fournisseur A, PN-001, 100, 10.50
```

### Format Coverage
```
pn, stock_level, daily_consumption
PN-001, 250, 2.5
```

## Technologie

- **Backend**: Flask
- **Base de données**: SQLite (SQLAlchemy)
- **Auth**: Flask-Login
- **Frontend**: Bootstrap 5 + Jinja2
- **Import/Export**: openpyxl, pandas
- **Charts**: Chart.js

## Configuration Production

1. Changer `FLASK_ENV=production`
2. Générer une `SECRET_KEY` forte
3. Utiliser une base de données (MySQL)
4. Activer HTTPS (`SESSION_COOKIE_SECURE=True`)
5. Configurer un serveur WSGI (Gunicorn, uWSGI)

## Support

Pour les problèmes ou questions, consulter la documentation Flask officielle.

---

**COBA Automotive** © 2025
