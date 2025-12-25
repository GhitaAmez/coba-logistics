from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Article, Supplier, PurchaseOrder, StockMovement

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/')

@dashboard_bp.route('')
@login_required
def index():
    """Dashboard principal"""
    # Statistiques générales
    total_articles = Article.query.count()
    total_suppliers = Supplier.query.filter_by(active=True).count()
    
    # PO en cours
    po_ongoing = PurchaseOrder.query.filter_by(status='EN_COURS').count()
    po_delayed = PurchaseOrder.query.filter_by(status='EN_RETARD').count()
    
    # Articles avec stock bas
    articles = Article.query.all()
    low_stock_count = 0
    for article in articles:
        if article.get_current_stock() < article.seuil_alerte:
            low_stock_count += 1
    
    # Dernier mouvement de stock
    latest_movements = StockMovement.query.order_by(StockMovement.created_at.desc()).limit(5).all()
    
    # Stock total
    total_stock_value = 0
    for article in articles:
        total_stock_value += article.get_current_stock()
    
    return render_template('dashboard/index.html',
                         total_articles=total_articles,
                         total_suppliers=total_suppliers,
                         po_ongoing=po_ongoing,
                         po_delayed=po_delayed,
                         low_stock_count=low_stock_count,
                         latest_movements=latest_movements,
                         total_stock_value=total_stock_value)

@dashboard_bp.route('api/chart-data')
@login_required
def chart_data():
    """Données pour les graphiques"""
    articles = Article.query.all()
    
    if not articles:
        return jsonify({
            'labels': [],
            'stocks': [],
            'consumption': []
        })
    
    labels = [a.pn for a in articles[:20]]  # Limiter à 20 articles
    stocks = [a.get_current_stock() for a in articles[:20]]
    consumption = [a.conso_jour for a in articles[:20]]
    
    return jsonify({
        'labels': labels,
        'stocks': stocks,
        'consumption': consumption
    })
