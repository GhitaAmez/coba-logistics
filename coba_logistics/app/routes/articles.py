from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, jsonify
from flask_login import login_required
from app import db
from app.models import Article
from app.utils.excel_import import import_articles_from_excel, export_articles_to_excel
import io

articles_bp = Blueprint('articles', __name__, url_prefix='/articles')

@articles_bp.route('')
@login_required
def list_articles():
    """Liste des articles"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    
    query = Article.query
    if search:
        query = query.filter(Article.pn.ilike(f'%{search}%'))
    
    articles = query.paginate(page=page, per_page=20)
    return render_template('articles/list.html', articles=articles, search=search)

@articles_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Créer un article"""
    if request.method == 'POST':
        pn = request.form.get('pn')
        
        # Vérifier unicité PN
        if Article.query.filter_by(pn=pn).first():
            flash(f'PN {pn} existe déjà', 'error')
            return redirect(url_for('articles.create'))
        
        try:
            article = Article(
                pn=pn,
                moq=int(request.form.get('moq', 1)),
                type_box=request.form.get('type_box', ''),
                qpb=request.form.get('qpb') and int(request.form.get('qpb')) or None,
                qpp=request.form.get('qpp') and int(request.form.get('qpp')) or None,
                lead_time=int(request.form.get('lead_time', 0)),
                transit_time=int(request.form.get('transit_time', 0)),
                seuil_alerte=int(request.form.get('seuil_alerte', 10)),
                conso_jour=float(request.form.get('conso_jour', 0))
            )
            db.session.add(article)
            db.session.commit()
            flash(f'Article {pn} créé avec succès', 'success')
            return redirect(url_for('articles.list_articles'))
        except Exception as e:
            flash(f'Erreur : {str(e)}', 'error')
            return redirect(url_for('articles.create'))
    
    return render_template('articles/create.html')

@articles_bp.route('/<int:article_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(article_id):
    """Modifier un article"""
    article = Article.query.get_or_404(article_id)
    
    if request.method == 'POST':
        try:
            article.moq = int(request.form.get('moq', 1))
            article.type_box = request.form.get('type_box', '')
            article.qpb = request.form.get('qpb') and int(request.form.get('qpb')) or None
            article.qpp = request.form.get('qpp') and int(request.form.get('qpp')) or None
            article.lead_time = int(request.form.get('lead_time', 0))
            article.transit_time = int(request.form.get('transit_time', 0))
            article.seuil_alerte = int(request.form.get('seuil_alerte', 10))
            article.conso_jour = float(request.form.get('conso_jour', 0))
            
            db.session.commit()
            flash(f'Article {article.pn} modifié avec succès', 'success')
            return redirect(url_for('articles.list_articles'))
        except Exception as e:
            flash(f'Erreur : {str(e)}', 'error')
    
    return render_template('articles/edit.html', article=article)

@articles_bp.route('/<int:article_id>/delete', methods=['POST'])
@login_required
def delete(article_id):
    """Supprimer un article"""
    article = Article.query.get_or_404(article_id)
    pn = article.pn
    
    try:
        db.session.delete(article)
        db.session.commit()
        flash(f'Article {pn} supprimé avec succès', 'success')
    except Exception as e:
        flash(f'Erreur : {str(e)}', 'error')
    
    return redirect(url_for('articles.list_articles'))

@articles_bp.route('/import', methods=['GET', 'POST'])
@login_required
def import_articles():
    """Import d'articles depuis Excel"""
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Aucun fichier sélectionné', 'error')
            return redirect(url_for('articles.import_articles'))
        
        file = request.files['file']
        if file.filename == '':
            flash('Aucun fichier sélectionné', 'error')
            return redirect(url_for('articles.import_articles'))
        
        try:
            result = import_articles_from_excel(file)
            flash(result['message'], result['type'])
            return redirect(url_for('articles.list_articles'))
        except Exception as e:
            flash(f'Erreur lors de l\'import : {str(e)}', 'error')
            return redirect(url_for('articles.import_articles'))
    
    return render_template('articles/import.html')

@articles_bp.route('/export')
@login_required
def export_articles():
    """Export d'articles en Excel"""
    articles = Article.query.all()
    
    if not articles:
        flash('Aucun article à exporter', 'warning')
        return redirect(url_for('articles.list_articles'))
    
    buffer = export_articles_to_excel(articles)
    return send_file(buffer, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    download_name='articles.xlsx', as_attachment=True)
