def test_create_transaction_success(client, auth_headers):
    # Fetch default categories
    cat_res = client.get('/api/categories', headers=auth_headers)
    categories = cat_res.get_json()['categories']
    expense_cat = next(c for c in categories if c['type'] == 'expense')

    payload = {
        'category_id': expense_cat['id'],
        'amount': 45.50,
        'type': 'expense',
        'date': '2026-07-15',
        'description': 'Weekly Grocery Shop'
    }

    res = client.post('/api/transactions', json=payload, headers=auth_headers)
    assert res.status_code == 201
    data = res.get_json()['transaction']
    assert data['amount'] == 45.50
    assert data['category_name'] == expense_cat['name']

def test_create_transaction_validation(client, auth_headers):
    # Negative amount
    res = client.post('/api/transactions', json={'category_id': 1, 'amount': -10}, headers=auth_headers)
    assert res.status_code == 400

    # Non-numeric amount
    res = client.post('/api/transactions', json={'category_id': 1, 'amount': 'abc'}, headers=auth_headers)
    assert res.status_code == 400

    # Invalid date format
    res = client.post('/api/transactions', json={'category_id': 1, 'amount': 20, 'date': '15-07-2026'}, headers=auth_headers)
    assert res.status_code == 400

def test_get_transactions_filtered(client, auth_headers):
    cat_res = client.get('/api/categories', headers=auth_headers)
    categories = cat_res.get_json()['categories']
    exp_cat = next(c for c in categories if c['type'] == 'expense')
    inc_cat = next(c for c in categories if c['type'] == 'income')

    client.post('/api/transactions', json={'category_id': exp_cat['id'], 'amount': 100, 'type': 'expense', 'date': '2026-07-10', 'description': 'Coffee'}, headers=auth_headers)
    client.post('/api/transactions', json={'category_id': inc_cat['id'], 'amount': 2000, 'type': 'income', 'date': '2026-07-01', 'description': 'Salary payout'}, headers=auth_headers)

    # Filter by expense
    res = client.get('/api/transactions?type=expense', headers=auth_headers)
    assert res.status_code == 200
    txs = res.get_json()['transactions']
    assert len(txs) == 1
    assert txs[0]['description'] == 'Coffee'

    # Filter by search term
    res = client.get('/api/transactions?search=Salary', headers=auth_headers)
    assert res.status_code == 200
    assert len(res.get_json()['transactions']) == 1

def test_update_and_delete_transaction(client, auth_headers):
    # Create initial transaction
    create_res = client.post('/api/transactions', json={
        'category_id': 1, 'amount': 50, 'type': 'expense', 'date': '2026-07-12', 'description': 'Old desc'
    }, headers=auth_headers)
    tx_id = create_res.get_json()['transaction']['id']

    # Update
    update_res = client.put(f'/api/transactions/{tx_id}', json={
        'category_id': 1, 'amount': 75, 'type': 'expense', 'date': '2026-07-12', 'description': 'New desc'
    }, headers=auth_headers)
    assert update_res.status_code == 200
    assert update_res.get_json()['transaction']['amount'] == 75.0

    # Delete
    del_res = client.delete(f'/api/transactions/{tx_id}', headers=auth_headers)
    assert del_res.status_code == 200

    # Verify deleted
    get_res = client.get(f'/api/transactions/{tx_id}', headers=auth_headers)
    assert get_res.status_code == 404
