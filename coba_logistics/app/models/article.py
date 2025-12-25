from app import db
from datetime import datetime

class Article(db.Model):
    """Modèle Article (PN - Part Number)"""
    __tablename__ = 'articles'
    
    id = db.Column(db.Integer, primary_key=True)
    pn = db.Column(db.String(50), unique=True, nullable=False, index=True)  # Part Number unique
    moq = db.Column(db.Integer, default=1)  # Minimum Order Quantity
    type_box = db.Column(db.String(50))  # Type d'emballage
    qpb = db.Column(db.Integer)  # Quantité Par Boîte
    qpp = db.Column(db.Integer)  # Quantité Par Palette
    lead_time = db.Column(db.Integer, default=0)  # Délai de fabrication (jours)
    transit_time = db.Column(db.Integer, default=0)  # Délai de transport (jours)
    seuil_alerte = db.Column(db.Integer, default=10)  # Seuil d'alerte stock
    conso_jour = db.Column(db.Float, default=0.0)  # Consommation journalière
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    stock_movements = db.relationship('StockMovement', backref='article', lazy=True, cascade='all, delete-orphan')
    po_lines = db.relationship('POLine', backref='article', lazy=True)
    
    def get_current_stock(self):
        """Retourne le stock actuel = IN - OUT"""
        from app.models.stock import StockMovement
        movements = StockMovement.query.filter_by(article_id=self.id).all()
        in_qty = sum(m.quantity for m in movements if m.movement_type == 'IN')
        out_qty = sum(m.quantity for m in movements if m.movement_type == 'OUT')
        return in_qty - out_qty
    
    def __repr__(self):
        return f'<Article {self.pn}>'
