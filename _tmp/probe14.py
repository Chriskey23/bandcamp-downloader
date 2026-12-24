# Probe 14: Download-Bezug im web_components-JS + Seiten-HTML
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
js = s.get('https://s4.bcbits.com/client-bundle/1/GlobalJS_2/web_components-ba929eb4c190a902d3516b647a86f62b.js', timeout=30).text
print('SIZE', len(js))
apis = sorted(set(re.findall(r'["\'](?:/api/[^"\']+)["\']', js)))
print('APIs:')
for a in apis: print('  ', a)
for pat in ['download_panel', 'downloadPanel', '/download', 'encodings']:
    ms = list(re.finditer(re.escape(pat), js))
    print(f'--- {pat}: {len(ms)} Treffer')
    for m in ms[:5]:
        print('CTX:', js[max(0,m.start()-250):m.start()+250].replace('\n',' '))
        print()
