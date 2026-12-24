# Probe 10: JS-Bundles auf Download-/Stream-Endpoints untersuchen
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
t = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
scripts = re.findall(r'<script[^>]+src="([^"]+)"', t)
print('scripts:', scripts)
for src in scripts:
    try:
        js = s.get(src, timeout=30).text
    except Exception as e:
        print('ERR', src, e); continue
    hits = set(re.findall(r'["\'][^"\']*(?:/download|/stream|downloadUrl|freeDownload)[^"\']*["\']', js))
    interesting = [h for h in hits if 'bandcamp' in h or 'bcbits' in h or 'action=' in h or 'api' in h.lower()]
    print('---', src.split('/')[-1], 'len', len(js), 'hits', len(hits))
    for h in sorted(interesting)[:30]:
        print('   ', h[:200])
