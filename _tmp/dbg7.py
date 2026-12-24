# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
fsig = "965d2c648fdc42407e7cf5bbcc6e0ede"
ts = "1798213972.0"
tid = "726196469"

# Variante 1: direkt
u1 = f"https://bandcamp.com/download/track?enc=flac&fsig={fsig}&id={tid}&ts={ts}"
r = s.get(u1, timeout=30)
print("direkt:", r.status_code, r.headers.get("Content-Type"), r.content[:8])

# Variante 2: statdownload -> retry_url
u2 = f"https://bandcamp.com/statdownload/track?enc=flac&fsig={fsig}&id={tid}&ts={ts}"
r2 = s.get(u2, timeout=30)
body = r2.text.strip()
import re, json
body = re.sub(r'^var\s+_statDL_result\s*=\s*', '', body).rstrip().rstrip(';')
for cand in (body, body.strip('{}"')):
    try:
        j = json.loads(cand); break
    except Exception:
        j = None
print("statdownload:", r2.status_code, str(j)[:300] if j else body[:200])
if isinstance(j, dict) and j.get("retry_url"):
    r3 = s.get(j["retry_url"], timeout=60, stream=True)
    head = r3.raw.read(8)
    print("retry_url:", r3.status_code, r3.headers.get("Content-Type"), head)
    r3.close()
