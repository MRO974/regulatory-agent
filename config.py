import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PDF_DIR = os.path.join(DATA_DIR, "pdfs")
METADATA_FILE = os.path.join(DATA_DIR, "metadata.json")
GRAPH_FILE = os.path.join(DATA_DIR, "graph.json")
PENDING_FILE = os.path.join(DATA_DIR, "pending.json")
PORT = 5000
