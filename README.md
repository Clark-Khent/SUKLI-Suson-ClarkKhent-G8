
# SUKLI

**Know Where Your Money Went**

SUKLI is a Django-based personal expense awareness application that helps users record everyday purchases and review where their money goes.

Project Development 1 established account management and role-based dashboards. Project Development 2 introduced Expense Recording and Management. Project Development 3 focuses on hardening the existing functionality through stronger security, error handling, database testing, and automated regression tests.

No new application features were introduced in PD3.

## Project Information

- **System:** SUKLI
- **Student:** Clark Khent A. Suson
- **Course:** CSIT327 — Information Management 2
- **Section:** G8
- **Instructor:** Frederick L. Revilleza Jr.
- **Repository:** https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8

## Technology Stack

- Python 3
- Django
- PostgreSQL hosted on Supabase
- SQLite for isolated automated testing
- HTML and CSS (Django templates)
- Git and GitHub

## Implemented Features

### Project Development 1 — Standard Account Features

The system provides:

- Account registration with server-side validation.
- Login, logout, and session management.
- Separate USER and ADMIN dashboards.
- Role-based access restrictions.
- Viewing and updating account profile information.
git add README.md
These standard features are retained and covered by regression tests in PD3.

### Project Development 2 — Expense Recording and Management

The core feature allows authenticated USER accounts to:

1. **Create** an expense with a title, category, amount, date, and optional notes.
2. **Read** their expense history, record count, and total spending.
3. **Update** their existing expense records.
4. **Delete** their expense records after confirmation.

Expense records are stored in PostgreSQL during normal application operation.

Each Expense is linked to its creator through a ForeignKey relationship with the custom User model.

Expense Tracking is available to USER accounts only. ADMIN accounts retain their separate management workspace.

### Validation and Business Rules

The system enforces the following rules:

- Expense titles are required and limited to 120 characters.
- Categories must match predefined choices.
- Amounts must be at least PHP 0.01.
- Amounts are stored with two decimal places.
- Expense dates cannot be in the future.
- Notes are optional and limited to 500 characters.
- Users can access only their own expense records.
- Expense creation and updates require valid submitted data.
- Actual deletion occurs through POST after confirmation.

Available expense categories:

- Food & Drinks
- Transportation
- School & Education
- Shopping
- Bills & Utilities
- Health
- Other

## Project Development 3 — Hardening

PD3 improves the security, reliability, validation, and testing of the existing SUKLI functionality.

The objective is to ensure that invalid input, unauthorized access, and unsupported requests are handled safely.

### 1. PD2 Outstanding Issue Resolution

**ISS-01: Supabase Test Database Cleanup**

During PD2, Django sometimes encountered a connection-in-use error when attempting to remove the PostgreSQL test database through the Supabase connection pooler.

**PD3 mitigation:**

- Configured automated tests to use an isolated in-memory SQLite database.
- Preserved Supabase PostgreSQL for normal application operations.
- Removed the need for the previous `--keepdb` workaround.
- Verified successful test database creation and cleanup.

The automated testing workflow now runs using:

    python manage.py test

**Limitation:** SQLite isolation does not repair the underlying Supabase pooler behavior and does not replace PostgreSQL-specific integration testing.

### 2. Validation and Error Handling

The existing server-side validation remains enforced through Django forms and model validators.

Hardening work includes:

- Validation of submitted expense data.
- Rejection of zero and negative amounts.
- Rejection of future expense dates.
- Rejection of blank titles and invalid categories.
- Handling of nonexistent expense IDs with HTTP 404.
- Custom 404 Page Not Found error page.
- Custom 500 Internal Server Error page.
- HTTP-method restrictions on expense views.
- Success messages after successful create, update, and delete operations.

Custom error-page templates:

- `templates/404.html`
- `templates/500.html`

Django displays these custom error pages when appropriate and when DEBUG is disabled.

### 3. Security and Access Control

Expense Tracking uses Django authentication, role checks, and record ownership restrictions.

Security measures include:

- Login required for every Expense Tracking view.
- USER-role verification inside views.
- ADMIN accounts blocked from the USER expense workspace.
- Users prevented from accessing another user's records.
- Record ownership assigned on the server.
- CSRF protection for POST forms.
- POST-only data modifications.
- GET requests permitted for displaying forms and delete confirmation.
- Unsupported HTTP methods rejected with HTTP 405.
- Django ORM used for database operations.
- Application secrets stored outside version control.
- DEBUG controlled through an environment variable.

### 4. Data Integrity and Database

The Expense model provides:

- A required ForeignKey relationship to the User model.
- CASCADE deletion behavior for the expense owner relationship.
- Required title, category, amount, and date fields.
- Predefined category choices.
- A minimum amount validator.
- A positive-amount database check constraint.
- Decimal amount storage.
- Automatic creation and modification timestamps.
- Optional notes.

Expense creation, updating, and deletion each modify a single expense record.

The current CRUD workflow does not require a multi-record database transaction.

The expense list accesses expense fields directly and does not currently require related-object prefetching.

Successful POST operations redirect to the expense list, following the Post/Redirect/Get pattern.

### 5. Automated Regression Testing

The automated test suite was expanded from 9 tests in PD2 to 24 tests in PD3.

Testing covers:

**Expense Recording and Management**

- Login requirements.
- User-specific expense visibility.
- Valid expense creation.
- Server-side ownership assignment.
- Updating owned expenses.
- Blocking access to other users' records.
- Delete confirmation and POST-only deletion.
- Rejection of zero and negative amounts.
- Rejection of future dates.
- ADMIN role restrictions.
- Rejection of invalid expense IDs.
- Rejection of blank titles.
- Rejection of invalid categories.
- HTTP 405 responses for unsupported methods.
- Blocking unauthorized ADMIN modifications.
- CSRF protection.
- CSRF tokens on expense forms.
- Custom 404 error handling.
- Custom 500 error handling.

**PD1 Standard Features**

- Registration and login page availability.
- Account registration.
- Login and logout.
- Role-based dashboard access.
- Profile access and updating.

**Verified PD3 Test Results**

- Tests executed: 24
- Tests passed: 24
- Failed tests: 0
- Django system check: No issues
- Temporary test database: Created and destroyed successfully

Test file:

`expenses/tests.py`

## Project Structure

```text
SUKLI-Suson-ClarkKhent-G8/
├── accounts/
│   └── Account management and standard features
├── expenses/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   └── templates/
├── config/
│   ├── settings.py
│   └── urls.py
├── templates/
│   ├── 404.html
│   └── 500.html
├── docs/
│   └── SUKLI-Suson-ClarkKhent-G8-PD2.pdf
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

The PD3 Hardening Report will also be placed in `docs/` when completed.

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8.git
cd SUKLI-Suson-ClarkKhent-G8
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux or GitHub Codespaces:**

```bash
source venv/bin/activate
```

If Windows PowerShell blocks activation, the execution policy may be adjusted temporarily for the current terminal session.

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

For normal PostgreSQL application operation, provide:

```dotenv
SECRET_KEY=your-generated-secret-key
DEBUG=True

DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=your-database-host
DB_PORT=your-database-port
```

Use the actual connection information from your Supabase project.

Do not upload or commit the `.env` file.

Set `DEBUG=False` for non-development environments and configure appropriate allowed hosts before deployment.

### 5. Apply Migrations

With the PostgreSQL connection configured:

```bash
python manage.py check
python manage.py migrate
```

### 6. Run the Development Server

```bash
python manage.py runserver
```

The local application can be accessed at:

- Login: http://127.0.0.1:8000/login/
- Registration: http://127.0.0.1:8000/register/
- USER Dashboard: http://127.0.0.1:8000/user-dashboard/
- Expense Tracking: http://127.0.0.1:8000/expenses/

## Testing

### Automated Testing Setup

PD3 uses an isolated SQLite database for automated tests instead of connecting to the normal Supabase PostgreSQL database.

For automated tests, install the project dependencies and configure a local `.env` file with a valid `SECRET_KEY`.

Normal Supabase database credentials are not required for the isolated SQLite test suite.

### Run the System Check

```bash
python manage.py check
```

Expected result:

```text
System check identified no issues (0 silenced).
```

### Run All Automated Tests

```bash
python manage.py test
```

Verified PD3 result:

```text
Found 24 test(s).
...
Ran 24 tests

OK
```

### Run Expense Tests Only

```bash
python manage.py test expenses
```

The test suite includes both Expense Tracking tests and regression tests for PD1 standard features.

### Testing Limitations

SQLite tests verify application-level behavior but do not confirm PostgreSQL-specific behavior.

Normal application functionality continues to use Supabase PostgreSQL.

Database-dependent integration testing against PostgreSQL should be performed separately in a controlled test environment when required.

## Development Workflow

SUKLI follows a branch-and-pull-request workflow.

### Main Branches

- `main` — Stable release branch.
- `develop` — Integration branch.

Development changes are made in separate work branches.

Work branches are merged into `develop` through pull requests.

Completed increments are merged from `develop` into `main`.

### Project Development 2 Pull Requests

- [PR #1 — Expense CRUD](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/1)
- [PR #2 — Expense Dashboard Integration](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/2)
- [PR #4 — PD2 Documentation](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/4)
- [PR #3 — PD2 Release into main](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/3)

### Project Development 3 Pull Requests

**PR #5 — Test Database Isolation**

Branch: `fix/iss-01-test-db-cleanup`

- Implemented isolated SQLite automated testing.
- Addressed the Supabase test database cleanup limitation.

[View PR #5](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/5)

**PR #6 — Validation, Security, and Error Pages**

Branch: `hardening/validation-security`

- Added custom 404 and 500 pages.
- Applied HTTP-method restrictions to Expense Tracking views.
- Preserved access-control protections.

[View PR #6](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/6)

**PR #7 — Automated Regression Testing**

Branch: `test/expense-regression`

- Expanded automated tests from 9 to 24.
- Added security, validation, and error-handling tests.
- Added standard-feature regression tests.

[View PR #7](https://github.com/Clark-Khent/SUKLI-Suson-ClarkKhent-G8/pull/7)

**PD3 Documentation Branch**

`hardening/pd3-documentation`

- README updates.
- PD3 Hardening Report.
- Supporting documentation and evidence.

The final PD3 release will use a pull request from `develop` into `main` after verification is complete.

Merged work branches are retained for assessment.

## Security and Scope

- `.env` is excluded from version control.
- Real passwords and database secrets are not committed.
- Django's authentication system handles account passwords.
- Expense CRUD is restricted to authenticated USER accounts.
- Users can access only their own expense records.
- Forms use CSRF protection.
- Invalid requests receive appropriate HTTP responses.
- DEBUG is controlled through environment configuration.
- The built-in Django development server is not intended for production deployment.

## Project Scope

PD3 focuses on hardening and testing the functionality implemented in PD1 and PD2.

No additional application features are included in this increment.

Future functionality, such as budget goals and advanced spending analytics, remains outside the verified PD3 scope.
