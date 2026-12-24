# -*- coding: utf-8 -*-
import json, re, sys, html as html_mod
import requests

URL = sys.argv[1] if len(sys.argv) > 1 else "https://radiohead.bandcamp.com/album/in-rainbows"
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
r = s.get(URL, timeout=30)
print("HTTP", r.status_code, len(r.text))
text = html_mod.unescape(r.text)
idx = text.find('data-tralbum="')
info, _ = json.JSONDecoder().raw_decode(text[idx + len('data-tralbum="'):])
ti = info.get("trackinfo") or []
print("trackinfo count:", len(ti))
if ti:
    t0 = ti[0]
    print("t0 keys:", sorted(t0.keys()))
    print("t0 file keys:", sorted((t0.get("file") or {}).keys()))
    print("encodings_id:", t0.get("encodings_id"))
m = re.search(r'"freeDownloadPage":"(https://bandcamp\.com/download\?[^"]+)"', text)
print("freeDownloadPage:", (m.group(1)[:120] if m else None))
# Suche nach allen download-Links im HTML
encs = re.findall(r'[?&]enc=([a-z0-9\-]+)', text)
from collections import Counter
print("enc-Vorkommen:", Counter(encs))
