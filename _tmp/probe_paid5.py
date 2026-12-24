# -*- coding: utf-8 -*-
import re, sys, hashlib
import requests

URL = "https://radiohead.bandcamp.com/album/in-rainbows"
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
r = s.get(URL, timeout=30)
text = r.text

# 1) Hypothese: t = md5(track_id + ts) bzw. Varianten
tid, ts, sig = "4260298729", "1798126538", "b0642fc886820d7694424ea92581236c6be2a8b3"
for combo in [tid+ts, ts+tid, tid+"|"+ts, ts+"|"+tid, tid+ts+"bandcamp", "track"+tid+ts]:
    print(combo[:30], hashlib.md5(combo.encode()).hexdigest() == sig)

# 2) Alle hrefs mit download
hrefs = set(re.findall(r'href="([^"]*download[^"]*)"', text))
for h in list(hrefs)[:15]:
    print("HREF:", h[:200])

# 3) Alle data-Attribute mit fsig
print("fsig Vorkommen:", text.count("fsig"))
m = re.search(r'fsig=([a-z0-9]+)[^"]*', text)
print("fsig:", m.group(0)[:120] if m else None)
