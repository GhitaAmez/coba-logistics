from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required
from app import db
from app.models import Article, PurchaseOrder
from datetime import datetime
import io
from openpyxl import Workbook

proposals_bp = Blueprint('proposals', __name__, url_prefix='/proposals')

@proposals_bp.route('')
@login_required
def list_proposals():
    """Liste des propositions de commandes"""
    articles = Article.query.all()
    
    if not articles:
        return render_template('proposals/list.html', proposals=None, message="Aucune donnée")
    
    proposals = []
    
    for article in articles:
        current_stock = article.get_current_stock()
        
        # Vérifier les données manquantes
        missing_data = []
        if article.moq == 0:
            missing_data.append('MOQ')
        if article.conso_jour == 0:
            missing_data.append('Consommation')
        
        if missing_data:
            continue  # Sauter les articles avec données manquantes
        
        # Calculer les PO en cours
        from app.models import POLine
        po_ongoing = db.session.query(db.func.sum(POLine.quantity)).filter(
            POLine.article_id == article.id,
            PurchaseOrder.id == POLine.po_id,
            PurchaseOrder.status == 'EN_COURS'
        ).scalar() or 0
        
        # Objectif coverage par défaut : 30 jours
        coverage_objective = 30
        
        # Calcul de la proposition
        if article.conso_jour > 0:
            needed_for_coverage = (article.conso_jour * coverage_objective) - current_stock
            
            if needed_for_coverage > 0:
                # Arrondir à MOQ
                quantity_to_order = article.moq * ((int(needed_for_coverage / article.moq)) + 1)
                
                proposals.append({
                    'article': article,
                    'current_stock': current_stock,
                    'daily_consumption': article.conso_jour,
                    'po_ongoing': po_ongoing,
                    'quantity_to_order': quantity_to_order,
                    'coverage_days': (current_stock + quantity_to_order) / article.conso_jour if article.conso_jour > 0 else 0
                })
    
    if not proposals:
        message = "Aucune proposition (vérifiez que les articles ont MOQ et consommation configurés)"
    else:
        message = None
    
    return render_template('proposals/list.html', proposals=proposals, message=message)

@proposals_bp.route('/export')
@login_required
def export_proposals():
    """Exporter les propositions en Excel"""
    # Récupérer les propositions
    articles = Article.query.all()
    
    if not articles:
        flash('Aucun article à exporter', 'warning')
        return redirect(url_for('proposals.list_proposals'))
    
    proposals = []
    for article in articles:
        current_stock = article.get_current_stock()
        
        if article.moq == 0 or article.conso_jour == 0:
            continue
        
        coverage_objective = 30
        if article.conso_jour > 0:
            needed_for_coverage = (article.conso_jour * coverage_objective) - current_stock
            if needed_for_coverage > 0:
                quantity_to_order = article.moq * ((int(needed_for_coverage / article.moq)) + 1)
                proposals.append({
                    'pn': article.pn,
                    'current_stock': current_stock,
                    'daily_consumption': article.conso_jour,
                    'quantity_to_order': quantity_to_order,
                    'coverage_days': (current_stock + quantity_to_order) / article.conso_jour
                })
    
    if not proposals:
        flash('Aucune proposition à exporter', 'warning')
        return redirect(url_for('proposals.list_proposals'))
    
    # Créer le workbook
    wb = Workbook()
    ws = wb.active
    ws.title = 'Propositions'
    
    # En-têtes
    headers = ['PN', 'Stock Actuel', 'Consommation/jour', 'Quantité à Commander', 'Couverture (jours)']
    ws.append(headers)
    
    # Données
    for p in proposals:
        ws.append([p['pn'], p['current_stock'], p['daily_consumption'], p['quantity_to_order'], round(p['coverage_days'], 1)])
    
    # Ajuster les largeurs
    ws.column_dimensions['A'].width = 15
    ws.column_dimensions['B'].width = 15
    ws.column_dimensions['C'].width = 18
    ws.column_dimensions['D'].width = 20
    ws.column_dimensions['E'].width = 18
    
    # Sauvegarder dans buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return send_file(buffer, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    download_name='propositions_commandes.xlsx', as_attachment=True)
