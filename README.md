# InvenTrack

A full-stack inventory and order management application for small retail stores. InvenTrack brings product cataloguing, stock tracking, customer orders, suppliers, and purchase receiving into one dashboard.

## Live application

- Frontend: https://inventrack-frontend-8e64.onrender.com
- Backend API: https://inventrack-api-66hb.onrender.com

The hosted services use Render. The production database is PostgreSQL hosted on Neon. Render's free web-service plan may spin down after inactivity, so the first request after a quiet period can take longer.

## Features

- Dashboard with product, stock, order, purchase, and low-stock summaries.
- Product and category management.
- Automatic stock-record creation when a product is added.
- Stock-in and stock-out adjustments with movement history.
- Low-stock alerts based on each product's reorder level.
- Customer and order management.
- Order completion deducts inventory in a database transaction.
- Duplicate order completion does not deduct stock twice.
- Supplier directory and editing.
- Purchase creation and purchase history.
- Receiving a purchase increases inventory and records stock movements.
- Duplicate purchase receiving is rejected.
- Token-based login and logout; API endpoints require authentication by default.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite 8, JavaScript, CSS |
| Backend | Python, Django 6, Django REST Framework |
| Local development database | SQLite |
| Production database | PostgreSQL (Neon) |
| Hosting | Render |
| Static file serving | WhiteNoise |

## Architecture

The React application communicates with the Django REST API over HTTP. Django REST Framework handles authentication, validation, and API responses. Business operations that change inventory are performed inside database transactions and create stock movement records.

```text
React + Vite frontend
        |
        | HTTP / JSON + token authentication
        v
Django REST Framework API
        |
        +-- Accounts
        +-- Products and Categories
        +-- Inventory and Stock Movements
        +-- Customers and Orders
        +-- Suppliers and Purchases
        |
        v
SQLite (local) / PostgreSQL (production)
```

## Run locally

### Prerequisites

- Python compatible with the pinned Django release.
- Node.js compatible with Vite 8.
- npm.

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

The API runs at `http://127.0.0.1:8000`.

If PowerShell blocks virtual-environment activation, run this in the same terminal session and retry activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

The backend uses SQLite automatically when `DATABASE_URL` is not set.

### 3. Start the frontend

Open a second terminal:

```powershell
cd frontend
npm install
```

Create `frontend/.env.local` with the local API base URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Then start Vite:

```powershell
npm run dev
```

Open the local URL printed by Vite (normally `http://localhost:5173`).

## Environment variables

Configure secrets in the hosting provider's environment settings. Do not commit secret values to Git.

### Backend

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Secret key used by Django. Required when debug mode is disabled. |
| `DJANGO_DEBUG` | Set to `False` in production. |
| `DATABASE_URL` | PostgreSQL connection URL in production; omit locally to use SQLite. |
| `FRONTEND_URL` | Allowed frontend origin for CORS. |
| `DJANGO_ALLOWED_HOSTS` | Optional comma-separated additional allowed hostnames. |

### Frontend

| Variable | Purpose |
|---|---|
| `VITE_API_BASE_URL` | Backend origin, without the trailing `/api`. |

## API overview

All API routes are under `/api/`. Authentication is required unless the endpoint is the login route.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login/` | Obtain an authentication token |
| POST | `/api/auth/logout/` | Revoke the current token |
| GET, POST | `/api/categories/` | List or create categories |
| GET, POST | `/api/products/` | List or create products |
| GET, PATCH, DELETE | `/api/products/{id}/` | Retrieve, update, or delete a product |
| GET | `/api/inventory/dashboard/` | Dashboard summary |
| GET | `/api/inventory/low-stock/` | Low-stock products |
| GET | `/api/inventory/movements/` | Stock movement history |
| POST | `/api/inventory/adjustments/` | Add or reduce stock |
| GET, POST | `/api/orders/customers/` | List or create customers |
| GET, POST | `/api/orders/orders/` | List or create orders |
| POST | `/api/orders/orders/{id}/complete/` | Complete an order and deduct stock |
| GET, POST | `/api/suppliers/` | List or create suppliers |
| PATCH | `/api/suppliers/{id}/` | Update a supplier |
| GET, POST | `/api/purchases/` | List or create purchases |
| POST | `/api/purchases/{id}/receive/` | Receive a purchase and increase stock |

For protected endpoints, send the token in the request header:

```http
Authorization: Token YOUR_TOKEN
```

## Automated tests

The backend test suite covers authentication, product creation and deletion rules, stock adjustments, low-stock reporting, order completion, and purchase receiving.

Run all backend tests from the `backend` directory:

```powershell
python manage.py test
```

## Production deployment

The current deployment uses:

- Render web service for the Django API.
- Neon PostgreSQL for production data.
- Render static site for the React frontend.

Set the backend and frontend environment variables in Render. Keep database credentials, Django secret keys, and administrator passwords private. Never place production credentials in this README or source control.

## Repository structure

```text
InvenTrack/
|-- backend/
|   |-- accounts/
|   |-- config/
|   |-- inventory/
|   |-- orders/
|   |-- products/
|   |-- purchases/
|   |-- manage.py
|   |-- requirements.txt
|-- frontend/
|   |-- public/
|   |-- src/
|   |-- index.html
|   |-- package.json
|   |-- package-lock.json
|-- README.md
```

## License

No license has been specified yet. Contact the repository owner before reusing or distributing this project.
