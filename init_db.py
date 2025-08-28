#!/usr/bin/env python3
"""
Database initialization script for Certification Planner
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
        print("* Database tables created")
        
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
            print("* Admin user created")
        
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
            print("✓ Sample employee created")
        
        # Create skills
        skills_data = [
            {'name': 'JavaScript', 'category': 'Frontend', 'description': 'Modern JavaScript programming language for web development'},
            {'name': 'Python', 'category': 'Backend', 'description': 'Versatile programming language for backend development'},
            {'name': 'CSS', 'category': 'Frontend', 'description': 'Styling language for web interfaces'},
            {'name': 'React', 'category': 'Frontend', 'description': 'Popular JavaScript library for building user interfaces'},
            {'name': 'Node.js', 'category': 'Backend', 'description': 'JavaScript runtime for server-side development'},
            {'name': 'AWS Cloud Practitioner', 'category': 'Cloud', 'description': 'Entry-level AWS cloud certification'},
            {'name': 'Docker', 'category': 'DevOps', 'description': 'Containerization platform'},
            {'name': 'OutSystems', 'category': 'Low-Code', 'description': 'Low-code platform for rapid application development'},
            {'name': 'PostgreSQL', 'category': 'Database', 'description': 'Advanced relational database system'},
            {'name': 'Git', 'category': 'DevOps', 'description': 'Version control system'},
        ]
        
        created_skills = {}
        for skill_data in skills_data:
            if not Skill.query.filter_by(name=skill_data['name']).first():
                skill = Skill(**skill_data)
                db.session.add(skill)
                created_skills[skill_data['name']] = skill
                print(f"✓ Skill '{skill_data['name']}' created")
        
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
                {'title': 'Build a Todo Application', 'step_type': 'Exercise', 'order_number': 5, 
                 'description': 'Create a complete todo app using vanilla JavaScript', 'estimated_hours': 16},
            ]
            
            for step_data in js_steps:
                step = PathStep(path_id=js_path.id, **step_data)
                db.session.add(step)
            
            print("✓ JavaScript learning path created")
        
        # Create Python learning path
        python_skill = Skill.query.filter_by(name='Python').first()
        if python_skill and not LearningPath.query.filter_by(skill_id=python_skill.id).first():
            python_path = LearningPath(
                skill_id=python_skill.id,
                name='Python for Backend Development',
                description='Learn Python programming for web backend development',
                proficiency_level='Beginner',
                estimated_hours=80
            )
            db.session.add(python_path)
            db.session.commit()
            
            python_steps = [
                {'title': 'Python Syntax and Basics', 'step_type': 'Course', 'order_number': 1, 
                 'description': 'Learn Python syntax, data types, and control structures', 'estimated_hours': 20},
                {'title': 'Python Fundamentals Quiz', 'step_type': 'Quiz', 'order_number': 2, 
                 'description': 'Test your understanding of Python basics', 'estimated_hours': 1},
                {'title': 'Object-Oriented Programming', 'step_type': 'Course', 'order_number': 3, 
                 'description': 'Master classes, objects, and inheritance in Python', 'estimated_hours': 15},
                {'title': 'Flask Web Framework', 'step_type': 'Course', 'order_number': 4, 
                 'description': 'Build web applications with Flask', 'estimated_hours': 25},
                {'title': 'Build a REST API', 'step_type': 'Exercise', 'order_number': 5, 
                 'description': 'Create a complete REST API using Flask', 'estimated_hours': 20},
            ]
            
            for step_data in python_steps:
                step = PathStep(path_id=python_path.id, **step_data)
                db.session.add(step)
            
            print("✓ Python learning path created")
        
        # Create AWS learning path
        aws_skill = Skill.query.filter_by(name='AWS Cloud Practitioner').first()
        if aws_skill and not LearningPath.query.filter_by(skill_id=aws_skill.id).first():
            aws_path = LearningPath(
                skill_id=aws_skill.id,
                name='AWS Cloud Practitioner Certification',
                description='Prepare for the AWS Cloud Practitioner certification exam',
                proficiency_level='Beginner',
                estimated_hours=40
            )
            db.session.add(aws_path)
            db.session.commit()
            
            aws_steps = [
                {'title': 'AWS Cloud Concepts', 'step_type': 'Course', 'order_number': 1, 
                 'description': 'Understanding cloud computing and AWS basics', 'estimated_hours': 10},
                {'title': 'AWS Core Services', 'step_type': 'Course', 'order_number': 2, 
                 'description': 'Learn about EC2, S3, RDS, and other core services', 'estimated_hours': 15},
                {'title': 'AWS Pricing and Billing', 'step_type': 'Course', 'order_number': 3, 
                 'description': 'Understand AWS pricing models and cost optimization', 'estimated_hours': 5},
                {'title': 'Practice Exam', 'step_type': 'Quiz', 'order_number': 4, 
                 'description': 'Take practice exams to test your knowledge', 'estimated_hours': 3},
                {'title': 'Schedule Certification Exam', 'step_type': 'Exam Registration', 'order_number': 5, 
                 'description': 'Register for the official AWS Cloud Practitioner exam', 'estimated_hours': 1},
                {'title': 'Take Certification Exam', 'step_type': 'Exam Completion', 'order_number': 6, 
                 'description': 'Complete the AWS Cloud Practitioner certification exam', 'estimated_hours': 2},
            ]
            
            for step_data in aws_steps:
                step = PathStep(path_id=aws_path.id, **step_data)
                db.session.add(step)
            
            print("✓ AWS learning path created")
        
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
            },
            {
                'title': 'Python for Everybody Specialization',
                'provider': 'Coursera',
                'skill_id': python_skill.id if python_skill else None,
                'estimated_hours': 60,
                'difficulty_level': 'Beginner',
                'description': 'Learn Python programming from scratch',
                'url': 'https://www.coursera.org/specializations/python'
            },
            {
                'title': 'AWS Cloud Practitioner Essentials',
                'provider': 'AWS',
                'skill_id': aws_skill.id if aws_skill else None,
                'estimated_hours': 20,
                'difficulty_level': 'Beginner',
                'description': 'Official AWS training for Cloud Practitioner certification',
                'url': 'https://aws.amazon.com/training/digital/aws-cloud-practitioner-essentials/'
            },
        ]
        
        for course_data in courses_data:
            if course_data['skill_id'] and not Course.query.filter_by(title=course_data['title']).first():
                course = Course(**course_data)
                db.session.add(course)
                print(f"✓ Course '{course_data['title']}' created")
        
        db.session.commit()
        print("\n🎉 Sample data creation completed!")
        print("\nTest users:")
        print("- Admin: admin@company.com / admin123")
        print("- Employee: john.doe@company.com / password123")

if __name__ == '__main__':
    create_sample_data()