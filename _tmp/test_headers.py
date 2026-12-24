# -*- coding: utf-8 -*-
"""Findet eine Variante, mit der die FLAC-URL von popplers5 funktioniert."""
import re

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
s = requests.Session()
s.headers.update({"User-Agent": UA})

flac = "https://popplers5.bandcamp.com/download/album?enc=flac&fsig=4cc373bd898c4fe3223eb399245b430a&id=162912105&ts=1798127114.0"

versuche = [
    ("direkt", {}),
    ("Referer bandcamp.com", {"Referer": "https://bandcamp.com/"}),
    ("Referer Artist", {"Referer": "https://bandcamp.bandcamp.com/"}),
    ("X-Requested-With", {"X-Requested-With": "XMLHttpRequest"}),
    ("Accept */*", {"Accept": "*/*"}),
]
for name, extra in versuche:
    try:
        r = s.get(flac, headers=extra, stream=True, timeout=30)
        head = next(r.iter_content(16), b"")
        print(name, "->", r.status_code, r.headers.get("Content-Type"), head[:8])
        r.close()
    except Exception as e:
        print(name, "-> FEHLER", e)

# statdownload-Variante mit neuem fsig
base = "https://popplers5.bandcamp.com/statdownload/album?enc=flac&fsig=4cc373bd898c4fe3223eb399245b430a&id=162912105&ts=1798127114.0"
for name, extra in [("statdownload", {}), ("statdownload Referer", {"Referer": "https://bandcamp.com/"})]:
    try:
        r = s.get(base, headers=extra, timeout=30)
        print(name, "->", r.status_code, r.text[:200])
    except Exception as e:
        print(name, "-> FEHLER", e)