
# SUKLI
### Know Where Your Money Went

SUKLI is a web-based personal expense awareness
application designed to help users become more
aware of their everyday spending habits.

## Project Information

- Developer: Clark Khent A. Suson
- Course: CSIT327 - Information Management 2
- Section: G8
- Instructor: Frederick L. Revilleza Jr.

## Technology Stack

- Python
- Django
- PostgreSQL (Supabase)
- HTML
- CSS
- Git and GitHub

## Implemented Features

- Account registration
- Username and email validation
- Password validation and confirmation
- Secure password hashing
- Login and logout
- Session management
- Role-based access control
- User dashboard
- Admin dashboard
- Profile viewing and editing
- Responsive user interface

## User Roles

### User
- Access personal dashboard
- View and update personal profile

### Admin
- Access administrative dashboard
- Manage user accounts
- View and update personal profile

## Installation

1. Clone the repository.
2. Create a Python virtual environment.
3. Activate the virtual environment.
4. Install the required dependencies:

   pip install -r requirements.txt

5. Configure the .env file with the required
   SECRET_KEY, DEBUG, DB_NAME, DB_USER,
   DB_PASSWORD, DB_HOST, and DB_PORT values.

6. Run the database migrations:

   python manage.py migrate

7. Start the development server:

   python manage.py runserver

8. Open http://127.0.0.1:8000/login/

## Security

Database credentials and secret keys are stored
in environment variables and excluded from Git.
Passwords are hashed using Django authentication.

## Project Status

Phase 1: Account Feature implemented.
Expense management will be developed in a
future phase.
