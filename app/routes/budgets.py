from flask import Blueprint, request, jsonify, g
from datetime import datetime
from app.auth import login_required
from app.db import query_db, execute_db

budgets_bp = Blueprint('budgets', __name__, url_prefix='/api/budgets')

@budgets_bp.route('', methods=['GET'])
@login_required
def get_budgets():
    """Fetch user budgets with real-time calculated spending comparisons."""
    now = datetime.now()
    month = request.args.get('month', default=now.month, type=int)
    year = request.args.get('year', default=now.year, type=int)

    # Format month strings for SQL date matching (YYYY-MM-%)
    month_str = f"{year}-{month:02d}%"

    sql = """
        SELECT 
            b.id, b.user_id, b.category_id, b.amount_limit, b.month, b.year, b.created_at,
            c.name as category_name, c.color as category_color, c.icon as category_icon,
            COALESCE(SUM(t.amount), 0) as actual_spent
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        LEFT JOIN transactions t ON t.user_id = b.user_id 
            AND t.category_id = b.category_id 
            AND t.type = 'expense'
            AND t.date LIKE ?
        WHERE b.user_id = ? AND b.month = ? AND b.year = ?
        GROUP BY b.id
        ORDER BY b.amount_limit DESC
    """
    
    budgets = query_db(sql, (month_str, g.user['id'], month, year))

    for b in budgets:
        limit = b['amount_limit']
        spent = b['actual_spent']
        b['remaining'] = max(0.0, limit - spent)
        b['percentage_used'] = round((spent / limit * 100), 1) if limit > 0 else 0.0
        b['is_over_budget'] = spent > limit

    return jsonify({
        'month': month,
        'year': year,
        'budgets': budgets
    }), 200

@budgets_bp.route('', methods=['POST'])
@login_required
def set_budget():
    """Create or update a monthly budget limit for a category."""
    data = request.get_json() or {}
    category_id = data.get('category_id')
    amount_limit = data.get('amount_limit')
    now = datetime.now()
    month = data.get('month', now.month)
    year = data.get('year', now.year)

    if not category_id:
        return jsonify({'error': 'category_id is required'}), 400

    cat = query_db("SELECT * FROM categories WHERE id = ? AND (user_id IS NULL OR user_id = ?)", (category_id, g.user['id']), one=True)
    if not cat:
        return jsonify({'error': 'Invalid category_id'}), 400

    try:
        amount_limit = float(amount_limit)
        if amount_limit <= 0:
            return jsonify({'error': 'amount_limit must be greater than 0'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'amount_limit must be a valid number'}), 400

    try:
        month = int(month)
        year = int(year)
        if not (1 <= month <= 12) or year < 2000:
            raise ValueError
    except ValueError:
        return jsonify({'error': 'Invalid month or year'}), 400

    # Upsert logic (insert or update on unique key constraint)
    existing = query_db(
        "SELECT id FROM budgets WHERE user_id = ? AND category_id = ? AND month = ? AND year = ?",
        (g.user['id'], category_id, month, year),
        one=True
    )

    if existing:
        execute_db(
            "UPDATE budgets SET amount_limit = ? WHERE id = ?",
            (amount_limit, existing['id'])
        )
        budget_id = existing['id']
        message = 'Budget updated successfully'
        status_code = 200
    else:
        budget_id, _ = execute_db(
            "INSERT INTO budgets (user_id, category_id, amount_limit, month, year) VALUES (?, ?, ?, ?, ?)",
            (g.user['id'], category_id, amount_limit, month, year)
        )
        message = 'Budget created successfully'
        status_code = 201

    budget = query_db("""
        SELECT b.*, c.name as category_name, c.color as category_color, c.icon as category_icon
        FROM budgets b JOIN categories c ON b.category_id = c.id
        WHERE b.id = ?
    """, (budget_id,), one=True)

    return jsonify({'message': message, 'budget': budget}), status_code

@budgets_bp.route('/<int:budget_id>', methods=['PUT'])
@login_required
def update_budget(budget_id):
    """Update budget limit."""
    b = query_db("SELECT * FROM budgets WHERE id = ? AND user_id = ?", (budget_id, g.user['id']), one=True)
    if not b:
        return jsonify({'error': 'Budget not found'}), 404

    data = request.get_json() or {}
    amount_limit = data.get('amount_limit')

    try:
        amount_limit = float(amount_limit)
        if amount_limit <= 0:
            return jsonify({'error': 'amount_limit must be greater than 0'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'amount_limit must be a valid number'}), 400

    execute_db("UPDATE budgets SET amount_limit = ? WHERE id = ? AND user_id = ?", (amount_limit, budget_id, g.user['id']))
    
    updated = query_db("""
        SELECT b.*, c.name as category_name, c.color as category_color, c.icon as category_icon
        FROM budgets b JOIN categories c ON b.category_id = c.id
        WHERE b.id = ?
    """, (budget_id,), one=True)

    return jsonify({'message': 'Budget updated successfully', 'budget': updated}), 200

@budgets_bp.route('/<int:budget_id>', methods=['DELETE'])
@login_required
def delete_budget(budget_id):
    """Delete budget limit."""
    b = query_db("SELECT * FROM budgets WHERE id = ? AND user_id = ?", (budget_id, g.user['id']), one=True)
    if not b:
        return jsonify({'error': 'Budget not found'}), 404

    execute_db("DELETE FROM budgets WHERE id = ? AND user_id = ?", (budget_id, g.user['id']))
    return jsonify({'message': 'Budget deleted successfully'}), 200
