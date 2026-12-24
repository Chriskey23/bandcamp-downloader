# Probe 8: file-URL Varianten auf FLAC/WAV/AAC testen
import sys, json, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session, get_trackinfo

s = make_session()
info, final_url = get_trackinfo(s, 'https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2')
f = info['trackinfo'][0]['file']
print(json.dumps(f, indent=1)[:600])
base = f.get('mp3-128')
variants = []
if base:
    variants.append(base)
    variants.append(re.sub(r'\.mp3$', '.flac', base))
    variants.append(re.sub(r'\.mp3$', '.wav', base))
    variants.append(base + '?flac=1')
    # bcbits Muster: -1750000000 ... oft quality im Pfad
for v in variants:
    try:
        r = s.head(v, timeout=20, allow_redirects=True)
        print(r.status_code, r.headers.get('Content-Type'), r.headers.get('Content-Length'), v[:130])
    except Exception as e:
        print('ERR', v[:100], e)
