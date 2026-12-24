# -*- coding: utf-8 -*-
import html as h, re, sys, json
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
r = s.get("https://bandcamp.bandcamp.com/track/warm-2", timeout=30)
text = h.unescape(r.text)
# Suche nach Album-URL-Mustern
for kw in ['"album_url"', 'tralbum_data', '/album/', 'albumPage']:
    j = text.find(kw)
    print(kw, "->", j if j >= 0 else "nein")
# href-Links auf /album/
links = set(re.findall(r'href="([^"]*?/album/[^"]*?)"', text))
print("Album-Links:", list(links)[:10])
# im tralbum-JSON: Schluessel mit 'album'
idx = text.find('data-tralbum="')
info, _ = json.JSONDecoder().raw_decode(text[idx + len('data-tralbum="'):])
keys = [k for k in info.keys() if "album" in k.lower() or "url" in k.lower()]
print("tralbum-keys:", keys)
for k in keys:
    print("  ", k, "=", str(info[k])[:120])
