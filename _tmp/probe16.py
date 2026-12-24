# Probe 16: Handler für .download-link in allen Page-Skripten finden
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
r = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30)
srcs = re.findall(r'<script[^>]+src="([^"]+)"', r.text)
print('Scripts:', len(srcs))
for src in srcs:
    if 'bcbits' not in src: continue
    js = s.get(src, timeout=30).text
    hits = []
    for pat in ['download-link', 'downloadInfo', '/api/tralbum', 'download?']:
        n = len(re.findall(re.escape(pat), js))
        if n: hits.append(f'{pat} x{n}')
    if hits:
        print(src.split('/')[-1], '->', hits)
        for m in list(re.finditer(r'download-link', js))[:3]:
            print('CTX:', js[max(0,m.start()-300):m.start()+500].replace('\n',' '))
            print()
