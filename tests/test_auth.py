class TestAuth:
    def test_register_user_success(self, client):
        response = client.post("/auth/register", json={
            "name": "New User",
            "email": "new@test.com",
            "password": "StrongPassword123!",
            "role": "patient"
        })
        assert response.status_code == 200
        assert "user_id" in response.json()

    def test_login_success(self, client, sample_patient):
        response = client.post("/auth/login", data={
            "username": "patient@test.com",
            "password": "Password123!"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_forgot_password_flow(self, client, sample_patient):
        # Request reset token
        resp = client.post("/auth/forgot-password", json={"email": "patient@test.com"})
        assert resp.status_code == 200
        token = resp.json()["reset_token"]

        # Use token to reset
        reset_resp = client.post("/auth/reset-password", json={
            "token": token,
            "new_password": "NewSecurePassword123!"
        })
        assert reset_resp.status_code == 200
