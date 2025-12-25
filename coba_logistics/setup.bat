@echo off
REM Script de setup pour COBA Logistics (Windows)

echo === Setup COBA Logistics ===

REM Créer environnement virtuel
echo Création de l'environnement virtuel...
python -m venv venv

REM Activer environnement
echo Activation de l'environnement...
call venv\Scripts\activate.bat

echo. 
echo Environnement activé!
echo.

REM Installer dépendances
echo Installation des dépendances...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Dépendances installées!
echo.

REM Configuration
echo Configuration...
if not exist ".env" (
    copy .env.example .env
    echo Fichier .env créé (à personnaliser)
) else (
    echo Fichier .env existe déjà
)

REM Initialiser la BD
echo.
echo Initialisation de la base de données...
python run.py

echo.
echo === Setup terminé! ===
echo.
echo Pour démarrer l'application:
echo   python run.py
echo.
echo Accédez à: http://localhost:5000
echo Identifiant: admin
echo Mot de passe: admin123
echo.
pause
