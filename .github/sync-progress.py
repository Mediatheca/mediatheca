import json
import re
from pathlib import Path
from datetime import date
from urllib.request import urlopen

keys = ("analyse", "cahier", "architecture", "maquettes", "developpement", "tests", "publication")
estimates = ("mi-décembre 2026", "fin décembre 2026", "mi-janvier 2027", "fin janvier 2027", "février à avril 2027", "mai à juin 2027", "été 2027")
with urlopen("https://mediatheca.com/progress.json", timeout=30) as response:
    raw = response.read(65537)
if len(raw) > 65536:
    raise ValueError("Oversized progress document")
data = json.loads(raw)
updated = date.fromisoformat(data["updated"]).isoformat()
if set(data["stages"]) != set(keys) or set(data["estimates"]) != set(keys):
    raise ValueError("Unexpected stages")
if any(data["estimates"][k] != e for k, e in zip(keys, estimates)):
    raise ValueError("Public calendar changed; review required")
languages = {
    "fr": ("Avancement", "Phase | État | Échéance prévisionnelle", "Dernière mise à jour", ("Analyse fonctionnelle", "Cahier des charges", "Architecture technique", "Maquettes interactives", "Développement", "Tests et validation finale", "Première version publique"), {"active": "En cours", "done": "Terminé", "pending": "À venir"}, estimates, "[Site officiel et avancement]"),
    "en": ("Progress", "Phase | Status | Estimated date", "Last updated", ("Functional analysis", "Requirements", "Technical architecture", "Interactive mockups", "Development", "Testing and final validation", "First public release"), {"active": "In progress", "done": "Completed", "pending": "Upcoming"}, ("Mid-December 2026", "Late December 2026", "Mid-January 2027", "Late January 2027", "February to April 2027", "May to June 2027", "Summer 2027"), "[Official website and progress]"),
    "es": ("Avance", "Fase | Estado | Fecha estimada", "Última actualización", ("Análisis funcional", "Requisitos", "Arquitectura técnica", "Maquetas interactivas", "Desarrollo", "Pruebas y validación final", "Primera versión pública"), {"active": "En curso", "done": "Completado", "pending": "Pendiente"}, ("Mediados de diciembre de 2026", "Finales de diciembre de 2026", "Mediados de enero de 2027", "Finales de enero de 2027", "Febrero a abril de 2027", "Mayo a junio de 2027", "Verano de 2027"), "[Sitio oficial y avances]"),
}
path = Path("README.md")
content = path.read_text(encoding="utf-8")
for lang, (title, header, label, names, states, dates, anchor) in languages.items():
    start = f"<!-- progress:{lang}:start -->"
    end = f"<!-- progress:{lang}:end -->"
    rows = [start, f"### {title}", "", f"| {header} |", "| --- | --- | --- |"]
    for k, name, estimate in zip(keys, names, dates):
        rows.append(f"| {name} | {states[data['stages'][k]]} | {estimate} |")
    rows += ["", f"*{label}: {updated}*", end]
    block = "\n".join(rows)
    if start in content or end in content:
        if content.count(start) != 1 or content.count(end) != 1 or content.index(start) >= content.index(end):
            raise ValueError("Invalid progress markers")
        content = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, content, count=1, flags=re.S)
    else:
        if content.count(anchor) != 1:
            raise ValueError("Missing or ambiguous README anchor")
        content = content.replace(anchor, block + "\n\n" + anchor, 1)
path.write_text(content, encoding="utf-8")
