# Probe 5: action=download Variante + data-tralbum Pruefung
import sys, re, json, html as html_mod
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
for url in [
    'https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2?action=download',
    'https://bandcamp.com/download?id=3440635292&type=t',
]:
    r = s.get(url, timeout=30)
    t = html_mod.unescape(r.text)
    print('===', url, '->', r.status_code, 'len', len(t), 'final', r.url)
    found = re.findall(r'"url":"(https://[^"]*?/download/(?:track|album)\?[^"]+)"', t)
    print('download-urls:', len(found))
    for u in sorted(set(found))[:10]:
        print(' ', u[:150])
