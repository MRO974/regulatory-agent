from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from core.graph_db import GraphDB
from core.task_manager import TaskManager

app = Flask(__name__, template_folder='web/templates')
CORS(app)

graph_db = GraphDB()
task_mgr = TaskManager()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/graph')
def get_graph():
    return jsonify(graph_db.load())

@app.route('/api/pending')
def get_pending():
    return jsonify(task_mgr.get_pending())

@app.route('/api/approve/<task_id>', methods=['POST'])
def approve(task_id):
    data = request.json or {}
    task = task_mgr.approve(task_id, reviewer=data.get('reviewer', 'test'))
    if task and task["type"] == "link_proposal":
        d = task["data"]
        graph_db.add_link(d["source"], d["target"], d["type"], d["label"])
        return jsonify({"status": "approved", "link_added": True})
    return jsonify({"status": "approved"})

@app.route('/api/reject/<task_id>', methods=['POST'])
def reject(task_id):
    data = request.json or {}
    task_mgr.reject(task_id, reviewer=data.get('reviewer', 'test'))
    return jsonify({"status": "rejected"})

if __name__ == '__main__':
    from config import PORT
    app.run(debug=True, port=PORT)
