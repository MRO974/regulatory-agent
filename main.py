import os
import logging
from datetime import datetime
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from core.graph_db import GraphDB
from core.task_manager import TaskManager

# Création du dossier logs s'il n'existe pas
os.makedirs("logs", exist_ok=True)

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/app.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='web/templates')
CORS(app)

# ========== DONNÉES EN DUR POUR TEST ==========
HARDCODED_GRAPH = {
    "nodes": [
        {"id": "RGPD", "title": "RGPD", "ref": "RGPD", "theme": "numerique", "weight": 95},
        {"id": "NIS2", "title": "NIS2", "ref": "NIS2", "theme": "numerique", "weight": 85},
        {"id": "ANSSI", "title": "ANSSI", "ref": "ANSSI", "theme": "numerique", "weight": 80}
    ],
    "links": [
        {"source": "RGPD", "target": "NIS2", "type": "se_chevauche", "label": "RGPD / NIS2"},
        {"source": "RGPD", "target": "ANSSI", "type": "cite", "label": "ANSSI renforce RGPD"}
    ]
}

HARDCODED_PENDING = [
    {
        "id": "task1",
        "type": "link_proposal",
        "data": {"source": "RGPD", "target": "NIS2", "type": "se_chevauche", "label": "RGPD / NIS2 : cybersécurité"},
        "priority": 2,
        "status": "pending"
    },
    {
        "id": "task2",
        "type": "link_proposal",
        "data": {"source": "RGPD", "target": "ANSSI", "type": "cite", "label": "ANSSI renforce RGPD"},
        "priority": 1,
        "status": "pending"
    },
    {
        "id": "task3",
        "type": "pending_alert",
        "data": {"ref": "RGPD", "title": "RGPD", "summary": "Nouvel article 32 renforcé."},
        "priority": 1,
        "status": "pending"
    }
]

# ========== ROUTES ==========
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/graph')
def get_graph():
    # Retourne les données en dur (pour test)
    logger.info("📊 /api/graph appelée - retourne données en dur")
    return jsonify(HARDCODED_GRAPH)

@app.route('/api/pending')
def get_pending():
    logger.info("📋 /api/pending appelée - retourne données en dur")
    return jsonify(HARDCODED_PENDING)

@app.route('/api/approve/<task_id>', methods=['POST'])
def approve(task_id):
    # Pour l'instant, on simule une approbation
    logger.info(f"✅ Approbation demandée pour {task_id}")
    return jsonify({"status": "approved"})

@app.route('/api/reject/<task_id>', methods=['POST'])
def reject(task_id):
    logger.info(f"❌ Rejet demandé pour {task_id}")
    return jsonify({"status": "rejected"})

if __name__ == '__main__':
    logger.info("🚀 Démarrage du serveur sur http://127.0.0.1:5000")
    app.run(debug=True, port=5000, host='127.0.0.1')
