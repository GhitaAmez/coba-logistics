from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Configuration
    from config import config
    app.config.from_object(config[config_name])
    
    # Initialiser extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
    
    # Créer dossier uploads
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    # Enregistrer blueprints
    with app.app_context():
        from app.routes.auth import auth_bp
        from app.routes.dashboard import dashboard_bp
        from app.routes.articles import articles_bp
        from app.routes.suppliers import suppliers_bp
        from app.routes.po import po_bp
        from app.routes.stock import stock_bp
        from app.routes.proposals import proposals_bp
        from app.routes.coverage import coverage_bp
        from app.routes.admin import admin_bp
        
        app.register_blueprint(auth_bp)
        app.register_blueprint(dashboard_bp)
        app.register_blueprint(articles_bp)
        app.register_blueprint(suppliers_bp)
        app.register_blueprint(po_bp)
        app.register_blueprint(stock_bp)
        app.register_blueprint(proposals_bp)
        app.register_blueprint(coverage_bp)
        app.register_blueprint(admin_bp)
        
        # Créer tables
        db.create_all()
        
        # Charger user pour login_manager
        from app.models import User
        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))
    
    return app
