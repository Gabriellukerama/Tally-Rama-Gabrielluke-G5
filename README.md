# Tally

Tally is an offline-friendly sales register built with Django and PostgreSQL (Supabase). It helps cashiers, small-store owners and independent sellers manage products, record customer purchases, and calculate totals and change accurately.

## Core Feature (Project Development 2): Product and Category Management

The catalog is the foundation of the sales workflow, since a purchase can only be rung up from products that have prices, categories and stock.

- **Owner:** creates, views, edits and deletes categories and products (name, category, price, stock quantity).
- **Cashier:** views the product catalog and filters it by category; cannot add, edit or delete.
- **Validation:** required names, price of at least 0.01, non-negative stock, valid category, unique category names, and a category with products cannot be deleted. Clear success and error messages are shown.
- **Integration with accounts:** only logged-in users can access the catalog, each product records the user who created it (ForeignKey), and access follows the user's role.
- **Persistence:** all records are stored in PostgreSQL on Supabase.

## Standard Features (Project Development 1)

- Account registration with validation and hashed passwords
- Login and logout
- Role-based dashboards (Owner and Cashier)
- User profile with editable details and photo

## Tech Stack

Django (templates), PostgreSQL via Supabase, Python 3, python-dotenv, Pillow.

## Setup

1. Clone the repository and open the folder:
   ```bash
   git clone https://github.com/Gabriellukerama/Tally-Rama-Gabrielluke-G5.git
   cd Tally-Rama-Gabrielluke-G5
   ```
2. Create and activate a virtual environment, then install the packages:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project root (this file is ignored by Git):
   ```
   SECRET_KEY=your-long-random-secret-key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   DB_NAME=postgres
   DB_USER=postgres.your-project-ref
   DB_PASSWORD=your-database-password
   DB_HOST=your-supabase-pooler-host
   DB_PORT=5432
   DB_SSLMODE=require
   ```
   Use the **Session pooler** connection details from Supabase (Connect, then Direct). The direct host only works on networks with IPv6.
4. Apply migrations and create an admin account:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
5. Start the server and open http://127.0.0.1:8000/:
   ```bash
   python manage.py runserver
   ```
6. New sign-ups are Cashiers. To make an Owner, log in to `/admin/`, open the user and set Role to Owner.

## Test Accounts

| Role | Username | Password |
|---|---|---|
| Owner | admin123 | admin123 |
| Cashier | lukerama123 | Gabz09423450324 |

## Branching

`main` holds stable code, `develop` is the integration branch, and each feature is built on a `feature/<name>` branch and merged through a Pull Request.

## Roadmap

Sales register with automatic totals and change calculation, transaction history, sales summary, and offline operation.

## Running Tests

    python manage.py test --keepdb

`--keepdb` reuses the temporary test database and avoids a cleanup error from Supabase's connection pooler.

## Deployment

**Live site:** https://tally-rama-g5.onrender.com

The free hosting plan puts the site to sleep after about 15 minutes without visitors, so the first page load can take up to a minute.

### Test accounts (test passwords only)

| Role | Username | Password |
|---|---|---|
| Owner | your-owner-username | your-test-password |
| Cashier | lukerama123 | your-test-password |

### Deployment steps

1. **Production settings** (branch `deploy/production-settings`): `DEBUG`, `SECRET_KEY`, the database login and the host names are read from environment variables. WhiteNoise serves the static files, gunicorn is the production server, and the HTTPS redirect and secure cookies turn on when the site runs on Render.
2. **Database:** Supabase PostgreSQL, using the **Session pooler** host (it works over IPv4).
3. **Render:** created a **New Web Service** from this repository, branch `main`, region Singapore, free instance.
4. **Build command:** `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate`
5. **Start command:** `gunicorn tallyapp.wsgi:application`
6. **Environment variables on Render:** `SECRET_KEY`, `DEBUG=False`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_SSLMODE` and `PYTHON_VERSION=3.13.5`. The `.onrender.com` domain is added to `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` automatically from `RENDER_EXTERNAL_HOSTNAME`.
7. **Checked the live site:** the login, both dashboards, the custom 404 page, and added sample categories and products as the Owner.