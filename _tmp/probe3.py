# Probe 3: Track-Seite analysieren
import sys, re, html as html_mod
sys.path.insert(0, '.')
from bandcamp_downloader import make_session, get_free_download_url, get_trackinfo, get_download_urls, pick_format

s = make_session()
url = 'https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2'
t = s.get(url, timeout=30).text
print('len', len(t))
print('freeDownloadPage vorkommen:', t.count('freeDownloadPage'))
for m in re.finditer(r'freeDownloadPage.{0,180}', t):
    print(repr(m.group(0)[:200]))

info, final_url = get_trackinfo(s, url)
print('final_url:', final_url)
fd = get_free_download_url(s, final_url)
print('freeDownloadPage:', fd)
if fd:
    page = html_mod.unescape(s.get(fd, timeout=30).text)
    urls = get_download_urls(s, fd)
    print('encs:', sorted(urls.keys()))
    if urls:
        print('gewaehlt:', pick_format(urls))
ti = info.get('trackinfo') or []
if ti and isinstance(ti[0], dict):
    print('trackinfo[0].file Keys:', sorted((ti[0].get('file') or {}).keys()))
