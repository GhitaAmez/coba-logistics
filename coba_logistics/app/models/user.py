from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db
from datetime import datetime

class User(UserMixin, db.Model):
    """Modèle Utilisateur"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(30), default='utilisateur')  # admin, responsable_logistique, utilisateur, plannificateur, approvisionneur
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    ROLES = {
        'admin': 'Admin',
        'responsable_logistique': 'Responsable Logistique',
        'utilisateur': 'Utilisateur',
        'plannificateur': 'Plannificateur',
        'approvisionneur': 'Approvisionneur'
    }
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_role_display(self):
        return self.ROLES.get(self.role, self.role)
    
    def __repr__(self):
        return f'<User {self.username}>'

