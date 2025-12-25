"""
Tests unitaires pour COBA Logistics
"""
import unittest
import os
from app import create_app, db
from app.models import User, Article, Supplier

class TestApp(unittest.TestCase):
    """Tests de base"""
    
    def setUp(self):
        """Setup avant chaque test"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
    
    def tearDown(self):
        """Cleanup après chaque test"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_app_creation(self):
        """Test création app"""
        self.assertIsNotNone(self.app)
    
    def test_login_page(self):
        """Test page connexion"""
        response = self.client.get('/auth/login')
        self.assertEqual(response.status_code, 200)
    
    def test_user_creation(self):
        """Test création utilisateur"""
        with self.app.app_context():
            user = User(username='test', email='test@test.com')
            user.set_password('test123')
            db.session.add(user)
            db.session.commit()
            
            found = User.query.filter_by(username='test').first()
            self.assertIsNotNone(found)
            self.assertTrue(found.check_password('test123'))
    
    def test_article_creation(self):
        """Test création article"""
        with self.app.app_context():
            article = Article(pn='TEST-001', moq=10)
            db.session.add(article)
            db.session.commit()
            
            found = Article.query.filter_by(pn='TEST-001').first()
            self.assertIsNotNone(found)
            self.assertEqual(found.moq, 10)

if __name__ == '__main__':
    unittest.main()
