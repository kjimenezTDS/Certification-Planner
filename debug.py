#!/usr/bin/env python3
"""
Debug script for Certification Planner Flask application
"""

import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_test_data():
    """Create test data for development"""
    from app import create_app, db
    from app.models import User, Skill, LearningPath, PathStep, Course
    
    app = create_app('development')
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✓ Database tables created")
        
        # Create test admin user
        admin = User.query.filter_by(email='admin@company.com').first()
        if not admin:
            admin = User(
                name='Admin User',
                email='admin@company.com',
                role='admin',
                department='IT'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("✓ Admin user created (admin@company.com / admin123)")
        
        # Create test employee
        employee = User.query.filter_by(email='employee@company.com').first()
        if not employee:
            employee = User(
                name='John Doe',
                email='employee@company.com',
                role='employee',
                department='Engineering'
            )
            employee.set_password('employee123')
            db.session.add(employee)
            print("✓ Employee user created (employee@company.com / employee123)")
        
        # Create test skills
        skills_data = [
            {'name': 'JavaScript', 'category': 'Frontend'},
            {'name': 'Python', 'category': 'Backend'},
            {'name': 'CSS', 'category': 'Frontend'},
            {'name': 'OutSystems', 'category': 'Low-Code'},
            {'name': 'AWS Cloud Practitioner', 'category': 'Cloud'},
            {'name': 'Docker', 'category': 'DevOps'},
        ]
        
        for skill_data in skills_data:
            skill = Skill.query.filter_by(name=skill_data['name']).first()
            if not skill:
                skill = Skill(**skill_data)
                db.session.add(skill)
        
        db.session.commit()
        print("✓ Test skills created")
        
        # Create sample learning paths
        js_skill = Skill.query.filter_by(name='JavaScript').first()
        if js_skill:
            path = LearningPath.query.filter_by(skill_id=js_skill.id).first()
            if not path:
                path = LearningPath(
                    skill_id=js_skill.id,
                    name='JavaScript Fundamentals',
                    description='Complete JavaScript learning path from basics to advanced',
                    proficiency_level='Beginner',
                    estimated_hours=40
                )
                db.session.add(path)
                db.session.commit()
                
                # Add steps to the learning path
                steps = [
                    {'title': 'JavaScript Basics Course', 'step_type': 'Course', 'order_number': 1},
                    {'title': 'DOM Manipulation Quiz', 'step_type': 'Quiz', 'order_number': 2},
                    {'title': 'Build a Todo App', 'step_type': 'Exercise', 'order_number': 3},
                    {'title': 'Advanced JavaScript Course', 'step_type': 'Course', 'order_number': 4},
                ]
                
                for step_data in steps:
                    step = PathStep(path_id=path.id, **step_data)
                    db.session.add(step)
                
                print("✓ JavaScript learning path created")
        
        # Create sample courses
        courses_data = [
            {
                'title': 'Complete JavaScript Course',
                'provider': 'Coursera',
                'skill_id': js_skill.id if js_skill else 1,
                'estimated_hours': 30,
                'difficulty_level': 'Beginner',
                'url': 'https://coursera.org/javascript'
            }
        ]
        
        for course_data in courses_data:
            course = Course.query.filter_by(title=course_data['title']).first()
            if not course:
                course = Course(**course_data)
                db.session.add(course)
        
        db.session.commit()
        print("✓ Sample courses created")
        
        print("\n🚀 Test data setup complete!")
        print("\nUsers created:")
        print("- Admin: admin@company.com / admin123")
        print("- Employee: employee@company.com / employee123")

def run_tests():
    """Run basic application tests"""
    from app import create_app
    
    app = create_app('testing')
    
    with app.app_context():
        print("✓ App created successfully")
        print(f"✓ Database URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print(f"✓ Debug mode: {app.config.get('DEBUG', False)}")

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'flask', 'flask_sqlalchemy', 'flask_login', 
        'flask_wtf', 'werkzeug', 'wtforms'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"✗ {package} (missing)")
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True

def main():
    """Main debug function"""
    print("=== Certification Planner Debug Script ===\n")
    
    # Check dependencies
    print("Checking dependencies...")
    if not check_dependencies():
        return
    
    print("\nRunning basic tests...")
    run_tests()
    
    print("\nCreating test data...")
    create_test_data()
    
    print("\n=== Debug Complete ===")

if __name__ == '__main__':
    main()