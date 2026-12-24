# Probe 25: download_url-Kontext im JS + download-Panel-HTML der Seite
import sys, json, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
js = s.get('https://s4.bcbits.com/client-bundle/1/trackpipe/tralbum-1a676442d48e155356d63d5e93a36218.js', timeout=30).text
for h in [222527, 222558]:
    print('CTX @', h, ':', js[max(0,h-400):h+400].replace('\n',' '))
    print('=====')

# Side: gibt es im HTML einen download-Endpoint oder free-download-Link?
html = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
print('html len', len(html))
for term in ['download_url', 'email_download', 'freeDownloadPage', 'download-info', 'free-download', 'flac', 'WAV', 'aiff']:
    hits = [mm.start() for mm in re.finditer(re.escape(term), html)]
    print(term, len(hits), hits[:5])
    for h in hits[:2]:
        print('   CTX:', html[max(0,h-200):h+250].replace('\n',' '))
