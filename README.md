# Certification Planner

A web application for tracking employee skills, learning paths, and certification progress designed for tech companies.

## 🚀 Features

- **User Management**: Employee registration/login with role-based access (admin/employee)
- **Skill Tracking**: Employees can select and track skills they want to improve
- **Learning Paths**: Structured learning journeys with ordered steps (courses, quizzes, exercises, exams)
- **Progress Tracking**: Visual progress indicators and completion tracking
- **Course Recommendations**: Curated course suggestions for each skill
- **Admin Dashboard**: Management tools for skills, learning paths, and user progress
- **Responsive Design**: Works on desktop and mobile devices

## 🛠 Tech Stack

- **Backend**: Flask (Python 3.8+)
- **Database**: SQLite (development) / PostgreSQL (production)
- **ORM**: SQLAlchemy with Flask-SQLAlchemy
- **Authentication**: Flask-Login
- **Forms**: Flask-WTF
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Icons**: Font Awesome

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## 🔧 Installation & Setup

### 1. Clone the repository
```bash
git clone <repository-url>
cd certification-planner
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file in the project root:
```env
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
DATABASE_URL=sqlite:///certification_planner.db
```

### 5. Initialize the database
```bash
python init_db.py
```

### 6. Run the application
```bash
python run.py
```

The application will be available at `http://localhost:5000`

## 🧪 Testing

The application includes a comprehensive test suite with unit tests, integration tests, and authentication tests.

### Running Tests

```bash
# Run all tests
python run_tests.py

# Run with coverage report
python run_tests.py --coverage

# Run specific test categories
python run_tests.py --unit           # Unit tests only
python run_tests.py --integration    # Integration tests only
python run_tests.py --auth          # Authentication tests only

# Using pytest directly
pytest                              # All tests
pytest -m unit                      # Unit tests
pytest -m integration              # Integration tests
pytest --cov=app                    # With coverage
```

### Test Categories

- **Unit Tests** (`@pytest.mark.unit`): Test individual functions and model methods
- **Integration Tests** (`@pytest.mark.integration`): Test API endpoints and database interactions
- **Authentication Tests** (`@pytest.mark.auth`): Test login, registration, and security features

### Test Coverage

The test suite covers:
- ✅ All SQLAlchemy models and their methods
- ✅ All API endpoints with various scenarios
- ✅ Authentication flow (login, register, logout)
- ✅ Utility functions and progress calculations
- ✅ Error handling and edge cases
- ✅ Security features (password hashing, session management)

### Test Structure

```
tests/
├── conftest.py          # Test configuration and fixtures
├── test_models.py       # Unit tests for SQLAlchemy models
├── test_api.py          # Integration tests for API endpoints  
├── test_auth.py         # Authentication system tests
└── test_utils.py        # Utility function tests
```

## 👥 Default Test Users

After running `init_db.py`, you can log in with:

- **Admin User**: `admin@company.com` / `admin123`
- **Employee**: `john.doe@company.com` / `password123`

## 📁 Project Structure

```
certification-planner/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py           # SQLAlchemy models
│   ├── utils.py            # Utility functions
│   ├── auth/               # Authentication blueprint
│   │   ├── __init__.py
│   │   ├── routes.py       # Auth routes (login, register, logout)
│   │   └── forms.py        # WTForms for authentication
│   ├── main/               # Main application blueprint
│   │   ├── __init__.py
│   │   └── routes.py       # Main routes (dashboard, skills, paths)
│   ├── api/                # API endpoints
│   │   ├── __init__.py
│   │   └── routes.py       # REST API routes
│   └── templates/          # Jinja2 templates
│       ├── base.html       # Base template
│       ├── index.html      # Landing page
│       ├── dashboard.html  # User dashboard
│       ├── skills.html     # Skills management
│       ├── learning_paths.html
│       ├── learning_path_detail.html
│       ├── progress.html   # Progress tracking
│       └── auth/
│           ├── login.html
│           └── register.html
├── config.py              # Configuration classes
├── run.py                # Application entry point
├── init_db.py            # Database initialization script
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
└── README.md
```

## 🗄 Database Schema

### Core Models

- **User**: Employee information and authentication
- **Skill**: Available skills (JavaScript, Python, AWS, etc.)
- **UserSkill**: Skills selected by users with proficiency levels
- **LearningPath**: Structured learning journeys for each skill
- **PathStep**: Individual steps in learning paths
- **UserPathProgress**: User progress tracking for each step
- **Course**: Course recommendations and resources

## 🔌 API Endpoints

### Authentication
- `POST /auth/login` - User login
- `POST /auth/register` - User registration
- `GET /auth/logout` - User logout

### Skills API
- `GET /api/skills` - Get all available skills
- `GET /api/user-skills` - Get current user's skills
- `POST /api/user-skills` - Add a skill to user's profile

### Progress API
- `PUT /api/progress/<step_id>` - Update progress for a learning step
- `GET /api/recommendations/<skill_id>` - Get course recommendations

### Main Routes
- `GET /` - Landing page
- `GET /dashboard` - User dashboard
- `GET /skills` - Skills management page
- `GET /learning-paths` - Learning paths overview
- `GET /learning-paths/<id>` - Detailed learning path view
- `GET /progress` - Progress tracking page

## 🎨 Features Overview

### For Employees:
1. **Dashboard**: Overview of skills, progress statistics, and quick actions
2. **Skills Management**: Browse and add skills with proficiency levels
3. **Learning Paths**: Follow structured learning journeys
4. **Progress Tracking**: Mark steps as completed and track overall progress
5. **Course Recommendations**: Get suggested courses for each skill

### For Admins:
1. **User Management**: View all users and their progress
2. **Skills Administration**: Add and manage available skills
3. **Learning Path Management**: Create and edit learning paths
4. **Reporting**: Analytics and progress reports

## 🚀 Deployment

### Production Setup

1. **Database**: Configure PostgreSQL
```env
DATABASE_URL=postgresql://username:password@localhost/certification_planner
```

2. **Security**: Update secret key and other sensitive configurations

3. **WSGI Server**: Use Gunicorn or similar
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

4. **Reverse Proxy**: Configure Nginx or Apache

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "run:app"]
```

## 📊 Sample Data

The `init_db.py` script creates sample data including:

- **Skills**: JavaScript, Python, CSS, React, AWS Cloud Practitioner, Docker, etc.
- **Learning Paths**: Complete paths for JavaScript, Python, and AWS certification
- **Courses**: Sample course recommendations from various providers
- **Users**: Admin and employee test accounts

## 🔧 Development

### Adding New Skills
1. Add skill to database via admin interface or directly in `init_db.py`
2. Create corresponding learning paths with ordered steps
3. Add course recommendations for the skill

### Customizing Learning Paths
1. Edit `init_db.py` to add new learning paths
2. Define steps with proper order numbers
3. Include various step types: Course, Quiz, Exercise, Exam Registration, Exam Completion

### Extending Functionality
- Add new step types in models and templates
- Implement notifications for deadlines and reminders
- Add integration with external learning platforms
- Implement team/department progress tracking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation and code comments

## 🎯 Future Enhancements

- **SSO Integration**: LDAP/Active Directory integration
- **Mobile App**: React Native or Flutter mobile application
- **Advanced Analytics**: Detailed progress analytics and reporting
- **Gamification**: Badges, achievements, and leaderboards
- **Integration APIs**: Connect with Coursera, Pluralsight, AWS Training
- **Team Features**: Team challenges and collaborative learning
- **Calendar Integration**: Deadline tracking and scheduling
- **Notifications**: Email and in-app notifications for reminders