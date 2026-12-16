import app as application


def test_home_page_displays_dashboard():
    client = application.app.test_client()
    response = client.get('/')
    assert response.status_code == 200
    assert b'EC2 System Dashboard' in response.data


def test_health_endpoint():
    client = application.app.test_client()
    response = client.get('/health')
    assert response.status_code == 200
    assert response.get_json() == {'status': 'UP'}


def test_system_api_contains_expected_fields():
    client = application.app.test_client()
    response = client.get('/api/system')
    payload = response.get_json()
    assert response.status_code == 200
    assert payload['hostname']
    assert payload['python_version']
    assert payload['cpu_count'] is not None
    assert payload['root_disk_total_gb'] >= 0
