import pytest
from app import db
from app.models import User, Skill, UserSkill, LearningPath, PathStep, UserPathProgress, Course
from app.utils import (
    get_user_progress_stats, 
    get_skill_recommendations, 
    initialize_user_progress,
    get_next_recommended_step,
    calculate_skill_progress
)

@pytest.mark.unit
class TestGetUserProgressStats:
    """Unit tests for get_user_progress_stats function"""
    
    def test_get_progress_stats_no_skills(self, app, test_user):
        """Test progress stats for user with no skills"""
        with app.app_context():
            stats = get_user_progress_stats(test_user.id)
            
            assert stats['total_steps'] == 0
            assert stats['completed_steps'] == 0
            assert stats['in_progress_steps'] == 0
            assert stats['completion_percentage'] == 0
    
    def test_get_progress_stats_with_skills_no_progress(self, app, test_user, test_skill, test_learning_path, test_path_steps):
        """Test progress stats for user with skills but no progress"""
        with app.app_context():
            # Add skill to user
            user_skill = UserSkill(user_id=test_user.id, skill_id=test_skill.id)
            db.session.add(user_skill)
            db.session.commit()
            
            stats = get_user_progress_stats(test_user.id)
            
            assert stats['total_steps'] == len(test_path_steps)
            assert stats['completed_steps'] == 0
            assert stats['in_progress_steps'] == 0
            assert stats['completion_percentage'] == 0
    
    def test_get_progress_stats_with_progress(self, app, test_user, test_skill, test_learning_path, test_path_steps):
        """Test progress stats with actual progress data"""
        with app.app_context():
            # Add skill to user
            user_skill = UserSkill(user_id=test_user.id, skill_id=test_skill.id)
            db.session.add(user_skill)
            db.session.commit()
            
            # Add progress for first step (completed)
            progress1 = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id,
                status='Completed'
            )
            db.session.add(progress1)
            
            # Add progress for second step (in progress)
            progress2 = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[1].id,
                status='In Progress'
            )
            db.session.add(progress2)
            db.session.commit()
            
            stats = get_user_progress_stats(test_user.id)
            
            assert stats['total_steps'] == 2
            assert stats['completed_steps'] == 1
            assert stats['in_progress_steps'] == 1
            assert stats['completion_percentage'] == 50.0
    
    def test_get_progress_stats_nonexistent_user(self, app):
        """Test progress stats for non-existent user"""
        with app.app_context():
            stats = get_user_progress_stats(999999)
            
            assert stats['total_steps'] == 0
            assert stats['completed_steps'] == 0
            assert stats['in_progress_steps'] == 0
            assert stats['completion_percentage'] == 0

@pytest.mark.unit
class TestGetSkillRecommendations:
    """Unit tests for get_skill_recommendations function"""
    
    def test_get_recommendations_with_courses(self, app, test_skill):
        """Test getting recommendations when courses exist"""
        with app.app_context():
            # Create test courses
            courses = [
                Course(
                    provider='Provider 1',
                    title='Course 1',
                    skill_id=test_skill.id,
                    estimated_hours=10,
                    difficulty_level='Beginner'
                ),
                Course(
                    provider='Provider 2',
                    title='Course 2',
                    skill_id=test_skill.id,
                    estimated_hours=20,
                    difficulty_level='Intermediate'
                )
            ]
            
            for course in courses:
                db.session.add(course)
            db.session.commit()
            
            recommendations = get_skill_recommendations(test_skill.id)
            
            assert len(recommendations) == 2
            assert recommendations[0].title in ['Course 1', 'Course 2']
            assert recommendations[1].title in ['Course 1', 'Course 2']
    
    def test_get_recommendations_no_courses(self, app, test_skill):
        """Test getting recommendations when no courses exist"""
        with app.app_context():
            recommendations = get_skill_recommendations(test_skill.id)
            
            assert len(recommendations) == 0
    
    def test_get_recommendations_with_limit(self, app, test_skill):
        """Test getting recommendations with specified limit"""
        with app.app_context():
            # Create multiple test courses
            for i in range(10):
                course = Course(
                    provider=f'Provider {i}',
                    title=f'Course {i}',
                    skill_id=test_skill.id
                )
                db.session.add(course)
            db.session.commit()
            
            recommendations = get_skill_recommendations(test_skill.id, limit=3)
            
            assert len(recommendations) == 3
    
    def test_get_recommendations_nonexistent_skill(self, app):
        """Test getting recommendations for non-existent skill"""
        with app.app_context():
            recommendations = get_skill_recommendations(999999)
            
            assert len(recommendations) == 0

@pytest.mark.unit
class TestInitializeUserProgress:
    """Unit tests for initialize_user_progress function"""
    
    def test_initialize_progress_new_skill(self, app, test_user, test_skill, test_learning_path, test_path_steps):
        """Test initializing progress for a new skill"""
        with app.app_context():
            # Verify no progress exists initially
            initial_progress = UserPathProgress.query.filter_by(user_id=test_user.id).count()
            assert initial_progress == 0
            
            initialize_user_progress(test_user.id, test_skill.id)
            
            # Verify progress records were created
            progress_records = UserPathProgress.query.filter_by(user_id=test_user.id).all()
            assert len(progress_records) == len(test_path_steps)
            
            for progress in progress_records:
                assert progress.status == 'Not Started'
                assert progress.user_id == test_user.id
    
    def test_initialize_progress_existing_progress(self, app, test_user, test_skill, test_learning_path, test_path_steps):
        """Test initializing progress when some progress already exists"""
        with app.app_context():
            # Create existing progress for first step
            existing_progress = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id,
                status='Completed'
            )
            db.session.add(existing_progress)
            db.session.commit()
            
            initialize_user_progress(test_user.id, test_skill.id)
            
            # Verify existing progress was not changed
            progress1 = UserPathProgress.query.filter_by(
                user_id=test_user.id, step_id=test_path_steps[0].id
            ).first()
            assert progress1.status == 'Completed'
            
            # Verify new progress was created for second step
            progress2 = UserPathProgress.query.filter_by(
                user_id=test_user.id, step_id=test_path_steps[1].id
            ).first()
            assert progress2 is not None
            assert progress2.status == 'Not Started'
    
    def test_initialize_progress_no_learning_paths(self, app, test_user):
        """Test initializing progress for skill with no learning paths"""
        with app.app_context():
            skill = Skill(name='Empty Skill', category='Test')
            db.session.add(skill)
            db.session.commit()
            
            initialize_user_progress(test_user.id, skill.id)
            
            # Should not create any progress records
            progress_records = UserPathProgress.query.filter_by(user_id=test_user.id).all()
            assert len(progress_records) == 0

@pytest.mark.unit
class TestGetNextRecommendedStep:
    """Unit tests for get_next_recommended_step function"""
    
    def test_get_next_step_no_progress(self, app, test_user, test_learning_path, test_path_steps):
        """Test getting next step when no progress exists"""
        with app.app_context():
            next_step = get_next_recommended_step(test_user.id, test_learning_path.id)
            
            # Should return first step
            assert next_step is not None
            assert next_step.id == test_path_steps[0].id
            assert next_step.order_number == 1
    
    def test_get_next_step_with_progress(self, app, test_user, test_learning_path, test_path_steps):
        """Test getting next step when some progress exists"""
        with app.app_context():
            # Complete first step
            progress1 = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id,
                status='Completed'
            )
            db.session.add(progress1)
            db.session.commit()
            
            next_step = get_next_recommended_step(test_user.id, test_learning_path.id)
            
            # Should return second step
            assert next_step is not None
            assert next_step.id == test_path_steps[1].id
            assert next_step.order_number == 2
    
    def test_get_next_step_all_completed(self, app, test_user, test_learning_path, test_path_steps):
        """Test getting next step when all steps are completed"""
        with app.app_context():
            # Complete all steps
            for step in test_path_steps:
                progress = UserPathProgress(
                    user_id=test_user.id,
                    step_id=step.id,
                    status='Completed'
                )
                db.session.add(progress)
            db.session.commit()
            
            next_step = get_next_recommended_step(test_user.id, test_learning_path.id)
            
            # Should return None when all steps are completed
            assert next_step is None
    
    def test_get_next_step_in_progress(self, app, test_user, test_learning_path, test_path_steps):
        """Test getting next step when current step is in progress"""
        with app.app_context():
            # Mark first step as in progress
            progress1 = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id,
                status='In Progress'
            )
            db.session.add(progress1)
            db.session.commit()
            
            next_step = get_next_recommended_step(test_user.id, test_learning_path.id)
            
            # Should return the in-progress step (first step)
            assert next_step is not None
            assert next_step.id == test_path_steps[0].id

@pytest.mark.unit
class TestCalculateSkillProgress:
    """Unit tests for calculate_skill_progress function"""
    
    def test_calculate_progress_no_paths(self, app, test_user):
        """Test calculating progress for skill with no learning paths"""
        with app.app_context():
            skill = Skill(name='Empty Skill', category='Test')
            db.session.add(skill)
            db.session.commit()
            
            progress = calculate_skill_progress(test_user.id, skill.id)
            
            assert progress == 0
    
    def test_calculate_progress_no_completion(self, app, test_user, test_skill, test_learning_path, test_path_steps):
        """Test calculating progress with no completed steps"""
        with app.app_context():
            progress = calculate_skill_progress(test_user.id, test_skill.id)
            
            assert progress == 0
    
    def test_calculate_progress_partial_completion(self, app, test_user, test_skill, test_learning_path, test_path_steps):
        """Test calculating progress with partial completion"""
        with app.app_context():
            # Complete first step only
            progress1 = UserPathProgress(
                user_id=test_user.id,
                step_id=test_path_steps[0].id,
                status='Completed'
            )
            db.session.add(progress1)
            db.session.commit()
            
            progress = calculate_skill_progress(test_user.id, test_skill.id)
            
            # Should be 50% (1 out of 2 steps)
            assert progress == 50.0
    
    def test_calculate_progress_full_completion(self, app, test_user, test_skill, test_learning_path, test_path_steps):
        """Test calculating progress with full completion"""
        with app.app_context():
            # Complete all steps
            for step in test_path_steps:
                progress = UserPathProgress(
                    user_id=test_user.id,
                    step_id=step.id,
                    status='Completed'
                )
                db.session.add(progress)
            db.session.commit()
            
            progress = calculate_skill_progress(test_user.id, test_skill.id)
            
            assert progress == 100.0
    
    def test_calculate_progress_multiple_paths(self, app, test_user, test_skill):
        """Test calculating progress across multiple learning paths"""
        with app.app_context():
            # Create two learning paths for the skill
            path1 = LearningPath(skill_id=test_skill.id, name='Path 1')
            path2 = LearningPath(skill_id=test_skill.id, name='Path 2')
            db.session.add_all([path1, path2])
            db.session.commit()
            
            # Create steps for each path
            step1 = PathStep(path_id=path1.id, title='Step 1', step_type='Course', order_number=1)
            step2 = PathStep(path_id=path2.id, title='Step 2', step_type='Quiz', order_number=1)
            db.session.add_all([step1, step2])
            db.session.commit()
            
            # Complete one step
            progress1 = UserPathProgress(
                user_id=test_user.id,
                step_id=step1.id,
                status='Completed'
            )
            db.session.add(progress1)
            db.session.commit()
            
            progress = calculate_skill_progress(test_user.id, test_skill.id)
            
            # Should be 50% (1 out of 2 total steps across both paths)
            assert progress == 50.0