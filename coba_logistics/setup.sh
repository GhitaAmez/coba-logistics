#!/bin/bash
# Script de setup pour COBA Logistics

echo "=== Setup COBA Logistics ==="

# Créer environnement virtuel
echo "📦 Création de l'environnement virtuel..."
python -m venv venv

# Activer environnement
if [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

echo "✅ Environnement activé"

# Installer dépendances
echo "📥 Installation des dépendances..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Dépendances installées"

# Configuration
echo "⚙️  Configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Fichier .env créé (à personnaliser)"
else
    echo "✅ Fichier .env existe déjà"
fi

# Initialiser la BD
echo "🗄️  Initialisation de la base de données..."
python run.py

echo ""
echo "=== ✅ Setup terminé! ==="
echo ""
echo "Pour démarrer l'application:"
echo "  python run.py"
echo ""
echo "Accédez à: http://localhost:5000"
echo "Identifiant: admin"
echo "Mot de passe: admin123"
