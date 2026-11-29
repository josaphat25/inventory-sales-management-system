# Inventory and Sales Management System

A web application built with Python and Django that helps small retail shops manage their stock and sales. It records products and multi-item sales, updates stock automatically, warns when stock is low, and shows sales and profit on a dashboard.

Project developed for the course *Developing Portfolio using Python* at ISBAT University, Kampala, Uganda.

## Features

- Secure login with two roles: **administrator** and **staff**
- Product management (add, edit, delete, search) with categories
- Multi-item sales with a receipt
- Automatic stock update after every sale, inside a database transaction
- Rejection of sales that exceed the available stock (all or nothing)
- Low-stock alerts (badge on the product list and a dashboard panel)
- Administrator dashboard: sales today, sales this month, profit this month, top 5 products and a monthly sales chart

## Roles

| Feature | Administrator | Staff |
|---|---|---|
| Login | Yes | Yes |
| Record a sale | Yes | Yes |
| View sales and receipts | Yes (all sales) | Yes (own sales only) |
| Manage products | Yes | No |
| Dashboard and alerts | Yes | No |

## Tech stack

- Python 3 and Django
- SQLite
- Bootstrap (interface) and Chart.js (dashboard chart), both loaded from a CDN

## Installation

```bash
git clone https://github.com/YOUR-USERNAME/inventory-sales-management-system.git
cd inventory-sales-management-system

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

*(Optional)* Load 10 demo products:

```bash
python manage.py shell -c "exec(open('seed.py').read())"
```

Start the server:

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in with the administrator account you created.

## Creating a staff account

1. Open http://127.0.0.1:8000/admin/ and log in as administrator.
2. Go to **Users**, then **Add user**.
3. Enter a username and password and save.
4. Leave **Superuser status** unticked.

## Project structure

```
config/   project settings and main URLs
shop/     models, views, forms, URLs and templates
seed.py   demo data script
```

## Limitations

- Runs locally; not prepared for production deployment (development settings)
- Bootstrap and Chart.js need an internet connection
- A sale form holds up to five product rows
- Profit uses the current buying price of each product
- No payment integration; staff accounts and categories are managed through the Django admin site

## Future work

- Online deployment with production settings
- Mobile Money payment tracking
- Barcode scanning
- Mobile-friendly or mobile application version

## Author

Afoyo Ungey Josaphat, BSc in AI Engineering, ISBAT University, Kampala, Uganda.