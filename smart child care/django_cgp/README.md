# Child Growth Planner - Django Version

A comprehensive Django web application for tracking child growth, developmental milestones, and providing educational resources for parents.

## Features

- **User Authentication**: Registration, login, and role-based access (Admin/User)
- **Child Profiles**: Add and manage multiple children per user
- **Growth Tracking**: Monitor height and weight with WHO standard comparisons
- **Developmental Milestones**: Track milestones across different age groups
- **Educational Resources**: Curated resources for child development
- **Admin Dashboard**: Manage users and resources
- **Responsive Design**: Mobile-friendly interface

## Technology Stack

- **Backend**: Django 4.2+
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap
- **Authentication**: Django's built-in auth system

## Installation

### Prerequisites

- Python 3.8+
- MySQL 5.7+ or 8.0+
- pip package manager

### Setup Instructions

1. **Clone the repository**
   ```bash
   cd django_cgp
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup**
   
   Create a MySQL database:
   ```sql
   CREATE DATABASE child_tracker CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
   
   Update database settings in `django_cgp/settings.py`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'child_tracker',
           'USER': 'your_mysql_username',
           'PASSWORD': 'your_mysql_password',
           'HOST': 'localhost',
           'PORT': '3306',
       }
   }
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create a superuser (admin)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Main application: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## Project Structure

```
django_cgp/
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── README.md                # This file
├── django_cgp/              # Project configuration
│   ├── __init__.py
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py              # WSGI configuration
│   └── asgi.py              # ASGI configuration
├── growth_tracker/           # Main Django app
│   ├── __init__.py
│   ├── admin.py             # Admin interface configuration
│   ├── apps.py              # App configuration
│   ├── models.py            # Database models
│   ├── views.py             # View functions
│   ├── urls.py              # App URL configuration
│   ├── forms.py             # Django forms
│   ├── utils.py             # Utility functions
│   └── migrations/          # Database migrations
├── templates/               # HTML templates
│   ├── base.html            # Base template
│   ├── home.html            # Home page
│   ├── login.html           # Login page
│   ├── register.html        # Registration page
│   ├── dashboard.html       # User dashboard
│   └── ...                  # Other templates
└── static/                  # Static files
    ├── css/
    │   └── style.css        # Main stylesheet
    └── js/
        └── script.js        # JavaScript utilities
```

## Usage

### For Regular Users

1. **Register**: Create an account with your email and password
2. **Add Children**: Add your children's profiles with basic information
3. **Track Growth**: Record height and weight measurements
4. **Monitor Milestones**: Track developmental milestones by age group
5. **Access Resources**: Browse educational resources

### For Administrators

1. **Admin Dashboard**: Access via `/admin-dashboard/`
2. **Manage Users**: View, edit, and delete user accounts
3. **Manage Resources**: Add, edit, and delete educational resources
4. **Admin Panel**: Full Django admin access at `/admin/`

## Key Features Explained

### Growth Tracking
- Records height and weight measurements
- Compares with WHO standards
- Visual charts showing growth trends
- Automatic age calculations

### Developmental Milestones
- Age-based milestone tracking (0-5 years)
- Default milestone questions for each age group
- Progress tracking with completion percentages
- Delay alerts for missed milestones

### User Management
- Role-based access control (Admin/User)
- Secure authentication system
- User profile management
- Session management

## Database Schema

The application uses the following main models:

- **User**: Django's built-in User model (extended for authentication)
- **Child**: Child profiles linked to users
- **GrowthRecord**: Height/weight measurements
- **MilestoneQuestion**: Developmental milestone questions
- **MilestoneRecord**: Child's milestone achievements
- **EducationalResource**: Educational content and links

## Development

### Running Tests
```bash
python manage.py test
```

### Creating New Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Django Shell
```bash
python manage.py shell
```

## Deployment

For production deployment:

1. Set `DEBUG = False` in settings.py
2. Configure proper database settings
3. Set up static file serving
4. Configure security settings
5. Set up proper logging
6. Use a production WSGI server (Gunicorn, uWSGI)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please create an issue in the repository.

## Security Notes

- Always keep Django updated to the latest version
- Use strong passwords for admin accounts
- Configure proper database permissions
- Enable HTTPS in production
- Set appropriate CORS settings if needed
