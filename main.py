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
        logging.StreamHandler()  # pour voir aussi dans la console
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='web/templates')
CORS(app)

graph_db = GraphDB()
task_mgr = TaskManager()

@app.route('/')
def index():
    logger.info("Accès à la page principale")
    return render_template('index.html')

@app.route('/api/graph')
def get_graph():
    data = graph_db.load()
    logger.info(f"API /graph : {len(data.get('nodes', []))} nœuds, {len(data.get('links', []))} liens")
    return jsonify(data)

@app.route('/api/pending')
def get_pending():
    tasks = task_mgr.get_pending()
    logger.info(f"API /pending : {len(tasks)} tâches en attente")
    return jsonify(tasks)

@app.route('/api/approve/<task_id>', methods=['POST'])
def approve(task_id):
    logger.info(f"Approbation demandée pour la tâche {task_id}")
    data = request.json or {}
    task = task_mgr.approve(task_id, reviewer=data.get('reviewer', 'test'))
    if task and task["type"] == "link_proposal":
        d = task["data"]
        added = graph_db.add_link(d["source"], d["target"], d["type"], d["label"])
        logger.info(f"Lien ajouté : {d['source']} -> {d['target']} ({d['type']})")
        return jsonify({"status": "approved", "link_added": added})
    logger.info(f"Tâche {task_id} approuvée (pas de lien)")
    return jsonify({"status": "approved"})

@app.route('/api/reject/<task_id>', methods=['POST'])
def reject(task_id):
    logger.info(f"Rejet demandé pour la tâche {task_id}")
    data = request.json or {}
    task_mgr.reject(task_id, reviewer=data.get('reviewer', 'test'))
    logger.info(f"Tâche {task_id} rejetée")
    return jsonify({"status": "rejected"})

if __name__ == '__main__':
    from config import PORT
    logger.info(f"Démarrage du serveur sur le port {PORT}")
    app.run(debug=True, port=PORT)
