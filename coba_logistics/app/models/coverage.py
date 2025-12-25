from app import db
from datetime import datetime

class Coverage(db.Model):
    """Modèle Coverage / Projection Stock"""
    __tablename__ = 'coverage'
    
    id = db.Column(db.Integer, primary_key=True)
    article_id = db.Column(db.Integer, db.ForeignKey('articles.id'), nullable=False)
    coverage_days = db.Column(db.Integer)  # Nombre de jours de couverture
    stock_level = db.Column(db.Integer)  # Niveau de stock à la date du calcul
    daily_consumption = db.Column(db.Float)  # Consommation journalière
    coverage_status = db.Column(db.String(20))  # OK, ALERTE, RUPTURE
    calculation_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    article = db.relationship('Article', backref='coverage_records', lazy=True)
    
    def calculate_coverage(self):
        """Calcule le nombre de jours de couverture"""
        if self.daily_consumption and self.daily_consumption > 0:
            self.coverage_days = int(self.stock_level / self.daily_consumption)
        else:
            self.coverage_days = 0
        
        # Déterminer le statut
        if self.coverage_days >= 30:
            self.coverage_status = 'OK'
        elif self.coverage_days >= 7:
            self.coverage_status = 'ALERTE'
        else:
            self.coverage_status = 'RUPTURE'
    
    def __repr__(self):
        return f'<Coverage Article:{self.article_id} Days:{self.coverage_days}>'
