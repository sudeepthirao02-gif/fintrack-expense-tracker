def test_register_success(client):
    res = client.post('/api/auth/register', json={
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'password123'
    })
    assert res.status_code == 201
    data = res.get_json()
    assert 'token' in data
    assert data['user']['username'] == 'newuser'

def test_register_validation_errors(client):
    # Short password
    res = client.post('/api/auth/register', json={
        'username': 'user2',
        'email': 'user2@example.com',
        'password': '123'
    })
    assert res.status_code == 400
    assert 'password' in res.get_json()['error'].lower()

    # Invalid email
    res = client.post('/api/auth/register', json={
        'username': 'user2',
        'email': 'notanemail',
        'password': 'password123'
    })
    assert res.status_code == 400

def test_register_duplicate_user(client):
    payload = {'username': 'dupuser', 'email': 'dup@example.com', 'password': 'password123'}
    client.post('/api/auth/register', json=payload)
    
    # Second registration attempt
    res = client.post('/api/auth/register', json=payload)
    assert res.status_code == 409
    assert 'already registered' in res.get_json()['error'].lower()

def test_login_success(client):
    client.post('/api/auth/register', json={
        'username': 'loginuser',
        'email': 'login@example.com',
        'password': 'password123'
    })

    res = client.post('/api/auth/login', json={
        'email': 'login@example.com',
        'password': 'password123'
    })
    assert res.status_code == 200
    assert 'token' in res.get_json()

def test_login_invalid_password(client):
    client.post('/api/auth/register', json={
        'username': 'loginuser2',
        'email': 'login2@example.com',
        'password': 'password123'
    })

    res = client.post('/api/auth/login', json={
        'email': 'login2@example.com',
        'password': 'wrongpassword'
    })
    assert res.status_code == 401

def test_get_me(client, auth_headers):
    res = client.get('/api/auth/me', headers=auth_headers)
    assert res.status_code == 200
    assert res.get_json()['user']['username'] == 'testuser'

def test_get_me_unauthorized(client):
    res = client.get('/api/auth/me')
    assert res.status_code == 401
