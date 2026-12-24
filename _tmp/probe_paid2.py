# -*- coding: utf-8 -*-
import json, re, sys, html as html_mod
import requests

URL = sys.argv[1] if len(sys.argv) > 1 else "https://radiohead.bandcamp.com/album/in-rainbows"
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
r = s.get(URL, timeout=30)
text = html_mod.unescape(r.text)

# 1) stream_redirect URLs im HTML
for m in re.finditer(r'https://[a-z0-9.]+\.bandcamp\.com/stream_redirect\?[^"\\ ]+', text):
    u = m.group(0)
    if "track_id=" in u:
        print("STREAM:", u[:250]); break

# 2) data-audiourl
m = re.search(r'data-audiourl="([^"]*)"', text)
print("audiourl raw:", (m.group(1)[:400] if m else None))

# 3) JSON-Blöcke mit ts= und track_id=
pairs = set(re.findall(r'track_id=(\d+)[^"]*?ts=([a-z0-9]+)', text))
print("ts-Paare:", list(pairs)[:3])

# 4) Suche nach "encodings" arrays / download options im HTML
for pat in [r'"download_opts[^"]*"', r'encodings[^"]{0,80}', r'"encodings"\s*:\s*\[[^\]]*\]']:
    ms = re.findall(pat, text)
    if ms:
        print(pat[:20], "->", ms[:5])
