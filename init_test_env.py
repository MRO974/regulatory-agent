import os
import json
import uuid
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from config import DATA_DIR, PDF_DIR, METADATA_FILE, GRAPH_FILE, PENDING_FILE

CONTENTS = {
    "ASS-001": "Recommandation AXA - Sécurité des machines (2024)\n\nArticle 3 : Dispositifs d'arrêt d'urgence.\nLes machines doivent être équipées de dispositifs d'arrêt d'urgence conformes à la norme EN 13849.",
    "SECU-001": "Règlement (UE) 2023/1230 sur les machines\n\nArticle 10 : Obligations des fabricants.\nLe fabricant doit réaliser une analyse des risques complète.",
    "SANTE-001": "Code du travail - Articles R.4312-1\n\nArticle R.4312-1 : L'employeur prend les mesures nécessaires pour assurer la sécurité.",
    "NUM-001": "RGPD (UE) 2016/679\n\nArticle 32 : Sécurité des données.\nLe responsable doit mettre en œuvre des mesures techniques.",
    "ENV-001": "Nomenclature ICPE - Rubrique 2510\n\nLes installations de combustion de puissance supérieure à 2 MW sont soumises à déclaration."
}

def generate_pdfs():
    os.makedirs(PDF_DIR, exist_ok=True)
    for ref, text in CONTENTS.items():
        path = os.path.join(PDF_DIR, f"{ref}.pdf")
        c = canvas.Canvas(path, pagesize=letter)
        width, height = letter
        y = height - 40
        lines = simpleSplit(text, "Helvetica", 12, width - 80)
        for line in lines:
            c.drawString(40, y, line)
            y -= 16
        c.save()
        print(f"PDF généré : {path}")

def init():
    os.makedirs(DATA_DIR, exist_ok=True)
    generate_pdfs()

    metadata = {
        "texts": {
            "ASS-001": {"ref": "ASS-001", "title": "Recommandation AXA", "source": "assurance", "theme": "assurances", "date_maj": "2024-06-01", "type": "recommandation"},
            "SECU-001": {"ref": "SECU-001", "title": "Règlement Machines 2023/1230", "source": "eurlex", "theme": "securite", "date_maj": "2024-03-01", "type": "obligation"},
            "SANTE-001": {"ref": "SANTE-001", "title": "Code du travail", "source": "legifrance", "theme": "sante", "date_maj": "2025-12-01", "type": "obligation"},
            "NUM-001": {"ref": "NUM-001", "title": "RGPD", "source": "eurlex", "theme": "numerique", "date_maj": "2026-08-03", "type": "obligation"},
            "ENV-001": {"ref": "ENV-001", "title": "ICPE Nomenclature", "source": "ineris", "theme": "environnement", "date_maj": "2024-11-20", "type": "obligation"}
        },
        "weights": {"ASS-001": 65, "SECU-001": 90, "SANTE-001": 85, "NUM-001": 95, "ENV-001": 88}
    }
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)

    graph = {
        "nodes": [
            {"id": "ASS-001_art3", "ref": "ASS-001", "article": "art3", "title": "Recommandation AXA", "text": "Arrêt d'urgence", "theme": "assurances", "weight": 65, "source": "assurance"},
            {"id": "SECU-001_art10", "ref": "SECU-001", "article": "art10", "title": "Règlement Machines", "text": "Analyse des risques", "theme": "securite", "weight": 90, "source": "eurlex"},
            {"id": "SANTE-001_R4312", "ref": "SANTE-001", "article": "R4312", "title": "Code du travail", "text": "Obligations employeur", "theme": "sante", "weight": 85, "source": "legifrance"},
            {"id": "NUM-001_art32", "ref": "NUM-001", "article": "art32", "title": "RGPD", "text": "Sécurité données", "theme": "numerique", "weight": 95, "source": "eurlex"},
            {"id": "ENV-001_rub2510", "ref": "ENV-001", "article": "rub2510", "title": "ICPE", "text": "Installations combustion", "theme": "environnement", "weight": 88, "source": "ineris"}
        ],
        "links": [
            {"source": "ASS-001_art3", "target": "SECU-001_art10", "type": "se_chevauche", "label": "Sécurité machines"}
        ]
    }
    with open(GRAPH_FILE, 'w') as f:
        json.dump(graph, f, indent=2)

    pending = [
        {
            "id": str(uuid.uuid4()),
            "type": "link_proposal",
            "data": {"source": "SECU-001_art10", "target": "SANTE-001_R4312", "type": "se_chevauche", "label": "Les deux parlent de sécurité", "proposed_by": "IA"},
            "status": "pending",
            "priority": 1,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None,
            "reviewed_by": None,
            "comment": None
        },
        {
            "id": str(uuid.uuid4()),
            "type": "pending_alert",
            "data": {"ref": "NUM-001", "title": "RGPD", "change_date": "2026-08-03", "effective_date": "2026-08-03", "summary": "Nouvel article 32 renforcé."},
            "status": "pending",
            "priority": 1,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None,
            "reviewed_by": None,
            "comment": None
        }
    ]
    with open(PENDING_FILE, 'w') as f:
        json.dump(pending, f, indent=2)

    print("✅ Jeu de test initialisé avec succès !")

if __name__ == "__main__":
    init()
