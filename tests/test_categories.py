def test_get_categories(client, auth_headers):
    res = client.get('/api/categories', headers=auth_headers)
    assert res.status_code == 200
    categories = res.get_json()['categories']
    assert len(categories) >= 10 # Default global categories

def test_create_custom_category(client, auth_headers):
    res = client.post('/api/categories', json={
        'name': 'Gym & Fitness',
        'type': 'expense',
        'color': '#10b981',
        'icon': 'activity'
    }, headers=auth_headers)
    assert res.status_code == 201
    cat = res.get_json()['category']
    assert cat['name'] == 'Gym & Fitness'

def test_create_duplicate_category(client, auth_headers):
    # Try creating category with name that matches global category
    res = client.post('/api/categories', json={
        'name': 'Housing & Rent',
        'type': 'expense'
    }, headers=auth_headers)
    assert res.status_code == 409

def test_delete_custom_category(client, auth_headers):
    create_res = client.post('/api/categories', json={
        'name': 'Streaming Subscriptions',
        'type': 'expense'
    }, headers=auth_headers)
    cat_id = create_res.get_json()['category']['id']

    del_res = client.delete(f'/api/categories/{cat_id}', headers=auth_headers)
    assert del_res.status_code == 200

def test_delete_global_category_forbidden(client, auth_headers):
    # Attempt deleting global category (id = 1)
    del_res = client.delete('/api/categories/1', headers=auth_headers)
    assert del_res.status_code == 403

def test_category_validation(client, auth_headers):
    # Missing name
    res = client.post('/api/categories', json={'type': 'expense'}, headers=auth_headers)
    assert res.status_code == 400

    # Invalid type
    res = client.post('/api/categories', json={'name': 'Valid', 'type': 'invalid'}, headers=auth_headers)
    assert res.status_code == 400
