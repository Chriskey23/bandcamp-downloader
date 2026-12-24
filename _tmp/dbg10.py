# -*- coding: utf-8 -*-
import sys, zipfile, io, re, json
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
free_url = bd.get_free_download_url(s, "https://bandcamp.bandcamp.com/album/you-re-getting-warm")
urls = bd.get_download_urls(s, free_url)
fmt, dl = bd.pick_format(urls)
print("gewaehlt:", fmt)

# statdownload-Variante
stat_url = re.sub(r'/download/(track|album)', r'/statdownload/\1', dl)
body = s.get(stat_url, timeout=60).text.strip()
body = re.sub(r'^var\s+_statDL_result\s*=\s*', '', body).rstrip().rstrip(';')
j = json.loads(body.strip('{}"'))
retry = j.get("retry_url")
print("retry_url:", (retry or "")[:100])
r = s.get(retry, timeout=180)
print("Status:", r.status_code, "CT:", r.headers.get("Content-Type"), "Len:", len(r.content))
data = r.content
print("Magic:", data[:4])
zf = zipfile.ZipFile(io.BytesIO(data))
for i in zf.infolist()[:25]:
    print("  ENTRY:", i.filename, i.file_size)
names = [n for n in zf.namelist() if not n.endswith("/")]
for n in names[:3]:
    print("  HEAD", repr(n), zf.read(n)[:4])
