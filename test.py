from app import app
import unittest
import tracemalloc
import re
tracemalloc.start()

class FlaskTestCase(unittest.TestCase):
    # Ensure that flask was set up correctly
    def test_index(self):
        # an isolated app that we can use to send requests and then test responses
        tester = app.test_client(self)
        response = tester.get('/login', content_type='html/text')
        self.assertEqual(response.status_code, 200)

    # Ensure that the login page loads correctly
    def test_login_page_loads(self):
        # an isolated app that we can use to send requests and then test responses
        tester = app.test_client(self)
        response = tester.get('/login', content_type='html/text')
        self.assertTrue(b'Please login' in response.data)

    # Ensure login behaves correctly given the correct credentials
    def test_correct_login(self):
        # an isolated app that we can use to send requests and then test responses
        with app.test_client() as tester:
            #login_page = tester.get('/login')
            #csrf_token = re.search(r'<input id="csrf_token" name="csrf_token" type="hidden" value="(.*)">', login_page.data.decode('utf-8')).group(1)
            response = tester.post(
                '/login', 
                data=dict(username='admin', password='admin'), 
                follow_redirects=True)
            self.assertTrue(b'Choose a calendar' in response.data)
    
    # Ensure login behaves correctly given the incorrect credentials
    def test_incorrect_login(self):
        # an isolated app that we can use to send requests and then test responses
        tester = app.test_client(self)
        response = tester.post(
            '/login', 
            data=dict(username='a', password='a'), 
            follow_redirects=True)
        self.assertTrue(b'Invalid Credentials. Please try again.' in response.data)
    
    # Ensure logout behaves correctly
    def test_logout(self):
        # an isolated app that we can use to send requests and then test responses
        with app.test_client(self) as tester:
            tester.post(
                '/login', 
                data=dict(username='admin', password='admin'), 
                follow_redirects=True
            )
            response = tester.get('/logout', follow_redirects=True)
            self.assertIn(b'You were just logged out', response.data)
     
    # Ensure that the main page requires login
    def test_main_route_requires_login(self):
        # an isolated app that we can use to send requests and then test responses
        tester = app.test_client(self)
        response = tester.get('/', follow_redirects=True)
        self.assertTrue(b'You need to login first' in response.data)
   
    # Ensure that the logout route requires user to be logged in
    def test_logout_route_requres_logged_in(self):
        tester = app.test_client(self)
        response = tester.get('/logout', follow_redirects=True)
        self.assertIn(b'You need to login first.', response.data)

  
    # Ensure that posts show up on the main page
    def test_post_show_up(self):
    # an isolated app that we can use to send requests and then test responses
        with app.test_client(self) as tester:
            response = tester.post(
                '/login', 
                data=dict(username='admin', password='admin'), 
                follow_redirects=True)
            self.assertTrue(b'task 1' in response.data)
   
if __name__ == '__main__':
    unittest.main()

