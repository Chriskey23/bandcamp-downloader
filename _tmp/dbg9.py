# -*- coding: utf-8 -*-
import sys, zipfile, io
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
free_url = bd.get_free_download_url(s, "https://bandcamp.bandcamp.com/album/you-re-getting-warm")
urls = bd.get_download_urls(s, free_url)
fmt, dl = bd.pick_format(urls)

r = s.get(dl, timeout=120)
print("Status:", r.status_code, "CT:", r.headers.get("Content-Type"), "Len:", len(r.content))
data = r.content
print("Magic:", data[:4])
zf = zipfile.ZipFile(io.BytesIO(data))
for i in zf.infolist():
    print("  ENTRY:", i.filename, i.file_size)
names = [n for n in zf.namelist() if not n.endswith("/")]
for n in names[:3]:
    print("  HEAD", n, zf.read(n)[:4])
