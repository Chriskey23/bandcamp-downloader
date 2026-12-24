# -*- coding: utf-8 -*-
import sys, zipfile, io
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
free_url = bd.get_free_download_url(s, "https://bandcamp.bandcamp.com/album/you-re-getting-warm")
print("freeDownloadPage:", bool(free_url))
urls = bd.get_download_urls(s, free_url)
fmt, dl = bd.pick_format(urls)
print("gewaehlt:", fmt)

data = bd.fetch_audio(s, dl)
print("Bytes:", len(data), "Magic:", data[:4])
zf = zipfile.ZipFile(io.BytesIO(data))
names = zf.namelist()
print("Eintraege:", names[:20])
for n in names:
    if not n.endswith("/"):
        head = zf.read(n)[:4]
        print("  ", n, "->", head)
