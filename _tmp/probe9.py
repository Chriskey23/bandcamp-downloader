# Probe 9: Pfad-Segment der Stream-URL tauschen (mp3-128 -> flac/wav/...)
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session, get_trackinfo

s = make_session()
info, final_url = get_trackinfo(s, 'https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2')
base = info['trackinfo'][0]['file']['mp3-128']
for enc in ['flac', 'wav', 'aac', 'alac', 'mp3-320', 'aiff', 'mp3-v0']:
    v = base.replace('/mp3-128/', f'/{enc}/')
    try:
        r = s.head(v, timeout=20, allow_redirects=True)
        print(r.status_code, r.headers.get('Content-Type'), r.headers.get('Content-Length'), enc)
    except Exception as e:
        print('ERR', enc, e)
