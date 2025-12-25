from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import User
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Décorateur pour vérifier que l'utilisateur est admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Accès refusé. Vous devez être administrateur.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/users')
@login_required
@admin_required
def list_users():
    """Liste des utilisateurs"""
    page = request.args.get('page', 1, type=int)
    users = User.query.paginate(page=page, per_page=10)
    return render_template('admin/users/list.html', users=users)

@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_user():
    """Créer un nouvel utilisateur"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'utilisateur')
        
        # Vérifications
        if not username or not email or not password:
            flash('Tous les champs sont obligatoires.', 'warning')
            return redirect(url_for('admin.create_user'))
        
        if User.query.filter_by(username=username).first():
            flash('Ce nom d\'utilisateur existe déjà.', 'danger')
            return redirect(url_for('admin.create_user'))
        
        if User.query.filter_by(email=email).first():
            flash('Cet email existe déjà.', 'danger')
            return redirect(url_for('admin.create_user'))
        
        # Créer l'utilisateur
        user = User(username=username, email=email, role=role, active=True)
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            flash(f'Utilisateur {username} créé avec succès.', 'success')
            return redirect(url_for('admin.list_users'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erreur lors de la création : {str(e)}', 'danger')
            return redirect(url_for('admin.create_user'))
    
    return render_template('admin/users/create.html', roles=User.ROLES)

@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    """Modifier un utilisateur"""
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        email = request.form.get('email')
        role = request.form.get('role')
        active = request.form.get('active') == 'on'
        password = request.form.get('password')
        
        # Vérifications
        existing_email = User.query.filter(User.email == email, User.id != user_id).first()
        if existing_email:
            flash('Cet email existe déjà.', 'danger')
            return redirect(url_for('admin.edit_user', user_id=user_id))
        
        user.email = email
        user.role = role
        user.active = active
        
        if password:
            user.set_password(password)
        
        try:
            db.session.commit()
            flash(f'Utilisateur {user.username} modifié avec succès.', 'success')
            return redirect(url_for('admin.list_users'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erreur lors de la modification : {str(e)}', 'danger')
            return redirect(url_for('admin.edit_user', user_id=user_id))
    
    return render_template('admin/users/edit.html', user=user, roles=User.ROLES)

@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Supprimer un utilisateur"""
    user = User.query.get_or_404(user_id)
    
    # Empêcher la suppression du dernier admin
    if user.role == 'admin' and User.query.filter_by(role='admin').count() == 1:
        flash('Impossible de supprimer le dernier administrateur.', 'danger')
        return redirect(url_for('admin.list_users'))
    
    # Empêcher de se supprimer soi-même
    if user.id == current_user.id:
        flash('Vous ne pouvez pas vous supprimer vous-même.', 'danger')
        return redirect(url_for('admin.list_users'))
    
    username = user.username
    try:
        db.session.delete(user)
        db.session.commit()
        flash(f'Utilisateur {username} supprimé avec succès.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erreur lors de la suppression : {str(e)}', 'danger')
    
    return redirect(url_for('admin.list_users'))

@admin_bp.route('/users/<int:user_id>/toggle-active', methods=['POST'])
@login_required
@admin_required
def toggle_user_active(user_id):
    """Activer/Désactiver un utilisateur"""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('Vous ne pouvez pas modifier votre propre statut.', 'danger')
        return redirect(url_for('admin.list_users'))
    
    try:
        user.active = not user.active
        db.session.commit()
        status = 'activé' if user.active else 'désactivé'
        flash(f'Utilisateur {user.username} {status}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erreur lors de la modification : {str(e)}', 'danger')
    
    return redirect(url_for('admin.list_users'))
