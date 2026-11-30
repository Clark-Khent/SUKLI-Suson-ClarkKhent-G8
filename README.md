# SUKLI

**Know Where Your Money Went**

SUKLI is a Django-based personal expense awareness application that helps users record everyday purchases and review where their money goes. Project Development 1 established user accounts and role-specific dashboards. Project Development 2 adds a working expense recording and management feature.

## Project Information

- **System:** SUKLI
- **Student:** Clark Khent A. Suson
- **Course:** CSIT327 — Information Management 2
- **Section:** G8
- **Instructor:** Frederick L. Revilleza Jr.
- **Repository:** https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8

## Technology Stack

- Python and Django
- PostgreSQL hosted on Supabase
- HTML and CSS (Django templates)
- Git and GitHub

## Implemented Features

### Project Development 1 — Standard Account Features

- Account registration with form and password validation
- Login, logout, and session management
- USER and ADMIN dashboards with role-based access
- View and update account profile information

### Project Development 2 — Core Feature: Expense Recording and Management

A signed-in USER can:

1. **Create** an expense with a title, category, amount, date, and optional notes.
2. **Read** their expense history, record count, and total recorded spending.
3. **Update** an existing expense.
4. **Delete** an expense after confirmation.

Expense data is stored in the PostgreSQL database. Every `Expense` is linked to its creator using a `ForeignKey` to the custom User model. The expense views filter by the currently authenticated user so users cannot view or modify each other's records. Expense tracking is restricted to `USER` accounts; `ADMIN` accounts retain their account-management workspace.

### Validation and Business Rules

- Title is required (up to 120 characters).
- Category must be one of the predefined choices: Food & Drinks, Transportation, School & Education, Shopping, Bills & Utilities, Health, or Other.
- Amount must be at least PHP 0.01 and is stored with two decimal places.
- Expense date cannot be in the future.
- Notes are optional (up to 500 characters).
- Deletion requires confirmation through the UI.
- Login and record-ownership checks are enforced in the Django views.

## Project Structure

```text
SUKLI/
├── accounts/            # Registration, authentication, profiles, dashboards
├── expenses/            # Expense model, form, CRUD views, templates, tests
├── config/              # Django project settings and routes
├── docs/                # PD2 implementation/completion report
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Local Setup

1. Clone this repository and enter the project directory:

   ```powershell
   git clone https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8.git
   cd SUKLI-Suson-ClarkKhent-G8
   ```

2. Create a virtual environment and activate it:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell prevents activation, you can temporarily allow scripts for the **current PowerShell process only** with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then retry activation.

3. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root and supply your **own** secrets and Supabase PostgreSQL connection parameters:

   ```dotenv
   SECRET_KEY=your-django-secret-key
   DEBUG=True
   DB_NAME=postgres
   DB_USER=your-supabase-pooler-user
   DB_PASSWORD=your-database-password
   DB_HOST=your-supabase-pooler-host
   DB_PORT=5432
   ```

   Obtain the actual database host, username, and password from your Supabase project connection settings. Do not commit `.env` or share real secrets.

5. Apply migrations and run the development server:

   ```powershell
   python manage.py check
   python manage.py migrate
   python manage.py runserver
   ```

6. Visit the application:

   - Login: http://127.0.0.1:8000/login/
   - Registration: http://127.0.0.1:8000/register/
   - User dashboard: http://127.0.0.1:8000/user-dashboard/
   - My expenses (login required): http://127.0.0.1:8000/expenses/

## Testing

Run Django's system check and automated expense tests:

```powershell
python manage.py check
python manage.py test expenses --keepdb
```

The expense test suite has 9 automated tests; all 9 passed in the documented PD2 test run. `--keepdb` reuses and preserves the separate test database, avoiding the connection-in-use error encountered when Django attempted to drop it through the Supabase pooler. Remove unused test databases only after confirming no active sessions and that the production database is unaffected.

Also manually verify registration, login/logout, roles, profile editing, expense CRUD, validation messages, and user ownership restrictions before release.

## Development Workflow

The project follows the required branch-and-pull-request flow:

- `main` — stable release branch; no direct development commits
- `develop` — integration branch
- `feature/expense-crud` — expense model, migration, forms, views, templates, and tests ([PR #1](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/1))
- `feature/expense-dashboard` — expense navigation on the USER dashboard ([PR #2](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/2))
- `feature/pd2-documentation` — README and PD2 report
- Final release pull request: [`develop` into `main` — PR #3](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/3) (merge only after release checks)

Keep merged feature branches for assessment.

## Security and Scope

- `.env` and `venv/` must remain excluded from Git.
- Passwords use Django's authentication and password-hashing system.
- Expense CRUD is limited to signed-in `USER` accounts and their own records.
- The built-in Django development server is **not** intended for production deployment.
- This increment covers expense recording and management. Budget goals, advanced analytics, and other optional functionality are future work, not part of the verified PD2 vertical slice.
