# InvenTrack — Inventory & Order Management System

InvenTrack is a full-stack inventory and order management application for a small retail store. It helps an administrator manage products, monitor stock, record customer orders, maintain suppliers, and receive purchases while keeping inventory movements traceable.

## Live application

- **Frontend:** https://inventrack-frontend-8e64.onrender.com
- **Backend API:** https://inventrack-api-66hb.onrender.com
- **Source code:** https://github.com/himatejachikkala/InvenTrack

The hosted application requires an administrator account. No public demo credentials are provided.

## Features

### Dashboard
- Product, stock, order, and purchase summaries.
- Low-stock alerts based on each product's reorder level.
- Recent order and purchase activity.

### Products
- Create, view, update, and delete products.
- Assign products to categories.
- Store barcode, price, and unit information.
- Automatically create a zero-quantity stock record for each new product.
- Prevent deletion of products that still have stock or movement history.

### Inventory
- View current stock and reorder levels.
- Add or reduce stock with a reason.
- Record every adjustment in stock movement history.
- Reject reductions that exceed available stock.

### Orders
- Maintain customer records.
- Create orders containing one or more products.
- Keep new orders pending until explicitly completed.
- Deduct inventory when an order is completed.
- Record stock deductions as movements.
- Prevent duplicate stock deduction and reject completion when stock is insufficient.

### Suppliers and purchases
- Create and update supplier records.
- Record purchases with multiple product lines and unit costs.
- Keep purchase creation separate from receiving.
- Increase inventory only when a purchase is received.
- Prevent a purchase from being received more than once.

### Authentication
- Token-based login and logout.
- Protected API endpoints.
- The frontend stores the login token in the browser session and sends it with API requests.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite, JavaScript, CSS |
| Backend | Python, Django, Django REST Framework |
| Local database | SQLite |
| Production database | PostgreSQL (Neon) |
| Hosting | Render |
| Version control | Git and GitHub |

## Run locally

### Requirements

- Python 3.12 or later
- Node.js 22.12 or later
- npm

### 1. Clone the repository

```powershell
git clone https://github.com/himatejachikkala/InvenTrack.git
cd InvenTrack
```

### 2. Start the backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000`. SQLite is used automatically when `DATABASE_URL` is not set.

If PowerShell blocks virtual-environment activation, run this in the same PowerShell window and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 3. Start the frontend

Open a second PowerShell window:

```powershell
cd path\to\InvenTrack\frontend
npm ci
```

Create `frontend/.env.local` with:

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Then start Vite:

```powershell
npm run dev
```

Open the local URL printed by Vite (normally `http://localhost:5173`) and sign in using the Django user created with `createsuperuser`.

## API overview

All API routes are under `/api/`. Except for login, endpoints require a valid token:

```http
Authorization: Token <your-token>
```

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login/` | Obtain an authentication token |
| POST | `/api/auth/logout/` | Revoke the current token |
| GET, POST | `/api/categories/` | List and create categories |
| GET, POST | `/api/products/` | List and create products |
| GET, PATCH, DELETE | `/api/products/{id}/` | Retrieve, update, or delete a product |
| GET | `/api/inventory/dashboard/` | Dashboard summary and inventory data |
| GET | `/api/inventory/low-stock/` | Products at or below reorder level |
| GET | `/api/inventory/movements/` | Stock movement history |
| POST | `/api/inventory/adjustments/` | Add or reduce stock |
| GET, POST | `/api/orders/customers/` | List and create customers |
| GET, POST | `/api/orders/orders/` | List and create orders |
| POST | `/api/orders/orders/{id}/complete/` | Complete an order and deduct stock |
| GET, POST | `/api/suppliers/` | List and create suppliers |
| GET, PATCH | `/api/suppliers/{id}/` | Retrieve or update a supplier |
| GET, POST | `/api/purchases/` | List and create purchases |
| POST | `/api/purchases/{id}/receive/` | Receive a purchase and add stock |

## Tests and quality checks

Run backend tests:

```powershell
cd backend
python manage.py test
python manage.py check
```

Run frontend checks:

```powershell
cd frontend
npm ci
npm run lint
npm run build
```

GitHub Actions runs the backend test suite and frontend lint/build checks on pushes and pull requests to `main`.

## Deployment configuration

The production application is hosted on Render and uses Neon PostgreSQL.

### Backend web service

- Root directory: `backend`
- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start command: `gunicorn config.wsgi:application`

Configure these environment variables in Render (values containing secrets must be entered privately):

- `DATABASE_URL` — Neon PostgreSQL connection string
- `DJANGO_SECRET_KEY` — a private, randomly generated Django secret
- `DJANGO_DEBUG` — `False`
- `FRONTEND_URL` — deployed frontend origin
- `DJANGO_ALLOWED_HOSTS` — optional comma-separated allowed hostnames

### Frontend static site

- Root directory: `frontend`
- Build command: `npm ci && npm run build`
- Publish directory: `dist`
- `VITE_API_BASE_URL` — deployed backend origin

Never commit database URLs, passwords, API keys, production tokens, or real secret keys. Keep local environment files out of version control.

## Important business rules

- Creating an order does not deduct stock; completing it does.
- Creating a purchase does not increase stock; receiving it does.
- A failed stock deduction must not partially update inventory.
- Stock movements provide an audit trail for manual adjustments, completed orders, and received purchases.
- A product with non-zero stock or movement history cannot be deleted.

## Project status

This repository contains the application source and automated regression tests. The hosted services use free-tier infrastructure, so the first request after inactivity may take longer while a service wakes up.
