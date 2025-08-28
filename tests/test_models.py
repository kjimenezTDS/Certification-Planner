import pytest
from datetime import datetime
from app import db
from app.models import User, Skill, UserSkill, LearningPath, PathStep, UserPathProgress, Course

@pytest.mark.unit
class TestUser:
    """Unit tests for User model"""
    
    def test_user_creation(self, app):
        """Test basic user creation"""
        with app.app_context():
            user = User(
                name='John Doe',
                email='john@example.com',
                role='employee',
                department='Engineering'
            )
            user.set_password('password123')
            
            assert user.name == 'John Doe'
            assert user.email == 'john@example.com'
            assert user.role == 'employee'
            assert user.department == 'Engineering'
            assert user.password_hash is not None
            assert user.password_hash != 'password123'
    
    def test_password_hashing(self, app, test_user):
        """Test password hashing and verification"""
        with app.app_context():
            user = User.query.get(test_user.id)
            
            assert user.check_password('testpassword') is True
            assert user.check_password('wrongpassword') is False
    
    def test_is_admin_method(self, app):
        """Test is_admin method"""
        with app.app_context():
            employee = User(name='Employee', email='emp@test.com', role='employee')
            admin = User(name='Admin', email='admin@test.com', role='admin')
            
            assert employee.is_admin() is False
            assert admin.is_admin() is True
    
    def test_user_repr(self, app, test_user):
        """Test user string representation"""
        with app.app_context():
            user = User.query.get(test_user.id)
            assert repr(user) == '<User Test User>'

@pytest.mark.unit
class TestSkill:
    """Unit tests for Skill model"""
    
    def test_skill_creation(self, app):
        """Test skill creation with required fields"""
        with app.app_context():
            skill = Skill(
                name='Python',
                category='Backend',
                description='Python programming language'
            )
            db.session.add(skill)
            db.session.commit()
            
            assert skill.name == 'Python'
            assert skill.category == 'Backend'
            assert skill.description == 'Python programming language'
            assert skill.id is not None
    
    def test_skill_repr(self, app, test_skill):
        """Test skill string representation"""
        with app.app_context():
            skill = Skill.query.get(test_skill.id)
            assert repr(skill) == '<Skill Test JavaScript>'

@pytest.mark.unit
class TestUserSkill:
    """Unit tests for UserSkill model"""
    
    def test_user_skill_creation(self, app, test_user, test_skill):
        """Test user skill association"""
        with app.app_context():
            user_skill = UserSkill(
                user_id=test_user.id,
                skill_id=test_skill.id,
                proficiency_level='Intermediate',
                target_level='Advanced'
            )
            db.session.add(user_skill)
            db.session.commit()
            
            assert user_skill.proficiency_level == 'Intermediate'
            assert user_skill.target_level == 'Advanced'
            assert user_skill.user_id == test_user.id
            assert user_skill.skill_id == test_skill.id
    
    def test_user_skill_defaults(self, app, test_user, test_skill):
        """Test default values for user skill"""
        with app.app_context():
            user_skill = UserSkill(
                user_id=test_user.id,
                skill_id=test_skill.id
            )
            db.session.add(user_skill)
            db.session.commit()
            
            assert user_skill.proficiency_level == 'Beginner'
            assert user_skill.target_level == 'Advanced'
            assert user_skill.created_at is not None

@pytest.mark.unit
class TestLearningPath:
    """Unit tests for LearningPath model"""
    
    def test_learning_path_creation(self, app, test_skill):
        """Test learning path creation"""
        with app.app_context():
            path = LearningPath(
                skill_id=test_skill.id,
                name='JavaScript Fundamentals',
                description='Complete JavaScript course',
                proficiency_level='Beginner',
                estimated_hours=40
            )
            db.session.add(path)
            db.session.commit()
            
            assert path.name == 'JavaScript Fundamentals'
            assert path.skill_id == test_skill.id
            assert path.proficiency_level == 'Beginner'
            assert path.estimated_hours == 40
    
    def test_learning_path_repr(self, app, test_learning_path):
        """Test learning path string representation"""
        with app.app_context():
            path = LearningPath.query.get(test_learning_path.id)
            assert repr(path) == '<LearningPath Test JavaScript Path>'

@pytest.mark.unit
class TestPathStep:
    """Unit tests for PathStep model"""
    
    def test_path_step_creation(self, app, test_learning_path):
        """Test path step creation"""
        with app.app_context():
            step = PathStep(
                path_id=test_learning_path.id,
                step_type='Course',
                title='JavaScript Variables',
                description='Learn about JavaScript variables',
                order_number=1,
                estimated_hours=5,
                url='https://example.com/course'
            )
            db.session.add(step)
            db.session.commit()
            
            assert step.step_type == 'Course'
            assert step.title == 'JavaScript Variables'
            assert step.order_number == 1
            assert step.estimated_hours == 5
            assert step.url == 'https://example.com/course'
    
    def test_path_step_repr(self, app, test_path_steps):
        """Test path step string representation"""
        with app.app_context():
            step = PathStep.query.get(test_path_steps[0].id)
            assert repr(step) == '<PathStep JavaScript Basics>'

@pytest.mark.unit
class TestUserPathProgress:
    """Unit tests for UserPathProgress model"""
    
    def test_progress_creation(self, app, test_user, test_path_steps):
        """Test progress record creation"""
        with app.app_context():
            progress = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id,
                status='In Progress',
                notes='Working on this step'
            )
            db.session.add(progress)
            db.session.commit()
            
            assert progress.status == 'In Progress'
            assert progress.notes == 'Working on this step'
            assert progress.user_id == test_user.id
            assert progress.step_id == test_path_steps[0].id
    
    def test_progress_defaults(self, app, test_user, test_path_steps):
        """Test default values for progress"""
        with app.app_context():
            progress = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id
            )
            db.session.add(progress)
            db.session.commit()
            
            assert progress.status == 'Not Started'
            assert progress.completion_date is None
            assert progress.started_at is None
    
    def test_mark_in_progress(self, app, test_user, test_path_steps):
        """Test marking step as in progress"""
        with app.app_context():
            progress = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id
            )
            db.session.add(progress)
            db.session.commit()
            
            progress.mark_in_progress()
            db.session.commit()
            
            assert progress.status == 'In Progress'
            assert progress.started_at is not None
    
    def test_mark_completed(self, app, test_user, test_path_steps):
        """Test marking step as completed"""
        with app.app_context():
            progress = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id
            )
            db.session.add(progress)
            db.session.commit()
            
            progress.mark_completed()
            db.session.commit()
            
            assert progress.status == 'Completed'
            assert progress.completion_date is not None

@pytest.mark.unit
class TestCourse:
    """Unit tests for Course model"""
    
    def test_course_creation(self, app, test_skill):
        """Test course creation"""
        with app.app_context():
            course = Course(
                provider='Coursera',
                title='Complete JavaScript Course',
                url='https://coursera.org/javascript',
                skill_id=test_skill.id,
                estimated_hours=30,
                difficulty_level='Beginner',
                description='Comprehensive JavaScript course'
            )
            db.session.add(course)
            db.session.commit()
            
            assert course.provider == 'Coursera'
            assert course.title == 'Complete JavaScript Course'
            assert course.skill_id == test_skill.id
            assert course.estimated_hours == 30
            assert course.difficulty_level == 'Beginner'
    
    def test_course_repr(self, app, test_skill):
        """Test course string representation"""
        with app.app_context():
            course = Course(
                provider='Test Provider',
                title='Test Course',
                skill_id=test_skill.id
            )
            db.session.add(course)
            db.session.commit()
            
            assert repr(course) == '<Course Test Course>'