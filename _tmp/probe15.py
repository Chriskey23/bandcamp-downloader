# Probe 15: Seiten-HTML nach download-Bezug durchsuchen
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session, get_trackinfo

s = make_session()
r = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30)
html = r.text
print('SIZE', len(html))
for pat in ['download', 'flac', 't4.bcbits']:
    ms = list(re.finditer(pat, html, re.I))
    print(f'--- {pat}: {len(ms)} Treffer')
    seen = set()
    for m in ms[:40]:
        ctx = html[max(0,m.start()-150):m.start()+200].replace('\n',' ')
        key = ctx[:80]
        if key in seen: continue
        seen.add(key)
        print('CTX:', ctx)
        print()
