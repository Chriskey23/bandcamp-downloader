# -*- coding: utf-8 -*-
import html as h, re, sys
from urllib.parse import urlparse, parse_qs
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
r = s.get("https://bandcamp.com/download?fsig=37ffd7a9d67ab0c44ddb51053d7b5904&id=162912105&ts=1798127426.3853773461&type=album", timeout=30)
page = h.unescape(r.text)
urls = re.findall(r'"url":"(https://[a-z0-9.]+\.bandcamp\.com/download/(?:track|album)\?[^"]+)"', page)
for u in urls:
    q = parse_qs(urlparse(u).query)
    print(urlparse(u).path, q.get("enc",[""])[0], "id=", q.get("id",[""])[0])
