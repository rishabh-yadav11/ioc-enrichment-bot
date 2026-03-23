import json
import csv
from typing import List, Dict
from pathlib import Path
from datetime import datetime
from jinja2 import Environment, FileSystemLoader
from app.models import EnrichmentRecord

def export_json(records: List[EnrichmentRecord], output_path: Path):
    data = [json.loads(r.model_dump_json()) for r in records]
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)

def export_csv(records: List[EnrichmentRecord], output_path: Path):
    if not records:
        return
        
    # Flatten structure for CSV
    rows = []
    for r in records:
        rows.append({
            "observable": r.observable,
            "type": r.observable_type,
            "risk_tag": r.risk_tag,
            "confidence_score": r.confidence_score,
            "org": r.ownership.org,
            "asn": r.network.asn,
            "country": r.geo.country,
            "verdict": r.reputation.verdict,
            "summary": r.summary
        })
        
    keys = rows[0].keys()
    with open(output_path, 'w', newline='') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(rows)

def export_html(records: List[EnrichmentRecord], output_path: Path):
    template_dir = Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("report.html")
    
    html_content = template.render(
        records=records,
        generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    )
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
