# InvenTrack - Inventory and Order Management System



A full-stack web application for managing products, inventory, customer orders, suppliers, and purchases.



## Features



\- Dashboard and inventory summaries

\- Product CRUD operations

\- Inventory monitoring

\- Stock adjustments and movement history

\- Customer and order management

\- Automatic stock deduction when orders are completed

\- Supplier management

\- Purchase creation and history

\- Automatic stock addition when purchases are received

\- Protection against duplicate purchase receiving



## Technology Stack



\- Frontend: React 19, Vite, JavaScript, CSS

\- Backend: Python, Django 6, Django REST Framework

\- Database: SQLite



## Setup



### Backend



```powershell

cd backend

python -m venv venv

.\\venv\\Scripts\\Activate.ps1

pip install -r requirements.txt

python manage.py migrate

python manage.py runserver


