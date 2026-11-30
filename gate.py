"""Decide se esta execução deve coletar.

O agendador grátis do GitHub pula muitas execuções, então ele "bate na porta" a cada 30 min
e este script só libera a coleta se a última foi há mais de MIN_GAP_MINUTES.
Execuções manuais (botão "Run workflow") sempre coletam.
"""
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

MIN_GAP_MINUTES = 165   # ~2h45: com batidas a cada 30 min, dá coleta a cada ~3h

db_path = Path(__file__).parent / "data" / "prices.db"
run, why = True, "primeira coleta"
if os.environ.get("GITHUB_EVENT_NAME") != "schedule":
    why = "execução manual"
elif db_path.exists():
    try:
        row = sqlite3.connect(db_path).execute(
            "SELECT v FROM kv WHERE k='last_collect'").fetchone()
    except sqlite3.Error:
        row = None
    if row:
        last = datetime.fromisoformat(row[0].replace("Z", "+00:00"))
        mins = (datetime.now(timezone.utc) - last).total_seconds() / 60
        run = mins >= MIN_GAP_MINUTES
        why = f"última coleta há {mins:.0f} min"

print(f"[gate] {'COLETAR' if run else 'pular'} ({why})")
with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
    f.write(f"run={'true' if run else 'false'}\n")
