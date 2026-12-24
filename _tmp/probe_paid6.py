# -*- coding: utf-8 -*-
import re, sys, html as html_mod
import requests

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
r = s.get("https://radiohead.bandcamp.com/track/videotape?action=download", timeout=30)
print("HTTP", r.status_code, len(r.text))
text = html_mod.unescape(r.text)

# Alle stream_redirect / download URLs
urls = set(re.findall(r'https://[a-z0-9.]+\.bandcamp\.com/stream_redirect\?[^"\\ ]+', text))
for u in sorted(urls)[:10]:
    print("STREAM:", u[:220])

# Encodings
from collections import Counter
print("enc:", Counter(re.findall(r'[?&]enc=([a-z0-9\-]+)', text)))

# fsig / download?page
m = re.search(r'"freeDownloadPage":"([^"]+)"', text)
print("freeDownloadPage:", m.group(1)[:160] if m else None)
idx = text.find('data-tralbum="')
if idx >= 0:
    info, _ = __import__("json").JSONDecoder().raw_decode(text[idx + len('data-tralbum="'):])
    ti = (info.get("trackinfo") or [{}])[0]
    print("t0 file keys:", sorted((ti.get("file") or {}).keys()))
