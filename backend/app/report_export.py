import csv
from html import escape
from io import StringIO

from .calendar import display_time


def export_rows(record):
    yield "Household", record["household_name"]
    if record.get("area"):
        yield "Area", record["area"]
    yield "Visit date", record.get("visit_day") or ""
    for observation in record.get("observations", []):
        yield f"Observation ({observation['reported_by']})", observation["text_en"]
    visited = record.get("health_centre_visited")
    if visited is not None:
        yield "Health centre visited", "Yes" if visited else "No"
    if task := record.get("followup"):
        yield "Follow-up", display_time(task["due_at_utc"])
        yield "Follow-up status", task["status"]
    yield "Record ID", record["_id"]


def spreadsheet(record):
    def cell(value):
        text = str(value)
        return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text

    buffer = StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Field", "Value"])
    writer.writerows((label, cell(value)) for label, value in export_rows(record))
    return "\ufeff" + buffer.getvalue()


def printable(record):
    rows = "".join(
        f"<dt>{escape(label)}</dt><dd>{escape(str(value))}</dd>"
        for label, value in export_rows(record)
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AshaSathi visit report</title>
<style>
@font-face{{font-family:Malayalam;src:url('/assets/assets/fonts/NotoSansMalayalam.ttf')}}
@font-face{{font-family:Devanagari;src:url('/assets/assets/fonts/NotoSansDevanagari.ttf')}}
body{{max-width:720px;margin:32px auto;padding:0 20px;font:16px/1.6 system-ui,Malayalam,Devanagari,sans-serif;color:#0B0B0B}}
h1{{font:normal 36px Georgia,serif}}dt{{font-weight:700;margin-top:12px}}dd{{margin:0;overflow-wrap:anywhere}}
button{{background:#0B0B0B;color:white;border:0;border-radius:8px;padding:12px 16px;font:inherit}}
@media print{{button{{display:none}}}}
</style></head><body><main><p>AshaSathi</p><h1>Visit report</h1>
<button type="button" onclick="window.print()">Print / Save as PDF</button>
<dl>{rows}</dl></main></body></html>"""
