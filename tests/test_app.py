import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

# Test 1 : Contrôle de disponibilité /health
def test_health(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}

# Test 2 : Route métier /vehicules
def test_get_vehicules(client):
    response = client.get('/vehicules')
    assert response.status_code == 200
    data = response.get_json()
    assert "vehicules" in data
    assert len(data["vehicules"]) >= 2

# Test 3 : Recherche par plaque d'immatriculation
def test_get_vehicule_by_plaque(client):
    response = client.get('/vehicules/AA-123-BB')
    assert response.status_code == 200
    assert response.get_json()["marque"] == "Peugeot"

# Test 4 : Route inexistante (Erreur 404)
def test_not_found(client):
    response = client.get('/route-inconnue')
    assert response.status_code == 404