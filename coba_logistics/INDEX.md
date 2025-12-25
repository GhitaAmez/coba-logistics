# COBA LOGISTICS - Guide Complet du Projet

## 📋 TABLE DES MATIÈRES

1. [Vue d'ensemble](#vue-densemble)
2. [Installation](#installation)
3. [Fonctionnalités](#fonctionnalités)
4. [Structure](#structure)
5. [Guides](#guides)
6. [Documentation](#documentation)

---

## 🎯 Vue d'ensemble

**COBA Logistics** est un système de gestion logistique complet pour COBA Automotive, développé en Flask.

### Points clés:
- ✅ **Prêt à l'emploi** - Fonctionne immédiatement après installation
- ✅ **Sans données d'exemple** - Interfaces vides par défaut
- ✅ **Full-Stack** - Backend + Frontend + Base de données
- ✅ **Extensible** - Architecture modulaire (Blueprints)
- ✅ **Responsive** - Bootstrap 5
- ✅ **Sécurisé** - Authentification + Rôles

### Technos:
- **Backend**: Flask 3.0.0
- **DB**: SQLite (→ MySQL production)
- **Auth**: Flask-Login
- **Frontend**: Jinja2 + Bootstrap 5
- **Import/Export**: openpyxl, pandas
- **Charts**: Chart.js (prêt)

---

## 🚀 Installation

### Option 1: Setup automatique (Recommandé)

**Windows**: 
```bash
double-cliquer sur setup.bat
```

**Linux/Mac**:
```bash
chmod +x setup.sh && ./setup.sh
```

### Option 2: Manuel
```bash
# 1. Environnement virtuel
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Dépendances
pip install -r requirements.txt

# 3. Démarrer
python run.py
```

### Accès initial
- **URL**: http://localhost:5000
- **User**: admin
- **Pass**: admin123

⚠️ **Changez le mot de passe!**

---

## 📦 Fonctionnalités

### A) Articles (PN)
| | |
|---|---|
| **Fonctions** | CRUD complet, Import/Export Excel |
| **Champs** | pn (unique), moq, type_box, qpb, qpp, lead_time, transit_time, seuil_alerte, conso_jour |
| **Calculs** | Stock actuel = IN - OUT |
| **Alertes** | Stock < seuil_alerte |

### B) Fournisseurs
| | |
|---|---|
| **Fonctions** | Création, modification, filtrages |
| **Champs** | nom (unique), contact, email, phone, lead_time, transit_time, statut |
| **Auto** | Aucune |

### C) Commandes (PO)
| | |
|---|---|
| **Fonctions** | CRUD, Import Excel, suivi |
| **Champs** | po_number (unique), fournisseur, date_commande, date_arrivée_prévue (auto), statut, commentaire |
| **Calculs** | Date arrivée = date_commande + lead_time_fournisseur + transit_time |
| **Alertes** | EN_RETARD si date_arrivée < now() et status ≠ RECUE |

### D) Stock
| | |
|---|---|
| **Fonctions** | Mouvements IN/OUT, historique, filtres |
| **Sécurité** | Interdit OUT si stock insuffisant |
| **Calculs** | Stock = SUM(IN) - SUM(OUT) |

### E) Propositions
| | |
|---|---|
| **Formule** | Basée sur MOQ + consommation + objectif 30j couverture |
| **Condition** | MOQ et conso_jour doivent être > 0 |
| **Export** | Excel avec quantités proposées |

### F) Coverage / Projection
| | |
|---|---|
| **Formule** | Jours de couverture = Stock / Conso/jour |
| **Statuts** | OK (≥30j), ALERTE (7-29j), RUPTURE (<7j) |
| **Projection** | Stock projeté = Stock - (Conso × N jours) |
| **Import** | Excel avec pn, stock_level, daily_consumption |

---

## 📂 Structure du Projet

```
coba_logistics/
├── 📄 Documentation
│   ├── README.md              ← Guide principal
│   ├── QUICKSTART.md          ← Démarrage rapide
│   ├── TECHNICAL.md           ← Détails techniques
│   └── INDEX.md               ← Ce fichier
│
├── ⚙️  Configuration
│   ├── config.py              ← Config Flask
│   ├── requirements.txt        ← Dépendances pip
│   ├── .env.example          ← Variables env
│   └── .gitignore            ← Git
│
├── 🚀 Application
│   ├── run.py                ← Point d'entrée
│   ├── app/
│   │   ├── __init__.py       ← Factory app
│   │   │
│   │   ├── 📊 models/        ← Modèles SQLAlchemy
│   │   │   ├── user.py
│   │   │   ├── article.py
│   │   │   ├── supplier.py
│   │   │   ├── po.py
│   │   │   ├── stock.py
│   │   │   └── coverage.py
│   │   │
│   │   ├── 🛣️  routes/       ← Blueprints Flask
│   │   │   ├── auth.py       ← Connexion
│   │   │   ├── dashboard.py  ← Accueil
│   │   │   ├── articles.py
│   │   │   ├── suppliers.py
│   │   │   ├── po.py
│   │   │   ├── stock.py
│   │   │   ├── proposals.py
│   │   │   └── coverage.py
│   │   │
│   │   ├── 🎨 templates/    ← Templates Jinja2
│   │   │   ├── base.html
│   │   │   ├── auth/
│   │   │   ├── dashboard/
│   │   │   ├── articles/
│   │   │   ├── suppliers/
│   │   │   ├── po/
│   │   │   ├── stock/
│   │   │   ├── proposals/
│   │   │   └── coverage/
│   │   │
│   │   ├── 📦 static/       ← Assets
│   │   │   ├── css/style.css
│   │   │   ├── js/
│   │   │   └── img/
│   │   │
│   │   └── 🔧 utils/        ← Utilitaires
│   │       └── excel_import.py
│   │
│   └── uploads/             ← Fichiers uploadés
│
├── 🧪 Tests
│   └── tests.py
│   └── check_structure.py
│
└── 📋 Setup
    ├── setup.sh
    └── setup.bat
```

---

## 📖 Guides

### 🎓 Pour Démarrer
→ Lire [QUICKSTART.md](QUICKSTART.md)

### 🔍 Pour Comprendre le Code
→ Lire [TECHNICAL.md](TECHNICAL.md)

### 📚 Pour Déployer
→ Lire [README.md](README.md)

---

## 📚 Documentation

### Par Module

#### 1. Authentification (`app/routes/auth.py`)
- Enregistrement nouveau user
- Connexion avec session
- Déconnexion

#### 2. Dashboard (`app/routes/dashboard.py`)
- KPI principaux
- Statistiques
- Graphiques (Chart.js ready)

#### 3. Articles (`app/routes/articles.py`)
- Liste, création, édition, suppression
- Import/Export Excel
- Recherche et pagination

#### 4. Fournisseurs (`app/routes/suppliers.py`)
- CRUD complet
- Filtrage statut
- Délais configurables

#### 5. Commandes (`app/routes/po.py`)
- Création multi-lignes
- Import Excel
- Suivi + alertes retard
- Calcul date arrivée auto

#### 6. Stock (`app/routes/stock.py`)
- Dashboard stock
- Mouvements IN/OUT
- Historique filtré
- Détail article

#### 7. Propositions (`app/routes/proposals.py`)
- Calcul automatique
- Export Excel
- Messages si données manquantes

#### 8. Coverage (`app/routes/coverage.py`)
- Dashboard coverage
- Projections N jours
- Import coverage Excel
- Alertes rupture

### Par Modèle

#### User
```python
username, email, password_hash, role (admin/manager/user), active
```

#### Article
```python
pn (UNIQUE), moq, type_box, qpb, qpp, lead_time, transit_time, seuil_alerte, conso_jour
Relation: stock_movements, po_lines, coverage_records
```

#### Supplier
```python
name (UNIQUE), contact, email, phone, lead_time_supplier, transit_time, active
Relation: purchase_orders
```

#### PurchaseOrder
```python
po_number (UNIQUE), supplier_id, order_date, expected_arrival_date, status, comment
Statuts: EN_COURS, RECUE, EN_RETARD
Relation: lines (POLine)
```

#### StockMovement
```python
article_id, movement_type (IN/OUT), quantity, reference, reason, user_id, created_at
Utilisé pour: Calcul stock en temps réel
```

#### Coverage
```python
article_id, coverage_days, stock_level, daily_consumption, coverage_status, calculation_date
Statuts: OK, ALERTE, RUPTURE
Utilisé pour: Analyse et alertes
```

---

## 🔐 Sécurité

- ✅ Authentification obligatoire (sauf login/register)
- ✅ Sessions Flask-Login
- ✅ Hash password (Werkzeug)
- ✅ Validation unicité (PN, PO#)
- ✅ Contrôle stock (OUT > disponible = forbidden)
- ✅ Cascade delete relations

### À améliorer:
- [ ] CSRF tokens sur tous les forms
- [ ] Rate limiting login
- [ ] Audit log
- [ ] Chiffrement données sensibles

---

## 🧪 Tests

### Exécuter
```bash
python -m unittest tests.py -v
```

### Inclus:
- Creation app
- Creation user
- Creation article
- Login/logout
- Form submissions

---

## 🚢 Déploiement

### Développement
```bash
python run.py  # Debug ON, port 5000
```

### Production
```bash
gunicorn -w 4 -b 0.0.0.0:8000 run:app
```

### Docker (bonus)
```dockerfile
FROM python:3.10
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-b", "0.0.0.0:5000", "run:app"]
```

---

## 📊 Formules Clés

| Calcul | Formule |
|--------|---------|
| Stock actuel | SUM(IN) - SUM(OUT) |
| Coverage jours | Stock / Conso/jour |
| Jours avant rupture | Stock / Conso/jour |
| Date arrivée PO | Date_cmd + Lead_time + Transit_time |
| Quantité proposée | MOQ × CEILING((Stock_gap) / MOQ) |
| Statut coverage | OK (≥30j) / ALERTE (7-29j) / RUPTURE (<7j) |

---

## 🎨 Branding

### Palette COBA
```css
--coba-bg: #F4F6F8;         /* Fond clair */
--coba-white: #FFFFFF;      /* Blanc */
--coba-title: #1F3C88;      /* Bleu foncé */
--coba-accent: #EAF2FB;     /* Bleu clair */
```

### Composants
- Navbar avec logo COBA
- Cartes avec ombre douce
- Tableaux responsive
- Badges statut colorés
- Messages "Aucune donnée"

---

## 📈 Performance

### Optimisé pour:
- 1000+ articles
- 500+ commandes
- 10k+ mouvements stock
- 100+ utilisateurs

### Avec:
- Index DB
- Pagination (20 items)
- Query optimization
- Lazy loading relations

---

## 🔮 Roadmap

### Phase 1 (FAIT ✅)
- ✅ Scaffolding Flask
- ✅ Modèles DB
- ✅ CRUD Articles, Suppliers, PO, Stock
- ✅ Import/Export Excel
- ✅ Coverage & Propositions
- ✅ Interface Bootstrap
- ✅ Authentification

### Phase 2 (À faire)
- [ ] Dashboard temps réel (Chart.js)
- [ ] Alertes email
- [ ] Mobile app
- [ ] Multi-entrepôts
- [ ] API REST
- [ ] Prévisions AI

### Phase 3 (Futur)
- [ ] ERP integration
- [ ] EDI messages
- [ ] Advanced analytics
- [ ] Blockchain traceability

---

## 📞 Support

- 📖 Lire QUICKSTART.md pour démarrer
- 🔧 Lire TECHNICAL.md pour le détail
- 📖 Lire README.md pour la config
- 🐛 Consulter les logs: `*.log`

---

## 📝 License

Propriétaire © COBA Automotive 2025

---

## ✨ Fait avec

- 💚 Flask
- 🗄️  SQLAlchemy
- 📊 Bootstrap
- 📁 openpyxl/pandas

---

**Prêt? → [QUICKSTART.md](QUICKSTART.md)**
