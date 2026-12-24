# -*- coding: utf-8 -*-
import html as h, re, sys
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
for u in ["https://bandcamp.bandcamp.com/track/warm-2", "https://bandcamp.bandcamp.com/album/"]:
    r = s.get(u, timeout=30, allow_redirects=True)
    text = h.unescape(r.text)
    idx = text.find("freeDownloadPage")
    print(u, "->", r.url)
    if idx < 0:
        print("   freeDownloadPage NICHT auf Seite")
        # suche aehnliche Schluessel
        for kw in ["downloadPage", "freeDownload", "/download?album_id"]:
            j = text.find(kw)
            print("   ", kw, ":", "ja" if j >= 0 else "nein")
    else:
        print("   Kontext:", text[idx:idx+220].replace("\n", " "))
