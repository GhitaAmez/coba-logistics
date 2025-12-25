from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db
from app.models import Supplier

suppliers_bp = Blueprint('suppliers', __name__, url_prefix='/suppliers')

@suppliers_bp.route('')
@login_required
def list_suppliers():
    """Liste des fournisseurs"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    search = request.args.get('search', '', type=str)
    
    query = Supplier.query
    
    if status_filter == 'active':
        query = query.filter_by(active=True)
    elif status_filter == 'inactive':
        query = query.filter_by(active=False)
    
    if search:
        query = query.filter(Supplier.name.ilike(f'%{search}%'))
    
    suppliers = query.paginate(page=page, per_page=20)
    return render_template('suppliers/list.html', suppliers=suppliers, status_filter=status_filter, search=search)

@suppliers_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Créer un fournisseur"""
    if request.method == 'POST':
        name = request.form.get('name')
        
        if Supplier.query.filter_by(name=name).first():
            flash(f'Fournisseur {name} existe déjà', 'error')
            return redirect(url_for('suppliers.create'))
        
        try:
            supplier = Supplier(
                name=name,
                contact=request.form.get('contact', ''),
                email=request.form.get('email', ''),
                phone=request.form.get('phone', ''),
                lead_time_supplier=int(request.form.get('lead_time_supplier', 0)),
                transit_time=int(request.form.get('transit_time', 0)),
                active=request.form.get('active') == 'on'
            )
            db.session.add(supplier)
            db.session.commit()
            flash(f'Fournisseur {name} créé avec succès', 'success')
            return redirect(url_for('suppliers.list_suppliers'))
        except Exception as e:
            flash(f'Erreur : {str(e)}', 'error')
            return redirect(url_for('suppliers.create'))
    
    return render_template('suppliers/create.html')

@suppliers_bp.route('/<int:supplier_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(supplier_id):
    """Modifier un fournisseur"""
    supplier = Supplier.query.get_or_404(supplier_id)
    
    if request.method == 'POST':
        try:
            supplier.contact = request.form.get('contact', '')
            supplier.email = request.form.get('email', '')
            supplier.phone = request.form.get('phone', '')
            supplier.lead_time_supplier = int(request.form.get('lead_time_supplier', 0))
            supplier.transit_time = int(request.form.get('transit_time', 0))
            supplier.active = request.form.get('active') == 'on'
            
            db.session.commit()
            flash(f'Fournisseur {supplier.name} modifié avec succès', 'success')
            return redirect(url_for('suppliers.list_suppliers'))
        except Exception as e:
            flash(f'Erreur : {str(e)}', 'error')
    
    return render_template('suppliers/edit.html', supplier=supplier)

@suppliers_bp.route('/<int:supplier_id>/delete', methods=['POST'])
@login_required
def delete(supplier_id):
    """Supprimer un fournisseur"""
    supplier = Supplier.query.get_or_404(supplier_id)
    name = supplier.name
    
    try:
        db.session.delete(supplier)
        db.session.commit()
        flash(f'Fournisseur {name} supprimé avec succès', 'success')
    except Exception as e:
        flash(f'Erreur : {str(e)}', 'error')
    
    return redirect(url_for('suppliers.list_suppliers'))
