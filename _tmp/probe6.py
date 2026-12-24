# Probe 6: JSON-Kontext um download-bezogene Keys
import sys, re, html as html_mod
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
t = html_mod.unescape(s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text)
for key in ['has_free_download', 'download_pref', 'is_downloadable', 'free_album_download', 'download-link']:
    i = t.find(key)
    if i >= 0:
        print('---', key)
        print(t[max(0, i-300):i+400].replace('\n', ' '))
        print()
