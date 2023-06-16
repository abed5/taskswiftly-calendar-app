from app import app, db
import unittest
from flask_testing import TestCase
import tracemalloc
from db_create import create_records
from db_create_users import create_users
from models import User, Form_general, Form_tasks, Todo
from flask_login import current_user
#tracemalloc.start()

class BaseTestCase(TestCase):
    #A base test case

    def create_app(self):
        app.config.from_object('config.DevelopmentConfig')
        return app

    def setUp(self):
        
        create_users(app, db, User)
        create_records(app, db, Form_general, Form_tasks, Todo)
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        

class FlaskTestCase(BaseTestCase):

    # Ensure that flask was set up correctly
    def test_index(self):
        # an isolated app that we can use to send requests and then test responses
        response = self.client.get('/login', content_type='html/text')
        self.assertEqual(response.status_code, 200)

    # Ensure that the login page loads correctly
    def test_login_page_loads(self):
        # an isolated app that we can use to send requests and then test responses
        response = self.client.get('/login', content_type='html/text')
        self.assertTrue(b'Please login' in response.data)

    # Ensure login behaves correctly given the correct credentials
    def test_correct_login(self):
        # an isolated app that we can use to send requests and then test responses
        response = self.client.post(
            '/login', 
            data=dict(username='admin', password='admin'), 
            follow_redirects=True)
        self.assertTrue(b'Choose a calendar' in response.data)
    
    # Ensure login behaves correctly given the incorrect credentials
    def test_incorrect_login(self):
        # an isolated app that we can use to send requests and then test responses
        response = self.client.post(
            '/login', 
            data=dict(username='a', password='a'), 
            follow_redirects=True)
        self.assertTrue(b'Invalid Credentials. Please try again.' in response.data)
    
    # Ensure logout behaves correctly
    def test_logout(self):
        # an isolated app that we can use to send requests and then test responses
        self.client.post(
            '/login', 
            data=dict(username='admin', password='admin'), 
            follow_redirects=True
        )
        response = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'You were just logged out', response.data)
     
    # Ensure that the main page requires login
    def test_main_route_requires_login(self):
        # an isolated app that we can use to send requests and then test responses
        response = self.client.get('/', follow_redirects=True)
        self.assertTrue(b'Please log in to access this page.' in response.data)
   
    # Ensure that the logout route requires user to be logged in
    def test_logout_route_requres_logged_in(self):
        response = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'Please log in to access this page.', response.data)

  
    # Ensure that posts show up on the main page
    def test_post_show_up(self):
    # an isolated app that we can use to send requests and then test responses
        response = self.client.post(
            '/login', 
            data=dict(username='admin', password='admin'), 
            follow_redirects=True)
        self.assertTrue(b'task_ 1' in response.data)

    # Ensure user can register
    def test_user_registration(self):
        # an isolated app that we can use to send requests and then test responses
        
        response = self.client.post(
            '/register', 
            data=dict(  
                username='admin', 
                email='adm@a.c' ,
                password='admin1',
                confirm='admin1'
                ), 
                follow_redirects=True
                                    )
        self.assertTrue(b'Choose a calendar' in response.data)
        self.assertTrue(current_user.name == 'admin')
        self.assertTrue(current_user.is_active() == True)

    def test_get_by_id(self):
        # Ensure id is correct for the current/logged in user
        with self.client:
            self.client.post('/login', data=dict(
                username='admin', password='admin'
            ), follow_redirects=True)
            self.assertTrue(current_user.id == 2)
            self.assertFalse(current_user.id == 20)

if __name__ == '__main__':
    unittest.main()

