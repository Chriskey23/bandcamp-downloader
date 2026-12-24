# -*- coding: utf-8 -*-
"""Untersucht die Struktur der freeDownloadPage (JSON-Blöcke, download-Links)."""
import html as h
import json
import re
from urllib.parse import parse_qs, urlparse

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
s = requests.Session()
s.headers.update({"User-Agent": UA})

page_url = "https://bandcamp.bandcamp.com/album/"
r = s.get(page_url, timeout=30)
text = h.unescape(r.text)
m = re.search(r'"freeDownloadPage":"(https://bandcamp\.com/download\?[^"]+)"', text)
free = m.group(1)
print("FREE:", free)
p2 = s.get(free, timeout=30).text
p2 = h.unescape(p2)

# Alle data-Attribute mit JSON
for am in re.finditer(r'data-([a-z-]+)="([^"]{0,120})', p2):
    print("ATTR:", am.group(1), "=", am.group(2)[:110])

# Nach "url"-Vorkommen suchen, jeweils Kontext zeigen
for um in list(re.finditer(r'"url":"([^"]+)"', p2))[:5]:
    print("URL-KONTEXT:", p2[max(0, um.start()-200):um.end()+50].replace("\n", " "))
    print("---")