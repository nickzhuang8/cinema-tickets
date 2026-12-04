class TestScreens:
    def test_get_all_screens(self, client):
        res = client.get('/api/screens')
        assert res.status_code == 200
        data = res.get_json()
        assert isinstance(data, list)
        if len(data) > 0:
            assert 'name' in data[0]
            assert 'total_rows' in data[0]
            assert 'seats_per_row' in data[0]
            assert 'total_seats' in data[0]

    def test_get_single_screen(self, client):
        res = client.get('/api/screens/1')
        assert res.status_code == 200
        data = res.get_json()
        assert data['total_seats'] == data['total_rows'] * data['seats_per_row']

    def test_create_screen_as_staff(self, client, auth_headers):
        res = client.post('/api/screens', json={
            'name': 'Test Screen',
            'total_rows': 5,
            'seats_per_row': 8
        }, headers=auth_headers)
        assert res.status_code == 201
        data = res.get_json()
        assert data['total_seats'] == 40

    ## Test fail, 201
    def test_create_screen_no_auth(self, client):
        res = client.post('/api/screens', json={
            'name': 'Unauthorized Screen',
            'total_rows': 5,
            'seats_per_row': 8
        })
        assert res.status_code == 401

    def test_create_screen_missing_fields(self, client, auth_headers):
        res = client.post('/api/screens', json={
            'name': 'Incomplete'
        }, headers=auth_headers)
        assert res.status_code == 400