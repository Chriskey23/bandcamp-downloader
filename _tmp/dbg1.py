# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
album = "https://bandcamp.bandcamp.com/album/"
urls = bd.get_album_track_urls(s, album)
t = urls[0]
info, final = bd.get_trackinfo(s, t)
print("Track:", t)
free = bd.get_free_download_url(s, final)
print("freeDownloadPage:", free)
if free:
    d = bd.get_download_urls(s, free)
    print("Formate:", sorted(d.keys()))
    fmt, u = bd.pick_format(d)
    print("gewaehlt:", fmt)
    print("URL:", u[:120])
    r = s.get(u, stream=True, timeout=60)
    print("direkt:", r.status_code, r.headers.get("Content-Type"))
    head = next(r.iter_content(16), b"")
    print("bytes:", head[:8])
    r.close()
dl, f2, info2 = bd.stream_url_for_track(s, t)
print("stream_url_for_track -> fmt:", f2, "url:", (dl or "")[:120])
