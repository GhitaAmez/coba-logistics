# CHANGELOG - COBA Logistics

## [1.0.0] - 2025-01-24

### ✨ Initiale (Complète)

#### Fonctionnalités Principales
- **Authentification**
  - Enregistrement utilisateurs
  - Connexion/déconnexion
  - Rôles (admin, manager, user)
  - Sessions Flask-Login 24h

- **Articles (PN)**
  - CRUD complet
  - Import/Export Excel
  - Gestion MOQ, délais, seuils
  - Consommation journalière
  - Calcul stock en temps réel

- **Fournisseurs**
  - Liste avec pagination
  - Filtrage statut (actif/inactif)
  - Gestion délais (lead time + transit)
  - Édition complète

- **Commandes (PO)**
  - Création multi-lignes
  - Import Excel
  - Suivi statut (EN_COURS, RECUE, EN_RETARD)
  - Calcul date arrivée automatique
  - Alertes retard
  - Commentaires

- **Stock**
  - Mouvements IN/OUT
  - Historique avec filtres
  - Interdiction OUT si stock insuffisant
  - Calcul stock = SUM(IN) - SUM(OUT)
  - Détail par article

- **Propositions de Commandes**
  - Calcul automatique
  - Basé sur: MOQ + consommation + objectif 30j
  - Export Excel
  - Messages si données manquantes

- **Coverage / Projection Stock**
  - Analyse couverture
  - Projection N jours
  - Statuts: OK / ALERTE / RUPTURE
  - Import coverage Excel
  - Alertes automatiques

- **Dashboard**
  - KPI principaux
  - Statistiques stock
  - Derniers mouvements
  - Graphiques prêts (Chart.js)

#### Backend
- Architecture Factory Pattern Flask
- Blueprints modulaires (7 modules)
- SQLAlchemy ORM
- Validation données
- Gestion erreurs

#### Frontend
- Bootstrap 5 responsive
- Jinja2 templates
- Navbar navigation
- Pagination
- Messages flash
- Design COBA (palette couleurs)

#### Database
- SQLite (dev)
- 6 modèles + User
- Relations complètes
- Constraints unicité
- Index optimisés

#### Import/Export
- openpyxl pour Excel
- pandas pour CSV
- Import articles, PO, coverage
- Export articles, propositions
- Validation + messages erreurs

#### Tests
- Unitaires de base
- Creation app
- Modèles
- Routes

#### Documentation
- README.md (guide principal)
- QUICKSTART.md (démarrage)
- TECHNICAL.md (architecture)
- INDEX.md (sommaire)
- CHANGELOG (ce fichier)

### 🏗️  Architecture

```
MVC avec Blueprints
├── Models (6 + User)
├── Routes (8 blueprints)
└── Templates (25+ vues)
```

### 📊 DB Schema

```
users (id, username, email, password_hash, role, active, created_at, last_login)
articles (id, pn, moq, type_box, qpb, qpp, lead_time, transit_time, seuil_alerte, conso_jour)
suppliers (id, name, contact, email, phone, lead_time_supplier, transit_time, active)
purchase_orders (id, po_number, supplier_id, order_date, expected_arrival_date, status, comment)
po_lines (id, po_id, article_id, quantity, unit_price, actual_delivery_date)
stock_movements (id, article_id, movement_type, quantity, reference, reason, user_id, created_at)
coverage (id, article_id, coverage_days, stock_level, daily_consumption, coverage_status, calculation_date)
```

### 📦 Dépendances

```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-WTF==1.2.1
WTForms==3.1.1
openpyxl==3.11.0
pandas==2.1.4
python-dotenv==1.0.0
Werkzeug==3.0.1
```

### 🔐 Sécurité

- Authentification requise (sauf auth routes)
- Hash password Werkzeug
- Session Flask-Login
- Validation données
- Contraintes DB

### ✅ Tests

- Tests unitaires inclus
- Structure check script
- Validation configuration

### 📈 Performance

- Pagination (20 items)
- Index DB
- Query optimization
- Lazy loading

### 🎨 UI/UX

- Bootstrap 5
- Palette COBA officielle
- Responsive design
- Messages clairs
- No dummy data

---

## À venir (Phase 2)

- [ ] Graphiques temps réel (Chart.js)
- [ ] Alertes email
- [ ] Mobile app
- [ ] Multi-entrepôts
- [ ] API REST
- [ ] Dashboard avancé

---

**Version Actuelle**: 1.0.0  
**Statut**: Stable / Production-ready  
**Date**: 24 janvier 2025
