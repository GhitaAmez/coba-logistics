from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required
from app import db
from app.models import PurchaseOrder, POLine, Supplier, Article
from app.utils.excel_import import import_po_from_excel
from datetime import datetime, timedelta
import io
from openpyxl import Workbook

po_bp = Blueprint('po', __name__, url_prefix='/po')

@po_bp.route('')
@login_required
def list_po():
    """Liste des commandes"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    search = request.args.get('search', '', type=str)
    
    query = PurchaseOrder.query
    
    if status_filter in ['EN_COURS', 'RECUE', 'EN_RETARD']:
        query = query.filter_by(status=status_filter)
    
    if search:
        query = query.filter(PurchaseOrder.po_number.ilike(f'%{search}%'))
    
    pos = query.order_by(PurchaseOrder.order_date.desc()).paginate(page=page, per_page=20)
    
    return render_template('po/list.html', pos=pos, status_filter=status_filter, search=search)

@po_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Créer une commande"""
    suppliers = Supplier.query.filter_by(active=True).all()
    articles = Article.query.all()
    
    if request.method == 'POST':
        po_number = request.form.get('po_number')
        supplier_id = request.form.get('supplier_id', type=int)
        
        if PurchaseOrder.query.filter_by(po_number=po_number).first():
            flash(f'PO {po_number} existe déjà', 'error')
            return redirect(url_for('po.create'))
        
        try:
            po = PurchaseOrder(
                po_number=po_number,
                supplier_id=supplier_id,
                order_date=datetime.utcnow(),
                comment=request.form.get('comment', '')
            )
            
            # Calculer la date d'arrivée prévue
            po.calculate_expected_arrival()
            
            db.session.add(po)
            db.session.flush()
            
            # Ajouter les lignes
            line_count = int(request.form.get('line_count', 0))
            for i in range(line_count):
                article_id = request.form.get(f'line_{i}_article_id', type=int)
                quantity = request.form.get(f'line_{i}_quantity', type=int)
                unit_price = request.form.get(f'line_{i}_unit_price')
                
                if article_id and quantity:
                    line = POLine(
                        po_id=po.id,
                        article_id=article_id,
                        quantity=quantity,
                        unit_price=float(unit_price) if unit_price else None
                    )
                    db.session.add(line)
            
            db.session.commit()
            flash(f'Commande {po_number} créée avec succès', 'success')
            return redirect(url_for('po.list_po'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erreur : {str(e)}', 'error')
            return redirect(url_for('po.create'))
    
    return render_template('po/create.html', suppliers=suppliers, articles=articles)

@po_bp.route('/<int:po_id>/view')
@login_required
def view_po(po_id):
    """Consulter une commande"""
    po = PurchaseOrder.query.get_or_404(po_id)
    
    # Vérifier les retards
    po.check_delay()
    db.session.commit()
    
    return render_template('po/view.html', po=po)

@po_bp.route('/<int:po_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(po_id):
    """Modifier une commande"""
    po = PurchaseOrder.query.get_or_404(po_id)
    suppliers = Supplier.query.filter_by(active=True).all()
    articles = Article.query.all()
    
    if request.method == 'POST':
        try:
            po.status = request.form.get('status')
            po.comment = request.form.get('comment', '')
            
            db.session.commit()
            flash(f'Commande {po.po_number} modifiée avec succès', 'success')
            return redirect(url_for('po.list_po'))
        except Exception as e:
            flash(f'Erreur : {str(e)}', 'error')
    
    return render_template('po/edit.html', po=po, suppliers=suppliers, articles=articles)

@po_bp.route('/<int:po_id>/delete', methods=['POST'])
@login_required
def delete(po_id):
    """Supprimer une commande"""
    po = PurchaseOrder.query.get_or_404(po_id)
    po_number = po.po_number
    
    try:
        db.session.delete(po)
        db.session.commit()
        flash(f'Commande {po_number} supprimée avec succès', 'success')
    except Exception as e:
        flash(f'Erreur : {str(e)}', 'error')
    
    return redirect(url_for('po.list_po'))

@po_bp.route('/import', methods=['GET', 'POST'])
@login_required
def import_po():
    """Import de commandes depuis Excel"""
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Aucun fichier sélectionné', 'error')
            return redirect(url_for('po.import_po'))
        
        file = request.files['file']
        if file.filename == '':
            flash('Aucun fichier sélectionné', 'error')
            return redirect(url_for('po.import_po'))
        
        try:
            result = import_po_from_excel(file)
            flash(result['message'], result['type'])
            return redirect(url_for('po.list_po'))
        except Exception as e:
            flash(f'Erreur lors de l\'import : {str(e)}', 'error')
            return redirect(url_for('po.import_po'))
    
    return render_template('po/import.html')
