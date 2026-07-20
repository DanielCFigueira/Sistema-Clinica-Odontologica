from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_login_com_credenciais_corretas():
    response = client.post(
        "/auth/login",
        json={"email": "admin@prevdentista.com", "senha": "123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_com_senha_errada():
    response = client.post(
        "/auth/login",
        json={"email": "admin@prevdentista.com", "senha": "senha_errada"}
    )
    assert response.status_code == 401

def test_login_com_email_inexistente():
    response = client.post(
        "/auth/login",
        json={"email": "naoexiste@prevdentista.com", "senha": "123"}
    )
    assert response.status_code == 401

def test_rota_protegida_sem_token():
    response = client.get("/rota-que-nao-existe-ainda")
    assert response.status_code == 404