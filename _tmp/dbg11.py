# -*- coding: utf-8 -*-
import sys, zipfile, io, re, json
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
free_url = bd.get_free_download_url(s, "https://bandcamp.bandcamp.com/album/you-re-getting-warm")
urls = bd.get_download_urls(s, free_url)
fmt, dl = bd.pick_format(urls)

stat_url = re.sub(r'/download/(track|album)', r'/statdownload/\1', dl)
body = s.get(stat_url, timeout=60).text.strip()
print("BODY-ANFANG:", repr(body[:200]))
