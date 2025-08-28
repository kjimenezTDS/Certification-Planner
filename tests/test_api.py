import pytest
import json
from app import db
from app.models import UserSkill, UserPathProgress

@pytest.mark.integration
class TestSkillsAPI:
    """Integration tests for Skills API endpoints"""
    
    def test_get_skills_unauthenticated(self, client):
        """Test that unauthenticated users cannot access skills API"""
        response = client.get('/api/skills')
        assert response.status_code == 302  # Redirect to login
    
    def test_get_skills_authenticated(self, authenticated_user, test_skill):
        """Test getting all skills when authenticated"""
        response = authenticated_user.get('/api/skills')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) >= 1
        
        skill_data = data[0]
        assert 'id' in skill_data
        assert 'name' in skill_data
        assert 'category' in skill_data
        assert skill_data['name'] == 'Test JavaScript'
        assert skill_data['category'] == 'Frontend'
    
    def test_get_user_skills_empty(self, authenticated_user):
        """Test getting user skills when user has no skills"""
        response = authenticated_user.get('/api/user-skills')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_add_user_skill_success(self, authenticated_user, test_skill, app):
        """Test successfully adding a skill to user profile"""
        skill_data = {
            'skill_id': test_skill.id,
            'proficiency_level': 'Intermediate',
            'target_level': 'Advanced'
        }
        
        response = authenticated_user.post('/api/user-skills',
                                         data=json.dumps(skill_data),
                                         content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'Skill added successfully'
        
        # Verify skill was added to database
        with app.app_context():
            user_skill = UserSkill.query.filter_by(skill_id=test_skill.id).first()
            assert user_skill is not None
            assert user_skill.proficiency_level == 'Intermediate'
            assert user_skill.target_level == 'Advanced'
    
    def test_add_user_skill_duplicate(self, authenticated_user, test_skill, app):
        """Test adding duplicate skill returns error"""
        with app.app_context():
            # Add skill first time
            user_skill = UserSkill(
                user_id=1,  # Test user ID from fixture
                skill_id=test_skill.id,
                proficiency_level='Beginner'
            )
            db.session.add(user_skill)
            db.session.commit()
        
        skill_data = {
            'skill_id': test_skill.id,
            'proficiency_level': 'Advanced'
        }
        
        response = authenticated_user.post('/api/user-skills',
                                         data=json.dumps(skill_data),
                                         content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == 'Skill already added'
    
    def test_add_user_skill_missing_data(self, authenticated_user):
        """Test adding skill with missing required data"""
        skill_data = {}  # Missing skill_id
        
        response = authenticated_user.post('/api/user-skills',
                                         data=json.dumps(skill_data),
                                         content_type='application/json')
        
        # Should handle missing skill_id gracefully
        assert response.status_code in [400, 500]
    
    def test_get_user_skills_with_data(self, authenticated_user, test_skill, app):
        """Test getting user skills when user has skills"""
        with app.app_context():
            user_skill = UserSkill(
                user_id=1,  # Test user ID from fixture
                skill_id=test_skill.id,
                proficiency_level='Intermediate',
                target_level='Advanced'
            )
            db.session.add(user_skill)
            db.session.commit()
        
        response = authenticated_user.get('/api/user-skills')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) == 1
        
        skill_data = data[0]
        assert skill_data['skill_name'] == 'Test JavaScript'
        assert skill_data['proficiency_level'] == 'Intermediate'
        assert skill_data['target_level'] == 'Advanced'

@pytest.mark.integration
class TestLearningPathsAPI:
    """Integration tests for Learning Paths API endpoints"""
    
    def test_get_learning_paths_for_skill(self, authenticated_user, test_learning_path):
        """Test getting learning paths for a specific skill"""
        response = authenticated_user.get(f'/api/learning-paths/{test_learning_path.skill_id}')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) >= 1
        
        path_data = data[0]
        assert 'id' in path_data
        assert 'name' in path_data
        assert 'description' in path_data
        assert path_data['name'] == 'Test JavaScript Path'
        assert path_data['proficiency_level'] == 'Beginner'
    
    def test_get_learning_paths_nonexistent_skill(self, authenticated_user):
        """Test getting learning paths for non-existent skill"""
        response = authenticated_user.get('/api/learning-paths/999999')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) == 0

@pytest.mark.integration
class TestProgressAPI:
    """Integration tests for Progress API endpoints"""
    
    def test_update_step_progress_new_record(self, authenticated_user, test_path_steps, app):
        """Test updating progress for a step with no existing record"""
        step_id = test_path_steps[0].id
        progress_data = {
            'status': 'In Progress',
            'notes': 'Started working on this step'
        }
        
        response = authenticated_user.put(f'/api/progress/{step_id}',
                                        data=json.dumps(progress_data),
                                        content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Progress updated successfully'
        
        # Verify progress was created in database
        with app.app_context():
            progress = UserPathProgress.query.filter_by(
                user_id=1,  # Test user ID
                step_id=step_id
            ).first()
            assert progress is not None
            assert progress.status == 'In Progress'
            assert progress.notes == 'Started working on this step'
            assert progress.started_at is not None
    
    def test_update_step_progress_existing_record(self, authenticated_user, test_path_steps, app):
        """Test updating progress for a step with existing record"""
        step_id = test_path_steps[0].id
        
        # Create existing progress record
        with app.app_context():
            progress = UserPathProgress(
                user_id=1,
                step_id=step_id,
                status='Not Started'
            )
            db.session.add(progress)
            db.session.commit()
        
        progress_data = {
            'status': 'Completed',
            'notes': 'Finished this step'
        }
        
        response = authenticated_user.put(f'/api/progress/{step_id}',
                                        data=json.dumps(progress_data),
                                        content_type='application/json')
        
        assert response.status_code == 200
        
        # Verify progress was updated
        with app.app_context():
            updated_progress = UserPathProgress.query.filter_by(
                user_id=1,
                step_id=step_id
            ).first()
            assert updated_progress.status == 'Completed'
            assert updated_progress.notes == 'Finished this step'
            assert updated_progress.completion_date is not None
    
    def test_update_step_progress_invalid_status(self, authenticated_user, test_path_steps):
        """Test updating progress with invalid status"""
        step_id = test_path_steps[0].id
        progress_data = {
            'status': 'Invalid Status'
        }
        
        response = authenticated_user.put(f'/api/progress/{step_id}',
                                        data=json.dumps(progress_data),
                                        content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == 'Invalid status'
    
    def test_update_progress_unauthenticated(self, client, test_path_steps):
        """Test that unauthenticated users cannot update progress"""
        step_id = test_path_steps[0].id
        progress_data = {'status': 'Completed'}
        
        response = client.put(f'/api/progress/{step_id}',
                            data=json.dumps(progress_data),
                            content_type='application/json')
        
        assert response.status_code == 302  # Redirect to login

@pytest.mark.integration
class TestRecommendationsAPI:
    """Integration tests for Course Recommendations API"""
    
    def test_get_recommendations_for_skill(self, authenticated_user, test_skill, app):
        """Test getting course recommendations for a skill"""
        # Create a test course
        from app.models import Course
        with app.app_context():
            course = Course(
                provider='Test Provider',
                title='Test JavaScript Course',
                url='https://example.com/course',
                skill_id=test_skill.id,
                estimated_hours=20,
                difficulty_level='Beginner',
                description='Test course description'
            )
            db.session.add(course)
            db.session.commit()
        
        response = authenticated_user.get(f'/api/recommendations/{test_skill.id}')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) >= 1
        
        course_data = data[0]
        assert 'id' in course_data
        assert 'title' in course_data
        assert 'provider' in course_data
        assert course_data['title'] == 'Test JavaScript Course'
        assert course_data['provider'] == 'Test Provider'
    
    def test_get_recommendations_no_courses(self, authenticated_user):
        """Test getting recommendations for skill with no courses"""
        response = authenticated_user.get('/api/recommendations/999999')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_recommendations_unauthenticated(self, client, test_skill):
        """Test that unauthenticated users cannot access recommendations"""
        response = client.get(f'/api/recommendations/{test_skill.id}')
        assert response.status_code == 302  # Redirect to login

@pytest.mark.integration
class TestAPIErrorHandling:
    """Integration tests for API error handling"""
    
    def test_api_json_parsing_error(self, authenticated_user):
        """Test API handles invalid JSON gracefully"""
        response = authenticated_user.post('/api/user-skills',
                                         data='invalid json',
                                         content_type='application/json')
        
        # Should not crash the application
        assert response.status_code in [400, 500]
    
    def test_api_missing_content_type(self, authenticated_user, test_skill):
        """Test API handles missing content type"""
        skill_data = json.dumps({
            'skill_id': test_skill.id,
            'proficiency_level': 'Beginner'
        })
        
        response = authenticated_user.post('/api/user-skills', data=skill_data)
        # Should handle missing content type gracefully
        assert response.status_code in [400, 415, 500]