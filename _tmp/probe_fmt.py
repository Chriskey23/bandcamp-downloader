# Probe: prueft, welche Formate ein Track/Album wirklich anbietet
import re, sys, os, html as html_mod
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bandcamp_downloader import (make_session, get_trackinfo, get_free_download_url,
                                 get_download_urls, pick_format)

url = sys.argv[1]
s = make_session()
info, final_url = get_trackinfo(s, url)
print("final_url:", final_url)

fd = get_free_download_url(s, final_url)
print("freeDownloadPage:", fd)
if fd:
    page = html_mod.unescape(s.get(fd, timeout=30).text)
    m = re.findall(r'"freeDownloadPage":"([^"]+)"', page)
    print("freeDownloadPage keys auf Seite:", m[:3])
    # alle download-URLs auf der Seite anzeigen
    found = re.findall(r'"url":"(https://[^"]+?/download/(?:track|album)\?[^"]+)"', page)
    for u in found:
        print("  URL:", u[:120])
    urls = get_download_urls(s, fd)
    print("encs:", sorted(urls.keys()))
    if urls:
        print("gewaehlt:", pick_format(urls))

# trackinfo file-Keys
trackinfo = info.get("trackinfo") or []
if trackinfo and isinstance(trackinfo[0], dict):
    print("trackinfo[0].file Keys:", sorted((trackinfo[0].get("file") or {}).keys()))
print("current.file Keys:", sorted(((info.get("current") or {}).get("file") or {}).keys()))
