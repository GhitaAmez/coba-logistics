# Documentation Technique - COBA Logistics

## Architecture Globale

### Pattern MVC avec Blueprints Flask
```
Request → Route (Blueprint) → Model (DB) → Template → Response
```

### Modules
- **auth**: Authentification, sessions Flask-Login
- **dashboard**: KPI et visualisations principales
- **articles**: Gestion des PN (Part Numbers)
- **suppliers**: Gestion des fournisseurs
- **po**: Commandes d'achat (Purchase Orders)
- **stock**: Mouvements et historique stock
- **proposals**: Calcul automatique des propositions
- **coverage**: Projections et coverage analysis

---

## Modèles de Données

### User
```
id (PK), username (UNIQUE), email (UNIQUE), password_hash, role, active, created_at, last_login
```

### Article
```
id (PK), pn (UNIQUE), moq, type_box, qpb, qpp, lead_time, transit_time, seuil_alerte, conso_jour, created_at, updated_at
```

### Supplier
```
id (PK), name (UNIQUE), contact, email, phone, lead_time_supplier, transit_time, active, created_at, updated_at
```

### PurchaseOrder
```
id (PK), po_number (UNIQUE), supplier_id (FK), order_date, expected_arrival_date, status, comment, created_at, updated_at
Status: EN_COURS | RECUE | EN_RETARD
```

### POLine
```
id (PK), po_id (FK), article_id (FK), quantity, unit_price, actual_delivery_date, created_at
```

### StockMovement
```
id (PK), article_id (FK), movement_type, quantity, reference, reason, created_at, user_id (FK)
movement_type: IN | OUT
```

### Coverage
```
id (PK), article_id (FK), coverage_days, stock_level, daily_consumption, coverage_status, calculation_date
coverage_status: OK | ALERTE | RUPTURE
```

---

## Formules et Calculs

### 1. Stock Actuel
```
Stock = SUM(Mouvements IN) - SUM(Mouvements OUT)
```

### 2. Couverture (jours)
```
Coverage Days = Stock / Consommation Journalière
```

### 3. Statut Coverage
```
Si Coverage Days >= 30  → OK
Si Coverage Days >= 7   → ALERTE
Si Coverage Days < 7    → RUPTURE
```

### 4. Proposition de Commande
```
Objectif Coverage = 30 jours (configurable)
Needed Stock = Consommation/jour × 30
Stock Gap = Needed Stock - Stock Actuel

Si Stock Gap > 0:
  Quantité = MOQ × CEILING(Stock Gap / MOQ)
Sinon:
  Pas de proposition
```

### 5. Date d'Arrivée PO
```
Expected Arrival = Order Date + Lead Time Fournisseur + Transit Time
```

### 6. Alertes Retard
```
Si Expected Arrival Date < Now() ET Status ≠ RECUE:
  Status = EN_RETARD
```

### 7. Jours avant Rupture
```
Days to Stockout = Stock / Consommation/jour
(Si Conso = 0, alors illimité)
```

---

## Flux de Données

### Import Articles (Excel)
```
Upload Excel
  ↓
Parse Openpyxl/Pandas
  ↓
Validation (PN unique)
  ↓
Create Article objects
  ↓
DB Commit
  ↓
Message succès/erreurs
```

### Mouvement de Stock
```
Utilisateur → Form add_movement
  ↓
Validation stock suffisant (si OUT)
  ↓
Create StockMovement
  ↓
Recalcul stock = SUM(IN) - SUM(OUT)
  ↓
Vérif alertes seuil
```

### Calcul Propositions
```
Pour chaque Article:
  ↓
Vérif MOQ et Conso configurés
  ↓
Récup stock actuel (calcul temps réel)
  ↓
Calcul gap vs objectif 30j
  ↓
Arrondi à MOQ supérieur
  ↓
Affichage proposition
```

### Création PO
```
Form create_po
  ↓
Validation PN unique
  ↓
Vérif fournisseur existe
  ↓
Calcul expected_arrival_date
  ↓
Add POLines
  ↓
DB Commit
```

---

## API Endpoints Clés

### Auth
- POST `/auth/register` - Enregistrement
- POST `/auth/login` - Connexion
- GET `/auth/logout` - Déconnexion

### Dashboard
- GET `/` - Page d'accueil
- GET `/api/chart-data` - Données graphiques (JSON)

### Articles
- GET `/articles` - Liste (pagination)
- GET `/articles/<id>/edit` - Édition
- POST `/articles/create` - Création
- POST `/articles/<id>/delete` - Suppression
- POST `/articles/import` - Import Excel
- GET `/articles/export` - Export Excel

### Stock
- GET `/stock` - Dashboard stock
- GET `/stock/movements` - Historique mouvements
- POST `/stock/add-movement` - Ajouter mouvement
- GET `/stock/article/<id>` - Détail stock article

### Commandes
- GET `/po` - Liste PO
- POST `/po/create` - Créer PO
- GET `/po/<id>/view` - Détail PO
- POST `/po/<id>/edit` - Modifier statut
- POST `/po/import` - Import Excel

### Coverage
- GET `/coverage` - Dashboard coverage
- GET `/coverage/projections` - Projections (N jours)
- POST `/coverage/import` - Import coverage Excel

### Propositions
- GET `/proposals` - Liste propositions
- GET `/proposals/export` - Export Excel

---

## Sécurité

### Authentification
- Tous les endpoints protégés par `@login_required`
- Sessions Flask-Login (configurable 24h)
- Hash password avec Werkzeug

### Validation
- Unicité PN, PO number, supplier name
- Validation quantité > 0
- Validation stock suffisant pour OUT

### CSRF
- Flask-WTF (optionnel sur forms POST)
- En production: activer SESSION_COOKIE_SECURE

---

## Performance

### Optimisations implémentées
- Index sur `pn`, `po_number`, `created_at`
- Relations lazy loading
- Pagination (20 items par page)
- Requêtes optimisées (filtres early)

### À améliorer (futur)
- Cache Redis pour KPI
- Indexation fulltext search
- Trigger DB pour alertes

---

## Gestion des Erreurs

### Import Excel
- Colonne manquante → Message clair
- Doublon PN → Sauté avec log
- Type invalide → Message par ligne
- Max 5 erreurs affichées

### Stock
- OUT > Stock → Forbidden + message
- Référence FK → Cascade delete

### PO
- Retard auto-détecté → Status change

---

## Tests

### Exécuter
```bash
python -m unittest tests.py -v
```

### Coverage
```bash
python -m coverage run -m unittest tests
python -m coverage report
```

---

## Déploiement

### Développement
```bash
python run.py
# Debug ON, port 5000
```

### Production
```bash
gunicorn -w 4 -b 0.0.0.0:8000 run:app
```

### Configuration production
```python
# config.py
DEBUG = False
SESSION_COOKIE_SECURE = True  # HTTPS seulement
DATABASE_URL = 'mysql+pymysql://...'  # MySQL
```

---

## Extension Future

- [ ] Alertes email
- [ ] Dashboard temps réel (WebSocket)
- [ ] Multi-entrepôts
- [ ] Prévisions AI
- [ ] Intégration ERP
- [ ] Mobile app
- [ ] Analytics avancée

---

## Troubleshooting

### Erreur: "duplicate key value"
Vérifier unicité PN/PO number avant insert

### DB verrouillée
SQLite n'aime pas les accès concurrents → MySQL recommandé

### Import freezes
Fichier trop gros → Max 16MB

### Calculs incorrects
Vérifier que conso_jour > 0 pour propositions

---

**Version**: 1.0  
**Dernière maj**: 2025-01-24  
**Licence**: Propriétaire COBA
