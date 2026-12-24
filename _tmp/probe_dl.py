import sys
sys.path.insert(0, '.')
from bandcamp_downloader import make_session
import re, html as htmllib

s = make_session()
t2 = htmllib.unescape(s.get('https://3rdavenue.bandcamp.com/track/closure?action=download', timeout=30).text)
scripts = list(dict.fromkeys(re.findall(r'src="([^"]+\.js[^"]*)"', t2)))
print('scripts:')
for x in scripts:
    print('  ', x)
# Suche nach download-bezogenen tokens
for pat in ['download_page', 'downloadPage', 'getDownload', 'download_form', 'package_download', 'encodings_id']:
    idxs = [m.start() for m in re.finditer(pat, t2)]
    if idxs:
        i = idxs[0]
        print('---', pat, len(idxs), ':', t2[max(0,i-150):i+250].replace('\n',' ')[:350])