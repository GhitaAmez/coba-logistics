"""
Script de vérification de la structure du projet
"""
import os
import sys

def check_structure():
    """Vérifier la structure du projet"""
    
    required_files = [
        'config.py',
        'run.py',
        'requirements.txt',
        'README.md',
        'QUICKSTART.md',
        'TECHNICAL.md',
        '.env.example',
        '.gitignore',
        'tests.py',
    ]
    
    required_dirs = [
        'app',
        'app/models',
        'app/routes',
        'app/templates',
        'app/static',
        'app/static/css',
        'app/static/js',
        'app/static/img',
        'app/utils',
        'uploads',
    ]
    
    template_dirs = [
        'app/templates/auth',
        'app/templates/dashboard',
        'app/templates/articles',
        'app/templates/suppliers',
        'app/templates/po',
        'app/templates/stock',
        'app/templates/proposals',
        'app/templates/coverage',
    ]
    
    models = [
        'app/models/__init__.py',
        'app/models/user.py',
        'app/models/article.py',
        'app/models/supplier.py',
        'app/models/po.py',
        'app/models/stock.py',
        'app/models/coverage.py',
    ]
    
    routes = [
        'app/routes/__init__.py',
        'app/routes/auth.py',
        'app/routes/dashboard.py',
        'app/routes/articles.py',
        'app/routes/suppliers.py',
        'app/routes/po.py',
        'app/routes/stock.py',
        'app/routes/proposals.py',
        'app/routes/coverage.py',
    ]
    
    utils = [
        'app/utils/__init__.py',
        'app/utils/excel_import.py',
    ]
    
    templates = [
        'app/templates/base.html',
        'app/templates/auth/login.html',
        'app/templates/auth/register.html',
        'app/templates/dashboard/index.html',
        'app/templates/articles/list.html',
        'app/templates/articles/create.html',
        'app/templates/articles/edit.html',
        'app/templates/articles/import.html',
        'app/templates/suppliers/list.html',
        'app/templates/suppliers/create.html',
        'app/templates/suppliers/edit.html',
        'app/templates/po/list.html',
        'app/templates/po/create.html',
        'app/templates/po/view.html',
        'app/templates/po/edit.html',
        'app/templates/po/import.html',
        'app/templates/stock/dashboard.html',
        'app/templates/stock/movements.html',
        'app/templates/stock/add_movement.html',
        'app/templates/stock/article_detail.html',
        'app/templates/proposals/list.html',
        'app/templates/coverage/dashboard.html',
        'app/templates/coverage/projections.html',
        'app/templates/coverage/import.html',
    ]
    
    static = [
        'app/static/css/style.css',
    ]
    
    print("=" * 60)
    print("VÉRIFICATION STRUCTURE COBA LOGISTICS")
    print("=" * 60)
    
    missing = []
    
    # Vérifier fichiers racine
    print("\n📋 Fichiers racine...")
    for f in required_files:
        if os.path.exists(f):
            print(f"  ✅ {f}")
        else:
            print(f"  ❌ {f}")
            missing.append(f)
    
    # Vérifier répertoires
    print("\n📁 Répertoires...")
    for d in required_dirs:
        if os.path.isdir(d):
            print(f"  ✅ {d}/")
        else:
            print(f"  ❌ {d}/")
            missing.append(d)
    
    # Vérifier modèles
    print("\n📊 Modèles...")
    for f in models:
        if os.path.exists(f):
            print(f"  ✅ {f}")
        else:
            print(f"  ❌ {f}")
            missing.append(f)
    
    # Vérifier routes
    print("\n🛣️  Routes...")
    for f in routes:
        if os.path.exists(f):
            print(f"  ✅ {f}")
        else:
            print(f"  ❌ {f}")
            missing.append(f)
    
    # Vérifier utilitaires
    print("\n🔧 Utilitaires...")
    for f in utils:
        if os.path.exists(f):
            print(f"  ✅ {f}")
        else:
            print(f"  ❌ {f}")
            missing.append(f)
    
    # Vérifier templates
    print("\n🎨 Templates...")
    for f in templates:
        if os.path.exists(f):
            print(f"  ✅ {f}")
        else:
            print(f"  ❌ {f}")
            missing.append(f)
    
    # Vérifier static
    print("\n🎬 Fichiers statiques...")
    for f in static:
        if os.path.exists(f):
            print(f"  ✅ {f}")
        else:
            print(f"  ❌ {f}")
            missing.append(f)
    
    # Résumé
    print("\n" + "=" * 60)
    if missing:
        print(f"❌ {len(missing)} fichier(s)/dossier(s) manquant(s):")
        for m in missing:
            print(f"   - {m}")
        return False
    else:
        print("✅ TOUS LES FICHIERS PRÉSENTS!")
        return True

if __name__ == '__main__':
    success = check_structure()
    sys.exit(0 if success else 1)
