# -*- coding: utf-8 -*-
import re, sys, html as html_mod
import requests

URL = "https://radiohead.bandcamp.com/album/in-rainbows"
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
r = s.get(URL, timeout=30)
text = r.text
tid = "4260298729"
for m in list(re.finditer(tid, text))[:4]:
    a = max(0, m.start()-200)
    print("-----KONTEXT-----")
    print(text[a:m.start()+400].replace("\n", " ")[:700])
