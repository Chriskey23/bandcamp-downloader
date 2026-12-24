# -*- coding: utf-8 -*-
"""Testet retry_url aus statdownload und erneut statdownload damit."""
import json
import re

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
s = requests.Session()
s.headers.update({"User-Agent": UA})

retry = "https://popplers5.bandcamp.com/download/album?enc=flac&fsig=53afa7e28079c9a6810a1f7b9b3778ef&id=162912105&ts=1798127197.4033419922"

r = s.get(retry, stream=True, timeout=30)
head = next(r.iter_content(16), b"")
print("retry_url direkt ->", r.status_code, r.headers.get("Content-Type"), head[:8])
r.close()

# statdownload mit den frischen Parametern + .rand
retry2 = retry + "&.rand=123456&.vrs=1"
r = s.get(retry2, timeout=30)
print("statdownload+rand ->", r.status_code, r.text[:300])

# Versuch: retry_url als Basis fuer statdownload (fsig/ts uebernehmen)
m = re.search(r"fsig=([a-f0-9]+)", retry)
fsig = m.group(1)
m2 = re.search(r"ts=([\d.]+)", retry)
ts = m2.group(1)
url = f"https://popplers5.bandcamp.com/statdownload/album?enc=flac&fsig={fsig}&id=162912105&ts={ts}&.rand=999&.vrs=1"
r = s.get(url, timeout=30)
print("statdownload frisch ->", r.status_code, r.text[:300])