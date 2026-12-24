# Probe 18: URL-Konstruktion im Download-Flow
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
js = s.get('https://s4.bcbits.com/client-bundle/1/trackpipe/tralbum-1a676442d48e155356d63d5e93a36218.js', timeout=30).text
for pat in ['downloadUrl', 'getDownload', 'DownloadLink', '/email_download', 'dl_link', 'download?', 'download&', 'ts=']:
    ms = list(re.finditer(re.escape(pat), js))
    print(f'--- {pat}: {len(ms)}')
    for m in ms[:6]:
        print('CTX:', js[max(0,m.start()-300):m.start()+400].replace('\n',' '))
        print()
