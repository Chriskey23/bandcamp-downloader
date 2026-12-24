# Probe 19: Komplettes data-tralbum-JSON inspizieren
import sys, json, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
html = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
m = re.search(r'data-tralbum="([^"]+)"', html)
data = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&'))
ti = data['trackinfo'][0]
print('trackinfo keys:', sorted(ti.keys()))
print('file keys:', list(ti['file'].keys()))
print('file values:', {k: v[:100] for k, v in ti['file'].items()})
# alle Keys mit 'download'
for k, v in data.items():
    if 'download' in k.lower() or 'enc' in str(k).lower():
        print('TOPKEY:', k, '=', str(v)[:300])
# irgendwo 'flac' im JSON?
raw = m.group(1)
print('flac im JSON:', raw.count('flac'))
for mm in list(re.finditer('flac', raw))[:5]:
    print('CTX:', raw[max(0,mm.start()-200):mm.start()+200])
