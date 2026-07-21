# FinTrack — Expense Tracker Web Application

[![GitHub Repository](https://img.shields.io/badge/GitHub-fintrack--expense--tracker-blue?logo=github)](https://github.com/sudeepthirao02-gif/fintrack-expense-tracker)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.0.3-green)
![PostgreSQL/SQLite](https://img.shields.io/badge/Relational_DB-SQL-orange)
![PyTest](https://img.shields.io/badge/PyTest-85%25%2B_Coverage-brightgreen)
![JWT](https://img.shields.io/badge/Auth-JWT-red)


FinTrack is a full-stack expense tracking web application built with **Python**, **Flask**, relational **SQL database** architecture, and a modern **SPA** (Single Page Application) frontend. It supports user registration, secure **JWT-based authentication**, real-time budget status alerts, full CRUD operations for transactions and categories, and multi-month aggregate financial reports.

---

## 🌟 Key Features

- 🔐 **Secure Authentication**: User registration and login with salted password hashing (`werkzeug.security`) and 24-hour **JWT tokens**.
- 💳 **Transaction Management**: Complete CRUD operations for income and expenses with search filters, date range filtering, category tagging, and pagination.
- 📊 **SQL Analytics & Aggregation**:
  - Monthly spending summaries & net savings calculation.
  - Category-wise expense distribution percentages.
  - Multi-month income vs. expense spending trends.
- 🎯 **Category Budgets**: Set spending limits per category per month, with automated real-time tracking, percentage progress bars, and over-budget warnings.
- 🎨 **Luxury Dark Mode UI**: Built with modern CSS design tokens, glassmorphism, responsive tables, interactive modals, and dynamic Chart.js charts.
- 🧪 **PyTest Test Suite**: Comprehensive unit and integration testing achieving 85%+ code coverage.
- 📬 **Postman API Documentation**: Exported Postman Collection with 15+ pre-configured REST API endpoints.

---

## 🏗️ Architecture & Database Schema

FinTrack uses a normalized relational database schema (`app/schema.sql`):

- `users` — `id`, `username`, `email`, `password_hash`, `created_at`
- `categories` — `id`, `user_id`, `name`, `type` (`expense`/`income`), `color`, `icon`, `created_at`
- `transactions` — `id`, `user_id`, `category_id`, `amount`, `type`, `date`, `description`, `created_at`
- `budgets` — `id`, `user_id`, `category_id`, `amount_limit`, `month`, `year`, `created_at`

---

## 🚀 15+ RESTful API Endpoints

### Authentication (`/api/auth`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/register` | Register a new user account |
| `POST` | `/api/auth/login` | Authenticate user & receive JWT token |
| `GET`  | `/api/auth/me` | Fetch authenticated user profile |

### Categories (`/api/categories`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/categories` | Get global & custom user categories |
| `POST` | `/api/categories` | Create custom category |
| `DELETE`| `/api/categories/:id` | Delete custom user category |

### Transactions (`/api/transactions`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/transactions` | List transactions (supports `category_id`, `type`, `search`, `start_date`, `end_date`) |
| `GET`  | `/api/transactions/:id` | Get transaction details |
| `POST` | `/api/transactions` | Create new transaction |
| `PUT`  | `/api/transactions/:id` | Update transaction |
| `DELETE`| `/api/transactions/:id` | Delete transaction |

### Budgets (`/api/budgets`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/budgets` | Fetch monthly budgets with real-time actual spending & remaining balance |
| `POST` | `/api/budgets` | Set or update category budget for month/year |
| `PUT`  | `/api/budgets/:id` | Update budget limit |
| `DELETE`| `/api/budgets/:id` | Delete budget limit |

### Reports & Analytics (`/api/reports`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/reports/monthly-summary` | Aggregate total income, total expense, net savings, & savings rate % |
| `GET`  | `/api/reports/category-breakdown` | Category distribution & percentage for donut charts |
| `GET`  | `/api/reports/spending-trends` | Multi-month trend comparison |

---

## ⚙️ Local Setup & Quickstart

### 1. Prerequisites
- Python 3.9+ installed on your system.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Application
```bash
python run.py
```
Open your browser and navigate to: **`http://localhost:5000`**

### 4. Run PyTest Test Suite
To run tests and verify coverage:
```bash
pytest -v --cov=app
```

---

## 📮 Postman Collection
Import `FinTrack.postman_collection.json` into Postman to test all endpoints. Set the `baseUrl` collection variable to `http://localhost:5000` and `jwtToken` to your Bearer token.
