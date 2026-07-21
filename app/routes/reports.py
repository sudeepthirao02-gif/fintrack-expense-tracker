from flask import Blueprint, request, jsonify, g
from datetime import datetime, timedelta
from app.auth import login_required
from app.db import query_db

reports_bp = Blueprint('reports', __name__, url_prefix='/api/reports')

@reports_bp.route('/monthly-summary', methods=['GET'])
@login_required
def monthly_summary():
    """Get aggregated monthly financial metrics using optimized SQL queries."""
    now = datetime.now()
    month = request.args.get('month', default=now.month, type=int)
    year = request.args.get('year', default=now.year, type=int)

    month_pattern = f"{year}-{month:02d}%"

    summary_sql = """
        SELECT 
            COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) as total_income,
            COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) as total_expense,
            COUNT(CASE WHEN type = 'income' THEN 1 END) as income_count,
            COUNT(CASE WHEN type = 'expense' THEN 1 END) as expense_count,
            COUNT(*) as total_transactions
        FROM transactions
        WHERE user_id = ? AND date LIKE ?
    """
    
    summary = query_db(summary_sql, (g.user['id'], month_pattern), one=True)
    
    total_income = summary['total_income']
    total_expense = summary['total_expense']
    net_savings = total_income - total_expense
    savings_rate = round(((net_savings / total_income) * 100), 2) if total_income > 0 else 0.0

    return jsonify({
        'month': month,
        'year': year,
        'summary': {
            'total_income': round(total_income, 2),
            'total_expense': round(total_expense, 2),
            'net_savings': round(net_savings, 2),
            'savings_rate': savings_rate,
            'income_count': summary['income_count'],
            'expense_count': summary['expense_count'],
            'total_transactions': summary['total_transactions']
        }
    }), 200

@reports_bp.route('/category-breakdown', methods=['GET'])
@login_required
def category_breakdown():
    """Get spending/income breakdown by category with percentages for donut charts."""
    now = datetime.now()
    month = request.args.get('month', default=now.month, type=int)
    year = request.args.get('year', default=now.year, type=int)
    tx_type = request.args.get('type', default='expense').lower()

    month_pattern = f"{year}-{month:02d}%"

    sql = """
        SELECT 
            c.id as category_id,
            c.name as category_name,
            c.color as category_color,
            c.icon as category_icon,
            COALESCE(SUM(t.amount), 0) as total_amount,
            COUNT(t.id) as transaction_count
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ? AND t.type = ? AND t.date LIKE ?
        GROUP BY c.id, c.name, c.color, c.icon
        HAVING total_amount > 0
        ORDER BY total_amount DESC
    """

    categories = query_db(sql, (g.user['id'], tx_type, month_pattern))

    total_sum = sum(c['total_amount'] for c in categories)
    for c in categories:
        c['percentage'] = round((c['total_amount'] / total_sum * 100), 1) if total_sum > 0 else 0.0

    return jsonify({
        'month': month,
        'year': year,
        'type': tx_type,
        'total_amount': round(total_sum, 2),
        'breakdown': categories
    }), 200

@reports_bp.route('/spending-trends', methods=['GET'])
@login_required
def spending_trends():
    """Get historical 6-month spending and income trend analysis."""
    months_limit = request.args.get('months', default=6, type=int)
    
    # Generate array of YYYY-MM targets for last N months
    today = datetime.now()
    trend_data = []

    for i in range(months_limit - 1, -1, -1):
        # Target date for i months ago
        # Calculation for month shift
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1

        month_pattern = f"{year}-{month:02d}%"
        month_name = datetime(year, month, 1).strftime('%b %Y')

        sql = """
            SELECT 
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) as total_income,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) as total_expense
            FROM transactions
            WHERE user_id = ? AND date LIKE ?
        """
        res = query_db(sql, (g.user['id'], month_pattern), one=True)
        
        trend_data.append({
            'month': month,
            'year': year,
            'label': month_name,
            'income': round(res['total_income'], 2),
            'expense': round(res['total_expense'], 2)
        })

    return jsonify({'trends': trend_data}), 200
