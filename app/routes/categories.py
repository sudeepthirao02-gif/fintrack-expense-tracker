from flask import Blueprint, request, jsonify, g
from app.auth import login_required
from app.db import query_db, execute_db

categories_bp = Blueprint('categories', __name__, url_prefix='/api/categories')

@categories_bp.route('', methods=['GET'])
@login_required
def get_categories():
    """Fetch global categories + user custom categories."""
    categories = query_db(
        "SELECT * FROM categories WHERE user_id IS NULL OR user_id = ? ORDER BY type DESC, name ASC",
        (g.user['id'],)
    )
    return jsonify({'categories': categories}), 200

@categories_bp.route('', methods=['POST'])
@login_required
def create_category():
    """Create a new custom user category."""
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    cat_type = data.get('type', 'expense').strip().lower()
    color = data.get('color', '#6366f1').strip()
    icon = data.get('icon', 'tag').strip()

    if not name:
        return jsonify({'error': 'Category name is required'}), 400

    if cat_type not in ['expense', 'income']:
        return jsonify({'error': 'Category type must be expense or income'}), 400

    # Check for duplicate category for this user
    existing = query_db(
        "SELECT id FROM categories WHERE (user_id = ? OR user_id IS NULL) AND LOWER(name) = LOWER(?)",
        (g.user['id'], name),
        one=True
    )
    if existing:
        return jsonify({'error': 'Category with this name already exists'}), 409

    cat_id, _ = execute_db(
        "INSERT INTO categories (user_id, name, type, color, icon) VALUES (?, ?, ?, ?, ?)",
        (g.user['id'], name, cat_type, color, icon)
    )

    new_cat = query_db("SELECT * FROM categories WHERE id = ?", (cat_id,), one=True)
    return jsonify({'message': 'Category created successfully', 'category': new_cat}), 201

@categories_bp.route('/<int:cat_id>', methods=['DELETE'])
@login_required
def delete_category(cat_id):
    """Delete a custom category owned by the user."""
    cat = query_db("SELECT * FROM categories WHERE id = ?", (cat_id,), one=True)
    if not cat:
        return jsonify({'error': 'Category not found'}), 404

    if cat['user_id'] != g.user['id']:
        return jsonify({'error': 'Cannot delete global or other users categories'}), 403

    _, count = execute_db("DELETE FROM categories WHERE id = ? AND user_id = ?", (cat_id, g.user['id']))
    return jsonify({'message': 'Category deleted successfully'}), 200
