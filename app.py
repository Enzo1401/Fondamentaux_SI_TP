import os

from flask import Flask, jsonify, request

app = Flask(__name__)

# Version fonctionnelle de l'application (à changer pour livrer une V2)
VERSION = "1.0.0"

# Commit court injecté par le pipeline au moment du build (voir Dockerfile)
COMMIT = os.getenv("APP_VERSION", "dev")

# Base de données fictive en mémoire
VEHICULES = [
    {
        "plaque": "AA-123-BB",
        "marque": "Peugeot",
        "modele": "208",
        "proprietaire": {
            "nom": "Dupont",
            "prenom": "Jean",
            "adresse": "12 Rue de la Paix, 75002 Paris"
        },
        "numero_de_serie": "VF312345678901234"
    },
    {
        "plaque": "CC-456-DD",
        "marque": "Renault",
        "modele": "Clio",
        "proprietaire": {
            "nom": "Martin",
            "prenom": "Sophie",
            "adresse": "5 Avenue des Champs-Élysées, 75008 Paris"
        },
        "numero_de_serie": "VF198765432109876"
    }
]

# Route de contrôle de santé (requise pour la CI/CD)
@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200

# Route de version : version fonctionnelle + commit déployé
@app.route('/version', methods=['GET'])
def version():
    return jsonify({"version": VERSION, "commit": COMMIT}), 200

# Obtenir la liste de tous les véhicules
@app.route('/vehicules', methods=['GET'])
def get_vehicules():
    return jsonify({"vehicules": VEHICULES, "total": len(VEHICULES)}), 200

# Rechercher un véhicule par sa plaque d'immatriculation
@app.route('/vehicules/<plaque>', methods=['GET'])
def get_vehicule_by_plaque(plaque):
    vehicule = next((v for v in VEHICULES if v["plaque"].upper() == plaque.upper()), None)
    if vehicule:
        return jsonify(vehicule), 200
    return jsonify({"error": "Véhicule non trouvé"}), 404

# Ajouter un nouveau véhicule
@app.route('/vehicules', methods=['POST'])
def add_vehicule():
    data = request.get_json()

    # Vérification basique des champs requis
    required_fields = ["plaque", "marque", "modele", "proprietaire", "numero_de_serie"]
    if not data or not all(field in data for field in required_fields):
        return jsonify({"error": "Données incomplètes"}), 400

    # Vérification de la présence des sous-champs propriétaire
    prop = data.get("proprietaire", {})
    if not all(field in prop for field in ["nom", "prenom", "adresse"]):
        return jsonify({"error": "Informations du propriétaire incomplètes"}), 400

    VEHICULES.append(data)
    return jsonify({"message": "Véhicule ajouté avec succès", "vehicule": data}), 201

if __name__ == '__main__':
    # Écoute sur 0.0.0.0 pour une compatibilité Docker/conteneur.
    # Mode debug désactivé par défaut : le débogueur Werkzeug permet
    # d'exécuter du code à distance s'il est exposé.
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host='0.0.0.0', port=8000, debug=debug)
