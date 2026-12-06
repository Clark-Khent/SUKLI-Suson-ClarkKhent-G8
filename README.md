# SUKLI

**Know Where Your Money Went**

SUKLI is a Django-based personal expense awareness application that helps users record everyday purchases and understand where their money goes. It provides account registration, role-based dashboards, profile management, and expense recording and management.

The project was developed incrementally:

- **Project Development 1 (PD1):** Account registration, authentication, role-based dashboards, and user profiles.
- **Project Development 2 (PD2):** Expense Recording and Management (create, read, update, and delete).
- **Project Development 3 (PD3):** Validation, security, error handling, data integrity, and automated regression testing; no new core feature was added.
- **Project Development 4 (PD4):** Production deployment on Render with Supabase PostgreSQL, production security and static-file configuration, homepage routing, and interface enhancements.

**Live application:** https://sukli-suson-clarkkhent-g8.onrender.com/

**GitHub repository:** https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8

## Project Information

| Item | Details |
|---|---|
| System | SUKLI |
| Student | Clark Khent A. Suson |
| Course | CSIT327 — Information Management 2 |
| Section | G8 |
| Instructor | Frederick L. Revilleza Jr. |
| Hosting | Render (Free Web Service) |
| Database | Supabase PostgreSQL |
| Production branch | `main` |

## Technology Stack

- **Backend:** Python, Django
- **Database:** Supabase-hosted PostgreSQL (`psycopg`)
- **Automated test database:** In-memory SQLite, used only when running Django tests
- **Frontend:** HTML, CSS, Django templates
- **Production server:** Gunicorn
- **Static-file serving:** WhiteNoise
- **Configuration:** Environment variables and `python-dotenv`
- **Version control:** Git and GitHub

## Implemented Features

### PD1 — Standard Account Features

- Account registration with server-side validation.
- Login, logout, and session management.
- Separate **USER** and **ADMIN** dashboards with role-based access controls.
- Viewing and updating the signed-in user's profile information.

**Administration note:** SUKLI has a custom ADMIN dashboard. The built-in Django Administration site (`/admin/`) is separate and requires appropriate Django staff permissions. The restricted ADMIN demonstration account is not a Django superuser and is not intended to manage users through Django Administration.

### PD2 — Expense Recording and Management

Authenticated **USER** accounts can:

1. **Create** expenses with a title, category, amount, expense date, and optional notes.
2. **Read** their expense history, record count, and total recorded spending.
3. **Update** their own expense records.
4. **Delete** their own expense records after confirmation.

Each expense is linked to its creator through a `ForeignKey` relationship. USER accounts can access only their own expense records; ADMIN accounts are blocked from the USER-only expense workspace.

### Expense Validation and Business Rules

- Expense titles are required and limited to **120 characters**.
- Categories must match the predefined choices.
- Amounts must be at least **PHP 0.01** and are stored with two decimal places.
- Expense dates cannot be in the future.
- Notes are optional and limited to **500 characters**.
- Ownership is assigned server-side and enforced when viewing or modifying a record.
- Invalid submissions do not create or update an expense.
- Deletion requires confirmation and occurs only on a POST request.

Available expense categories:

- Food & Drinks
- Transportation
- School & Education
- Shopping
- Bills & Utilities
- Health
- Other

## PD3 — Hardening and Testing

PD3 improved the reliability and security of the features built in PD1 and PD2.

### Outstanding PD2 Issue: ISS-01

During PD2, Django sometimes encountered an `ObjectInUse` error when removing a PostgreSQL test database through the Supabase connection pooler.

**Mitigation:** Django's automated test command uses an isolated in-memory SQLite database. Normal application operations continue to use Supabase PostgreSQL. Tests can therefore create and destroy their temporary database without the previous `--keepdb` workaround.

**Limitation:** This approach does not fix the underlying Supabase pooler behavior and does not substitute for PostgreSQL-specific integration testing.

### Validation and Error Handling

- Server-side form and model validation.
- Rejection of blank titles, invalid categories, nonpositive amounts, and future expense dates.
- Custom `404.html` and `500.html` templates.
- Safe 404 responses for nonexistent or inaccessible expense IDs.
- Appropriate HTTP-method restrictions and 405 responses.
- Success messages for successful expense operations.

### Security and Data Integrity

- Authentication required for all core expense views.
- Role checks performed in views, not only by hiding navigation elements.
- Cross-user record access prevented through ownership filtering.
- CSRF protection on POST forms.
- Data modifications performed using POST, not GET.
- Django ORM used for database queries.
- Secrets maintained outside version control.
- `DEBUG` controlled by an environment variable.
- Model field validators, predefined choices, and a positive-amount database constraint.
- `CASCADE` deletion for the expense owner's foreign-key relationship.
- Successful writes redirect to the expense list (Post/Redirect/Get).

Expense creation, editing, and deletion operate on one expense record per action, so the current workflows do not need additional multi-record `transaction.atomic()` blocks. The expense list accesses expense fields directly, so related-object prefetching is not currently required.

### Automated Regression Tests

The test suite was expanded from **9 tests in PD2** to **24 tests in PD3**. It covers:

- Valid and invalid expense creation and updating.
- Expense ownership and cross-user access restrictions.
- Login requirements and ADMIN role restrictions.
- Confirmation and POST-only deletion.
- Invalid IDs, unsupported HTTP methods, and CSRF protection.
- Custom 404 and 500 error handling.
- Registration, login/logout, role-based dashboards, and profile management.

**Locally verified result:** 24 tests passed, 0 failures, and Django system checks reported 0 issues.

Test file: `expenses/tests.py`.

## PD4 — Production Deployment

### Live Website

https://sukli-suson-clarkkhent-g8.onrender.com/

### Deployment Configuration

| Setting | Configuration |
|---|---|
| Hosting platform | Render, Free Web Service |
| Source branch | `main` |
| Hosted database | Supabase PostgreSQL (Session Pooler) |
| Production web server | Gunicorn |
| Static files | WhiteNoise with Django `collectstatic` |
| HTTPS | Render-hosted HTTPS URL |
| Production `DEBUG` | `False` |
| Secret key and database credentials | Render environment variables; not committed to GitHub |
| Hosts and CSRF origins | Configured for the Render deployment domain |

### Render Commands

**Build command:**

```bash
bash build.sh
```

**Start command:**

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

The repository includes `build.sh` and `.python-version`. The build script installs dependencies, collects static assets, and applies migrations to the configured hosted database. The application uses Gunicorn rather than Django's development server in production.

### Deployment Steps Performed

1. Configured production security settings and environment variables in Django.
2. Added Gunicorn and WhiteNoise to `requirements.txt`.
3. Added `build.sh` and `.python-version` for the Render environment.
4. Connected the GitHub repository to Render and selected the `main` branch.
5. Selected the Python runtime and free web-service plan.
6. Set `SECRET_KEY`, `DEBUG=False`, and Supabase database credentials in Render's Environment settings.
7. Configured the hosted PostgreSQL connection using Supabase's Session Pooler.
8. Ran dependency installation, static-file collection, and database migrations through the Render build process.
9. Started SUKLI using Gunicorn and accessed it through HTTPS.
10. Added a redirect from `/` to `/login/` and deployed the change through pull requests.
11. Deployed UI hover and animation enhancements.
12. Verified the deployed role-based dashboards, USER expense CRUD, profile persistence, role restrictions, and custom 404 page.

**Hosting note:** Render's free instance can spin down during inactivity, resulting in a slower first request. The deployed service should be kept available until final grades are released.

### Demonstration Accounts

The following accounts are intended only for academic evaluation and contain no real personal or financial data.

| Role | Username | Test Password |
|---|---|---|
| ADMIN | `sukli_demo_admin` | `4pGEygh5cCTL24i` |
| USER | `sukli_demo_user` | `vPUBALzWA6YhTa9` |

**Security:** These are disposable test passwords, not production secrets. The demo ADMIN account has restricted permissions and does not have Django superuser access. Because this repository is public, anyone can see and use these credentials. Reset or disable the test accounts after evaluation, and never place a personal administrator password, `.env`, database password, or `SECRET_KEY` in this repository.

### Live Verification

The deployed system was manually checked on December 6, 2026:

- The homepage redirects to the login page.
- Registration and login/logout are available.
- Dedicated USER and ADMIN demo accounts can access their respective dashboards.
- USER expense creation, viewing, updating, and deletion work with the hosted database.
- An ADMIN account is blocked from USER-only expense pages.
- Profile updates persist after saving and refreshing.
- Invalid URLs display the custom SUKLI 404 page.
- Updated CSS and hover effects load on the live site.

These manual checks complement the 24 automated Django tests; the automated tests use SQLite rather than the hosted PostgreSQL database.

## Project Structure

```text
SUKLI-Suson-ClarkKhent-G8/
├── accounts/                    # Authentication, roles, profiles, templates and CSS
├── expenses/                    # Expense CRUD, validation, templates and tests
├── config/                      # Django settings, routing and WSGI configuration
├── templates/                   # Custom 404 and 500 pages
├── docs/
│   ├── SUKLI-Suson-ClarkKhent-G8-PD2.pdf
│   ├── SUKLI-Suson-ClarkKhent-G8-PD3.pdf
│   └── SUKLI-Suson-ClarkKhent-G8-SRS.pdf
├── .gitattributes
├── .gitignore
├── .python-version
├── build.sh
├── manage.py
├── requirements.txt
└── README.md
```

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8.git
cd SUKLI-Suson-ClarkKhent-G8
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv venv
```

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, use a temporary process-scoped policy change in that terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**Linux / GitHub Codespaces:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root. Example values (not real credentials):

```dotenv
SECRET_KEY=replace-with-a-generated-secret
DEBUG=True
DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=your-database-host
DB_PORT=5432
```

For local application operation, use your actual Supabase PostgreSQL connection settings. The `.env` file is excluded from version control and must not be committed.

For production, use `DEBUG=False` and configure the deployment hostname and CSRF origins. Store all secrets in the hosting platform's environment-variable settings.

### 5. Apply Migrations

With the hosted PostgreSQL connection configured:

```bash
python manage.py check
python manage.py migrate
```

### 6. Run the Local Development Server

```bash
python manage.py runserver
```

Local URLs:

- Homepage: http://127.0.0.1:8000/ (redirects to login)
- Login: http://127.0.0.1:8000/login/
- Registration: http://127.0.0.1:8000/register/
- USER dashboard: http://127.0.0.1:8000/user-dashboard/
- ADMIN dashboard: http://127.0.0.1:8000/admin-dashboard/
- Expense Tracking: http://127.0.0.1:8000/expenses/
- Profile: http://127.0.0.1:8000/profile/

## Automated Testing

The test command uses an isolated **in-memory SQLite database**. Supabase credentials are not needed for the test database, but a valid `SECRET_KEY` must be configured.

**System check:**

```bash
python manage.py check
```

**All tests:**

```bash
python manage.py test
```

**Expense and standard-feature regression tests:**

```bash
python manage.py test expenses
```

Expected result for the current test suite:

```text
Found 24 test(s).
...
Ran 24 tests

OK
```

**Limitation:** SQLite regression testing checks application behavior but does not by itself establish PostgreSQL-specific database compatibility. Hosted PostgreSQL functionality was also checked manually on the deployed application.

## GitHub Development Workflow

SUKLI uses `main` as the stable release branch and `develop` as the integration branch. Changes are made in separate work branches, merged into `develop` through pull requests, and released to `main` through another pull request. Merged branches are retained for academic assessment.

### PD2 Pull Requests

- [PR #1 — Expense CRUD](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/1)
- [PR #2 — Expense Dashboard Integration](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/2)
- [PR #4 — PD2 Documentation](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/4)
- [PR #3 — PD2 Release into main](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/3)

### PD3 Pull Requests

- [PR #5 — Test Database Isolation](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/5)
- [PR #6 — Validation, Security, and Error Pages](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/6)
- [PR #7 — Automated Regression Testing](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/7)
- [PR #8 — PD3 Documentation](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/8)
- [PR #9 — PD3 Release into main](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/9)

### PD4 Pull Requests

- [PR #10 — Render Production Configuration](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/10)
- [PR #11 — Production Configuration Release](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/11)
- [PR #12 — Homepage Redirect Fix](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/12)
- [PR #13 — Homepage Redirect Release](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/13)
- [PR #14 — UI Hover Effects and Animations](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/14)
- [PR #15 — UI Enhancements Release](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/15)

## Security and Project Scope

- The `.env` file is ignored by Git.
- Real database credentials and Django secrets are not stored in the repository.
- Passwords are handled by Django's authentication framework.
- Expense CRUD is restricted to authenticated USER accounts and enforced by ownership checks.
- CSRF protections and HTTP-method restrictions are applied to data-changing actions.
- Custom error pages are provided for missing pages and server errors.
- Gunicorn serves the deployed application; `runserver` is for local development only.
- Budget goals, advanced spending analytics, and other unimplemented features are outside the current system scope and may be considered future enhancements.

## Project Reports and Final SRS

- PD2 Report: `docs/SUKLI-Suson-ClarkKhent-G8-PD2.pdf`
- PD3 Hardening Report: `docs/SUKLI-Suson-ClarkKhent-G8-PD3.pdf`
- **Final SRS:** `docs/SUKLI-Suson-ClarkKhent-G8-SRS.pdf`

The Final SRS documents the implemented and deployed system, its requirements, business rules, security controls, verification, and deployment environment.
