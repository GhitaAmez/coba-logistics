from openpyxl import load_workbook, Workbook
import pandas as pd
from app import db
from app.models import Article, PurchaseOrder, POLine, Supplier, Coverage
from datetime import datetime
import io

def import_articles_from_excel(file):
    """Import d'articles depuis Excel"""
    try:
        # Lire le fichier
        df = pd.read_excel(file)
        
        # Colonnes requises
        required_columns = ['pn']
        
        # Vérifier les colonnes
        for col in required_columns:
            if col not in df.columns:
                return {'type': 'error', 'message': f'Colonne manquante : {col}'}
        
        imported_count = 0
        errors = []
        
        for idx, row in df.iterrows():
            try:
                pn = str(row['pn']).strip()
                
                # Vérifier si l'article existe déjà
                if Article.query.filter_by(pn=pn).first():
                    errors.append(f"Ligne {idx+2}: PN {pn} existe déjà")
                    continue
                
                article = Article(
                    pn=pn,
                    moq=int(row.get('moq', 1)) if pd.notna(row.get('moq')) else 1,
                    type_box=str(row.get('type_box', '')) if pd.notna(row.get('type_box')) else '',
                    qpb=int(row.get('qpb')) if pd.notna(row.get('qpb')) else None,
                    qpp=int(row.get('qpp')) if pd.notna(row.get('qpp')) else None,
                    lead_time=int(row.get('lead_time', 0)) if pd.notna(row.get('lead_time')) else 0,
                    transit_time=int(row.get('transit_time', 0)) if pd.notna(row.get('transit_time')) else 0,
                    seuil_alerte=int(row.get('seuil_alerte', 10)) if pd.notna(row.get('seuil_alerte')) else 10,
                    conso_jour=float(row.get('conso_jour', 0)) if pd.notna(row.get('conso_jour')) else 0
                )
                
                db.session.add(article)
                imported_count += 1
            except Exception as e:
                errors.append(f"Ligne {idx+2}: {str(e)}")
        
        db.session.commit()
        
        message = f"{imported_count} article(s) importé(s)"
        if errors:
            message += f"\n{len(errors)} erreur(s):\n" + "\n".join(errors[:5])
        
        return {'type': 'success', 'message': message}
    
    except Exception as e:
        return {'type': 'error', 'message': f'Erreur lors de la lecture du fichier : {str(e)}'}

def export_articles_to_excel(articles):
    """Export d'articles en Excel"""
    wb = Workbook()
    ws = wb.active
    ws.title = 'Articles'
    
    # En-têtes
    headers = ['PN', 'MOQ', 'Type Box', 'QPB', 'QPP', 'Lead Time', 'Transit Time', 'Seuil Alerte', 'Conso/jour']
    ws.append(headers)
    
    # Données
    for article in articles:
        ws.append([
            article.pn,
            article.moq,
            article.type_box or '',
            article.qpb or '',
            article.qpp or '',
            article.lead_time,
            article.transit_time,
            article.seuil_alerte,
            article.conso_jour
        ])
    
    # Ajuster les largeurs
    ws.column_dimensions['A'].width = 15
    ws.column_dimensions['B'].width = 10
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 10
    ws.column_dimensions['E'].width = 10
    ws.column_dimensions['F'].width = 12
    ws.column_dimensions['G'].width = 12
    ws.column_dimensions['H'].width = 13
    ws.column_dimensions['I'].width = 12
    
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return buffer

def import_po_from_excel(file):
    """Import de commandes depuis Excel"""
    try:
        df = pd.read_excel(file)
        
        required_columns = ['po_number', 'supplier_name', 'article_pn', 'quantity']
        
        for col in required_columns:
            if col not in df.columns:
                return {'type': 'error', 'message': f'Colonne manquante : {col}'}
        
        imported_count = 0
        errors = []
        
        for idx, row in df.iterrows():
            try:
                po_number = str(row['po_number']).strip()
                supplier_name = str(row['supplier_name']).strip()
                article_pn = str(row['article_pn']).strip()
                quantity = int(row['quantity'])
                
                # Vérifier si PO existe
                existing_po = PurchaseOrder.query.filter_by(po_number=po_number).first()
                supplier = Supplier.query.filter_by(name=supplier_name).first()
                article = Article.query.filter_by(pn=article_pn).first()
                
                if not supplier:
                    errors.append(f"Ligne {idx+2}: Fournisseur {supplier_name} introuvable")
                    continue
                
                if not article:
                    errors.append(f"Ligne {idx+2}: Article {article_pn} introuvable")
                    continue
                
                if not existing_po:
                    po = PurchaseOrder(
                        po_number=po_number,
                        supplier_id=supplier.id,
                        order_date=datetime.utcnow(),
                        status='EN_COURS'
                    )
                    po.calculate_expected_arrival()
                    db.session.add(po)
                    db.session.flush()
                else:
                    po = existing_po
                
                line = POLine(
                    po_id=po.id,
                    article_id=article.id,
                    quantity=quantity,
                    unit_price=float(row.get('unit_price')) if pd.notna(row.get('unit_price')) else None
                )
                
                db.session.add(line)
                imported_count += 1
            
            except Exception as e:
                errors.append(f"Ligne {idx+2}: {str(e)}")
        
        db.session.commit()
        
        message = f"{imported_count} ligne(s) importée(s)"
        if errors:
            message += f"\n{len(errors)} erreur(s):\n" + "\n".join(errors[:5])
        
        return {'type': 'success', 'message': message}
    
    except Exception as e:
        return {'type': 'error', 'message': f'Erreur lors de la lecture du fichier : {str(e)}'}

def import_coverage_from_excel(file):
    """Import Coverage depuis Excel"""
    try:
        df = pd.read_excel(file)
        
        required_columns = ['pn', 'stock_level', 'daily_consumption']
        
        for col in required_columns:
            if col not in df.columns:
                return {'type': 'error', 'message': f'Colonne manquante : {col}'}
        
        imported_count = 0
        errors = []
        
        for idx, row in df.iterrows():
            try:
                pn = str(row['pn']).strip()
                stock_level = int(row['stock_level'])
                daily_consumption = float(row['daily_consumption'])
                
                article = Article.query.filter_by(pn=pn).first()
                
                if not article:
                    errors.append(f"Ligne {idx+2}: Article {pn} introuvable")
                    continue
                
                coverage = Coverage(
                    article_id=article.id,
                    stock_level=stock_level,
                    daily_consumption=daily_consumption
                )
                coverage.calculate_coverage()
                
                db.session.add(coverage)
                imported_count += 1
            
            except Exception as e:
                errors.append(f"Ligne {idx+2}: {str(e)}")
        
        db.session.commit()
        
        message = f"{imported_count} coverage(s) importé(s)"
        if errors:
            message += f"\n{len(errors)} erreur(s):\n" + "\n".join(errors[:5])
        
        return {'type': 'success', 'message': message}
    
    except Exception as e:
        return {'type': 'error', 'message': f'Erreur lors de la lecture du fichier : {str(e)}'}
