# Probe 23: /api/tralbum-Kontext + refresh-Endpoint mit Original-URL + enc-Parameter
import sys, json, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session
from urllib.parse import quote

s = make_session()
js = s.get('https://s4.bcbits.com/client-bundle/1/trackpipe/tralbum-1a676442d48e155356d63d5e93a36218.js', timeout=30).text
for mm in re.finditer(r'/api/tralbum', js):
    print('CTX:', js[max(0,mm.start()-400):mm.start()+500].replace('\n',' '))
    print('-----')

html = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
m = re.search(r'data-tralbum="([^"]+)"', html)
data = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&'))
url = data['trackinfo'][0]['file']['mp3-128']

# refresh-Endpoint mit Original-URL -> Antwortstruktur?
r = s.get('https://bandcamp.com/api/stream/1/refresh?url=' + quote(url, safe=''), timeout=20)
print('refresh original:', r.status_code, r.text[:400])
# mit enc-Parameter?
for extra in ['&enc=flac', '&encoding=flac']:
    r = s.get('https://bandcamp.com/api/stream/1/refresh?url=' + quote(url.replace('/mp3-128/','/flac/'), safe='') + extra, timeout=20)
    print('refresh flac'+extra, ':', r.status_code, r.text[:300])
