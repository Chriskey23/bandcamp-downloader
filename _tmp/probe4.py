# Probe 4: Download-bezogene Links im HTML finden
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
t = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
# Alle Link-Muster mit "download" finden
pats = set(re.findall(r'[\w./?=&%-]*download[\w./?=&%-]*', t))
for p in sorted(pats):
    if len(p) < 120 and ('=' in p or 'download' in p):
        print(repr(p))
