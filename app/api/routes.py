from flask import jsonify, request
from flask_login import login_required, current_user
from app import db
from app.api import bp
from app.models import User, Skill, UserSkill, LearningPath, PathStep, UserPathProgress, Course

@bp.route('/skills', methods=['GET'])
@login_required
def get_skills():
    skills = Skill.query.all()
    return jsonify([{
        'id': skill.id,
        'name': skill.name,
        'category': skill.category,
        'description': skill.description
    } for skill in skills])

@bp.route('/user-skills', methods=['GET'])
@login_required
def get_user_skills():
    user_skills = UserSkill.query.filter_by(user_id=current_user.id).all()
    return jsonify([{
        'id': us.id,
        'skill_name': us.skill.name,
        'proficiency_level': us.proficiency_level,
        'target_level': us.target_level
    } for us in user_skills])

@bp.route('/user-skills', methods=['POST'])
@login_required
def add_user_skill():
    data = request.get_json()
    skill_id = data.get('skill_id')
    proficiency_level = data.get('proficiency_level', 'Beginner')
    target_level = data.get('target_level', 'Advanced')
    
    # Check if user already has this skill
    existing = UserSkill.query.filter_by(
        user_id=current_user.id, skill_id=skill_id
    ).first()
    
    if existing:
        return jsonify({'error': 'Skill already added'}), 400
    
    user_skill = UserSkill(
        user_id=current_user.id,
        skill_id=skill_id,
        proficiency_level=proficiency_level,
        target_level=target_level
    )
    
    db.session.add(user_skill)
    db.session.commit()
    
    return jsonify({'message': 'Skill added successfully'}), 201

@bp.route('/learning-paths/<int:skill_id>', methods=['GET'])
@login_required
def get_learning_paths(skill_id):
    paths = LearningPath.query.filter_by(skill_id=skill_id).all()
    return jsonify([{
        'id': path.id,
        'name': path.name,
        'description': path.description,
        'proficiency_level': path.proficiency_level,
        'estimated_hours': path.estimated_hours
    } for path in paths])

@bp.route('/progress/<int:step_id>', methods=['PUT'])
@login_required
def update_step_progress():
    step_id = request.view_args['step_id']
    data = request.get_json()
    new_status = data.get('status')
    
    if new_status not in ['Not Started', 'In Progress', 'Completed']:
        return jsonify({'error': 'Invalid status'}), 400
    
    progress = UserPathProgress.query.filter_by(
        user_id=current_user.id, step_id=step_id
    ).first()
    
    if not progress:
        progress = UserPathProgress(
            user_id=current_user.id,
            step_id=step_id,
            status=new_status
        )
        db.session.add(progress)
    else:
        progress.status = new_status
    
    if new_status == 'In Progress':
        progress.mark_in_progress()
    elif new_status == 'Completed':
        progress.mark_completed()
    
    progress.notes = data.get('notes', progress.notes)
    
    db.session.commit()
    
    return jsonify({'message': 'Progress updated successfully'})

@bp.route('/recommendations/<int:skill_id>', methods=['GET'])
@login_required
def get_recommendations(skill_id):
    courses = Course.query.filter_by(skill_id=skill_id).all()
    return jsonify([{
        'id': course.id,
        'title': course.title,
        'provider': course.provider,
        'url': course.url,
        'estimated_hours': course.estimated_hours,
        'difficulty_level': course.difficulty_level,
        'description': course.description
    } for course in courses])