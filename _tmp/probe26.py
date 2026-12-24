# Probe 26: free-download-Kontexte im HTML
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
html = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
hits = [mm.start() for mm in re.finditer('free-download', html)]
for h in hits:
    print('CTX @', h, ':', html[max(0,h-150):h+200].replace('\n',' '))
    print('-----')
