"""Tests de integración de la API de autenticación (endpoint + dependencias + DB de test)."""


# Payload base de usuario para reutilizar en los tests
def _user_payload(email="test@example.com", password="Password123", name="Test User"):
    return {"name": name, "email": email, "password": password}


def test_register_success(client):
    response = client.post("/auth/register", json=_user_payload())

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["name"] == "Test User"
    assert data["is_active"] is True
    assert "id" in data
    # La respuesta nunca debe exponer la contraseña ni su hash
    assert "password" not in data
    assert "password_hash" not in data


def test_register_duplicate_email_returns_409(client):
    payload = _user_payload(email="dup@example.com")
    first = client.post("/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post("/auth/register", json=payload)
    # No se permite registrar dos veces el mismo email
    assert second.status_code == 409


def test_register_weak_password_returns_422(client):
    response = client.post(
        "/auth/register",
        json=_user_payload(email="weak@example.com", password="weakpass"),
    )

    # La validación de Pydantic rechaza contraseñas que no cumplen las reglas
    assert response.status_code == 422


def test_login_success_returns_token(client):
    client.post("/auth/register", json=_user_payload(email="login@example.com"))
    response = client.post(
        "/auth/login",
        json={"email": "login@example.com", "password": "Password123"},
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials_returns_401(client):
    client.post("/auth/register", json=_user_payload(email="badlogin@example.com"))
    response = client.post(
        "/auth/login",
        json={"email": "badlogin@example.com", "password": "WrongPassword1"},
    )

    # Credenciales incorrectas: no debe revelar si falló el email o la contraseña
    assert response.status_code == 401

def test_logout_revokes_token(client):
    client.post("/auth/register", json=_user_payload(email="logout@example.com"))
    login = client.post(
        "/auth/login",
        json={"email": "logout@example.com", "password": "Password123"},
    )
    token = login.json()["access_token"]

#Cabecera con el token
    headers = {"Authorization": f"Bearer {token}"}

    logout_response = client.post("/auth/logout", headers=headers)
    assert logout_response.status_code == 204

# El mismo token ya no debe funcionar tras el logout
    profile_response = client.get("/users/me/profile", headers=headers)
    assert profile_response.status_code == 401
    assert profile_response.json()["detail"] == "Token revocado."

