from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='employee')
    department = db.Column(db.String(100))
    date_joined = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user_skills = db.relationship('UserSkill', backref='user', lazy='dynamic')
    progress_records = db.relationship('UserPathProgress', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def __repr__(self):
        return f'<User {self.name}>'

class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    
    # Relationships
    user_skills = db.relationship('UserSkill', backref='skill', lazy='dynamic')
    learning_paths = db.relationship('LearningPath', backref='skill', lazy='dynamic')
    courses = db.relationship('Course', backref='skill', lazy='dynamic')
    
    def __repr__(self):
        return f'<Skill {self.name}>'

class UserSkill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    skill_id = db.Column(db.Integer, db.ForeignKey('skill.id'), nullable=False)
    proficiency_level = db.Column(db.String(20), nullable=False, default='Beginner')
    target_level = db.Column(db.String(20), nullable=False, default='Advanced')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'skill_id'),)
    
    def __repr__(self):
        return f'<UserSkill user_id={self.user_id} skill_id={self.skill_id}>'

class LearningPath(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey('skill.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    proficiency_level = db.Column(db.String(20), nullable=False, default='Beginner')
    estimated_hours = db.Column(db.Integer)
    
    # Relationships
    steps = db.relationship('PathStep', backref='learning_path', lazy='dynamic', 
                          cascade='all, delete-orphan', order_by='PathStep.order_number')
    
    def __repr__(self):
        return f'<LearningPath {self.name}>'

class PathStep(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    path_id = db.Column(db.Integer, db.ForeignKey('learning_path.id'), nullable=False)
    step_type = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    order_number = db.Column(db.Integer, nullable=False)
    url = db.Column(db.String(500))
    estimated_hours = db.Column(db.Integer)
    
    # Relationships
    progress_records = db.relationship('UserPathProgress', backref='step', lazy='dynamic')
    
    def __repr__(self):
        return f'<PathStep {self.title}>'

class UserPathProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    step_id = db.Column(db.Integer, db.ForeignKey('path_step.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Not Started')
    started_at = db.Column(db.DateTime)
    completion_date = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'step_id'),)
    
    def mark_completed(self):
        self.status = 'Completed'
        self.completion_date = datetime.utcnow()
    
    def mark_in_progress(self):
        self.status = 'In Progress'
        if not self.started_at:
            self.started_at = datetime.utcnow()
    
    def __repr__(self):
        return f'<UserPathProgress user_id={self.user_id} step_id={self.step_id}>'

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    provider = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    url = db.Column(db.String(500))
    skill_id = db.Column(db.Integer, db.ForeignKey('skill.id'), nullable=False)
    estimated_hours = db.Column(db.Integer)
    difficulty_level = db.Column(db.String(20))
    description = db.Column(db.Text)
    
    def __repr__(self):
        return f'<Course {self.title}>'