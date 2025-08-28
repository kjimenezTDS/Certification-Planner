#!/usr/bin/env python3
"""
Simple database initialization script for Certification Planner
Creates tables and loads sample data
"""

from app import create_app, db
from app.models import User, Skill, LearningPath, PathStep, Course

def create_sample_data():
    """Create sample data for development and testing"""
    app = create_app('development')
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Database tables created")
        
        # Create admin user
        if not User.query.filter_by(email='admin@company.com').first():
            admin = User(
                name='Admin User',
                email='admin@company.com',
                role='admin',
                department='IT'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("Admin user created")
        
        # Create sample employee
        if not User.query.filter_by(email='john.doe@company.com').first():
            employee = User(
                name='John Doe',
                email='john.doe@company.com',
                role='employee',
                department='Engineering'
            )
            employee.set_password('password123')
            db.session.add(employee)
            print("Sample employee created")
        
        # Create skills
        skills_data = [
            {'name': 'JavaScript', 'category': 'Frontend', 'description': 'Modern JavaScript programming language for web development'},
            {'name': 'Python', 'category': 'Backend', 'description': 'Versatile programming language for backend development'},
            {'name': 'CSS', 'category': 'Frontend', 'description': 'Styling language for web interfaces'},
            {'name': 'React', 'category': 'Frontend', 'description': 'Popular JavaScript library for building user interfaces'},
            {'name': 'AWS Cloud Practitioner', 'category': 'Cloud', 'description': 'Entry-level AWS cloud certification'},
        ]
        
        created_skills = {}
        for skill_data in skills_data:
            if not Skill.query.filter_by(name=skill_data['name']).first():
                skill = Skill(**skill_data)
                db.session.add(skill)
                created_skills[skill_data['name']] = skill
                print(f"Skill '{skill_data['name']}' created")
        
        db.session.commit()
        
        # Create learning paths
        js_skill = Skill.query.filter_by(name='JavaScript').first()
        if js_skill and not LearningPath.query.filter_by(skill_id=js_skill.id).first():
            js_path = LearningPath(
                skill_id=js_skill.id,
                name='JavaScript Fundamentals',
                description='Complete JavaScript learning path from basics to advanced concepts',
                proficiency_level='Beginner',
                estimated_hours=60
            )
            db.session.add(js_path)
            db.session.commit()
            
            # Add steps for JavaScript path
            js_steps = [
                {'title': 'JavaScript Basics Course', 'step_type': 'Course', 'order_number': 1, 
                 'description': 'Learn JavaScript syntax, variables, and basic concepts', 'estimated_hours': 15},
                {'title': 'Functions and Scope Quiz', 'step_type': 'Quiz', 'order_number': 2, 
                 'description': 'Test your knowledge of JavaScript functions and scope', 'estimated_hours': 1},
                {'title': 'DOM Manipulation Exercise', 'step_type': 'Exercise', 'order_number': 3, 
                 'description': 'Practice manipulating HTML elements with JavaScript', 'estimated_hours': 8},
                {'title': 'Async JavaScript Course', 'step_type': 'Course', 'order_number': 4, 
                 'description': 'Master promises, async/await, and event handling', 'estimated_hours': 20},
            ]
            
            for step_data in js_steps:
                step = PathStep(path_id=js_path.id, **step_data)
                db.session.add(step)
            
            print("JavaScript learning path created")
        
        # Create sample courses
        courses_data = [
            {
                'title': 'Complete JavaScript Course 2024',
                'provider': 'Coursera',
                'skill_id': js_skill.id if js_skill else None,
                'estimated_hours': 40,
                'difficulty_level': 'Beginner',
                'description': 'Comprehensive JavaScript course covering all fundamentals',
                'url': 'https://www.coursera.org/learn/javascript'
            }
        ]
        
        for course_data in courses_data:
            if course_data['skill_id'] and not Course.query.filter_by(title=course_data['title']).first():
                course = Course(**course_data)
                db.session.add(course)
                print(f"Course '{course_data['title']}' created")
        
        db.session.commit()
        print("\nSample data creation completed!")
        print("\nTest users:")
        print("- Admin: admin@company.com / admin123")
        print("- Employee: john.doe@company.com / password123")

if __name__ == '__main__':
    create_sample_data()