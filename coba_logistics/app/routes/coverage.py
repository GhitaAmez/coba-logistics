from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, jsonify
from flask_login import login_required
from app import db
from app.models import Article, Coverage
from app.utils.excel_import import import_coverage_from_excel
from datetime import datetime
import io
from openpyxl import Workbook

coverage_bp = Blueprint('coverage', __name__, url_prefix='/coverage')

@coverage_bp.route('')
@login_required
def dashboard():
    """Dashboard Coverage/Projection Stock"""
    articles = Article.query.all()
    
    if not articles:
        return render_template('coverage/dashboard.html',
                             coverage_data=None,
                             message="Aucune donnée")
    
    coverage_data = []
    
    for article in articles:
        # Vérifier les données manquantes
        if article.conso_jour == 0:
            continue
        
        current_stock = article.get_current_stock()
        
        # Créer ou mettre à jour le coverage
        coverage = Coverage.query.filter_by(article_id=article.id).order_by(Coverage.calculation_date.desc()).first()
        
        if not coverage:
            coverage = Coverage(
                article_id=article.id,
                stock_level=current_stock,
                daily_consumption=article.conso_jour
            )
            db.session.add(coverage)
        else:
            coverage.stock_level = current_stock
            coverage.daily_consumption = article.conso_jour
            coverage.calculation_date = datetime.utcnow()
        
        coverage.calculate_coverage()
        
        coverage_data.append({
            'article': article,
            'coverage': coverage,
            'alert_status': 'danger' if coverage.coverage_status == 'RUPTURE' else 'warning' if coverage.coverage_status == 'ALERTE' else 'success'
        })
    
    db.session.commit()
    
    if not coverage_data:
        message = "Aucune donnée (vérifiez que les articles ont une consommation configurée)"
    else:
        message = None
    
    # Compter les alertes
    alerts = {
        'rupture': len([c for c in coverage_data if c['coverage'].coverage_status == 'RUPTURE']),
        'alerte': len([c for c in coverage_data if c['coverage'].coverage_status == 'ALERTE']),
        'ok': len([c for c in coverage_data if c['coverage'].coverage_status == 'OK'])
    }
    
    return render_template('coverage/dashboard.html',
                         coverage_data=coverage_data,
                         message=message,
                         alerts=alerts)

@coverage_bp.route('/projections')
@login_required
def projections():
    """Projection stock sur N jours"""
    projection_days = request.args.get('days', 30, type=int)
    articles = Article.query.all()
    
    if not articles:
        return render_template('coverage/projections.html',
                             projections_data=None,
                             message="Aucune donnée")
    
    projections_data = []
    
    for article in articles:
        if article.conso_jour == 0:
            continue
        
        current_stock = article.get_current_stock()
        projected_stock = current_stock - (article.conso_jour * projection_days)
        
        # Jours avant rupture
        if article.conso_jour > 0:
            days_to_stockout = int(current_stock / article.conso_jour)
        else:
            days_to_stockout = 999
        
        projections_data.append({
            'article': article,
            'current_stock': current_stock,
            'daily_consumption': article.conso_jour,
            'projected_stock': max(0, projected_stock),
            'days_to_stockout': days_to_stockout,
            'will_stockout': days_to_stockout <= projection_days
        })
    
    if not projections_data:
        message = "Aucune donnée"
    else:
        message = None
    
    return render_template('coverage/projections.html',
                         projections_data=projections_data,
                         projection_days=projection_days,
                         message=message)

@coverage_bp.route('/import', methods=['GET', 'POST'])
@login_required
def import_coverage():
    """Import Coverage depuis Excel"""
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Aucun fichier sélectionné', 'error')
            return redirect(url_for('coverage.import_coverage'))
        
        file = request.files['file']
        if file.filename == '':
            flash('Aucun fichier sélectionné', 'error')
            return redirect(url_for('coverage.import_coverage'))
        
        try:
            result = import_coverage_from_excel(file)
            flash(result['message'], result['type'])
            return redirect(url_for('coverage.dashboard'))
        except Exception as e:
            flash(f'Erreur lors de l\'import : {str(e)}', 'error')
            return redirect(url_for('coverage.import_coverage'))
    
    return render_template('coverage/import.html')

@coverage_bp.route('/api/chart-data')
@login_required
def chart_data():
    """Données pour les graphiques de coverage"""
    articles = Article.query.limit(20).all()
    
    if not articles:
        return jsonify({
            'labels': [],
            'coverage_days': [],
            'alert_status': []
        })
    
    data = {
        'labels': [],
        'coverage_days': [],
        'alert_status': []
    }
    
    for article in articles:
        if article.conso_jour == 0:
            continue
        
        coverage = Coverage.query.filter_by(article_id=article.id).order_by(Coverage.calculation_date.desc()).first()
        if coverage:
            data['labels'].append(article.pn)
            data['coverage_days'].append(coverage.coverage_days)
            data['alert_status'].append(coverage.coverage_status)
    
    return jsonify(data)
