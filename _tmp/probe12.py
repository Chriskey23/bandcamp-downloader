# Probe 12: /api/stream/1/refresh mit modifizierter (flac-)URL testen
import sys, urllib.parse
sys.path.insert(0, '.')
from bandcamp_downloader import make_session, get_trackinfo

s = make_session()
info, final_url = get_trackinfo(s, 'https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2')
base = info['trackinfo'][0]['file']['mp3-128']
print('base:', base[:120])

for enc in ['flac', 'wav', 'aac', 'alac', 'mp3-320']:
    u = base.replace('/mp3-128/', f'/{enc}/')
    r = s.get('https://bandcamp.com/api/stream/1/refresh',
              params={'url': u}, timeout=30)
    try:
        data = r.json()
        new_url = data.get('url', data)
        print(enc, '->', r.status_code, str(new_url)[:130])
        if isinstance(new_url, str) and new_url.startswith('http'):
            h = s.head(new_url, timeout=20)
            print('   HEAD:', h.status_code, h.headers.get('Content-Type'), h.headers.get('Content-Length'))
    except Exception as e:
        print(enc, 'ERR', r.status_code, str(data)[:200] if 'data' in dir() else e)
