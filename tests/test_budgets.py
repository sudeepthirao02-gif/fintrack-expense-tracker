def test_set_and_get_budget(client, auth_headers):
    # Set budget for category 1
    res = client.post('/api/budgets', json={
        'category_id': 1,
        'amount_limit': 500.0,
        'month': 7,
        'year': 2026
    }, headers=auth_headers)
    assert res.status_code == 201

    # Add expense transaction in July 2026
    client.post('/api/transactions', json={
        'category_id': 1,
        'amount': 150.0,
        'type': 'expense',
        'date': '2026-07-10',
        'description': 'Rent portion'
    }, headers=auth_headers)

    # Get budgets for July 2026
    get_res = client.get('/api/budgets?month=7&year=2026', headers=auth_headers)
    assert get_res.status_code == 200
    budgets = get_res.get_json()['budgets']
    assert len(budgets) == 1
    b = budgets[0]
    assert b['amount_limit'] == 500.0
    assert b['actual_spent'] == 150.0
    assert b['remaining'] == 350.0
    assert b['percentage_used'] == 30.0
    assert b['is_over_budget'] is False

def test_budget_upsert_and_over_limit(client, auth_headers):
    # Set initial budget
    client.post('/api/budgets', json={'category_id': 2, 'amount_limit': 100, 'month': 7, 'year': 2026}, headers=auth_headers)

    # Upsert (update existing)
    res = client.post('/api/budgets', json={'category_id': 2, 'amount_limit': 120, 'month': 7, 'year': 2026}, headers=auth_headers)
    assert res.status_code == 200
    assert res.get_json()['budget']['amount_limit'] == 120.0

    # Add transaction exceeding limit
    client.post('/api/transactions', json={'category_id': 2, 'amount': 150, 'type': 'expense', 'date': '2026-07-20'}, headers=auth_headers)

    get_res = client.get('/api/budgets?month=7&year=2026', headers=auth_headers)
    b = get_res.get_json()['budgets'][0]
    assert b['is_over_budget'] is True
    assert b['percentage_used'] == 125.0

def test_budget_validation_and_crud(client, auth_headers):
    # Missing category_id
    res = client.post('/api/budgets', json={'amount_limit': 100}, headers=auth_headers)
    assert res.status_code == 400

    # Invalid amount_limit
    res = client.post('/api/budgets', json={'category_id': 1, 'amount_limit': -50}, headers=auth_headers)
    assert res.status_code == 400

    # Invalid month
    res = client.post('/api/budgets', json={'category_id': 1, 'amount_limit': 100, 'month': 15}, headers=auth_headers)
    assert res.status_code == 400

    # Update budget limit
    b_res = client.post('/api/budgets', json={'category_id': 3, 'amount_limit': 200, 'month': 7, 'year': 2026}, headers=auth_headers)
    b_id = b_res.get_json()['budget']['id']

    put_res = client.put(f'/api/budgets/{b_id}', json={'amount_limit': 250}, headers=auth_headers)
    assert put_res.status_code == 200
    assert put_res.get_json()['budget']['amount_limit'] == 250.0

    # Delete budget limit
    del_res = client.delete(f'/api/budgets/{b_id}', headers=auth_headers)
    assert del_res.status_code == 200

    # Delete non-existent budget
    del_404 = client.delete('/api/budgets/9999', headers=auth_headers)
    assert del_404.status_code == 404
