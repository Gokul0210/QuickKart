# QuickKart – AI-Powered Quick Commerce Aggregator & Multi-Vendor Marketplace

QuickKart is a full-stack web application designed to bring quick-commerce product comparison and multi-vendor marketplace functionality together in one platform.

Users can compare product prices across different platforms, browse products, manage shopping carts, and place orders. Vendors can manage their products and orders, while administrators can manage users, vendors, categories, orders, and settlements.

## Project Overview

**Project:** QuickKart  
**Architecture:** Full-stack web application  
**Frontend:** React + Vite  
**Backend:** Python + Flask  
**Database:** SQLite + SQLAlchemy  
**Authentication:** JWT-based authentication with role-based access control

## Key Features

### 1. Product Price Comparison
- Browse products and compare prices across Blinkit, Zepto, and BigBasket.
- Search and filter products.
- Sort products by price.
- View the best available price.
- Display product images and availability information.
- Use sample price data for demonstration.

### 2. Multi-Vendor Marketplace

**Customer**
- Register and log in.
- Browse marketplace products.
- Search and filter products.
- Add products to the cart.
- Place orders.
- View order history.

**Vendor**
- Manage vendor products.
- Add, update, and delete products.
- Manage product stock.
- View vendor orders.
- Update order statuses.

**Administrator**
- Manage customers and vendors.
- Approve and manage vendors.
- Manage products and categories.
- View and manage orders.
- Monitor vendor orders, commissions, and settlements.

### 3. Payment and Commission Management
- Create payment records.
- Track payment statuses.
- Calculate vendor commissions.
- Generate vendor settlement records.
- Manage settlement statuses.

**Note:** Payment and settlement functionality is simulated for demonstration. No real money is transferred.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, Flask |
| Database | SQLite |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-JWT-Extended |
| Security | Werkzeug password hashing |
| API | REST API |
| Testing | Playwright |
| Version Control | Git and GitHub |

## Project Structure

```text
QuickKart/
│
├── backend/
│   ├── app.py
│   ├── auth.py
│   ├── config.py
│   ├── decorators.py
│   ├── models.py
│   ├── routes.py
│   ├── seed.py
│   ├── create_admin.py
│   ├── data/
│   │   └── sample_prices.json
│   └── scraper/
│       ├── api_data_source.py
│       ├── base_scraper.py
│       ├── blinkit.py
│       ├── bigbasket.py
│       ├── zepto.py
│       ├── price_comparator.py
│       └── ...
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── AdminDashboard.jsx
│   │   │   ├── CustomerDashboard.jsx
│   │   │   └── VendorDashboard.jsx
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following:
- Python 3.13 or a compatible Python version.
- Node.js and npm.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/Gokul0210/QuickKart.git
cd QuickKart
```

### 2. Backend Setup

Open a terminal:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the backend dependencies:

```bash
pip install Flask Flask-SQLAlchemy Flask-JWT-Extended Flask-Cors requests
```

Configure the JWT secret in PowerShell:

```powershell
$env:QUICKKART_JWT_SECRET = python -c "import secrets; print(secrets.token_hex(32))"
```

Start the backend:

```powershell
python app.py
```

Backend URL:

`http://127.0.0.1:5000`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

`http://localhost:5173`

## Database

QuickKart uses SQLite with SQLAlchemy models.

The database contains entities for:
- Users and vendor accounts
- Products and vendor products
- Categories and platforms
- Product prices
- Shopping carts
- Orders and order items
- Payments
- Vendor orders
- Commissions and settlements

The SQLite database is created locally by the backend. Demo data can be initialized using the backend seed script.

## Testing

The frontend includes Playwright browser tests.

To run the tests:

```bash
cd frontend
npx playwright test
```

To run the tests with the browser visible:

```bash
npx playwright test --headed
```

## Environment Variables

The application uses environment variables for sensitive configuration.

| Variable | Purpose |
|---|---|
| `QUICKKART_JWT_SECRET` | Secret key used for JWT authentication |

Never commit actual passwords, API keys, tokens, or `.env` files to GitHub.

For production, configure a strong secret through the hosting provider's environment settings.

## Deployment Considerations

The application can be deployed using separate frontend and backend hosting services.

A possible deployment architecture:

- **Frontend:** Vercel or Netlify.
- **Backend:** Render or another Python-compatible hosting service.
- **Database:** A managed production database such as PostgreSQL.

Before production deployment:
- Configure production environment variables.
- Use a production WSGI server instead of Flask's development server.
- Configure CORS for the deployed frontend domain.
- Use a production-ready database.
- Enable HTTPS.
- Integrate authorized live commerce APIs where available.
- Integrate a payment gateway for real transactions.

The current project is configured primarily for local demonstration and development.

## Important Limitations

- Product prices are based on demonstration/sample data and are not guaranteed to reflect live platform prices.
- Live commerce integrations require authorized APIs and appropriate access.
- Payment and settlement records are simulated.
- Production deployment requires additional security, infrastructure, and configuration.

## AI-Assisted Development

AI assistance was used during development for:
- Code generation and implementation support.
- Debugging and resolving errors.
- Improving backend API logic.
- Frontend development assistance.
- Reviewing code and testing workflows.

Generated code was reviewed, modified, and tested during implementation.

## GitHub Repository

[https://github.com/Gokul0210/QuickKart](https://github.com/Gokul0210/QuickKart)

## Author

**Gokul Sivan Nair**

Full-Stack Application Project – QuickKart