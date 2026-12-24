# Probe 13: Alle /api/-Endpoints + download-bezogene Keys im tralbum-JS
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
js = s.get('https://s4.bcbits.com/client-bundle/1/trackpipe/tralbum-1a676442d48e155356d63d5e93a36218.js', timeout=30).text
apis = sorted(set(re.findall(r'["\'](?:/api/[^"\']+)["\']', js)))
print('APIs tralbum.js:')
for a in apis: print('  ', a)
# download-Verwandtes
for m in list(re.finditer(r'(getDownload|downloadUrl|download_url|/download)', js))[:15]:
    print('CTX:', js[max(0,m.start()-250):m.start()+250].replace('\n',' '))
    print()
