# Probe 11: Kontext um /api/stream/1/refresh und FLAC im JS
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
for src in ['https://s4.bcbits.com/client-bundle/1/GlobalJS_2/web_components-ba929eb4c190a902d3516b647a86f62b.js',
            'https://s4.bcbits.com/client-bundle/1/trackpipe/tralbum-1a676442d48e155356d63d5e93a36218.js',
            'https://s4.bcbits.com/client-bundle/1/trackpipe/tralbum_templates-d0f0b030792ff4710097de8a4fb57262.js']:
    js = s.get(src, timeout=30).text
    print('=====', src.split('/')[-1])
    for m in list(re.finditer(r'stream/1/refresh', js))[:3]:
        print('REFRESH CTX:', js[max(0,m.start()-600):m.start()+600].replace('\n',' '))
        print()
    for m in list(re.finditer(r'flac', js, re.I))[:6]:
        print('FLAC CTX:', js[max(0,m.start()-200):m.start()+200].replace('\n',' '))
        print()
