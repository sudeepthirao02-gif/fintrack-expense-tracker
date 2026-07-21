-- FinTrack Normalized Relational Database Schema
-- Compatible with PostgreSQL and SQLite

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NULLABLE,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(20) NOT NULL CHECK (type IN ('expense', 'income')),
    color VARCHAR(20) DEFAULT '#6366f1',
    icon VARCHAR(50) DEFAULT 'tag',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    type VARCHAR(20) NOT NULL CHECK (type IN ('expense', 'income')),
    date TEXT NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    amount_limit REAL NOT NULL,
    month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    year INTEGER NOT NULL CHECK (year >= 2000),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE,
    UNIQUE(user_id, category_id, month, year)
);

-- Seed default global categories if table is empty
INSERT OR IGNORE INTO categories (id, user_id, name, type, color, icon) VALUES
(1, NULL, 'Housing & Rent', 'expense', '#ef4444', 'home'),
(2, NULL, 'Food & Groceries', 'expense', '#f59e0b', 'shopping-bag'),
(3, NULL, 'Transportation', 'expense', '#3b82f6', 'car'),
(4, NULL, 'Utilities & Bills', 'expense', '#8b5cf6', 'zap'),
(5, NULL, 'Entertainment & Leisure', 'expense', '#ec4899', 'film'),
(6, NULL, 'Healthcare & Fitness', 'expense', '#10b981', 'activity'),
(7, NULL, 'Salary & Income', 'income', '#22c55e', 'dollar-sign'),
(8, NULL, 'Investments & Freelance', 'income', '#06b6d4', 'trending-up'),
(9, NULL, 'Shopping & Personal', 'expense', '#a855f7', 'shopping-cart'),
(10, NULL, 'Miscellaneous', 'expense', '#64748b', 'more-horizontal');
