import pytest
from flask import url_for
from app import db
from app.models import User

@pytest.mark.auth
class TestUserRegistration:
    """Tests for user registration functionality"""
    
    def test_registration_page_loads(self, client):
        """Test that registration page loads correctly"""
        response = client.get('/auth/register')
        assert response.status_code == 200
        assert b'Register' in response.data
        assert b'Full Name' in response.data
        assert b'Email' in response.data
    
    def test_successful_registration(self, client, app):
        """Test successful user registration"""
        registration_data = {
            'name': 'New User',
            'email': 'newuser@example.com',
            'department': 'Marketing',
            'password': 'password123',
            'password2': 'password123',
            'role': 'employee'
        }
        
        response = client.post('/auth/register', data=registration_data, follow_redirects=True)
        assert response.status_code == 200
        assert b'Registration successful' in response.data
        
        # Verify user was created in database
        with app.app_context():
            user = User.query.filter_by(email='newuser@example.com').first()
            assert user is not None
            assert user.name == 'New User'
            assert user.department == 'Marketing'
            assert user.role == 'employee'
            assert user.check_password('password123')
    
    def test_registration_duplicate_email(self, client, test_user):
        """Test registration with duplicate email fails"""
        registration_data = {
            'name': 'Another User',
            'email': 'test@example.com',  # Same as test_user
            'password': 'password123',
            'password2': 'password123',
            'role': 'employee'
        }
        
        response = client.post('/auth/register', data=registration_data)
        assert response.status_code == 200
        assert b'Email already registered' in response.data
    
    def test_registration_password_mismatch(self, client):
        """Test registration with mismatched passwords fails"""
        registration_data = {
            'name': 'New User',
            'email': 'newuser@example.com',
            'password': 'password123',
            'password2': 'differentpassword',
            'role': 'employee'
        }
        
        response = client.post('/auth/register', data=registration_data)
        assert response.status_code == 200
        # Form validation should catch this
        assert b'Field must be equal to password' in response.data or b'error' in response.data.lower()
    
    def test_registration_missing_required_fields(self, client):
        """Test registration with missing required fields"""
        registration_data = {
            'name': '',  # Missing name
            'email': 'test@example.com',
            'password': 'password123',
            'password2': 'password123',
            'role': 'employee'
        }
        
        response = client.post('/auth/register', data=registration_data)
        assert response.status_code == 200
        # Should stay on registration page with error
        assert b'Register' in response.data
    
    def test_registration_invalid_email(self, client):
        """Test registration with invalid email format"""
        registration_data = {
            'name': 'New User',
            'email': 'invalid-email',  # Invalid format
            'password': 'password123',
            'password2': 'password123',
            'role': 'employee'
        }
        
        response = client.post('/auth/register', data=registration_data)
        assert response.status_code == 200
        assert b'Invalid email address' in response.data or b'Register' in response.data

@pytest.mark.auth
class TestUserLogin:
    """Tests for user login functionality"""
    
    def test_login_page_loads(self, client):
        """Test that login page loads correctly"""
        response = client.get('/auth/login')
        assert response.status_code == 200
        assert b'Sign In' in response.data
        assert b'Email' in response.data
        assert b'Password' in response.data
    
    def test_successful_login(self, client, test_user):
        """Test successful login with valid credentials"""
        login_data = {
            'email': 'test@example.com',
            'password': 'testpassword'
        }
        
        response = client.post('/auth/login', data=login_data, follow_redirects=True)
        assert response.status_code == 200
        assert b'Welcome back' in response.data
        # Should redirect to dashboard after login
        assert b'Dashboard' in response.data
    
    def test_login_invalid_email(self, client):
        """Test login with non-existent email"""
        login_data = {
            'email': 'nonexistent@example.com',
            'password': 'somepassword'
        }
        
        response = client.post('/auth/login', data=login_data)
        assert response.status_code == 200
        assert b'Invalid email or password' in response.data
        assert b'Sign In' in response.data  # Still on login page
    
    def test_login_invalid_password(self, client, test_user):
        """Test login with incorrect password"""
        login_data = {
            'email': 'test@example.com',
            'password': 'wrongpassword'
        }
        
        response = client.post('/auth/login', data=login_data)
        assert response.status_code == 200
        assert b'Invalid email or password' in response.data
        assert b'Sign In' in response.data
    
    def test_login_missing_credentials(self, client):
        """Test login with missing email or password"""
        login_data = {
            'email': '',
            'password': ''
        }
        
        response = client.post('/auth/login', data=login_data)
        assert response.status_code == 200
        # Should stay on login page with validation errors
        assert b'Sign In' in response.data
    
    def test_login_redirect_to_next_page(self, client, test_user):
        """Test login redirects to next page if specified"""
        # Try to access dashboard without authentication
        response = client.get('/dashboard', follow_redirects=False)
        assert response.status_code == 302  # Redirect to login
        
        # Login with next parameter
        login_data = {
            'email': 'test@example.com',
            'password': 'testpassword'
        }
        
        response = client.post('/auth/login?next=/dashboard', 
                             data=login_data, follow_redirects=True)
        assert response.status_code == 200
        assert b'Dashboard' in response.data

@pytest.mark.auth
class TestUserLogout:
    """Tests for user logout functionality"""
    
    def test_logout_success(self, authenticated_user):
        """Test successful logout"""
        response = authenticated_user.get('/auth/logout', follow_redirects=True)
        assert response.status_code == 200
        assert b'You have been logged out' in response.data
        
        # Verify user is logged out by trying to access dashboard
        response = authenticated_user.get('/dashboard', follow_redirects=False)
        assert response.status_code == 302  # Redirect to login
    
    def test_logout_unauthenticated(self, client):
        """Test logout when not authenticated"""
        response = client.get('/auth/logout', follow_redirects=True)
        assert response.status_code == 200
        # Should still work and show logout message
        assert b'You have been logged out' in response.data or b'Certification Planner' in response.data

@pytest.mark.auth
class TestAuthenticationRequiredRoutes:
    """Tests for routes that require authentication"""
    
    def test_dashboard_requires_auth(self, client):
        """Test dashboard redirects to login when unauthenticated"""
        response = client.get('/dashboard', follow_redirects=False)
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_skills_requires_auth(self, client):
        """Test skills page redirects to login when unauthenticated"""
        response = client.get('/skills', follow_redirects=False)
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_learning_paths_requires_auth(self, client):
        """Test learning paths redirects to login when unauthenticated"""
        response = client.get('/learning-paths', follow_redirects=False)
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_progress_requires_auth(self, client):
        """Test progress page redirects to login when unauthenticated"""
        response = client.get('/progress', follow_redirects=False)
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_authenticated_user_can_access_protected_routes(self, authenticated_user):
        """Test authenticated users can access protected routes"""
        protected_routes = ['/dashboard', '/skills', '/learning-paths', '/progress']
        
        for route in protected_routes:
            response = authenticated_user.get(route)
            assert response.status_code == 200, f"Failed to access {route}"

@pytest.mark.auth
class TestUserRoles:
    """Tests for user role functionality"""
    
    def test_admin_role_detection(self, app):
        """Test admin role is correctly detected"""
        with app.app_context():
            admin = User(name='Admin', email='admin@test.com', role='admin')
            employee = User(name='Employee', email='emp@test.com', role='employee')
            
            assert admin.is_admin() is True
            assert employee.is_admin() is False
    
    def test_admin_user_creation(self, client, app):
        """Test admin user can be created through registration"""
        registration_data = {
            'name': 'Admin User',
            'email': 'admin@example.com',
            'department': 'IT',
            'password': 'adminpass123',
            'password2': 'adminpass123',
            'role': 'admin'
        }
        
        response = client.post('/auth/register', data=registration_data, follow_redirects=True)
        assert response.status_code == 200
        
        with app.app_context():
            admin = User.query.filter_by(email='admin@example.com').first()
            assert admin is not None
            assert admin.is_admin() is True

@pytest.mark.auth
class TestAuthenticationSecurity:
    """Tests for authentication security features"""
    
    def test_password_is_hashed(self, app, test_user):
        """Test that passwords are properly hashed"""
        with app.app_context():
            user = User.query.get(test_user.id)
            # Password should not be stored in plain text
            assert user.password_hash != 'testpassword'
            assert len(user.password_hash) > 20  # Hashed passwords are longer
    
    def test_user_session_persistence(self, client, test_user):
        """Test that user session persists across requests"""
        # Login
        login_data = {
            'email': 'test@example.com',
            'password': 'testpassword'
        }
        response = client.post('/auth/login', data=login_data)
        
        # Make another request - should still be authenticated
        response = client.get('/dashboard')
        assert response.status_code == 200
        assert b'Dashboard' in response.data
    
    def test_csrf_protection_enabled(self, client):
        """Test that CSRF protection is working (indirectly)"""
        # This tests that forms require CSRF tokens
        # The test client automatically handles CSRF in our setup
        response = client.get('/auth/login')
        assert response.status_code == 200
        # If CSRF is enabled, forms should have hidden CSRF tokens
        assert b'csrf_token' in response.data or b'hidden' in response.data