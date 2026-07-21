def test_monthly_summary_report(client, auth_headers):
    # Add income and expense transactions for July 2026
    client.post('/api/transactions', json={'category_id': 7, 'amount': 5000, 'type': 'income', 'date': '2026-07-01'}, headers=auth_headers)
    client.post('/api/transactions', json={'category_id': 1, 'amount': 1200, 'type': 'expense', 'date': '2026-07-05'}, headers=auth_headers)
    client.post('/api/transactions', json={'category_id': 2, 'amount': 300, 'type': 'expense', 'date': '2026-07-12'}, headers=auth_headers)

    res = client.get('/api/reports/monthly-summary?month=7&year=2026', headers=auth_headers)
    assert res.status_code == 200
    s = res.get_json()['summary']
    assert s['total_income'] == 5000.0
    assert s['total_expense'] == 1500.0
    assert s['net_savings'] == 3500.0
    assert s['savings_rate'] == 70.0
    assert s['total_transactions'] == 3

def test_category_breakdown_report(client, auth_headers):
    client.post('/api/transactions', json={'category_id': 1, 'amount': 600, 'type': 'expense', 'date': '2026-07-05'}, headers=auth_headers)
    client.post('/api/transactions', json={'category_id': 2, 'amount': 400, 'type': 'expense', 'date': '2026-07-12'}, headers=auth_headers)

    res = client.get('/api/reports/category-breakdown?month=7&year=2026&type=expense', headers=auth_headers)
    assert res.status_code == 200
    data = res.get_json()
    assert data['total_amount'] == 1000.0
    breakdown = data['breakdown']
    assert len(breakdown) == 2
    # First category should be cat 1 with 60%
    assert breakdown[0]['category_id'] == 1
    assert breakdown[0]['percentage'] == 60.0
    assert breakdown[1]['category_id'] == 2
    assert breakdown[1]['percentage'] == 40.0

def test_spending_trends_report(client, auth_headers):
    res = client.get('/api/reports/spending-trends?months=6', headers=auth_headers)
    assert res.status_code == 200
    trends = res.get_json()['trends']
    assert len(trends) == 6
