import pytest
import tempfile
import os
from app import create_app, db
from app.models import User, Skill, LearningPath, PathStep, UserSkill, UserPathProgress

@pytest.fixture
def app():
    """Create application for testing"""
    db_fd, db_path = tempfile.mkstemp()
    
    test_config = {
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'WTF_CSRF_ENABLED': False,
        'SECRET_KEY': 'test-secret-key'
    }
    
    app = create_app('testing')
    app.config.update(test_config)
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()
    
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()

@pytest.fixture
def runner(app):
    """Create test CLI runner"""
    return app.test_cli_runner()

@pytest.fixture
def test_user(app):
    """Create a test user"""
    user = User(
        name='Test User',
        email='test@example.com',
        role='employee',
        department='Engineering'
    )
    user.set_password('testpassword')
    
    with app.app_context():
        db.session.add(user)
        db.session.commit()
        return user

@pytest.fixture
def test_admin(app):
    """Create a test admin user"""
    admin = User(
        name='Test Admin',
        email='admin@example.com',
        role='admin',
        department='IT'
    )
    admin.set_password('adminpassword')
    
    with app.app_context():
        db.session.add(admin)
        db.session.commit()
        return admin

@pytest.fixture
def test_skill(app):
    """Create a test skill"""
    skill = Skill(
        name='Test JavaScript',
        category='Frontend',
        description='JavaScript for testing'
    )
    
    with app.app_context():
        db.session.add(skill)
        db.session.commit()
        return skill

@pytest.fixture
def test_learning_path(app, test_skill):
    """Create a test learning path"""
    path = LearningPath(
        skill_id=test_skill.id,
        name='Test JavaScript Path',
        description='Test learning path for JavaScript',
        proficiency_level='Beginner',
        estimated_hours=20
    )
    
    with app.app_context():
        db.session.add(path)
        db.session.commit()
        return path

@pytest.fixture
def test_path_steps(app, test_learning_path):
    """Create test path steps"""
    steps = [
        PathStep(
            path_id=test_learning_path.id,
            step_type='Course',
            title='JavaScript Basics',
            description='Learn JavaScript fundamentals',
            order_number=1,
            estimated_hours=10
        ),
        PathStep(
            path_id=test_learning_path.id,
            step_type='Quiz',
            title='JavaScript Quiz',
            description='Test your JavaScript knowledge',
            order_number=2,
            estimated_hours=1
        )
    ]
    
    with app.app_context():
        for step in steps:
            db.session.add(step)
        db.session.commit()
        return steps

@pytest.fixture
def authenticated_user(client, test_user):
    """Login a user and return the client"""
    client.post('/auth/login', data={
        'email': 'test@example.com',
        'password': 'testpassword'
    })
    return client