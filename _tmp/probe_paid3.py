# -*- coding: utf-8 -*-
import re, sys, html as html_mod
import requests

URL = "https://radiohead.bandcamp.com/album/in-rainbows"
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
r = s.get(URL, timeout=30)
text = r.text
print("stream_redirect Vorkommen:", text.count("stream_redirect"))
for m in list(re.finditer(r'stream_redirect', text))[:2]:
    a = max(0, m.start()-300)
    print("-----KONTEXT-----")
    print(text[a:m.start()+500].replace("\\n", " ")[:900])
