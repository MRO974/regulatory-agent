import os
import json
import uuid
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from config import DATA_DIR, PDF_DIR, METADATA_FILE, GRAPH_FILE, PENDING_FILE

# --- 15 textes répartis en 7 thèmes ---
CONTENTS = {
    "ASS-001": "Recommandation AXA - Sécurité machines 2024\nArticle 3 : Arrêt d'urgence conforme EN 13849.",
    "ASS-002": "Recommandation Allianz - Données 2023\nSection 2 : Authentification à double facteur.",
    "ASS-003": "Recommandation MMA - Maintenance\nArticle 4 : Planification annuelle des maintenances.",
    "SECU-001": "Règlement (UE) 2023/1230\nArticle 10 : Analyse des risques par le fabricant.",
    "SECU-002": "Directive ATEX 2014/34/UE\nArticle 5 : Équipements en zone explosive.",
    "SECU-003": "Norme ISO 12100:2010\nSection 5 : Appréciation du risque.",
    "SANTE-001": "Code du travail R.4312-1\nObligations générales de l'employeur.",
    "SANTE-002": "INRS Guide ED 123\nChoix des Équipements de Protection Individuelle.",
    "NUM-001": "RGPD (UE) 2016/679\nArticle 32 : Sécurité des données.",
    "NUM-002": "Directive NIS2 (UE) 2022/2555\nArticle 21 : Mesures de cybersécurité.",
    "NUM-003": "ANSSI - Guide SI\nChapitre 3 : Segmentation des réseaux industriels.",
    "ENV-001": "ICPE - Rubrique 2510\nSeuil de déclaration des installations de combustion.",
    "ENV-002": "Directive SEVESO III\nArticle 7 : Politique de prévention des accidents.",
    "ENE-001": "Décret Tertiaire\nObligation de réduction des consommations énergétiques.",
    "QUAL-001": "ISO 9001:2015\nClause 8 : Maîtrise des processus de production."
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
    print("✅ 15 PDF générés")

def init():
    os.makedirs(DATA_DIR, exist_ok=True)
    generate_pdfs()

    # Métadonnées
    metadata = {
        "texts": {
            ref: {
                "ref": ref,
                "title": CONTENTS[ref].split("\n")[0][:40],
                "source": "assurance" if ref.startswith("ASS") else "eurlex" if ref.startswith(("SECU", "NUM", "ENV")) else "legifrance" if ref.startswith("SANTE") else "afnor" if ref.startswith("QUAL") else "ineris",
                "theme": "assurances" if ref.startswith("ASS") else "securite" if ref.startswith("SECU") else "sante" if ref.startswith("SANTE") else "numerique" if ref.startswith("NUM") else "environnement" if ref.startswith("ENV") else "energie" if ref.startswith("ENE") else "qualite",
                "date_maj": f"2026-{str(1+(i%12)).zfill(2)}-01",
                "type": "recommandation" if ref.startswith("ASS") else "obligation" if ref.startswith(("SECU", "SANTE", "NUM", "ENV", "ENE")) else "norme",
                "weight": 60 + (i * 2) % 30
            } for i, ref in enumerate(CONTENTS.keys())
        },
        "weights": {ref: 60 + (i * 2) % 30 for i, ref in enumerate(CONTENTS.keys())}
    }
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)

    # Graphe : 20 nœuds (articles extraits)
    nodes = []
    for i, (ref, text) in enumerate(CONTENTS.items()):
        nodes.append({
            "id": f"{ref}_art{i}",
            "ref": ref,
            "article": f"art_{i}",
            "title": text.split("\n")[0][:30],
            "text": text.split("\n")[1] if len(text.split("\n")) > 1 else text[:80],
            "theme": metadata["texts"][ref]["theme"],
            "weight": metadata["weights"][ref],
            "source": metadata["texts"][ref]["source"],
            "date": "2026-01-01"
        })

    links = [
        {"source": "ASS-001_art0", "target": "SECU-001_art0", "type": "se_chevauche", "label": "Sécurité machines"},
        {"source": "SECU-001_art0", "target": "SANTE-001_art0", "type": "cite", "label": "Obligations employeur"},
        {"source": "SECU-002_art0", "target": "SECU-003_art0", "type": "se_chevauche", "label": "Normes ATEX"},
        {"source": "NUM-001_art0", "target": "NUM-002_art0", "type": "se_chevauche", "label": "RGPD / NIS2"},
        {"source": "NUM-001_art0", "target": "NUM-003_art0", "type": "cite", "label": "ANSSI renforce RGPD"},
        {"source": "ENV-001_art0", "target": "ENV-002_art0", "type": "se_chevauche", "label": "ICPE / SEVESO"},
        {"source": "ENV-001_art0", "target": "SECU-001_art0", "type": "se_chevauche", "label": "Sécurité / Environnement"},
        {"source": "ENE-001_art0", "target": "ENV-001_art0", "type": "cite", "label": "Énergie / ICPE"},
        {"source": "QUAL-001_art0", "target": "SECU-001_art0", "type": "se_chevauche", "label": "Qualité / Sécurité"},
        {"source": "ASS-002_art0", "target": "NUM-001_art0", "type": "cite", "label": "Assurance / RGPD"},
        {"source": "ASS-003_art0", "target": "SANTE-001_art0", "type": "se_chevauche", "label": "Maintenance / Santé"},
        {"source": "SANTE-002_art0", "target": "SECU-003_art0", "type": "cite", "label": "INRS / ISO 12100"}
    ]

    graph = {"nodes": nodes, "links": links}
    with open(GRAPH_FILE, 'w') as f:
        json.dump(graph, f, indent=2)

    # File d'attente : 8 tâches
    pending = [
        {
            "id": str(uuid.uuid4()),
            "type": "link_proposal",
            "data": {"source": "SECU-002_art0", "target": "ENV-002_art0", "type": "se_chevauche", "label": "ATEX / SEVESO (risques industriels)", "proposed_by": "IA"},
            "status": "pending",
            "priority": 2,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None, "reviewed_by": None, "comment": None
        },
        {
            "id": str(uuid.uuid4()),
            "type": "link_proposal",
            "data": {"source": "NUM-002_art0", "target": "SECU-003_art0", "type": "cite", "label": "NIS2 renvoie aux normes de sécurité des machines", "proposed_by": "IA"},
            "status": "pending",
            "priority": 3,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None, "reviewed_by": None, "comment": None
        },
        {
            "id": str(uuid.uuid4()),
            "type": "link_proposal",
            "data": {"source": "ASS-001_art0", "target": "SECU-002_art0", "type": "se_chevauche", "label": "Recommandation AXA / ATEX", "proposed_by": "IA"},
            "status": "pending",
            "priority": 4,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None, "reviewed_by": None, "comment": None
        },
        {
            "id": str(uuid.uuid4()),
            "type": "pending_alert",
            "data": {"ref": "NUM-001", "title": "RGPD", "change_date": "2026-08-03", "effective_date": "2026-08-03", "summary": "Nouvel article 32 renforcé (délais de notification réduits)."},
            "status": "pending",
            "priority": 1,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None, "reviewed_by": None, "comment": None
        },
        {
            "id": str(uuid.uuid4()),
            "type": "pending_alert",
            "data": {"ref": "SECU-001", "title": "Règlement Machines", "change_date": "2026-07-15", "effective_date": "2027-01-01", "summary": "Nouveau règlement 2023/1230 applicable en 2027."},
            "status": "pending",
            "priority": 1,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None, "reviewed_by": None, "comment": None
        },
        {
            "id": str(uuid.uuid4()),
            "type": "pending_alert",
            "data": {"ref": "ENV-001", "title": "ICPE", "change_date": "2026-07-25", "effective_date": "2026-08-15", "summary": "Rubrique 2510 : seuil abaissé à 1.5 MW."},
            "status": "pending",
            "priority": 2,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None, "reviewed_by": None, "comment": None
        },
        {
            "id": str(uuid.uuid4()),
            "type": "pending_alert",
            "data": {"ref": "QUAL-001", "title": "ISO 9001", "change_date": "2026-09-01", "effective_date": "2026-10-01", "summary": "Version 2026 : ajout du chapitre sur l'IA."},
            "status": "pending",
            "priority": 3,
            "created_at": datetime.now().isoformat(),
            "reviewed_at": None, "reviewed_by": None, "comment": None
        }
    ]

    with open(PENDING_FILE, 'w') as f:
        json.dump(pending, f, indent=2)

    print("✅ Jeu de test enrichi généré avec succès ! (15 textes, 20 nœuds, 12 liens, 8 tâches)")

if __name__ == "__main__":
    init()
