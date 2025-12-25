# GUIDE DE DÉMARRAGE RAPIDE - COBA Logistics

## Installation Rapide (Windows)

1. **Double-cliquer sur `setup.bat`**
   - Installe automatiquement tout
   - Crée les dossiers nécessaires
   - Initialise la base de données

2. **Démarrer l'application**
   ```bash
   python run.py
   ```

3. **Accéder à l'interface**
   - URL: http://localhost:5000
   - Identifiant: `admin`
   - Mot de passe: `admin123`

---

## Installation Rapide (Linux/Mac)

1. **Exécuter le script de setup**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Démarrer l'application**
   ```bash
   python run.py
   ```

3. **Accéder à l'interface**
   - URL: http://localhost:5000
   - Identifiant: `admin`
   - Mot de passe: `admin123`

---

## Installation Manuelle

### Étape 1: Environnement virtuel
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### Étape 2: Dépendances
```bash
pip install -r requirements.txt
```

### Étape 3: Configuration
```bash
cp .env.example .env
```

### Étape 4: Démarrer
```bash
python run.py
```

---

## Premiers pas

### 1. Changer le mot de passe admin
- Connexion avec admin/admin123
- Aller dans les paramètres (futur)

### 2. Créer un fournisseur
- Menu "Fournisseurs" → "Créer"
- Remplir: nom, contact, délai fournisseur, transit time
- Exemple:
  - Nom: "Fournisseur A"
  - Lead Time: 5 jours
  - Transit Time: 3 jours

### 3. Créer des articles
- Menu "Articles" → "Créer"
- Champs importants:
  - PN (unique): "PN-2025-001"
  - MOQ: 10
  - Seuil alerte: 50
  - **Consommation/jour: 2.5** (pour les calculs)

### 4. Ajouter du stock
- Menu "Stock" → "Ajouter mouvement"
- Type: Entrée (IN)
- Article: sélectionner
- Quantité: ex 100
- Raison: "Stock initial"

### 5. Créer une commande
- Menu "Commandes" → "Créer"
- PO number: "PO-2025-001"
- Fournisseur: sélectionner
- Ajouter lignes: article + quantité
- La date d'arrivée est calculée automatiquement

### 6. Voir les propositions
- Menu "Logistique" → "Propositions"
- L'app calcule automatiquement les quantités à commander
- Basé sur: MOQ + consommation + stock actuel

### 7. Importer depuis Excel
- Articles: Menu "Articles" → "Importer"
- Commandes: Menu "Commandes" → "Importer"
- Coverage: Menu "Coverage" → "Import Excel"

---

## Fonctionnalités principales

### Dashboard (Accueil)
- Statistiques globales
- KPI (PO en cours, alertes stock)
- Derniers mouvements
- Stock total

### Articles (PN)
- ✅ CRUD complet
- ✅ Import/Export Excel
- ✅ MOQ, délais, seuils
- ✅ Consommation journalière

### Fournisseurs
- ✅ Liste avec filtres
- ✅ Délais fournisseur
- ✅ Statut actif/inactif

### Commandes (PO)
- ✅ Création multi-lignes
- ✅ Import Excel
- ✅ Suivi statut
- ✅ Alertes retard automatiques

### Stock
- ✅ Mouvements IN/OUT
- ✅ Historique complet
- ✅ Filtres
- ✅ Interdiction rupture

### Propositions
- ✅ Calcul automatique
- ✅ Export Excel
- ✅ Messages si données manquantes

### Coverage
- ✅ Projection stock
- ✅ Import fichier coverage
- ✅ Alertes rupture
- ✅ Statut OK/ALERTE/RUPTURE

---

## Format des fichiers d'import

### Articles.xlsx
```
pn | moq | type_box | qpb | qpp | lead_time | transit_time | seuil_alerte | conso_jour
PN-001 | 10 | BOX | 100 | 1000 | 5 | 3 | 50 | 2.5
PN-002 | 5 | CARTON | 50 | 500 | 7 | 2 | 30 | 1.2
```

### PO.xlsx
```
po_number | supplier_name | article_pn | quantity | unit_price
PO-2025-001 | Fournisseur A | PN-001 | 100 | 10.50
PO-2025-001 | Fournisseur A | PN-002 | 50 | 8.25
```

### Coverage.xlsx
```
pn | stock_level | daily_consumption
PN-001 | 250 | 2.5
PN-002 | 100 | 1.2
```

---

## Structure des données

### Flux principal:
1. **Articles** → Créer ou importer
2. **Fournisseurs** → Créer fournisseurs
3. **Stock** → Ajouter stock initial (mouvement IN)
4. **Commandes** → Créer PO ou importer
5. **Coverage** → Voir projections et alertes
6. **Propositions** → Vérifier commandes à faire

### Calculs automatiques:
- **Stock actuel** = Entrées (IN) - Sorties (OUT)
- **Couverture** = Stock / Consommation journalière
- **Jours avant rupture** = Stock / Conso/jour
- **Quantité proposée** = arrondi à MOQ pour 30 jours couverture
- **Date arrivée PO** = Date commande + Lead time fournisseur + Transit time

---

## Dépannage

### La BD n'est pas créée
```bash
python
>>> from app import create_app, db
>>> app = create_app()
>>> with app.app_context(): db.create_all()
```

### Réinitialiser la BD
- Supprimer `coba_logistics.db`
- Relancer `python run.py`

### Port 5000 déjà utilisé
Modifier dans `run.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

---

## Prochaines étapes

- [ ] Configurer paramètres utilisateurs
- [ ] Ajouter des articles
- [ ] Importer fournisseurs
- [ ] Importer commandes
- [ ] Mettre en place mouvements stock
- [ ] Analyser coverage et propositions
- [ ] Configurer alertes (futur)

---

**Questions?** Consultez le README.md ou la documentation Flask officielle.
