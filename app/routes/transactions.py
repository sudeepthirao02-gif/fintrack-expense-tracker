from flask import Blueprint, request, jsonify, g
from datetime import datetime
from app.auth import login_required
from app.db import query_db, execute_db

transactions_bp = Blueprint('transactions', __name__, url_prefix='/api/transactions')

@transactions_bp.route('', methods=['GET'])
@login_required
def get_transactions():
    """Fetch user transactions with optional filters and pagination."""
    category_id = request.args.get('category_id', type=int)
    tx_type = request.args.get('type')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    search = request.args.get('search')
    limit = request.args.get('limit', default=50, type=int)
    offset = request.args.get('offset', default=0, type=int)

    sql = """
        SELECT t.*, c.name as category_name, c.color as category_color, c.icon as category_icon
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ?
    """
    params = [g.user['id']]

    if category_id:
        sql += " AND t.category_id = ?"
        params.append(category_id)

    if tx_type in ['expense', 'income']:
        sql += " AND t.type = ?"
        params.append(tx_type)

    if start_date:
        sql += " AND t.date >= ?"
        params.append(start_date)

    if end_date:
        sql += " AND t.date <= ?"
        params.append(end_date)

    if search:
        sql += " AND (t.description LIKE ? OR c.name LIKE ?)"
        search_pattern = f"%{search}%"
        params.extend([search_pattern, search_pattern])

    sql += " ORDER BY t.date DESC, t.id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    transactions = query_db(sql, params)

    # Get total count for pagination metadata
    count_sql = "SELECT COUNT(*) as total FROM transactions t WHERE t.user_id = ?"
    total_res = query_db(count_sql, [g.user['id']], one=True)
    total = total_res['total'] if total_res else 0

    return jsonify({
        'transactions': transactions,
        'total': total,
        'limit': limit,
        'offset': offset
    }), 200

@transactions_bp.route('/<int:tx_id>', methods=['GET'])
@login_required
def get_transaction(tx_id):
    """Get single transaction by ID."""
    sql = """
        SELECT t.*, c.name as category_name, c.color as category_color, c.icon as category_icon
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE t.id = ? AND t.user_id = ?
    """
    tx = query_db(sql, (tx_id, g.user['id']), one=True)
    if not tx:
        return jsonify({'error': 'Transaction not found'}), 404
    return jsonify({'transaction': tx}), 200

@transactions_bp.route('', methods=['POST'])
@login_required
def create_transaction():
    """Create a new transaction."""
    data = request.get_json() or {}
    category_id = data.get('category_id')
    amount = data.get('amount')
    tx_type = data.get('type', 'expense').strip().lower()
    date_str = data.get('date')
    description = data.get('description', '').strip()

    if not category_id:
        return jsonify({'error': 'category_id is required'}), 400

    # Verify category exists
    cat = query_db("SELECT * FROM categories WHERE id = ? AND (user_id IS NULL OR user_id = ?)", (category_id, g.user['id']), one=True)
    if not cat:
        return jsonify({'error': 'Invalid category_id'}), 400

    try:
        amount = float(amount)
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than 0'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'Amount must be a valid number'}), 400

    if tx_type not in ['expense', 'income']:
        return jsonify({'error': 'Type must be expense or income'}), 400

    if not date_str:
        date_str = datetime.now().strftime('%Y-%m-%d')
    else:
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            return jsonify({'error': 'Date format must be YYYY-MM-DD'}), 400

    tx_id, _ = execute_db(
        "INSERT INTO transactions (user_id, category_id, amount, type, date, description) VALUES (?, ?, ?, ?, ?, ?)",
        (g.user['id'], category_id, amount, tx_type, date_str, description)
    )

    new_tx = query_db("""
        SELECT t.*, c.name as category_name, c.color as category_color, c.icon as category_icon
        FROM transactions t JOIN categories c ON t.category_id = c.id
        WHERE t.id = ?
    """, (tx_id,), one=True)

    return jsonify({'message': 'Transaction created successfully', 'transaction': new_tx}), 201

@transactions_bp.route('/<int:tx_id>', methods=['PUT'])
@login_required
def update_transaction(tx_id):
    """Update existing transaction."""
    tx = query_db("SELECT * FROM transactions WHERE id = ? AND user_id = ?", (tx_id, g.user['id']), one=True)
    if not tx:
        return jsonify({'error': 'Transaction not found'}), 404

    data = request.get_json() or {}
    category_id = data.get('category_id', tx['category_id'])
    amount = data.get('amount', tx['amount'])
    tx_type = data.get('type', tx['type']).strip().lower()
    date_str = data.get('date', tx['date'])
    description = data.get('description', tx['description'])

    # Verify category
    cat = query_db("SELECT * FROM categories WHERE id = ? AND (user_id IS NULL OR user_id = ?)", (category_id, g.user['id']), one=True)
    if not cat:
        return jsonify({'error': 'Invalid category_id'}), 400

    try:
        amount = float(amount)
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than 0'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'Amount must be a valid number'}), 400

    if tx_type not in ['expense', 'income']:
        return jsonify({'error': 'Type must be expense or income'}), 400

    try:
        datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        return jsonify({'error': 'Date format must be YYYY-MM-DD'}), 400

    execute_db(
        "UPDATE transactions SET category_id = ?, amount = ?, type = ?, date = ?, description = ? WHERE id = ? AND user_id = ?",
        (category_id, amount, tx_type, date_str, description, tx_id, g.user['id'])
    )

    updated_tx = query_db("""
        SELECT t.*, c.name as category_name, c.color as category_color, c.icon as category_icon
        FROM transactions t JOIN categories c ON t.category_id = c.id
        WHERE t.id = ?
    """, (tx_id,), one=True)

    return jsonify({'message': 'Transaction updated successfully', 'transaction': updated_tx}), 200

@transactions_bp.route('/<int:tx_id>', methods=['DELETE'])
@login_required
def delete_transaction(tx_id):
    """Delete a transaction."""
    tx = query_db("SELECT * FROM transactions WHERE id = ? AND user_id = ?", (tx_id, g.user['id']), one=True)
    if not tx:
        return jsonify({'error': 'Transaction not found'}), 404

    execute_db("DELETE FROM transactions WHERE id = ? AND user_id = ?", (tx_id, g.user['id']))
    return jsonify({'message': 'Transaction deleted successfully'}), 200
