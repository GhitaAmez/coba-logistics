from app import db
from datetime import datetime

class StockMovement(db.Model):
    """Modèle Mouvement de Stock"""
    __tablename__ = 'stock_movements'
    
    id = db.Column(db.Integer, primary_key=True)
    article_id = db.Column(db.Integer, db.ForeignKey('articles.id'), nullable=False)
    movement_type = db.Column(db.String(10), nullable=False)  # IN ou OUT
    quantity = db.Column(db.Integer, nullable=False)
    reference = db.Column(db.String(100))  # Référence PO, bon d'entrée, etc.
    reason = db.Column(db.String(100))  # Raison du mouvement
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    def __repr__(self):
        return f'<StockMovement {self.article_id} {self.movement_type}:{self.quantity}>'
