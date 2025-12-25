from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import StockMovement, Article
from datetime import datetime, timedelta

stock_bp = Blueprint('stock', __name__, url_prefix='/stock')

@stock_bp.route('')
@login_required
def dashboard():
    """Tableau de bord stock"""
    articles = Article.query.all()
    
    # Calculer les statistiques
    total_stock = 0
    low_stock_items = 0
    
    for article in articles:
        stock = article.get_current_stock()
        total_stock += stock
        if stock < article.seuil_alerte:
            low_stock_items += 1
    
    # Derniers mouvements
    movements = StockMovement.query.order_by(StockMovement.created_at.desc()).limit(10).all()
    
    return render_template('stock/dashboard.html',
                         total_stock=total_stock,
                         low_stock_items=low_stock_items,
                         articles_count=len(articles),
                         movements=movements)

@stock_bp.route('/movements')
@login_required
def movements():
    """Liste des mouvements de stock"""
    page = request.args.get('page', 1, type=int)
    movement_type = request.args.get('type', 'all')
    article_id = request.args.get('article_id', type=int)
    
    query = StockMovement.query
    
    if movement_type in ['IN', 'OUT']:
        query = query.filter_by(movement_type=movement_type)
    
    if article_id:
        query = query.filter_by(article_id=article_id)
    
    movements = query.order_by(StockMovement.created_at.desc()).paginate(page=page, per_page=20)
    articles = Article.query.all()
    
    return render_template('stock/movements.html',
                         movements=movements,
                         movement_type=movement_type,
                         article_id=article_id,
                         articles=articles)

@stock_bp.route('/add-movement', methods=['GET', 'POST'])
@login_required
def add_movement():
    """Ajouter un mouvement de stock"""
    articles = Article.query.all()
    
    if request.method == 'POST':
        article_id = request.form.get('article_id', type=int)
        movement_type = request.form.get('movement_type')
        quantity = request.form.get('quantity', type=int)
        reference = request.form.get('reference', '')
        reason = request.form.get('reason', '')
        
        article = Article.query.get(article_id)
        if not article:
            flash('Article introuvable', 'error')
            return redirect(url_for('stock.add_movement'))
        
        # Vérifier les OUT
        if movement_type == 'OUT':
            current_stock = article.get_current_stock()
            if quantity > current_stock:
                flash(f'Stock insuffisant pour {article.pn}. Stock actuel: {current_stock}', 'error')
                return redirect(url_for('stock.add_movement'))
        
        try:
            movement = StockMovement(
                article_id=article_id,
                movement_type=movement_type,
                quantity=quantity,
                reference=reference,
                reason=reason,
                user_id=current_user.id
            )
            db.session.add(movement)
            db.session.commit()
            
            flash(f'Mouvement enregistré: {movement_type} {quantity} pour {article.pn}', 'success')
            return redirect(url_for('stock.movements'))
        except Exception as e:
            flash(f'Erreur : {str(e)}', 'error')
            return redirect(url_for('stock.add_movement'))
    
    return render_template('stock/add_movement.html', articles=articles)

@stock_bp.route('/article/<int:article_id>')
@login_required
def article_stock(article_id):
    """Détails stock d'un article"""
    article = Article.query.get_or_404(article_id)
    page = request.args.get('page', 1, type=int)
    
    movements = StockMovement.query.filter_by(article_id=article_id).order_by(
        StockMovement.created_at.desc()).paginate(page=page, per_page=20)
    
    current_stock = article.get_current_stock()
    in_qty = sum(m.quantity for m in article.stock_movements if m.movement_type == 'IN')
    out_qty = sum(m.quantity for m in article.stock_movements if m.movement_type == 'OUT')
    
    return render_template('stock/article_detail.html',
                         article=article,
                         movements=movements,
                         current_stock=current_stock,
                         in_qty=in_qty,
                         out_qty=out_qty)
