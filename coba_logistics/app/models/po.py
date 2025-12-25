from app import db
from datetime import datetime, timedelta

class PurchaseOrder(db.Model):
    """Modèle Commande d'Achat (PO)"""
    __tablename__ = 'purchase_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    po_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False)
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    expected_arrival_date = db.Column(db.DateTime)  # Auto-calculée
    status = db.Column(db.String(20), default='EN_COURS')  # EN_COURS, RECUE, EN_RETARD
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    lines = db.relationship('POLine', backref='purchase_order', lazy=True, cascade='all, delete-orphan')
    
    def calculate_expected_arrival(self):
        """Calcule la date d'arrivée prévue basée sur les délais fournisseur et transport"""
        if self.supplier and self.order_date:
            total_days = self.supplier.lead_time_supplier + self.supplier.transit_time
            self.expected_arrival_date = self.order_date + timedelta(days=total_days)
    
    def check_delay(self):
        """Vérifie si la commande est en retard"""
        if self.expected_arrival_date and self.status != 'RECUE':
            if datetime.utcnow() > self.expected_arrival_date:
                self.status = 'EN_RETARD'
    
    def __repr__(self):
        return f'<PurchaseOrder {self.po_number}>'

class POLine(db.Model):
    """Modèle Ligne de Commande"""
    __tablename__ = 'po_lines'
    
    id = db.Column(db.Integer, primary_key=True)
    po_id = db.Column(db.Integer, db.ForeignKey('purchase_orders.id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('articles.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float)
    actual_delivery_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<POLine PO:{self.po_id} Article:{self.article_id}>'
