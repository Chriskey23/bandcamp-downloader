# Probe 24: encodings_id im JS + download_url Baustelle + download_info Keys
import sys, json, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session
from urllib.parse import quote

s = make_session()
js = s.get('https://s4.bcbits.com/client-bundle/1/trackpipe/tralbum-1a676442d48e155356d63d5e93a36218.js', timeout=30).text
print('js len', len(js))
for term in ['encodings_id', 'download_url', 'downloadUrl', 'download-info', 'download_info', 'getDownloadUrl', 'flac']:
    hits = [mm.start() for mm in re.finditer(re.escape(term), js)]
    print(term, len(hits), hits[:10])
    for h in hits[:3]:
        print('   CTX:', js[max(0,h-250):h+300].replace('\n',' '))
