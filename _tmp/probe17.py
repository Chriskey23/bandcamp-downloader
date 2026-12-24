# Probe 17: TralbumDownload-Implementierung in tralbum.js
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
js = s.get('https://s4.bcbits.com/client-bundle/1/trackpipe/tralbum-1a676442d48e155356d63d5e93a36218.js', timeout=30).text
for pat in ['TralbumDownload', 'begin', 'checksum', 'enc']:
    ms = list(re.finditer(re.escape(pat), js))
    print(f'--- {pat}: {len(ms)}')
# TralbumDownload-Definition
i = js.find('TralbumDownload')
while i != -1:
    print('=== @', i, ':', js[i:i+300].replace('\n',' '))
    i = js.find('TralbumDownload', i+1)
