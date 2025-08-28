from flask import render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.main import bp
from app.models import User, Skill, UserSkill, LearningPath, PathStep, UserPathProgress, Course
from app.utils import get_user_progress_stats

@bp.route('/')
def index():
    return render_template('index.html', title='Certification Planner')

@bp.route('/dashboard')
@login_required
def dashboard():
    user_skills = UserSkill.query.filter_by(user_id=current_user.id).all()
    progress_stats = get_user_progress_stats(current_user.id)
    return render_template('dashboard.html', title='Dashboard', 
                         user_skills=user_skills, progress_stats=progress_stats)

@bp.route('/skills')
@login_required
def skills():
    all_skills = Skill.query.all()
    user_skills = {us.skill_id: us for us in UserSkill.query.filter_by(user_id=current_user.id).all()}
    return render_template('skills.html', title='Skills', 
                         skills=all_skills, user_skills=user_skills)

@bp.route('/learning-paths')
@login_required
def learning_paths():
    user_skills = UserSkill.query.filter_by(user_id=current_user.id).all()
    paths = []
    for user_skill in user_skills:
        skill_paths = LearningPath.query.filter_by(skill_id=user_skill.skill_id).all()
        paths.extend(skill_paths)
    return render_template('learning_paths.html', title='Learning Paths', paths=paths)

@bp.route('/learning-paths/<int:path_id>')
@login_required
def learning_path_detail(path_id):
    path = LearningPath.query.get_or_404(path_id)
    steps = PathStep.query.filter_by(path_id=path_id).order_by(PathStep.order_number).all()
    
    user_progress = {}
    for step in steps:
        progress = UserPathProgress.query.filter_by(
            user_id=current_user.id, step_id=step.id
        ).first()
        user_progress[step.id] = progress
    
    return render_template('learning_path_detail.html', title=path.name,
                         path=path, steps=steps, user_progress=user_progress)

@bp.route('/progress')
@login_required
def progress():
    progress_records = UserPathProgress.query.filter_by(user_id=current_user.id).all()
    return render_template('progress.html', title='My Progress', 
                         progress_records=progress_records)

