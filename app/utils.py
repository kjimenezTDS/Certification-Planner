from app import db
from app.models import UserPathProgress, PathStep, UserSkill, LearningPath

def get_user_progress_stats(user_id):
    """Calculate progress statistics for a user"""
    user_skills = UserSkill.query.filter_by(user_id=user_id).all()
    
    if not user_skills:
        return {
            'total_steps': 0,
            'completed_steps': 0,
            'in_progress_steps': 0,
            'completion_percentage': 0
        }
    
    skill_ids = [us.skill_id for us in user_skills]
    
    total_steps = db.session.query(PathStep).join(LearningPath).filter(
        LearningPath.skill_id.in_(skill_ids)
    ).count()
    
    completed_steps = UserPathProgress.query.filter_by(
        user_id=user_id, status='Completed'
    ).count()
    
    in_progress_steps = UserPathProgress.query.filter_by(
        user_id=user_id, status='In Progress'
    ).count()
    
    completion_percentage = (completed_steps / total_steps * 100) if total_steps > 0 else 0
    
    return {
        'total_steps': total_steps,
        'completed_steps': completed_steps,
        'in_progress_steps': in_progress_steps,
        'completion_percentage': completion_percentage
    }

def get_skill_recommendations(skill_id, limit=5):
    """Get course recommendations for a specific skill"""
    from app.models import Course
    
    return Course.query.filter_by(skill_id=skill_id).limit(limit).all()

def initialize_user_progress(user_id, skill_id):
    """Initialize progress tracking for all steps in skill's learning paths"""
    learning_paths = LearningPath.query.filter_by(skill_id=skill_id).all()
    
    for path in learning_paths:
        steps = PathStep.query.filter_by(path_id=path.id).all()
        
        for step in steps:
            existing_progress = UserPathProgress.query.filter_by(
                user_id=user_id, step_id=step.id
            ).first()
            
            if not existing_progress:
                progress = UserPathProgress(
                    user_id=user_id,
                    step_id=step.id,
                    status='Not Started'
                )
                db.session.add(progress)
    
    db.session.commit()

def get_next_recommended_step(user_id, learning_path_id):
    """Get the next recommended step for a user in a learning path"""
    steps = PathStep.query.filter_by(path_id=learning_path_id).order_by(PathStep.order_number).all()
    
    for step in steps:
        progress = UserPathProgress.query.filter_by(
            user_id=user_id, step_id=step.id
        ).first()
        
        if not progress or progress.status != 'Completed':
            return step
    
    return None

def calculate_skill_progress(user_id, skill_id):
    """Calculate progress percentage for a specific skill"""
    learning_paths = LearningPath.query.filter_by(skill_id=skill_id).all()
    
    total_steps = 0
    completed_steps = 0
    
    for path in learning_paths:
        steps = PathStep.query.filter_by(path_id=path.id).all()
        total_steps += len(steps)
        
        for step in steps:
            progress = UserPathProgress.query.filter_by(
                user_id=user_id, step_id=step.id, status='Completed'
            ).first()
            if progress:
                completed_steps += 1
    
    return (completed_steps / total_steps * 100) if total_steps > 0 else 0