"""Cheap first step for scheduled runs: GitHub's free scheduler can start runs late or drop them, so the workflow
wakes every 2 hours and this decides whether today's posting slot is still open. Prints skip=true/false."""
import json, os
from datetime import datetime, timedelta, timezone

cfg = json.load(open('config.json'))
now = datetime.now(timezone.utc)
slot = now.replace(hour=cfg.get('post_hour_utc', 16), minute=cfg.get('post_minute_utc', 30), second=0, microsecond=0)
if slot > now: slot -= timedelta(days=1)
try:
    posted = json.load(open('posted.json')).get('posted', [])
except Exception:
    posted = []
done = cfg.get('paused', False) or any(datetime.fromisoformat(p['date']) >= slot for p in posted if p.get('date'))
print(f'slot {slot:%Y-%m-%d %H:%M} UTC  paused: {cfg.get("paused", False)}  skip: {done}')
with open(os.environ.get('GITHUB_OUTPUT', '/dev/null'), 'a') as f:
    f.write(f"skip={'true' if done else 'false'}\n")
