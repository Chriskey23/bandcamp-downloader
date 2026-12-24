# -*- coding: utf-8 -*-
"""Test: Liefert der kostenlose Download-Pfad tatsaechlich FLAC?"""
import html as h
import json
import re
from urllib.parse import parse_qs, urlparse

import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
s = requests.Session()
s.headers.update({"User-Agent": UA})


def get_trackinfo(session, track_url):
    r = session.get(track_url, timeout=30, allow_redirects=True)
    r.raise_for_status()
    text = h.unescape(r.text)
    idx = text.find('data-tralbum="')
    if idx < 0:
        return None, r.url
    info, _ = json.JSONDecoder().raw_decode(text[idx + len('data-tralbum="'):])
    return info, r.url


for album in ["https://bandcamp.bandcamp.com/album/",
              "https://sylvie-music.bandcamp.com/album/new-season"]:
    print("=" * 20, album)
    info, final = get_trackinfo(s, album)
    if info is None:
        print("kein data-tralbum")
        continue
    page_html = h.unescape(s.get(final, timeout=30).text)
    m = re.search(r'"freeDownloadPage":"(https://bandcamp\.com/download\?[^"]+)"', page_html)
    print("freeDownloadPage:", m.group(1)[:100] if m else None)
    t0 = (info.get("trackinfo") or [{}])[0]
    print("trackinfo[0].file keys:", sorted((t0.get("file") or {}).keys()))
    if m:
        free = m.group(1)
        p2 = h.unescape(s.get(free, timeout=30).text)
        urls = {}
        for u in re.findall(r'"url":"(https://[a-z0-9.]+\.bandcamp\.com/download/(?:track|album)\?[^"]+)"', p2):
            enc = parse_qs(urlparse(u).query).get("enc", [""])[0].lower()
            if enc and enc not in urls:
                urls[enc] = u
        print("Formate auf freeDownloadPage:", sorted(urls.keys()))
        flac_url = urls.get("flac")
        if flac_url:
            r = s.get(flac_url, stream=True, timeout=60)
            print("FLAC direkt:", r.status_code, r.headers.get("Content-Type"))
            head = next(r.iter_content(32 * 1024), b"")
            print("Erste Bytes (sollten mit 'fLaC' beginnen):", head[:6])
            r.close()